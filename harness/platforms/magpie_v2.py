"""Check Magpie V2 evidence or plan a batch of Codex subagents, without writes."""

import argparse
import gzip
import json
import os
import sqlite3
import sys
import time
import tomllib
from collections import Counter
from contextlib import closing
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path


ASTRA = "gpt-6.3-astra"
SOL = "gpt-6.2-sol"
DIFFICULTIES = ("simple", "moderate", "complex")
TIERS = {
    "reviewer": [(ASTRA, "medium"), (ASTRA, "high"), (ASTRA, "xhigh")],
    "worker": [(SOL, "medium"), (SOL, "high"), (ASTRA, "medium")],
}
MODELS = ("gpt-6-luna", "gpt-6.1-terra", SOL, ASTRA)
PENDING_SECONDS = 30


class MissingParent(ValueError):
    """The current thread has no completed gateway request yet."""


def delivery(row, route):
    parts = route.split("/")
    if len(parts) < 2 or not all(parts):
        return None
    if row.get("status") == 200:
        if (row.get("sealedTask") is True and row.get("provider") == parts[0]
                and row.get("served") == parts[-1]):
            return True
    elif "sealed subagent task" in str(row.get("error", "")).lower():
        return False
    return None


def events(directory):
    # Retain only routing metadata. Concurrent requests can finish out of order.
    for path in directory.iterdir():
        if not path.name.endswith((".jsonl", ".jsonl.gz")):
            continue
        opener = gzip.open if path.suffix == ".gz" else open
        with opener(path, "rb") as stream:
            for line in stream:
                if not line.strip():
                    continue
                row = json.loads(line)
                session = row.get("session")
                if not session:
                    continue
                kind = row.get("kind")
                if kind == "collab_spawn":
                    route = row.get("model")
                    verdict = delivery(row, route) if route else None
                    if verdict is None:
                        continue
                elif kind in (None, "agent_created_thread") and row.get("status") == 200:
                    route = None
                    verdict = (row.get("provider"), row.get("served"))
                else:
                    continue
                when = datetime.fromisoformat(row["time"])
                if when.tzinfo is None:
                    raise ValueError("missing time zone")
                effort = row.get("effort")
                if route and verdict and row.get("tries"):
                    attempt = row["tries"][-1]
                    if (attempt.get("id"), attempt.get("served"), attempt.get("effort"),
                            attempt.get("status")) != (row["provider"], row["served"], effort, 200):
                        effort = None
                # Only completed parent requests are visible to concurrent planners.
                completed = when.timestamp() + (row.get("ms") or 0) / 1000
                yield when, session, route, verdict, effort, completed


@dataclass
class Rotation:
    last: dict[tuple[str, str], tuple[int, float]]
    pending: list[int]

    def select(self, tied, name, seed):
        if len(tied) == 1:
            return tied[0]
        order = sorted(tied, key=lambda key: self.last.get((name, key), (-1, 0)))
        newest = self.last.get((name, order[-1]))
        if newest is None:
            return tied[seed % len(tied)]
        offset = sum(index > newest[0] for index in self.pending)
        return order[offset % len(order)]


def prior_rotation(starts, launches, backend, thread):
    # Use a stable parent order even if parallel children finish in reverse order.
    cutoff = starts[backend, thread]
    earlier = sorted((ready, parent) for (source, parent), ready in starts.items()
                     if source == backend and (ready, parent) < (cutoff, thread))
    last = {}
    pending = []
    for index, (ready, parent) in enumerate(earlier):
        assigned = launches.get((backend, parent))
        if assigned is None:
            if cutoff - ready <= PENDING_SECONDS:
                pending.append(index)
            continue
        for pair, first in assigned.items():
            last[pair] = (index, first)
    return Rotation(last, pending)


def summarize(directory, thread):
    parents = {}
    latest = {}
    starts = {}
    launches = {}
    ordered = sorted(events(directory), key=lambda event: event[0])
    for when, session, route, value, effort, completed in ordered:
        if route is None:
            parents[session] = value
            key = (value, session)
            starts[key] = min(starts.get(key, completed), completed)
            continue
        backend = parents.get(session)
        if not backend or not all(backend):
            continue
        routes = latest.setdefault(backend, {})
        assigned = launches.setdefault((backend, session), {})
        # A rejection invalidates all efforts, including successes at the same instant.
        if not value:
            routes[route] = (when, {})
            continue
        rejected, successes = routes.setdefault(route, (None, {}))
        if when != rejected:
            successes[effort] = when.timestamp()
            # Retain one first use per parent, model version and actual channel.
            assigned.setdefault((model_name(route), channel(route)), when.timestamp())

    current = parents.get(thread)
    if not current or not all(current):
        raise MissingParent("unknown current backend")
    routes = latest.get(current, {})
    confirmed = {route: successes for route, (_, successes) in routes.items() if successes}
    summary = {
        "parent": current,
        "thread_byte": int(thread[-2:], 16),
        "confirmed": sorted(confirmed),
        "rejected": sorted(routes.keys() - confirmed.keys()),
    }
    return summary, confirmed, prior_rotation(starts, launches, current, thread)


def current_evidence(directory, thread):
    # A streamed tool call can start while Magpie is still writing the parent request.
    for delay in (0.1, 0.3, 0.6):
        try:
            return summarize(directory, thread)
        except (MissingParent, json.JSONDecodeError, FileNotFoundError, PermissionError):
            time.sleep(delay)
    return summarize(directory, thread)


def gateway(model):
    return model if "/" in model else "codex/" + model


def channel(model):
    return gateway(model).split("/", 1)[0]


def model_name(model):
    return model.rsplit("/", 1)[-1]


def read_toml(path):
    with path.open("rb") as stream:
        return tomllib.load(stream)


def catalog(path, live):
    supported = {}
    for item in json.loads(path.read_bytes())["models"]:
        model = item["slug"]
        if model_name(model) not in MODELS:
            continue
        levels = {level["effort"] for level in item.get("supported_reasoning_levels", [])}
        if (item.get("visibility") == "hide" or item.get("supported_in_api") is False
                or item.get("multi_agent_version") == "v1"
                or not item.get("display_name", "").startswith("GPT-")):
            levels.clear()
        supported[model] = supported.get(model, levels) & levels

    if live:
        # An explicit host snapshot restricts membership and can supply additional IDs.
        active = {}
        for entry in live:
            model, _, efforts = entry.partition("=")
            if model_name(model) not in MODELS:
                continue
            levels = set(efforts.split(",")) if efforts else supported.get(model, set())
            levels &= supported.get(model, levels)
            active[model] = active.get(model, levels) & levels
        return active
    return supported


def previous_assignments(home, thread):
    # Count each child once, including finished siblings. Never count HTTP requests.
    databases = [path for path in home.glob("state_*.sqlite") if path.stem[6:].isdigit()]
    if not databases:
        return []
    db = max(databases, key=lambda path: int(path.stem[6:]))
    with closing(sqlite3.connect(db.as_uri() + "?mode=ro", uri=True, timeout=1)) as con:
        rows = con.execute("""
            SELECT model FROM threads WHERE model IS NOT NULL AND id IN (
                SELECT child_thread_id FROM thread_spawn_edges WHERE parent_thread_id = ?
            )
        """, (thread,))
        return [row[0] for row in rows]


@dataclass
class Choice:
    role: str
    routes: list[str]
    effort: str
    pass_model: bool
    pass_effort: bool

    def dispatch(self, model):
        spawn = {"agent_type": self.role, "fork_turns": "none"}
        if self.pass_model:
            spawn["model"] = model
        if self.pass_effort:
            spawn["reasoning_effort"] = self.effort
        result = {"spawn": spawn}
        if not self.pass_model or not self.pass_effort:
            result["effective"] = [model, self.effort]
        return result


def pairs(role, level, model, effort):
    if role == "explorer":
        names = [model_name(model)] if model else MODELS[level:]
        return [(name, effort or ("low", "medium", "high")[level]) for name in names]
    tiers = TIERS[role]
    if effort:
        # An explicit effort is a lock. For a worker, medium can describe two tiers.
        preferred = tiers[level:] + tiers[:level]
        return [pair for pair in preferred if pair[1] == effort]
    return tiers[level:]


def candidates(task, locks, supported, allowed, default, inherit):
    role, difficulty, requested, effort = task
    level = DIFFICULTIES.index(difficulty)
    locked = locks.get("model")
    locked_effort = locks.get("model_reasoning_effort")
    fixed = locked or (default if inherit else None)
    if inherit and not fixed:
        return None
    if requested and fixed and requested != fixed:
        return None
    if effort and locked_effort and effort != locked_effort:
        return None
    model = fixed or requested
    for name, selected in pairs(role, level, model, locked_effort or effort):
        if locked and not locked_effort and selected not in supported.get(default, ()):
            continue
        routes = [key for key, levels in supported.items()
                  if gateway(key) in allowed and model_name(key) == name and selected in levels
                  and (not model or key == model)]
        if routes:
            return Choice(role, routes, selected, not fixed, not locked_effort)
    return None


def allocate(choices, previous, seed, rotation=None):
    rotation = rotation or Rotation({}, [])
    totals = Counter(channel(model) for model in previous)
    per_model = Counter((channel(model), model_name(model)) for model in previous)
    usage = Counter(previous)
    result = [None] * len(choices)
    pending = []
    for index, choice in enumerate(choices):
        if choice is None:
            result[index] = {"blocked": "No compatible route, model and effort for these settings"}
            continue
        channels = {channel(route) for route in choice.routes}
        pending.append((len(channels), len(choice.routes) > 1, index, channels))

    for _, _, index, channels in sorted(pending):
        choice = choices[index]
        name = model_name(choice.routes[0])
        load = {key: (per_model[key, name], totals[key]) for key in channels}
        minimum = min(load.values())
        tied = sorted(key for key in channels if load[key] == minimum)
        selected = rotation.select(tied, name, seed)
        routes = (route for route in choice.routes if channel(route) == selected)
        model = min(routes, key=lambda route: (usage[route], route))
        result[index] = choice.dispatch(model)
        totals[selected] += 1
        per_model[selected, name] += 1
        usage[model] += 1
    return result


def verified_batch(choices, confirmed, supported, changed):
    # A live host may advertise an extra proven route missing from the local catalog.
    known = {gateway(model) for model in supported}
    if any(route not in known and model_name(route) in MODELS for route in confirmed):
        return False
    now = time.time()
    for choice in choices:
        if choice is None:
            return False
        for model in choice.routes:
            last = confirmed[gateway(model)].get(choice.effort)
            if last is None or not changed < last <= now:
                return False
    return True


def plan(home, thread, summary, confirmed, rotation, args):
    config_path = home / "config.toml"
    config = read_toml(config_path)
    catalog_path = home / config["model_catalog_json"]
    supported = catalog(catalog_path, args.live)
    default = args.default or config.get("agent_model") or config.get("model")
    allowed = set(summary["confirmed"]) - {gateway(model) for model in args.exclude}
    roles = {}
    choices = []
    for raw in args.tasks:
        fields = raw.split(":")
        role = fields[0]
        if role not in (*TIERS, "explorer") or not 2 <= len(fields) <= 4:
            sys.exit("Expected role:difficulty[:model[:effort]] for reviewer, worker or explorer.")
        if fields[1] not in DIFFICULTIES:
            sys.exit("Expected a difficulty of simple, moderate or complex.")
        if role not in roles:
            entry = config.get("agents", {}).get(role, {})
            path = home / entry.get("config_file", f"agents/{role}.toml")
            roles[role] = read_toml(path)
        task = fields + [""] * (4 - len(fields))
        choices.append(candidates(task, roles[role], supported, allowed, default, args.inherit))
    if args.fast:
        changed = max(config_path.stat().st_mtime, catalog_path.stat().st_mtime)
        if not verified_batch(choices, confirmed, supported, changed):
            return {"needs_live": True}
    previous = previous_assignments(home, thread) if args.used is None else args.used
    return {"plan": allocate(choices, previous, summary["thread_byte"], rotation)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("tasks", nargs="*", metavar="role:difficulty[:model[:effort]]")
    parser.add_argument("--exclude", action="append", default=[], metavar="ID")
    parser.add_argument("--inherit", action="store_true", help="Use the default model for unlocked roles")
    parser.add_argument("--default", metavar="ID", help="Effective default subagent model")
    parser.add_argument("--used", nargs="*", metavar="ID", help="Replace session history with prior launches")
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--fast", action="store_true",
                        help="Require exact sealed deliveries since the last catalog/config change")
    source.add_argument("--live", nargs="+", metavar="ID[=effort,...]", help="Live host model snapshot")
    args = parser.parse_args()
    thread = os.environ["CODEX_THREAD_ID"]
    summary, confirmed, rotation = current_evidence(Path.home() / ".config/magpie/routing", thread)
    if not args.tasks:
        return summary
    home = Path(os.environ.get("CODEX_HOME", Path.home() / ".codex")).resolve()
    return plan(home, thread, summary, confirmed, rotation, args)


if __name__ == "__main__":
    try:
        print(json.dumps(main()))
    except MissingParent:
        sys.exit("Cannot verify the current parent backend in the Magpie routing log.")
    except sqlite3.Error:
        sys.exit("Codex history unavailable. Supply prior successful launches with --used.")
    except (OSError, EOFError, ValueError, KeyError, TypeError, AttributeError):
        sys.exit("Cannot verify the current thread, Magpie logs, model catalog or role configuration.")
