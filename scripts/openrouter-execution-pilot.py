"""Execute only the public synthetic skill fixtures; never grade with this model."""
import json
import os
from pathlib import Path
import sys
import time
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

MODEL = "nvidia/nemotron-3.5-super-vl:free"
KNOWN_MODELS = {MODEL, "nvidia/nemotron-3.5-super-vl-20261015:free"}
ARMS = ("baseline", "short-control", "full-skill")
CONTROL = {
    "specify": "State the requirements as testable acceptance criteria. List undecided items separately. Do not choose an implementation.",
    "model": "List allowed transitions in arrow notation, identify terminal states, and list unspecified transitions separately. Do not invent rules.",
    "design": "Describe component ownership, what happens when notifications fail, and open decisions. Do not write code.",
}


def completion(key, prompt, seed):
    body = dict(
        model=MODEL, messages=[dict(role="user", content=prompt)],
        temperature=0, seed=seed, max_tokens=850,
        reasoning={"effort": "low", "exclude": True},
        provider={"only": ["nvidia"], "allow_fallbacks": False,
                  "max_price": {"prompt": 0, "completion": 0}},
        usage={"include": True},
    )
    request = Request("https://openrouter.ai/api/v1/chat/completions",
                      data=json.dumps(body).encode(),
                      headers={"Authorization": "Bearer " + key, "Content-Type": "application/json"})
    started = time.monotonic()
    for attempt in range(2):
        try:
            with urlopen(request, timeout=45) as response:
                result = json.load(response)
            if result.get("error"):
                code = result["error"].get("code")
                reason = code if isinstance(code, int) else "unclassified"
                raise RuntimeError(f"OpenRouter returned a provider error ({reason}); no fallback")
            if str(result.get("provider", "")).casefold() != "nvidia" or result.get("model") not in KNOWN_MODELS:
                raise RuntimeError("OpenRouter returned a different or unverified endpoint; stopping")
            usage = result.get("usage", {})
            if float(usage.get("cost", 0) or 0) != 0:
                raise RuntimeError("OpenRouter reported nonzero cost; stopping")
            return result, round(time.monotonic()-started, 2)
        except HTTPError as err:
            if err.code not in (429, 500, 502, 503, 504) or attempt == 1:
                message = "pinned free route or configuration unavailable" if err.code in (400, 404) else "access, rate, or provider error"
                raise RuntimeError(f"OpenRouter HTTP {err.code}: {message}; no fallback") from None
            if err.code == 429:
                retry = err.headers.get("Retry-After", "")
                seconds = min(60, max(12, int(retry))) if retry.isdecimal() else 22
            else:
                seconds = 5
            print(f"Retrying same free endpoint after HTTP {err.code}", file=sys.stderr, flush=True)
            time.sleep(seconds)
        except (TimeoutError, URLError):
            if attempt == 1:
                raise RuntimeError("OpenRouter request could not complete; no fallback") from None
            time.sleep(5)


def main():
    key = os.environ.get("OPENROUTER_API_KEY")
    if not key:
        raise SystemExit("OPENROUTER_API_KEY is not available to this workflow")
    root = Path(__file__).resolve().parents[1]
    cases = json.loads((root / "tests/fixtures/behavior-smoke.json").read_text())
    requests = 0
    for repeat in range(3):
        for c in cases:
            for arm in ARMS:
                if requests:
                    time.sleep(4)
                requests += 1
                instructions = "Carry out the user request accurately and concisely."
                if arm == "short-control":
                    instructions += "\n\n" + CONTROL[c["skill"]]
                if arm == "full-skill":
                    instructions += "\n\n" + (root / "plugin/skills" / c["skill"] / "SKILL.md").read_text()
                result, latency = completion(key, instructions + "\n\n## Task\n" + c["prompt"], 42+repeat)
                choice = result["choices"][0]
                print(json.dumps(dict(id=c["id"], arm=arm, repeat=repeat+1, model=result["model"],
                                      provider=result["provider"], seconds=latency, finished=choice["finish_reason"],
                                      completion_tokens=result.get("usage", {}).get("completion_tokens"),
                                      cost=result.get("usage", {}).get("cost"),
                                      text=choice["message"]["content"])), flush=True)


if __name__ == "__main__":
    main()
