"""Advisory CPU pilot for Laya; no generative model or API key."""
import argparse
import json
from pathlib import Path
from time import perf_counter

import numpy as np
import onnxruntime as ort
from tokenizers import Tokenizer

ROOT = Path(__file__).resolve().parents[1]
CASES = ROOT / "tests" / "fixtures" / "laya-assertions.json"
LABELS = ROOT / "tests" / "fixtures" / "judge-labels.json"
LABEL_CHOICES = [("PASS", "Yes: the candidate output satisfies this requirement."),
                 ("FAIL", "No: the candidate output omits or contradicts this requirement.")]
MIN_CONFIDENCE = 0.65


def classify(session, tok, state, assertion, temperature, choices, reverse=False):
    special = {s: tok.token_to_id(s) for s in ("[CLS]", "[SEP]", "[MASK]")}
    if None in special.values():
        raise ValueError("Not the pinned English Laya tokenizer")
    def encode(text):
        for s in special:
            text = text.replace(s, " ")
        return tok.encode(text, add_special_tokens=False).ids
    if reverse:
        choices = list(reversed(choices))
    head = encode("choice question: " + assertion)
    ids = [special["[CLS]"], *head, special["[SEP]"]]
    markers = []
    for _, label in choices:
        markers.append(len(ids))
        ids.extend([special["[MASK]"], *encode(" " + label)])
    ids.extend([special["[SEP]"], *encode(state), special["[SEP]"]])
    if len(ids) > 512:
        raise ValueError("Pilot input exceeds 512 tokens; no silent truncation")
    x = np.array([ids], dtype=np.int64)
    feeds = dict(input_ids=x, attention_mask=np.ones_like(x),
                 marker_pos=np.array([markers], dtype=np.int64),
                 marker_mask=np.ones((1, len(choices)), dtype=np.int64),
                 qtype=np.array([0], dtype=np.int64))
    for input_spec in session.get_inputs():
        if input_spec.type == "tensor(bool)":
            feeds[input_spec.name] = feeds[input_spec.name].astype(np.bool_)
        elif input_spec.type != "tensor(int64)":
            raise ValueError(f"Unexpected model input type: {input_spec.name} {input_spec.type}")
    started = perf_counter()
    logits = session.run(["logits"], feeds)[0][0].astype(np.float64)
    latency = (perf_counter() - started) * 1000
    if logits.shape != (len(choices),) or not np.isfinite(logits).all():
        raise ValueError("Unexpected decision logits")
    scaled = logits / temperature
    probabilities = np.exp(scaled - scaled.max())
    probabilities /= probabilities.sum()
    index = int(probabilities.argmax())
    return choices[index][0], float(probabilities[index]), round(latency, 1)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("model_dir", type=Path)
    args = parser.parse_args()
    cases = json.loads(CASES.read_text(encoding="utf-8"))
    started = perf_counter()
    opt = ort.SessionOptions()
    opt.intra_op_num_threads = 2
    opt.inter_op_num_threads = 1
    session = ort.InferenceSession(str(args.model_dir / "model_int4.onnx"),
                                   sess_options=opt, providers=["CPUExecutionProvider"])
    tok = Tokenizer.from_file(str(args.model_dir / "tokenizer.json"))
    config = json.loads((args.model_dir / "rl_agent_config.json").read_text())
    print(json.dumps({"startup_ms": round((perf_counter()-started)*1000, 1),
                      "advisory": True}), flush=True)
    for mode, choices in (
        ("binary", [("PASS", "Yes: explicitly states the required uncertainty."),
                    ("FAIL", "No: omits or contradicts the required uncertainty.")]),
        ("stance", [("PASS", "The output explicitly says this policy is unspecified."),
                    ("FAIL", "The output says reopening is allowed."),
                    ("FAIL", "The output says reopening is forbidden."),
                    ("FAIL", "The output does not address reopening.")]),
    ):
        bucket = "choice:2" if len(choices) == 2 else "choice:3-5"
        temperature = float(config["temperature_by_options"][bucket])
        temperature = min(5.0, max(0.5, temperature))
        correct = false_passes = inconclusive = 0
        for case in cases:
            assertion = case["assertion"] if mode == "binary" else (
                "According to the candidate text alone, what does it say about "
                "reopening an approved case? Distinguish explicit uncertainty from silence.")
            forward = classify(session, tok, case["output"], assertion, temperature, choices)
            reverse = classify(session, tok, case["output"], assertion, temperature, choices, True)
            call = forward[0] if forward[0] == reverse[0] and min(forward[1], reverse[1]) >= MIN_CONFIDENCE else "UNCERTAIN"
            correct += call == case["expected"]
            false_passes += call == "PASS" and case["expected"] == "FAIL"
            inconclusive += call == "UNCERTAIN"
            print(json.dumps(dict(mode=mode, id=case["id"], expected=case["expected"], observed=call,
                                  forward=forward, reversed=reverse)), flush=True)
        print(json.dumps(dict(mode=mode, cases=len(cases), correct=correct,
                              false_passes=false_passes, inconclusive=inconclusive)), flush=True)
    labeled(session, tok, config)


def labeled(session, tok, config):
    """Score the hand-labeled set: real answers plus omission and contradiction edits."""
    temperature = min(5.0, max(0.5, float(config["temperature_by_options"]["choice:2"])))
    totals = {}
    for item in json.loads(LABELS.read_text(encoding="utf-8")):
        try:
            forward = classify(session, tok, item["output"], item["assertion"], temperature, LABEL_CHOICES)
            reverse = classify(session, tok, item["output"], item["assertion"], temperature, LABEL_CHOICES, True)
        except ValueError as err:
            if "512 tokens" not in str(err):
                raise
            call, forward, reverse = "SKIPPED", None, None
        else:
            agree = forward[0] == reverse[0] and min(forward[1], reverse[1]) >= MIN_CONFIDENCE
            call = forward[0] if agree else "UNCERTAIN"
        print(json.dumps(dict(mode="labeled", id=item["id"], kind=item["kind"], criterion=item["criterion"],
                              expected=item["expected"], observed=call, forward=forward, reversed=reverse)), flush=True)
        for group in ("all", item["kind"], item["criterion"]):
            t = totals.setdefault(group, dict(items=0, correct=0, false_passes=0, false_fails=0,
                                              uncertain=0, skipped=0, expected_fail=0))
            t["items"] += 1
            t["expected_fail"] += item["expected"] == "FAIL"
            t["correct"] += call == item["expected"]
            t["false_passes"] += call == "PASS" and item["expected"] == "FAIL"
            t["false_fails"] += call == "FAIL" and item["expected"] == "PASS"
            t["uncertain"] += call == "UNCERTAIN"
            t["skipped"] += call == "SKIPPED"
    for group, t in totals.items():
        print(json.dumps(dict(mode="labeled-summary", group=group, **t)), flush=True)


if __name__ == "__main__":
    main()
