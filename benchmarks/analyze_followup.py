"""Summarize complete, position-matched follow-up runs against the frozen dataset."""

import argparse
from collections import Counter
import gzip
import json
from pathlib import Path
from statistics import median, quantiles


RUNS = ("lemonade", "ollama", "lemonade-4b", "ollama-4b")
ROUTES = ("lookup", "answer", "abstain", "clarify", "reject")


def read_run(path, cases):
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt", encoding="utf-8") as source:
        rows = [json.loads(line) for line in source]
    if len(rows) != len(cases) + 2 or not rows[0].get("warmup"):
        raise ValueError(f"{path}: expected one warm-up, every test case, and an embedding probe")
    measured = rows[1:-1]
    for index, ((route, prompt, value), row) in enumerate(zip(cases, measured, strict=True), 1):
        expected = (index, route, prompt, value, False)
        recorded = tuple(row[key] for key in ("case", "expected_route", "prompt", "expected_value", "warmup"))
        if expected != recorded:
            raise ValueError(f"{path}: recorded data differs at case {index}")
    dimension = rows[-1]["embedding_probe"].get("dimensions")
    if dimension != 768:
        raise ValueError(f"{path}: expected a 768-dimensional embedding probe, got {dimension}")
    return measured


def summarize(rows):
    score = Counter(row["expected_route"] for row in rows if row["passed"])
    directions = Counter(
        (row["expected_route"], (row.get("decision") or {}).get("route") or "invalid")
        for row in rows
    )
    latencies = [row["seconds"] for row in rows]
    return {
        "passed": sum(score.values()),
        "valid": sum(row["structured_valid"] for row in rows),
        "passes_by_route": {route: score[route] for route in ROUTES},
        "observed_routes": {
            route: {observed: directions[route, observed] for observed in (*ROUTES, "invalid")}
            for route in ROUTES
        },
        "observed_chat_responses": sum(len(row.get("responses", [])) for row in rows),
        "second_chat_responses_on_non_lookup": sum(
            len(row.get("responses", [])) == 2 and row["expected_route"] != "lookup" for row in rows
        ),
        "median_seconds": median(latencies),
        "p95_seconds": quantiles(latencies, n=100)[94],
    }


def compare(a, b):
    pairs = list(zip(a, b, strict=True))
    return {
        "exact_decision_agreements_including_shared_invalid": sum(
            left.get("decision") == right.get("decision") for left, right in pairs
        ),
        "score_disagreement_cases": [
            left["case"] for left, right in pairs if left["passed"] != right["passed"]
        ],
        "improved_cases": [left["case"] for left, right in pairs if not left["passed"] and right["passed"]],
        "regressed_cases": [left["case"] for left, right in pairs if left["passed"] and not right["passed"]],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", type=Path, default=Path(__file__).with_name("followup-100.json"))
    parser.add_argument("--evidence", type=Path, default=Path(__file__).with_name("evidence"))
    args = parser.parse_args()
    cases = json.loads(args.dataset.read_text())
    if Counter(row[0] for row in cases) != {route: 20 for route in ROUTES}:
        raise ValueError("Expected 20 cases for each route")
    results = {}
    for name in RUNS:
        raw = args.evidence / f"{name}-routed-followup-100.jsonl"
        results[name] = read_run(raw if raw.is_file() else raw.with_suffix(".jsonl.gz"), cases)
    print(json.dumps({
        "runs": {name: summarize(results[name]) for name in RUNS},
        "comparisons": {
            f"{a}_vs_{b}": compare(results[a], results[b]) for a, b in (
                ("lemonade", "ollama"),
                ("lemonade-4b", "ollama-4b"),
                ("lemonade", "lemonade-4b"),
                ("ollama", "ollama-4b"),
            )
        },
    }, indent=2))


if __name__ == "__main__":
    main()
