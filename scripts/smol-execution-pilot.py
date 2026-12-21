"""Paired keyless executor smoke with a concise-instruction control."""
import json
from pathlib import Path
import sys
import time
import urllib.request

CONTROL = {
    "specify": "State the requirements as testable acceptance criteria. List undecided items separately. Do not choose an implementation.",
    "model": "List allowed transitions in arrow notation, identify terminal states, and list unspecified transitions separately. Do not invent rules.",
    "design": "Describe component ownership, what happens when notifications fail, and open decisions. Do not write code.",
}
repo = Path(sys.argv[1])
cases = json.loads((repo / "tests/fixtures/behavior-smoke.json").read_text())
for c in cases:
    for arm in ("baseline", "short-control", "full-skill"):
        system = "Carry out the user request accurately and concisely."
        if arm == "short-control":
            system += "\n\n" + CONTROL[c["skill"]]
        if arm == "full-skill":
            system += "\n\n" + (repo / "plugin" / "skills" / c["skill"] / "SKILL.md").read_text()
        data = json.dumps(dict(model="local", messages=[
            dict(role="system", content=system), dict(role="user", content=c["prompt"]),
        ], temperature=0, seed=42, max_tokens=220, cache_prompt=False)).encode()
        req = urllib.request.Request("http://127.0.0.1:18767/v1/chat/completions", data,
                                     {"Content-Type": "application/json"})
        start = time.monotonic()
        with urllib.request.urlopen(req, timeout=90) as r:
            result = json.load(r)
        m = result["choices"][0]
        print(json.dumps(dict(id=c["id"], arm=arm, seconds=round(time.monotonic()-start, 2),
                              finished=m["finish_reason"], tokens=result.get("usage", {}).get("completion_tokens"),
                              text=m["message"]["content"])), flush=True)
