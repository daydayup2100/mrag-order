# Sanity reproduction (planned, ~10 minutes on a single 24 GB GPU)

This document describes the reviewer-walkthrough reproduction path that
will be executable once the scoring scripts and the Qwen2.5-VL-7B C₂
prediction-log file land in this anonymous release. Both are listed as
**forthcoming** in `README.md` and `CHANGELOG.md`; this file describes
the *interface* so that reviewers can sanity-check the planned workflow
even before the underlying files arrive.

---

## Target cell

The MVP reproduction targets **one cell of Table 4** in the main paper:

> **Qwen2.5-VL-7B × condition C₂ (gt + 3 ColPali distractors) × neutral-prompt
> q-retention ablation × MRAG-Order-Lite (240q stratified subsample)**.

Expected output (within Monte-Carlo noise):

| Statistic | Expected value | 95% paired-qid bootstrap CI | CI ⊥ 0 |
|---|---|---|---|
| ΔM₀ | +5.36 pp | [+2.72, +7.99] | yes |
| ΔM₁ | +3.52 pp | [+1.04, +5.92] | yes |
| ΔAcc | −0.55 pp | [−1.80, +0.65] | no |

The full-1251q numbers above are the headline rows of the audit table
in the paper. The MRAG-Order-Lite (240q stratified) sub-sample is
expected to recover the **direction and significance** of the
controlled-retrieval q-retention effect; magnitudes will fall within
the wider Monte-Carlo bootstrap CI of the smaller sample.

---

## Planned environment

```
python                3.12
torch                 2.x   (CUDA 12.1)
transformers          4.45+
mlcroissant           1.1.0
numpy                 1.26+
scipy                 1.13+
```

A `requirements.txt` will accompany the scoring-script push.

---

## Planned commands

```bash
# 1. validate the manifest
mlcroissant validate --jsonld croissant.json

# 2. run the audit on the bundled prediction logs (no model inference;
#    the JSONL files contain the model's already-scored answers)
python scoring/compute_official_metric.py \
    --predictions     predictions/qwen25vl-7b_c2_qret-neutral_lite240.jsonl \
    --predictions     predictions/qwen25vl-7b_c2_official_lite240.jsonl \
    --schedule        order_schedules/schedule_v1.json \
    --metric          M0 M1 Acc \
    --paired-bootstrap-B 5000 \
    --seed            42 \
    --output          /tmp/sanity_qwen_c2_qret.json
```

Expected runtime: under 60 s on a CPU. No GPU is required for this
sanity cell — the prediction logs already contain decoded model
answers.

---

## Optional: end-to-end reproduction (requires a GPU)

For reviewers who want to verify the prediction logs themselves rather
than trust them, an `end_to_end_lite.sh` script will be shipped that:

1. Pulls the MRAG-Bench imagery from the upstream `uclanlp/MRAG-Bench`
   HuggingFace dataset (this artifact does not redistribute imagery).
2. Materialises the C₂ image stack per the schedule and distractor
   index in this release.
3. Runs Qwen2.5-VL-7B with greedy decoding (T=0) and the constrained
   first-token decoder over the 240-q sub-sample × 8 orders × {official,
   q-ret-neutral} = 3840 forward passes.
4. Writes a fresh prediction-log JSONL.
5. Re-runs step (2) above on the freshly generated file.

Expected runtime on a single 24 GB GPU: approximately **10 minutes**
(MRAG-Order-Lite is 240q × 8 orders × 2 protocols × ~1.2 s/forward).

---

## Mapping back to the paper

| Sanity reproduction value | Paper reference |
|---|---|
| ΔM₀ = +5.36 pp [+2.72, +7.99] | Table 4 row "Qwen C₂ q-ret" (full 1251q) |
| ΔAcc = −0.55 pp [−1.80, +0.65] | Same row, ΔAcc column |
| Schedule deterministic seeds | Section 4 (audit harness) "Permutation schedule" paragraph |
| Paired-qid bootstrap B = 5000 seed = 42 | Section 4 "Statistics" paragraph |

Reviewers who reproduce this single cell are reproducing the C₂ row of
the paper's main empirical claim (image-only component of the 2 × 2
attribution decomposition reported in Table 4 / Section 5 prose).

---

*This file will be replaced by an executable walkthrough once the
forthcoming scoring scripts and prediction-log files land in this
release. The expected outputs above will not change.*
