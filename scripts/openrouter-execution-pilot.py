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
# A trial wording, sent only when named: the current skill with the replacements
# in tests/fixtures/candidate-<skill>.json applied.
CANDIDATE = "candidate"
# One completion budget for every arm. On this route it also covers the hidden
# reasoning: in run 50812362219 a 72-word answer used 522 tokens, and all nine
# full-skill answers stopped at the old 850-token cap.
MAX_TOKENS = 4000
REQUEST_TIMEOUT = 180
# At temperature 0 some repeats came back word for word, so they were not extra
# samples. Runs up to 50826378009 used temperature 0 and three repeats.
TEMPERATURE = 0.7
REPEATS = 5
FIXTURES = ("behavior-smoke.json", "behavior-heldout.json", "behavior-hard.json",
            "behavior-conflicts.json", "behavior-design.json")
END_MARKER = "END"
BASE = "Carry out the user request accurately and concisely."
# Format only, identical in every arm; it must not hint at any expected answer.
CONTRACT = ("Answer in plain text or Markdown, at most 300 words. Do not restate the task "
            "or these instructions. When the answer is complete, add a final line that "
            f"contains only {END_MARKER}.")
CONTROL = {
    "specify": "State the requirements as testable acceptance criteria. List undecided items separately. Do not choose an implementation.",
    "model": "List allowed transitions in arrow notation, identify terminal states, and list unspecified transitions separately. Do not invent rules.",
    "design": "Describe component ownership, what happens when notifications fail, and open decisions. Do not write code.",
}


def candidate_text(skill, replacements):
    """The skill with a trial wording; stops if the skill has changed underneath it."""
    for old, new in replacements:
        if skill.count(old) != 1:
            raise SystemExit(f"candidate wording does not fit the current skill: {old[:40]!r}")
        skill = skill.replace(old, new)
    return skill


def choose_arms(only=""):
    wanted = [part.strip() for part in only.split(",") if part.strip()]
    if set(wanted) - {*ARMS, CANDIDATE}:
        raise SystemExit(f"unknown arm in {only!r}")
    return tuple(arm for arm in (*ARMS, CANDIDATE) if arm in wanted) or ARMS


def build_prompt(root, case, arm):
    parts = [BASE]
    if arm == "short-control":
        parts.append(CONTROL[case["skill"]])
    elif arm in ("full-skill", CANDIDATE):
        skill = (root / "plugin/skills" / case["skill"] / "SKILL.md").read_text(encoding="utf-8")
        if arm == CANDIDATE:
            trial = json.loads((root / f"tests/fixtures/candidate-{case['skill']}.json").read_text(encoding="utf-8"))
            skill = candidate_text(skill, trial["replace"])
        parts.append(skill)
    elif arm != "baseline":
        raise ValueError(f"unknown arm {arm}")
    parts += ["## Answer format\n" + CONTRACT, "## Task\n" + case["prompt"]]
    return "\n\n".join(parts)


def complete_answer(text):
    lines = (text or "").rstrip().splitlines()
    return bool(lines) and lines[-1].strip() == END_MARKER


def request_body(prompt, seed):
    return dict(
        model=MODEL, messages=[dict(role="user", content=prompt)],
        temperature=TEMPERATURE, seed=seed, max_tokens=MAX_TOKENS,
        reasoning={"effort": "low", "exclude": True},
        provider={"only": ["nvidia"], "allow_fallbacks": False,
                  "max_price": {"prompt": 0, "completion": 0}},
        usage={"include": True},
    )


def completion(key, prompt, seed):
    request = Request("https://openrouter.ai/api/v1/chat/completions",
                      data=json.dumps(request_body(prompt, seed)).encode(),
                      headers={"Authorization": "Bearer " + key, "Content-Type": "application/json"})
    started = time.monotonic()
    for attempt in range(2):
        try:
            with urlopen(request, timeout=REQUEST_TIMEOUT) as response:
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


def load_cases(root, name, only=""):
    """Only the public synthetic fixture files in tests/fixtures may be sent."""
    if name not in FIXTURES:
        raise SystemExit(f"unknown fixture file {name}")
    cases = json.loads((root / "tests/fixtures" / name).read_text())
    wanted = [part.strip() for part in only.split(",") if part.strip()]
    if set(wanted) - {c["id"] for c in cases}:
        raise SystemExit(f"unknown case in {only!r}")
    return [dict(id=c["id"], skill=c["skill"], prompt=c["prompt"]) for c in cases if not wanted or c["id"] in wanted]


def main():
    key = os.environ.get("OPENROUTER_API_KEY")
    if not key:
        raise SystemExit("OPENROUTER_API_KEY is not available to this workflow")
    root = Path(__file__).resolve().parents[1]
    cases = load_cases(root, os.environ.get("CORE_SKILLS_FIXTURES", "behavior-smoke.json"),
                       os.environ.get("CORE_SKILLS_CASES", ""))
    arms = choose_arms(os.environ.get("CORE_SKILLS_ARMS", ""))
    # Build every prompt first, so that a bad wording stops the run before any request.
    prompts = {(c["id"], arm): build_prompt(root, c, arm) for c in cases for arm in arms}
    requests = 0
    for repeat in range(REPEATS):
        for c in cases:
            for arm in arms:
                if requests:
                    time.sleep(4)
                requests += 1
                result, latency = completion(key, prompts[c["id"], arm], 42+repeat)
                choice = result["choices"][0]
                text = choice["message"]["content"]
                print(json.dumps(dict(id=c["id"], arm=arm, repeat=repeat+1, model=result["model"],
                                      provider=result["provider"], seconds=latency, finished=choice["finish_reason"],
                                      end_marker=complete_answer(text), max_tokens=MAX_TOKENS,
                                      temperature=TEMPERATURE, seed=42+repeat,
                                      prompt_tokens=result.get("usage", {}).get("prompt_tokens"),
                                      completion_tokens=result.get("usage", {}).get("completion_tokens"),
                                      cost=result.get("usage", {}).get("cost"),
                                      text=text)), flush=True)


if __name__ == "__main__":
    main()
