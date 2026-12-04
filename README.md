# Can a flight briefing support its claims?

A gate change was observed at 09:05 but only published at 09:12. If someone asks for the gate at 09:08, the answer is **A2**, with source **g01**. The newer gate, B6, becomes a supported answer at 09:12.

This small evaluation kit checks a reporting system’s structured answers against a timestamped event log. It tests four things that can go wrong in an airport briefing: looking ahead, using an outdated correction, overlooking a withdrawal, and choosing a side when two sources conflict.

## Run the benchmark

Only Python 3.9+ is required.

```sh
python3 briefing_eval.py
python3 briefing_eval.py --ask observed-but-unpublished
python3 -m unittest -v test_briefing_eval
```

| Strategy | Exact answers | What happened |
| --- | ---: | --- |
| Always return unknown | 3 / 14 | Correct when the requested information was missing |
| Use the latest entry across the full log | 5 / 14 | Returned information published after the question |
| Filter by the cutoff, then resolve revisions | 14 / 14 | Matched all 14 published expectations, including the source IDs |

These are results for three deterministic strategies on a deliberately small, synthetic regression suite. It includes 12 events, two fictional flights with records, and a third flight with no records. A language model has yet to be evaluated here.

## Evaluate another system

1. Export the 14 questions and event logs using `python3 briefing_eval.py --prompts > questions.jsonl`. Each line contains a question and its source records. Expected answers are omitted from this export.
2. For each flight, field and cutoff, consider records whose observation **and** publication times are at or before the cutoff. Use the latest observation time. For a revision of that same observation, use the latest publication time. Cite all records tied at that rank. Matching values support one answer, differing values mean `conflicting`, and a null value means `withdrawn`. With no eligible records, return `unknown` and an empty evidence list.
3. Save the responses keyed by case ID and run `python3 briefing_eval.py --score answers.json`. A match requires the correct status, value and exact set of source IDs. Missing answers fail. The output includes the score by status and the IDs of failed cases.

A valid partial submission looks like this:

```json
{
  "observed-but-unpublished": {"status": "known", "value": "A2", "evidence": ["g01"]}
}
```

The [fixtures and labels](briefing_cases.json) are public so failures can be inspected. The score measures the assistant’s structured claims on these cases. Generalization would need fresh, independently labeled timelines. The kit does not score unrestricted prose.

## Original report example

`python3 app.py` still runs the [original report template](app.py). It formats a weather-delay description and four fixed follow-up items into a draft for a person to review. The benchmark above can be used separately with any system that returns the answer schema.

Mouza AlDarmaki · Built with Codex assistance.
