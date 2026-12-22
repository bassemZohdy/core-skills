"""Measure TypeSafe's Jev on the labeled judge set. Advisory only; it gates nothing.

Billed per input token, so it runs only by hand. It sends only the public synthetic
text in tests/fixtures/judge-labels.json. API format: https://docs.typesafe.ai/api/system-one
"""
from collections import defaultdict
import json
import os
from pathlib import Path
import sys
import time
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
LABELS = ROOT / "tests" / "fixtures" / "judge-labels.json"
URL = "https://api.typesafe.ai/v1/systemone"
# Pinned: an alias such as jev-latest can move to another version between runs.
MODEL = "jev-1.16.0"
# Fixed before the first run and equal to the Laya pilot's 0.65. Do not tune them on this set.
PASS_AT = 0.65
FAIL_AT = 0.35
# Stop well under one US cent: 200,000 input tokens cost $0.0084 at the standard $0.042 per million.
MAX_INPUT_TOKENS = 200_000
CRITERIA = {"true": "The candidate output satisfies this requirement.",
            "false": "The candidate output omits or contradicts this requirement."}


def requests_for(items):
    """One request per distinct output, with one named yes/no question per labeled item."""
    groups = defaultdict(list)
    for item in items:
        groups[item["output"]].append(item)
    for output, group in groups.items():
        # Neutral names: item ids say "omission" or "contradiction" and would give the label away.
        questions = {f"q{n}": dict(type="noul", instructions=i["assertion"], criteria=CRITERIA)
                     for n, i in enumerate(group, 1)}
        yield group, dict(model=MODEL, state=dict(candidate_output=output), questions=questions)


def verdict(probability):
    if probability >= PASS_AT:
        return "PASS"
    return "FAIL" if probability <= FAIL_AT else "UNCERTAIN"


def ask(key, body):
    request = Request(URL, data=json.dumps(body).encode(),
                      headers={"Authorization": "Bearer " + key, "Content-Type": "application/json"})
    for attempt in range(3):
        try:
            with urlopen(request, timeout=60) as response:
                return json.load(response)
        except HTTPError as err:
            if err.code not in (429, 500, 502, 503, 504) or attempt == 2:
                raise SystemExit(f"TypeSafe API HTTP {err.code}; stopping") from None
            wait = err.headers.get("Retry-After", "")
            time.sleep(min(60, int(wait)) if wait.isdecimal() else 5 * (attempt + 1))
        except (TimeoutError, URLError):
            if attempt == 2:
                raise SystemExit("TypeSafe API request could not complete; stopping") from None
            time.sleep(5)


def read_answers(group, result):
    """Probabilities by item id; refuses another model or a missing or malformed answer."""
    if result.get("model") != MODEL:
        raise SystemExit(f"answered by {result.get('model')!r}, not the pinned model; stopping")
    answers = result.get("answers", {})
    names = [f"q{n}" for n in range(1, len(group) + 1)]
    if set(answers) != set(names):
        raise SystemExit("answers do not match the questions; stopping")
    values = {i["id"]: answers[name].get("noul") for name, i in zip(names, group)}
    if not all(isinstance(v, (int, float)) and 0 <= v <= 1 for v in values.values()):
        raise SystemExit("an answer is not a probability; stopping")
    return values


def summarize(rows):
    totals = {}
    for row in rows:
        for group in ("all", row["kind"], row["criterion"]):
            t = totals.setdefault(group, dict(items=0, expected_fail=0, caught=0, false_passes=0,
                                              false_fails=0, uncertain_fail=0, uncertain_pass=0))
            fail = row["expected"] == "FAIL"
            t["items"] += 1
            t["expected_fail"] += fail
            t["caught"] += fail and row["observed"] == "FAIL"
            t["false_passes"] += fail and row["observed"] == "PASS"
            t["false_fails"] += not fail and row["observed"] == "FAIL"
            t["uncertain_fail"] += fail and row["observed"] == "UNCERTAIN"
            t["uncertain_pass"] += not fail and row["observed"] == "UNCERTAIN"
    return totals


def ranking(rows):
    """Chance that a PASS item scores above a FAIL item; 0.5 is guessing. Needs no threshold."""
    good = [r["probability"] for r in rows if r["expected"] == "PASS"]
    bad = [r["probability"] for r in rows if r["expected"] == "FAIL"]
    if not good or not bad:
        return None
    return round(sum((g > b) + (g == b) / 2 for g in good for b in bad) / (len(good) * len(bad)), 3)


def main():
    key = os.environ.get("TYPESAFE_API_KEY")
    if not key:
        raise SystemExit("TYPESAFE_API_KEY is not available to this workflow")
    rows, tokens = [], 0
    for group, body in requests_for(json.loads(LABELS.read_text(encoding="utf-8"))):
        if tokens >= MAX_INPUT_TOKENS:
            raise SystemExit(f"input token cap reached after {len(rows)} items; stopping")
        result = ask(key, body)
        values = read_answers(group, result)
        tokens += int(result["usage"]["input_tokens"])
        for item in group:
            row = dict(id=item["id"], kind=item["kind"], criterion=item["criterion"], expected=item["expected"],
                       observed=verdict(values[item["id"]]), probability=values[item["id"]], model=result["model"])
            rows.append(row)
            print(json.dumps(row), flush=True)
    for group, t in summarize(rows).items():
        print(json.dumps(dict(summary=group, **t)), flush=True)
    print(json.dumps(dict(summary="run", items=len(rows), input_tokens=tokens, ranking=ranking(rows),
                          pass_at=PASS_AT, fail_at=FAIL_AT)), flush=True)


if __name__ == "__main__":
    sys.exit(main())
