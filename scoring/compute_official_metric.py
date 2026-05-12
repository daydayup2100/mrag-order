"""
MRAG-Order audit-harness scorer.

Inputs:
  - --treatment   path to predictions.jsonl for the treatment cell (e.g. q-retention ablation)
  - --control     path to predictions.jsonl for the control cell (e.g. official protocol)
  - --schedule    path to order_schedules/schedule_v1.json
  - [--metric M0 M1 Acc ...]                 metrics to compute (default: all three)
  - [--n-boot 5000] [--seed 42]              paired-qid bootstrap parameters
  - [--cell C2]                              filter both files to one MRAG-Bench retrieval condition
  - [--output PATH]                          where to write the JSON report (default: stdout)

Outputs (JSON):
  {
    "cell": "...",
    "n_qids_matched": ...,
    "treatment_n_orders": ...,
    "control_n_orders": ...,
    "M0": {"treatment_mean": ..., "control_mean": ..., "delta": ..., "ci95_lo": ..., "ci95_hi": ..., "ci_excludes_zero": bool},
    "M1": {...},
    "Acc": {...}
  }

Definitions match Section 3 of the paper:

  M0 (prediction-flip rate, per-qid)    = 1 [exists k, k' s.t. pred[k] != pred[k']]
  M1 (correctness-flip rate, per-qid)   = 1 [exists k, k' s.t. (pred[k]==gt) != (pred[k']==gt)]
  Acc (mean accuracy, per-qid average)  = mean_k 1[pred[k] == gt]

The headline "Delta X" statistic is the paired-qid bootstrap mean of
  X_treatment(qid) - X_control(qid)
on the qid intersection.

SPDX-License-Identifier: MIT
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path
from typing import Dict, List, Tuple

import numpy as np

from paired_bootstrap import paired_bootstrap_delta

VALID_METRICS = ("M0", "M1", "Acc")


def load_jsonl(path: Path, cell_filter: str | None) -> Dict[str, List[dict]]:
    """Return {qid: [row, row, ...]} for vanilla per-order rows in the file."""
    by_qid: Dict[str, List[dict]] = defaultdict(list)
    with path.open() as f:
        for line in f:
            r = json.loads(line)
            if r.get("method", "vanilla") != "vanilla":
                continue
            if r.get("order_label") in ("pooled", None):
                continue
            if cell_filter is not None and r.get("cell") != cell_filter:
                continue
            by_qid[r["qid"]].append(r)
    return by_qid


def per_qid_stats(rows: List[dict]) -> Tuple[int, int, float]:
    """Return (M0, M1, Acc) for one qid's per-order rows.

    M0 = 1 if any two orders disagree on the predicted letter, else 0.
    M1 = 1 if any two orders disagree on correctness, else 0.
    Acc = mean over orders of 1[pred == gt].
    """
    if not rows:
        raise ValueError("empty per-qid row group")
    preds = [r["pred"] for r in rows]
    gts = [r["gt"] for r in rows]
    if len(set(gts)) != 1:
        raise ValueError(f"qid {rows[0]['qid']}: gold label not constant across orders: {set(gts)}")
    gt = gts[0]
    correct = [int(p == gt) for p in preds]
    m0 = int(len(set(preds)) > 1)
    m1 = int(len(set(correct)) > 1)
    acc = float(np.mean(correct))
    return m0, m1, acc


def build_per_qid_array(
    by_qid: Dict[str, List[dict]],
    qids: List[str],
    metric: str,
) -> np.ndarray:
    out = np.empty(len(qids), dtype=np.float64)
    idx = {"M0": 0, "M1": 1, "Acc": 2}[metric]
    for i, q in enumerate(qids):
        out[i] = per_qid_stats(by_qid[q])[idx]
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--treatment", type=Path, required=True, help="treatment cell predictions.jsonl")
    ap.add_argument("--control", type=Path, required=True, help="control cell predictions.jsonl")
    ap.add_argument("--schedule", type=Path, required=False, default=None,
                    help="order_schedules/schedule_v1.json (used only for completeness checks)")
    ap.add_argument("--metric", nargs="+", choices=VALID_METRICS, default=list(VALID_METRICS),
                    help=f"metrics to compute (default: {' '.join(VALID_METRICS)})")
    ap.add_argument("--n-boot", type=int, default=5000)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--cell", type=str, default=None, help="filter rows to a single retrieval condition (e.g. C2)")
    ap.add_argument("--output", type=Path, default=None, help="where to write the JSON report (default: stdout)")
    args = ap.parse_args()

    tr_by_qid = load_jsonl(args.treatment, args.cell)
    ct_by_qid = load_jsonl(args.control, args.cell)

    common = sorted(set(tr_by_qid) & set(ct_by_qid), key=lambda q: int(q) if q.isdigit() else q)
    if not common:
        sys.exit("ERROR: no qids in common between treatment and control")

    # Sanity: orders-per-qid should be 8 on both sides for every common qid.
    n_orders_tr = {q: len(tr_by_qid[q]) for q in common}
    n_orders_ct = {q: len(ct_by_qid[q]) for q in common}
    expected_orders = max(set(list(n_orders_tr.values()) + list(n_orders_ct.values())), key=list(n_orders_tr.values()).count)
    bad_qids = [q for q in common if n_orders_tr[q] != expected_orders or n_orders_ct[q] != expected_orders]
    if bad_qids:
        sys.stderr.write(f"WARN: {len(bad_qids)} qids have non-{expected_orders}-order rows; first few: {bad_qids[:5]}\n")

    report: dict = {
        "cell": args.cell,
        "n_qids_matched": len(common),
        "treatment_path": str(args.treatment),
        "control_path": str(args.control),
        "treatment_n_orders": expected_orders,
        "control_n_orders": expected_orders,
        "n_boot": args.n_boot,
        "seed": args.seed,
        "metrics": {},
    }

    if args.schedule is not None:
        sched = json.loads(args.schedule.read_text())
        report["schedule_name"] = sched.get("name")
        report["schedule_n_questions"] = sched.get("n_questions")
        report["schedule_orders_per_question"] = sched.get("n_orders_per_question")

    for metric in args.metric:
        t = build_per_qid_array(tr_by_qid, common, metric)
        c = build_per_qid_array(ct_by_qid, common, metric)
        delta, ci_lo, ci_hi, _ = paired_bootstrap_delta(t, c, n_boot=args.n_boot, seed=args.seed)
        t_mean = float(t.mean())
        c_mean = float(c.mean())
        # report in percentage points for human reading; raw fraction also kept
        report["metrics"][metric] = {
            "treatment_mean_frac": t_mean,
            "control_mean_frac": c_mean,
            "delta_frac": delta,
            "ci95_lo_frac": ci_lo,
            "ci95_hi_frac": ci_hi,
            "treatment_mean_pp": round(t_mean * 100, 4),
            "control_mean_pp": round(c_mean * 100, 4),
            "delta_pp": round(delta * 100, 4),
            "ci95_lo_pp": round(ci_lo * 100, 4),
            "ci95_hi_pp": round(ci_hi * 100, 4),
            "ci_excludes_zero": (ci_lo > 0) or (ci_hi < 0),
        }

    payload = json.dumps(report, indent=2)
    if args.output is None:
        sys.stdout.write(payload + "\n")
    else:
        args.output.write_text(payload)
        sys.stderr.write(f"wrote {args.output}\n")


if __name__ == "__main__":
    main()
