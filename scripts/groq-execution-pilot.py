"""Run the public synthetic skill cases on Groq, without judging the outputs."""
import json
import os
from pathlib import Path
import sys
import time
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

MODEL = "openai/gpt-oss-120b"
ARMS = ("baseline", "short-control", "full-skill")
CONTROL = {
    "specify": "State the requirements as testable acceptance criteria. List undecided items separately. Do not choose an implementation.",
    "model": "List allowed transitions in arrow notation, identify terminal states, and list unspecified transitions separately. Do not invent rules.",
    "design": "Describe component ownership, what happens when notifications fail, and open decisions. Do not write code.",
}


def completion(key, prompt, seed):
    request = Request("https://api.groq.com/openai/v1/chat/completions",
                      data=json.dumps(dict(model=MODEL, messages=[dict(role="user", content=prompt)],
                                           temperature=0, seed=seed, max_completion_tokens=700,
                                           reasoning_effort="low", include_reasoning=False)).encode(),
                      headers={"Authorization": "Bearer " + key, "Content-Type": "application/json"})
    started = time.monotonic()
    for attempt in range(3):
        try:
            with urlopen(request, timeout=35) as response:
                return json.load(response), round(time.monotonic()-started, 2)
        except HTTPError as err:
            if err.code not in (429, 500, 502, 503, 504) or attempt == 2:
                raise RuntimeError(f"Groq returned HTTP {err.code}; no fallback model used") from None
            retry = err.headers.get("Retry-After", "")
            seconds = max(2.0, min(60.0, float(retry))) if retry.isdecimal() else (12 if err.code == 429 else 3)
            print(f"Retrying provider HTTP {err.code} after {seconds}s", file=sys.stderr, flush=True)
            time.sleep(seconds)
        except (TimeoutError, URLError):
            if attempt == 2:
                raise RuntimeError("Groq request could not complete") from None
            time.sleep(4)


def main():
    key = os.environ.get("GROQ_API_KEY")
    if not key:
        raise SystemExit("GROQ_API_KEY is not available to this workflow")
    root = Path(__file__).resolve().parents[1]
    cases = json.loads((root / "tests/fixtures/behavior-smoke.json").read_text())
    requests = 0
    for repeat in range(3):
        for c in cases:
            for arm in ARMS:
                if requests:
                    time.sleep(7)
                requests += 1
                instructions = "Carry out the user request accurately and concisely."
                if arm == "short-control":
                    instructions += "\n\n" + CONTROL[c["skill"]]
                if arm == "full-skill":
                    instructions += "\n\n" + (root / "plugin/skills" / c["skill"] / "SKILL.md").read_text()
                result, latency = completion(key, instructions + "\n\n## Task\n" + c["prompt"], 42+repeat)
                choice = result["choices"][0]
                print(json.dumps(dict(id=c["id"], arm=arm, repeat=repeat+1, model=result["model"],
                                      seconds=latency, finished=choice["finish_reason"],
                                      completion_tokens=result.get("usage", {}).get("completion_tokens"),
                                      text=choice["message"]["content"])), flush=True)


if __name__ == "__main__":
    main()
