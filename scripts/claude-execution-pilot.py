"""Run public synthetic cases on Claude through Claude Code, old skill text against current. BILLED: needs approval.

python scripts/claude-execution-pilot.py OUT.jsonl MAX_USD REPEATS specify=REV,model=REV CASE[,CASE...]

Prompts are the ones of openrouter-execution-pilot.py. Arm "full-skill" is the
current skill; arm "skill-before" is the same skill at the given Git revision.
No tools, settings, plugins or MCP servers are loaded. The run stops starting
requests once MAX_USD is spent.
"""
from concurrent.futures import ThreadPoolExecutor
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from threading import Lock

ROOT = Path(__file__).resolve().parents[1]
MODEL = "claude-sonnet-5-6"
spec = importlib.util.spec_from_file_location("pilot", ROOT / "scripts/openrouter-execution-pilot.py")
pilot = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pilot)


def prompt(case, revision):
    text = pilot.build_prompt(ROOT, case, "full-skill")
    if revision is None:
        return text
    path = f"plugin/skills/{case['skill']}/SKILL.md"
    before = subprocess.run(["git", "show", f"{revision}:{path}"], cwd=ROOT, check=True, capture_output=True, text=True).stdout
    current = (ROOT / path).read_text(encoding="utf-8")
    if text.count(current) != 1 or before == current:
        raise SystemExit(f"{path} at {revision} gives no separate arm")
    return text.replace(current, before)


def main():
    out, limit, repeats, revisions, ids = Path(sys.argv[1]), float(sys.argv[2]), int(sys.argv[3]), sys.argv[4], sys.argv[5].split(",")
    revisions = dict(pair.split("=") for pair in revisions.split(","))
    cases = {c["id"]: c for name in pilot.FIXTURES for c in json.loads((ROOT / "tests/fixtures" / name).read_text(encoding="utf-8"))}
    jobs = [(cases[i], arm, n, prompt(cases[i], revisions[cases[i]["skill"]] if arm == "skill-before" else None))
            for n in range(1, repeats + 1) for i in ids for arm in ("full-skill", "skill-before")]
    spent, lock = [0.0], Lock()

    def run(job):
        case, arm, repeat, text = job
        with lock:
            if spent[0] >= limit:
                return
        with tempfile.TemporaryDirectory() as empty:
            done = subprocess.run(
                ["claude", "-p", "--model", MODEL, "--tools", "", "--system-prompt", "You are a helpful assistant.",
                 "--setting-sources", "", "--strict-mcp-config", "--no-session-persistence",
                 "--output-format", "json", "--max-budget-usd", "0.3"],
                input=text, cwd=empty, capture_output=True, text=True, timeout=300)
        reply = json.loads(done.stdout)
        usage = reply["usage"]
        row = dict(id=case["id"], arm=arm, repeat=repeat, model=",".join(reply["modelUsage"]),
                   seconds=round(reply["duration_ms"] / 1000, 2),
                   finished="stop" if reply["subtype"] == "success" and not reply["is_error"] else reply["subtype"],
                   prompt_tokens=sum(usage[k] for k in ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens")),
                   completion_tokens=usage["output_tokens"], cost=reply["total_cost_usd"], text=reply.get("result") or "")
        with lock:
            spent[0] += row["cost"]
            with out.open("a", encoding="utf-8", newline="\n") as file:
                file.write(json.dumps(row) + "\n")

    with ThreadPoolExecutor(4) as pool:
        list(pool.map(run, jobs))
    print(f"{len(jobs)} planned, ${spent[0]:.2f} spent")


if __name__ == "__main__":
    main()
