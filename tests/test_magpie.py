import json
import os
import runpy
import sqlite3
import subprocess
import sys
import time
from contextlib import closing
from datetime import datetime

import pytest

from native import ROOT, run


ASTRA = "gpt-6.3-astra"
SOL = "gpt-6.2-sol"


@pytest.fixture
def planner(tmp_path):
    user = tmp_path / "user"
    run(ROOT, "export", "codex", user)
    home = user / ".codex"
    env = dict(os.environ, HOME=str(user), USERPROFILE=str(user),
               CODEX_HOME=str(home), CODEX_THREAD_ID="thread-00")
    (home / "config.toml").write_text(f'model = "{ASTRA}"\nmodel_catalog_json = "models.json"\n')
    logs = user / ".config/magpie/routing"
    logs.mkdir(parents=True)
    events = [dict(session="thread-00", status=200, provider="codex", served=ASTRA)]
    models = []
    for name in (ASTRA, SOL, "gpt-6-luna"):
        for prefix in ("", "bzs/auto/"):
            route = (prefix or "codex/") + name
            levels = [{"effort": value} for value in ("low", "medium", "high", "xhigh")]
            models.append(dict(slug=prefix + name, display_name=name.upper(),
                               supported_reasoning_levels=levels))
            events.append(dict(session="thread-00", kind="collab_spawn", model=route,
                               served=name, provider=route.split("/")[0], status=200,
                               sealedTask=True, effort="high"))
    events.append(dict(session="thread-00", kind="collab_spawn", model="bzs/auto/gpt-6-luna",
                       status=400, error="sealed subagent task"))
    (home / "models.json").write_text(json.dumps({"models": models}))
    before = datetime.fromisoformat("2025-12-31T23:59:59Z").timestamp()
    for path in (home / "config.toml", home / "models.json"):
        os.utime(path, (before, before))
    with (logs / "events.jsonl").open("w") as stream:
        for index, row in enumerate(events):
            stream.write(json.dumps(dict(row, time=f"2026-01-01T00:00:{index:02}Z")) + "\n")

    def invoke(*tasks, thread="thread-00"):
        script = home / "praxis/magpie_v2.py"
        output = subprocess.check_output([sys.executable, "-ISB", script, *tasks],
                                         env=dict(env, CODEX_THREAD_ID=thread))
        result = json.loads(output)
        return result.get("plan", result)

    return home, invoke


@pytest.mark.parametrize("changed", ["config.toml", "models.json"])
def test_fast_batch_checks_every_eligible_route_and_refreshes_after_change(planner, changed):
    home, plan = planner
    tasks = ("reviewer:moderate", "worker:moderate")
    live = (ASTRA, SOL, "bzs/auto/" + ASTRA, "bzs/auto/" + SOL)
    expected = plan(*tasks, "--live", *live)
    assert plan(*tasks, "--fast") == expected
    assert plan("reviewer:moderate", "worker:simple", "--fast") == {"needs_live": True}

    # Only the unselected native reviewer route predates the change.
    stamp = datetime.fromisoformat("2026-01-01T00:00:01Z").timestamp()
    os.utime(home / changed, (stamp, stamp))
    assert plan(*tasks, "--fast") == {"needs_live": True}
    assert plan(*tasks, "--fast", "--exclude", ASTRA) == expected
    assert plan(*tasks, "--live", *live) == expected
    restricted = plan(*tasks, "--live", ASTRA, SOL, "bzs/auto/" + ASTRA + "=medium")
    assert restricted[0]["spawn"]["model"] == ASTRA


def test_fast_delivery_must_match_effort_and_follow_last_rejection(planner):
    home, plan = planner
    log = home.parent / ".config/magpie/routing/events.jsonl"
    route = "bzs/auto/" + ASTRA
    task = "reviewer:moderate:" + route
    child = dict(session="thread-00", kind="collab_spawn", model=route, provider="bzs",
                 served=ASTRA, status=200, sealedTask=True, effort="high")

    def append(second, **changes):
        event = child | changes | {"time": f"2026-01-01T00:00:{second:02}Z"}
        with log.open("a") as stream:
            stream.write(json.dumps(event) + "\n")

    append(8, status=400, error="sealed subagent task")
    append(8)
    assert "blocked" in plan(task, "--live", route)[0]
    append(9, effort="medium")
    append(10, tries=[dict(id="bzs", served=ASTRA, status=200, effort="medium")])
    assert plan(task, "--fast") == {"needs_live": True}
    assert plan(task, "--live", route)[0]["spawn"]["model"] == route
    append(11)
    assert plan(task, "--fast") == plan(task, "--live", route)


def test_fast_needs_live_for_a_proven_extra_route(planner):
    home, plan = planner
    path = home / "models.json"
    catalog = json.loads(path.read_text())
    catalog["models"] = [row for row in catalog["models"] if row["slug"] != SOL]
    before = path.stat().st_mtime
    path.write_text(json.dumps(catalog))
    os.utime(path, (before, before))
    assert plan("worker:moderate", "--fast") == {"needs_live": True}
    assert plan("worker:moderate", "--live", SOL + "=high")[0]["spawn"]["model"] == SOL


def test_first_call_waits_for_complete_parent_record_and_fails_closed(planner, monkeypatch):
    home, _ = planner
    script = runpy.run_path(str(home / "praxis/magpie_v2.py"))
    logs = home.parent / ".config/magpie/routing"
    record = json.dumps(dict(time="2026-01-01T00:00:09Z", session="new-01", status=200,
                             provider="codex", served=ASTRA))
    chunks = iter([record[:-1], record[-1:] + "\n"])

    def write_chunk(delay):
        with (logs / "new.jsonl").open("a") as stream:
            stream.write(next(chunks))

    monkeypatch.setattr(time, "sleep", write_chunk)
    summary, confirmed, rotation = script["current_evidence"](logs, "new-01")
    assert summary["parent"] == ("codex", ASTRA)
    assert "high" in confirmed["codex/" + ASTRA]
    assert rotation.select(["bzs", "codex"], ASTRA, 0) == "codex"
    waits = []
    monkeypatch.setattr(time, "sleep", waits.append)
    with pytest.raises(script["MissingParent"]):
        script["current_evidence"](logs, "absent-02")
    assert 0 < sum(waits) <= 1


def test_rotation_staggers_concurrent_parents_and_keeps_local_split(planner):
    home, plan = planner
    log = home.parent / ".config/magpie/routing/events.jsonl"
    threads = ["first-00", "second-00", "third-00"]
    tasks = ("reviewer:moderate", "worker:moderate", "--fast", "--used")
    with log.open("a") as stream:
        for thread, ms in zip(threads, [3000, 1000, 2000]):
            stream.write(json.dumps(dict(session=thread, time="2026-01-01T00:01:00Z",
                                         provider="codex", served=ASTRA, status=200, ms=ms)) + "\n")

    def models(thread):
        return [item["spawn"]["model"] for item in plan(*tasks, thread=thread)]

    native_first = [ASTRA, "bzs/auto/" + SOL]
    other_first = ["bzs/auto/" + ASTRA, SOL]
    assert [models(t) for t in threads] == [native_first, native_first, other_first]
    assert models(threads[2]) == other_first

    # These children arrive in reverse parent order. Repeated HTTP calls add no turns.
    with log.open("a") as stream:
        for second, index in enumerate([0, 2, 1, 2], 10):
            provider = "bzs" if index == 2 else "codex"
            route = "bzs/auto/" + ASTRA if provider == "bzs" else "codex/" + ASTRA
            stream.write(json.dumps(dict(session=threads[index], kind="collab_spawn", model=route,
                                         served=ASTRA, provider=provider, status=200, sealedTask=True,
                                         effort="high", time=f"2026-01-01T00:01:{second}Z")) + "\n")
        stream.write(json.dumps(dict(session="next-01", time="2026-01-01T00:02:00Z",
                                     provider="codex", served=ASTRA, status=200)) + "\n")
    assert models("next-01") == other_first
    assert plan("worker:moderate", "--fast", "--used", thread="next-01")[0]["spawn"]["model"] == SOL
    assert plan("reviewer:moderate", "--used", "bzs/auto/" + ASTRA,
                thread="next-01")[0]["spawn"]["model"] == ASTRA


def test_rotation_ignores_stale_unassigned_sessions_and_other_backends(planner):
    home, plan = planner
    log = home.parent / ".config/magpie/routing/events.jsonl"
    with log.open("a") as stream:
        for second, thread, provider in [(8, "idle-00", "codex"), (42, "else-00", "other"),
                                         (44, "current-00", "codex")]:
            stream.write(json.dumps(dict(time=f"2026-01-01T00:00:{second:02}Z", session=thread,
                                         provider=provider, served=ASTRA, status=200)) + "\n")
    assert plan("reviewer:moderate", "--fast", "--used", thread="current-00")[0]["spawn"]["model"] == ASTRA


def test_tiers_and_balancing(planner):
    _, plan = planner
    tasks = [f"{role}:{level}" for level in ("simple", "moderate", "complex")
             for role in ("reviewer", "worker")]
    calls = [entry["spawn"] for entry in plan(*tasks)]
    assert all(call["fork_turns"] == "none" for call in calls)
    assert [(c["model"], c["reasoning_effort"]) for c in calls] == [
        ("bzs/auto/" + ASTRA, "medium"), (SOL, "medium"),
        (ASTRA, "high"), ("bzs/auto/" + SOL, "high"),
        ("bzs/auto/" + ASTRA, "xhigh"), (ASTRA, "medium"),
    ]
    assert plan("explorer:simple")[0]["spawn"]["model"] == "gpt-6-luna"


def test_independent_locks_and_fixed_sibling_first(planner):
    home, plan = planner
    path = home / "agents/worker.toml"
    path.write_text(f'model = "bzs/auto/{SOL}"\n', encoding="utf-8")
    reviewer, worker = plan("reviewer:moderate", "worker:moderate")
    assert reviewer["spawn"]["model"] == ASTRA
    assert "model" not in worker["spawn"] and worker["spawn"]["reasoning_effort"] == "high"
    assert "blocked" in plan(f"worker:moderate:{SOL}")[0]
    assert "blocked" in plan("worker:moderate", "--live", ASTRA + "=low", "bzs/auto/" + SOL)[0]
    path.write_text('model_reasoning_effort = "high"\n')
    worker = plan("worker:simple")[0]
    assert worker["spawn"]["model"].endswith(SOL)
    assert "reasoning_effort" not in worker["spawn"]
    path.write_text(f'model = "{ASTRA}"\nmodel_reasoning_effort = "medium"\n')
    worker = plan("worker:complex")[0]
    assert worker["spawn"] == {"agent_type": "worker", "fork_turns": "none"}
    assert worker["effective"] == [ASTRA, "medium"]


def test_replan_and_upgrade_only_with_confirmed_routes(planner):
    _, plan = planner
    call = plan("worker:moderate", "--exclude", "bzs/auto/" + SOL)[0]["spawn"]
    assert call["model"] == SOL
    assert plan("worker:moderate", "--inherit")[0]["effective"] == [ASTRA, "medium"]
    assert "blocked" in plan("worker:moderate", "--live", "other/auto/" + SOL + "=high")[0]
    assert "blocked" in plan("reviewer:complex", "--live", ASTRA + "=high")[0]
    assert "blocked" in plan("reviewer:moderate::low")[0]


def test_history_counts_only_direct_children_once(planner):
    home, plan = planner
    with closing(sqlite3.connect(home / "state_5.sqlite")) as db:
        db.executescript(f"""
            CREATE TABLE threads(id TEXT, model TEXT);
            CREATE TABLE thread_spawn_edges(parent_thread_id TEXT, child_thread_id TEXT);
            INSERT INTO threads VALUES ('a','bzs/auto/{SOL}'), ('b','{SOL}');
            INSERT INTO thread_spawn_edges VALUES ('thread-00','a'), ('other','b');
        """)
    assert plan("reviewer:moderate")[0]["spawn"]["model"] == ASTRA
    assert plan("reviewer:moderate", "--used")[0]["spawn"]["model"] == "bzs/auto/" + ASTRA
    assert plan("reviewer:moderate", "--used", "bzs/auto/" + ASTRA, SOL, SOL)[0]["spawn"]["model"] == ASTRA
