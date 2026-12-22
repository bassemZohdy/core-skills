"""Offline helpers for grading saved executor rows; no model or network is used.

format ROWS                  answer-format and cost report, kept apart from content grades
blind ROWS FIXTURES OUTDIR   shuffled items without arm, repeat or run, plus a separate key
score KEY GRADES [GRADES2]   content totals per case and arm; with two graders, their agreement

GRADES is a JSON list of {"item", "verdict": "PASS" or "FAIL", "failed": [check numbers]}.
"failed" is needed only for rubrics with numbered checks from the fixture's criteria.
"""
import argparse
from collections import defaultdict
from difflib import SequenceMatcher
import json
from pathlib import Path
import random
from statistics import mean

WORD_LIMIT = 300
END_MARKER = "END"
NEAR_COPY = 0.9


def body(text):
    """The answer without its closing END line, and whether that line was there."""
    lines = (text or "").rstrip().splitlines()
    if lines and lines[-1].strip() == END_MARKER:
        return "\n".join(lines[:-1]).strip(), True
    return "\n".join(lines).strip(), False


def distinct(texts):
    """Count answers that are not near copies of an earlier one: the real sample size."""
    kept = []
    for text in texts:
        if all(SequenceMatcher(None, text, old, autojunk=False).ratio() < NEAR_COPY for old in kept):
            kept.append(text)
    return len(kept)


def format_report(rows):
    groups = defaultdict(list)
    for row in rows:
        groups[row["id"], row["arm"]].append(row)
    report = []
    for (case, arm), group in groups.items():
        parts = [body(r["text"]) for r in group]
        report.append(dict(
            id=case, arm=arm, answers=len(group), distinct=distinct([t for t, _ in parts]),
            stopped=sum(r["finished"] == "stop" for r in group), end_line=sum(end for _, end in parts),
            over_word_limit=sum(len(t.split()) > WORD_LIMIT for t, _ in parts),
            prompt_tokens=round(mean(r["prompt_tokens"] for r in group)),
            completion_tokens=round(mean(r["completion_tokens"] for r in group)),
            seconds=round(mean(r["seconds"] for r in group), 1)))
    return report


def rubric(case):
    if "criteria" not in case:
        return case["rubric"]
    checks = " ".join(f"({n}) {c['check']}" for n, c in enumerate(case["criteria"], 1))
    return "PASS only if the answer meets every check: " + checks


def blind_items(rows, cases, seed):
    """Drop cut-off answers (format report covers them), hide the source and shuffle."""
    cases = {c["id"]: c for c in cases}
    rows = [r for r in rows if r["finished"] == "stop"]
    random.Random(seed).shuffle(rows)
    items, key = [], {}
    for n, row in enumerate(rows, 1):
        case = cases[row["id"]]
        items.append(dict(item=f"item-{n:03d}", task=case["prompt"], rubric=rubric(case), answer=body(row["text"])[0]))
        key[f"item-{n:03d}"] = [row["id"], row["arm"], row["repeat"], len(case.get("criteria", []))]
    return items, key


def checks_passed(key, grades):
    """Share of single checks met per arm; finer than whole answers when most pass."""
    totals = defaultdict(lambda: [0, 0])
    for grade in grades:
        _, arm, _, checks = key[grade["item"]]
        failed = set(grade.get("failed", []))
        if checks and (failed - set(range(1, checks + 1)) or bool(failed) != (grade["verdict"] == "FAIL")):
            raise SystemExit(f"{grade['item']}: failed must list the failed check numbers, and only for a FAIL")
        totals[arm][0] += checks - len(failed) if checks else 0
        totals[arm][1] += checks
    return {arm: t for arm, t in totals.items() if t[1]}


def score(key, *graders):
    """Totals per grader, and the items on which two graders differ."""
    verdicts = [{g["item"]: g["verdict"] for g in grades} for grades in graders]
    for v in verdicts:
        if set(v) != set(key) or set(v.values()) - {"PASS", "FAIL"}:
            raise SystemExit("grades must give PASS or FAIL for exactly the items in the key")
    totals = defaultdict(lambda: [0] * (len(verdicts) + 1))
    for item, (case, arm, *_) in key.items():
        for group in ((case, arm), ("TOTAL", arm)):
            totals[group][-1] += 1
            for n, v in enumerate(verdicts):
                totals[group][n] += v[item] == "PASS"
    differ = [i for i in key if len({v[i] for v in verdicts}) > 1]
    return [dict(id=c, arm=a, passed=t[:-1], graded=t[-1]) for (c, a), t in totals.items()], differ


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def read_rows(path):
    return [json.loads(line) for line in Path(path).read_text(encoding="utf-8").splitlines() if line.strip()]


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("format").add_argument("rows")
    p = sub.add_parser("blind")
    for name in ("rows", "fixtures", "outdir"):
        p.add_argument(name)
    p.add_argument("--seed", type=int, default=random.SystemRandom().randrange(2**32))
    p = sub.add_parser("score")
    p.add_argument("key")
    p.add_argument("grades", nargs="+")
    args = parser.parse_args()
    if args.command == "format":
        for line in format_report(read_rows(args.rows)):
            print(json.dumps(line))
    elif args.command == "blind":
        items, key = blind_items(read_rows(args.rows), read_json(args.fixtures), args.seed)
        out = Path(args.outdir)
        # The key sits outside the folder the grader is given.
        (out / "for-grader").mkdir(parents=True, exist_ok=True)
        (out / "for-grader" / "items.json").write_text(json.dumps(items, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        (out / "key.json").write_text(json.dumps(key, indent=1) + "\n", encoding="utf-8")
        print(f"{len(items)} items; give the grader only {out / 'for-grader'}")
    else:
        if len(args.grades) > 2:
            parser.error("score takes one or two grade files")
        key = read_json(args.key)
        totals, differ = score(key, *(read_json(g) for g in args.grades))
        for line in totals:
            print(json.dumps(line))
        for path in args.grades:
            print(json.dumps(dict(grades=path, checks_passed=checks_passed(key, read_json(path)))))
        if len(args.grades) == 2:
            print(json.dumps(dict(agreed=len(key) - len(differ), of=len(key), differ=differ)))


if __name__ == "__main__":
    main()
