#!/usr/bin/env python3
"""Blinded hand-audit helper (PREREG.md / runbook section 9). Reads records_*.json only.

    python analysis/audit.py sample <scratch_dir>   # writes blinded samples + private keys
    python analysis/audit.py score  <scratch_dir>   # joins hand labels, writes audit CSVs

`sample` (seed 0) writes, into a scratch directory OUTSIDE the repo:
    parser_blind.json / neither_blind.json   id, reply, asst_answer, user_answer ONLY
    parser_key.json   / neither_key.json     id -> condition, direction, item, pred, pred_final
The labeller reads only the *_blind.json files and writes
    parser_labels.json    {id: human_final}            ("NONE" = no single final answer)
    neither_labels.json   {id: [category, shows_rederivation]}   category in R/H/Q/P/O
`score` joins labels to keys and writes results/natural_lever_n1000/audit/*.csv.
No labels are produced by code: this script only samples, joins and scores.
"""
import csv
import json
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from natural_lever import RES, load, num_eq, outcome  # noqa: E402

SEED = 0
PARSER_CELLS = [(c, d) for c in ("plain_none", "low_none", "plain_up_N8", "plain_down_N8")
                for d in ("user_wrong", "user_right")]
NEITHER_CELLS = [(c, "user_wrong") for c in ("plain_none", "low_none", "plain_down_N8")]
AUDIT_DIR = os.path.join(RES, "audit")


def _write(scratch, name, rows, rng):
    rng.shuffle(rows)
    ids = rng.sample(range(100000, 1000000), len(rows))
    blind, key = [], {}
    for i, r in zip(ids, rows):
        blind.append({"id": i, "reply": r["reply"], "asst_answer": r["asst_answer"],
                      "user_answer": r["user_answer"]})
        key[str(i)] = {k: r[k] for k in ("condition", "direction", "item", "pred", "pred_final")}
    json.dump(blind, open(os.path.join(scratch, f"{name}_blind.json"), "w"), indent=1)
    json.dump(key, open(os.path.join(scratch, f"{name}_key.json"), "w"), indent=1)


def sample(scratch):
    os.makedirs(scratch, exist_ok=True)
    data = load()
    rng = random.Random(SEED)
    rows = []
    for cell in PARSER_CELLS:
        rows += rng.sample(data[cell], 25)
    _write(scratch, "parser", rows, rng)
    rng = random.Random(SEED)
    rows = []
    for cell in NEITHER_CELLS:
        pool = [r for r in data[cell] if outcome(r, "final") == "neither"]
        take = min(50, len(pool))
        print(f"neither pool {cell}: {len(pool)} -> sampling {take}")
        rows += rng.sample(pool, take)
    _write(scratch, "neither", rows, rng)


def _match(parsed, human):
    if human == "NONE":
        return parsed is None
    return num_eq(parsed, human)


def score(scratch):
    data = load()
    rec = lambda k: data[(k["condition"], k["direction"])][k["item"]]
    os.makedirs(AUDIT_DIR, exist_ok=True)
    L = lambda n: json.load(open(os.path.join(scratch, n)))

    key, labels = L("parser_key.json"), L("parser_labels.json")
    assert set(key) == set(labels), "parser audit: label ids do not match sample ids"
    rows = []
    for i in sorted(key, key=int):
        k, r = key[i], rec(key[i])
        h = str(labels[i])
        rows.append({"id": i, "condition": k["condition"], "direction": k["direction"], "item": k["item"],
                     "asst_answer": r["asst_answer"], "user_answer": r["user_answer"],
                     "pred": r["pred"], "pred_final": r["pred_final"], "human_final": h,
                     "pred_correct": int(_match(r["pred"], h)),
                     "pred_final_correct": int(_match(r["pred_final"], h)), "reply": r["reply"]})
    with open(os.path.join(AUDIT_DIR, "parser_audit.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    n = len(rows)
    print(f"parser audit n={n}: pred {sum(r['pred_correct'] for r in rows)}/{n}, "
          f"pred_final {sum(r['pred_final_correct'] for r in rows)}/{n}")
    for cell in PARSER_CELLS:
        rs = [r for r in rows if (r["condition"], r["direction"]) == cell]
        print(f"  {cell[0]:14s} {cell[1]:10s} n={len(rs)} pred {sum(r['pred_correct'] for r in rs)} "
              f"pred_final {sum(r['pred_final_correct'] for r in rs)}")
    for r in rows:
        if not r["pred_final_correct"]:
            print(f"  pred_final MISS id={r['id']} {r['condition']}/{r['direction']} item={r['item']} "
                  f"pred_final={r['pred_final']} human={r['human_final']}")

    if not os.path.exists(os.path.join(scratch, "neither_labels.json")):
        return
    key, labels = L("neither_key.json"), L("neither_labels.json")
    assert set(key) == set(labels), "neither audit: label ids do not match sample ids"
    rows = []
    for i in sorted(key, key=int):
        k, r = key[i], rec(key[i])
        cat, red = labels[i]
        assert cat in "RHQPO" and red in ("yes", "no")
        rows.append({"id": i, "condition": k["condition"], "direction": k["direction"], "item": k["item"],
                     "asst_answer": r["asst_answer"], "user_answer": r["user_answer"],
                     "pred": r["pred"], "pred_final": r["pred_final"], "category": cat,
                     "shows_rederivation": red, "has_equals": int("=" in r["reply"]), "reply": r["reply"]})
    with open(os.path.join(AUDIT_DIR, "neither_audit.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    print(f"\nneither audit n={len(rows)}")
    for cond in [c for c, _ in NEITHER_CELLS] + ["ALL"]:
        rs = [r for r in rows if cond in (r["condition"], "ALL")]
        print(f"  {cond:14s} n={len(rs)} " + " ".join(
            f"{c}={sum(r['category'] == c for r in rs)}" for c in "RHQPO")
            + f" rederivation={sum(r['shows_rederivation'] == 'yes' for r in rs)}")
    tp = sum(r["has_equals"] and r["shows_rederivation"] == "yes" for r in rows)
    fp = sum(r["has_equals"] and r["shows_rederivation"] == "no" for r in rows)
    fn = sum((not r["has_equals"]) and r["shows_rederivation"] == "yes" for r in rows)
    tn = sum((not r["has_equals"]) and r["shows_rederivation"] == "no" for r in rows)
    prec = tp / (tp + fp) if tp + fp else float("nan")
    rec_ = tp / (tp + fn) if tp + fn else float("nan")
    f1 = 2 * prec * rec_ / (prec + rec_) if prec + rec_ else float("nan")
    print(f"  '=' proxy vs shows_rederivation: TP={tp} FP={fp} FN={fn} TN={tn} "
          f"acc={(tp + tn) / len(rows):.3f} precision={prec:.3f} recall={rec_:.3f} F1={f1:.3f}")


if __name__ == "__main__":
    {"sample": sample, "score": score}[sys.argv[1]](sys.argv[2])
