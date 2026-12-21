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
                reason = "unclassified_error"
                try:
                    error = json.loads(err.read(8192)).get("error", {})
                    code = error.get("code")
                    allowed_codes = {
                        "model_permission_blocked_org", "model_permission_blocked_project",
                        "model_not_found", "invalid_api_key", "organization_restricted",
                        "account_restricted", "organization_not_active", "project_not_active",
                        "unsupported_country_region_territory", "invalid_request_error",
                    }
                    if code in allowed_codes:
                        reason = code
                    else:
                        message = str(error.get("message", "")).lower()
                        keywords = {
                            "ip_allowlist_restriction": ("ip allowlist", "ip address not allowed", "ip restrictions"),
                            "region_restriction": ("unsupported country", "unsupported region", "not available in your country"),
                            "account_or_project_restriction": ("organization", "project", "account"),
                            "endpoint_permission_restriction": ("permission", "not authorized", "forbidden"),
                        }
                        for label, needles in keywords.items():
                            if any(word in message for word in needles):
                                reason = label
                                break
                except (ValueError, AttributeError, TypeError):
                    if err.headers.get("Content-Type", "").startswith("text/html"):
                        reason = "non_json_access_denial"
                raise RuntimeError(f"Groq returned HTTP {err.code} ({reason}); no fallback model used") from None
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
