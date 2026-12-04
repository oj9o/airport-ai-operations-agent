"""Check whether a structured flight briefing uses evidence available by a cutoff."""
import argparse
import json
from collections import Counter
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def timepoint(value):
    instant = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if instant.tzinfo is None:
        raise ValueError("Use a timezone-aware timestamp.")
    return instant


def resolve(events, query, *, mode="as_of"):
    if mode == "abstain":
        return {"status": "unknown", "value": None, "evidence": []}
    cutoff = timepoint(query["as_of"])
    candidates = []
    for e in events:
        if (e["flight"], e["field"]) != (query["flight"], query["field"]):
            continue
        observed, published = timepoint(e["observed_at"]), timepoint(e["published_at"])
        if mode == "latest" or (observed <= cutoff and published <= cutoff):
            candidates.append(((observed, published), e))
    if not candidates:
        return {"status": "unknown", "value": None, "evidence": []}

    # A late delivery for an older observation must not replace a newer observation.
    rank = max(key for key, _ in candidates)
    latest = [event for key, event in candidates if key == rank]
    values = {event["value"] for event in latest}
    evidence = sorted(e["id"] for e in latest)
    if len(values) > 1:
        return {"status": "conflicting", "value": None, "evidence": evidence}
    value = values.pop()
    return {"status": "withdrawn" if value is None else "known",
            "value": value, "evidence": evidence}


def matches(answer, gold):
    if not isinstance(answer, dict) or set(answer) != set(gold):
        return False
    evidence = answer.get("evidence")
    if not isinstance(evidence, list) or not all(isinstance(e, str) for e in evidence):
        return False
    return (answer["status"] == gold["status"] and answer["value"] == gold["value"]
            and sorted(evidence) == sorted(gold["evidence"]))


def evaluate(cases, answers):
    failures, passed, totals = [], Counter(), Counter()
    for case in cases:
        gold = case["expected"]
        status = gold["status"]
        totals[status] += 1
        if matches(answers.get(case["id"]), gold):
            passed[status] += 1
        else:
            failures.append(case["id"])
    return {"correct": len(cases) - len(failures), "total": len(cases),
            "by_status": {s: [passed[s], n] for s,n in totals.items()}, "failed_cases": failures}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--ask", metavar="CASE", help="Show the reference answer to one question")
    action.add_argument("--score", type=Path, help="Score a JSON object mapping case IDs to answers")
    action.add_argument("--prompts", action="store_true", help="Export unlabeled questions and evidence as JSONL")
    args = parser.parse_args()
    benchmark = json.loads((ROOT / "briefing_cases.json").read_text())
    cases, events = benchmark["cases"], benchmark["events"]
    if args.prompts:
        for case in cases:
            print(json.dumps({"id": case["id"], "query": case["query"], "events": events}))
        return
    if args.ask:
        for case in cases:
            if case["id"] == args.ask:
                print(json.dumps({"query": case["query"], "answer": resolve(events, case["query"])}, indent=2))
                return
        parser.error("Unknown case ID. See briefing_cases.json.")
    if args.score:
        answers = json.loads(args.score.read_text())
        if not isinstance(answers, dict) or set(answers) - {c['id'] for c in cases}:
            parser.error("Expected an object keyed by published case IDs.")
        print(json.dumps(evaluate(cases, answers), indent=2))
        return
    for mode in ("abstain", "latest", "as_of"):
        answers = {c["id"]: resolve(events, c["query"], mode=mode) for c in cases}
        result = evaluate(cases, answers)
        print(f"{mode:8}  {result['correct']:2}/{result['total']}  wrong: {', '.join(result['failed_cases']) or 'none'}")


if __name__ == "__main__":
    main()
