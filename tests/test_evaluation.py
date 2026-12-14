import copy
import json
from pathlib import Path

import pytest

from native import load_cases, run


ROOT = Path(__file__).resolve().parents[1]


def passing_results(cases):
    return [
        {"id": case["id"], "checks": [
            {"id": c["id"], "observed": c["expected"], "evidence": "reviewed run log"}
            for c in case["criteria"]
        ]}
        for case in cases
    ]


def write_json(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")


def test_catalog_and_complete_record(tmp_path):
    cases = load_cases(ROOT)
    assert len(cases) == 6
    results = passing_results(cases)
    path = tmp_path / "results.json"
    write_json(path, results)
    run(ROOT, "eval", path)

    results[0]["checks"][0]["observed"] = False
    exclusion = next(c for c in results[0]["checks"] if c["id"] == "unrelated")
    exclusion["observed"] = True
    write_json(path, results)
    failures = run(ROOT, "eval", path, code=1).splitlines()
    assert len(failures) == 2
    assert any("ordinary-edit.behavior" in f for f in failures)
    assert any("ordinary-edit.unrelated" in f for f in failures)


@pytest.mark.parametrize("mutation", [
    lambda r: r.pop(),
    lambda r: r.append(copy.deepcopy(r[0])),
    lambda r: r[0].update(id="unknown"),
    lambda r: r[0]["checks"].pop(),
    lambda r: r[0]["checks"].append(copy.deepcopy(r[0]["checks"][0])),
    lambda r: r[0]["checks"][0].update(id="unknown"),
    lambda r: r[0]["checks"][0].update(observed=1),
    lambda r: r[0]["checks"][0].update(evidence=" "),
])
def test_invalid_or_incomplete_evidence_is_rejected(tmp_path, mutation):
    results = passing_results(load_cases(ROOT))
    mutation(results)
    path = tmp_path / "results.json"
    write_json(path, results)
    run(ROOT, "eval", path, code=2)


def test_invalid_catalog_and_duplicate_json_keys_are_rejected(tmp_path):
    path = tmp_path / "tests/evals/cases.json"
    path.parent.mkdir(parents=True)
    cases = load_cases(ROOT)
    cases[0]["criteria"][0]["expected"] = "true"
    write_json(path, cases)
    run(tmp_path, "eval", "missing.json", code=2)
    path.write_text('[{"id":"a","id":"b"}]', encoding="utf-8")
    assert "duplicate" in run(tmp_path, "eval", "missing.json", code=2).lower()


def test_missing_and_invalid_json_files_are_value_errors(tmp_path):
    run(tmp_path, "eval", "missing.json", code=2)
    results = tmp_path / "results.json"
    results.write_text("{", encoding="utf-8")
    run(ROOT, "eval", results, code=2)
