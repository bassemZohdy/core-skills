"""Offline helpers for grading saved executor rows; no model or network is used.

format ROWS                  answer-format and cost report, kept apart from content grades
blind ROWS FIXTURES OUTDIR   shuffled items without arm, repeat or run, plus a separate key
score KEY GRADES [GRADES2]   content totals per case and arm; with two graders, their agreement
agreed                       real checks that every saved blind grade calls met or not met
judge ROWS RUN               saved Jev rows for the answers of RUN, against the agreed checks
labels LINE                  a person's LABELS line, against the graders and Jev, per sampling group

GRADES is a JSON list of {"item", "verdict": "PASS" or "FAIL", "failed": [check numbers]}.
"failed" is needed only for rubrics with numbered checks from the fixture's criteria.
"""
import argparse
from collections import Counter, defaultdict
from difflib import SequenceMatcher
import json
from pathlib import Path
import random
import re
from statistics import mean

WORD_LIMIT = 300
END_MARKER = "END"
NEAR_COPY = 0.9
ROOT = Path(__file__).resolve().parents[1]
RUNS = ROOT / "docs" / "eval-runs"
LABELING = ROOT / "docs" / "labeling"
# The answers and Jev verdicts from which each labeling page was drawn.
LABEL_SOURCES = {"20261222": ("50948091050", "jev-50954337585.jsonl")}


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


def saved_checks():
    """{(run, case, arm, repeat, check): [met, met, ...]}, one entry per blind grade of a real answer."""
    sizes = {c["id"]: len(c["criteria"]) for p in (ROOT / "tests" / "fixtures").glob("behavior-*.json")
             for c in read_json(p) if "criteria" in c}
    votes = defaultdict(list)
    for path in sorted(RUNS.glob("blind-grades-*.jsonl")):
        for row in read_rows(path):
            run, arm = row.get("run", path.stem.rsplit("-", 1)[1]), row["arm"]
            if arm == "full-skill-before":  # earlier answers, graded again next to run 50959682128
                run, arm = "50948091050", "full-skill"
            for check in range(1, sizes[row["id"]] + 1):
                votes[run, row["id"], arm, row["repeat"], check] += [
                    check not in row[grader]["failed"] for grader in ("grader_a", "grader_b")]
    return votes


def agreed_report(votes):
    """Met, not met and split per check, then in total."""
    counts = defaultdict(Counter)
    for (_, case, _, _, check), met in votes.items():
        result = "split" if len(set(met)) > 1 else "met" if met[0] else "not_met"
        counts[case, check][result] += 1
        counts["TOTAL", None][result] += 1
    return [dict(id=c, check=n, **{k: t[k] for k in ("not_met", "met", "split")})
            for (c, n), t in sorted(counts.items(), key=lambda x: (x[0][0] == "TOTAL", x[0]))]


def judge_verdicts(path):
    return {(r["case"], r["arm"], r["repeat"], r["check"]): r["observed"] for r in read_rows(path) if "case" in r}


def judge_report(votes, verdicts, run):
    """What the judge said about the checks of one run on which every grader agrees."""
    if not any(key[0] == run for key in votes):
        raise SystemExit(f"no saved grades for run {run}")
    table = {True: Counter(), False: Counter()}
    for (r, *rest), met in votes.items():
        if r == run and len(set(met)) == 1:
            table[met[0]][verdicts.get(tuple(rest), "MISSING")] += 1
    return [dict(graders=name, checks=sum(table[met].values()), **table[met])
            for name, met in (("met", True), ("not met", False))]


def parse_labels(line):
    """The page date and {question number: "Y", "N" or "U"}."""
    match = re.fullmatch(r"LABELS-(\d{8}):((?:\s+\d+[YNU])+)", line.strip())
    if not match or match[1] not in LABEL_SOURCES:
        raise SystemExit("expected the line from a labeling page, such as: LABELS-20261222: 1Y 2N 3U")
    pairs = [(int(p[:-1]), p[-1]) for p in match[2].split()]
    if len(dict(pairs)) != len(pairs):
        raise SystemExit("a question is labeled twice")
    return match[1], dict(pairs)


def label_report(key, labels, votes, verdicts, run):
    """Per group, how often each grader and the judge side with the person. Groups are not mixed:
    the page over-samples disputed checks, so one overall rate would mean nothing."""
    if not set(labels) <= {entry["n"] for entry in key}:
        raise SystemExit("a question number is not on the page")
    groups, against = {}, []
    for entry in key:
        t = groups.setdefault(entry["group"], dict(group=entry["group"], questions=0, answered=0, unsure=0, met=0,
                                                   grader_a=0, grader_b=0, judge=0, judge_uncertain=0))
        t["questions"] += 1
        label = labels.get(entry["n"])
        t["unsure"] += label == "U"
        if label not in ("Y", "N"):
            continue
        met = label == "Y"
        place = entry["id"], entry["arm"], entry["repeat"], entry["check"]
        grades, judged = votes[(run, *place)], verdicts[place]
        t["answered"] += 1
        t["met"] += met
        t["grader_a"] += grades[0] == met
        t["grader_b"] += grades[1] == met
        t["judge"] += judged == ("PASS" if met else "FAIL")
        t["judge_uncertain"] += judged == "UNCERTAIN"
        if met not in grades[:2]:
            against.append(entry["n"])
    return list(groups.values()), against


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
    sub.add_parser("agreed")
    p = sub.add_parser("judge")
    p.add_argument("rows")
    p.add_argument("run")
    sub.add_parser("labels").add_argument("line")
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
    elif args.command == "agreed":
        for line in agreed_report(saved_checks()):
            print(json.dumps(line))
    elif args.command == "judge":
        for line in judge_report(saved_checks(), judge_verdicts(args.rows), args.run):
            print(json.dumps(line))
    elif args.command == "labels":
        date, labels = parse_labels(args.line)
        run, judged = LABEL_SOURCES[date]
        groups, against = label_report(read_json(LABELING / f"key-{date}.json"), labels, saved_checks(),
                                       judge_verdicts(RUNS / judged), run)
        for line in groups:
            print(json.dumps(line))
        print(json.dumps(dict(person_against_both_graders=against)))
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
