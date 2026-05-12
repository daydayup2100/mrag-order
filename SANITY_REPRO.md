# Sanity reproduction walkthrough

This release ships executable evidence for every numerical row of the
matched-protocol audit table (paper Table 2). A reviewer can reproduce
any single row in roughly 30 seconds on a single CPU core; the
audit-table-wide loop completes in about 8 minutes. No GPU is
required — the bundled prediction-log files contain the model's
already-decoded answer letters.

---

## 1. Environment

```bash
python -m pip install -r scoring/requirements.txt
```

`numpy` (≥ 1.26) is the only runtime requirement for the scorer.
`mlcroissant` is optional (re-validates the manifest); `jsonschema`
is optional (re-validates the prediction-log schema).

---

## 2. Headline reproduction (one row, ~30 s)

Target: paper Table 2 row **"Qwen $C_2$ q-ret"** = +5.36 pp [+2.72, +7.99].

```bash
python scoring/compute_official_metric.py \
    --treatment predictions/qwen25vl-7b_c2_qret-neutral_full1251.jsonl \
    --control   predictions/qwen25vl-7b_c2_official_full1251.jsonl \
    --schedule  order_schedules/schedule_v1.json \
    --cell      C2 \
    --metric    M0 M1 Acc \
    --n-boot    5000 \
    --seed      42
```

Expected JSON output:

```
metrics.M0.delta_pp         +5.36
metrics.M0.ci95_lo_pp       +2.72 (within ~0.1 pp)
metrics.M0.ci95_hi_pp       +7.99 (within ~0.1 pp)
metrics.M0.ci_excludes_zero true

metrics.M1.delta_pp         +3.52
metrics.Acc.delta_pp        -0.55
```

---

## 3. Full Table 2 sweep (17 paper rows, ~8 minutes)

The scoring command above can be applied to every paper row by
swapping the `(treatment, control)` pair. The README "Paper-to-release
crosswalk" table lists all 17 pairings and their expected ΔM₀ values:

- 6 q-retention ablation rows (Qwen and InternVL × C₁/C₂/C₃)
- 7 direct query-dropped variant rows (Qwen × C₁/C₂/C₃, Qwen C₂
  alternate-index check, InternVL × C₁/C₂/C₃)
- 4 prompt-control 2 × 2 attribution diagnostic rows (Qwen × C₁/C₂
  × prompt-only / image-only)

Each pair reproduces the paper point estimate exactly. The 95% CI
bounds may differ by up to ~0.3 pp from the values printed in the
paper because the bundled scorer uses NumPy's `default_rng(seed=42)`
while the paper's analysis used `RandomState(seed=42)`; the
substantive conclusion (CI ⊥ 0 versus CI ⊃ 0) is invariant under that
RNG choice on every row.

A reviewer who wants to batch-verify can use any shell loop that
iterates the crosswalk. A minimal example:

```bash
for spec in \
  "qwen25vl-7b_c1_qret-neutral qwen25vl-7b_c1_official C1" \
  "qwen25vl-7b_c2_qret-neutral qwen25vl-7b_c2_official C2" \
  "qwen25vl-7b_c3_qret-neutral qwen25vl-7b_c3_official C3" \
  "internvl2_5-8b_c1_qret-neutral internvl2_5-8b_c1_official C1" \
  "internvl2_5-8b_c2_qret-neutral internvl2_5-8b_c2_official C2" \
  "internvl2_5-8b_c3_qret-neutral internvl2_5-8b_c3_official C3"
do
  read t c cell <<< "$spec"
  python scoring/compute_official_metric.py \
    --treatment predictions/${t}_full1251.jsonl \
    --control   predictions/${c}_full1251.jsonl \
    --schedule  order_schedules/schedule_v1.json \
    --cell      $cell --metric M0 --n-boot 5000 --seed 42
done
```

---

## 4. Optional: end-to-end GPU reproduction

For reviewers who do not want to trust the bundled prediction logs
and have a 24 GB+ GPU available, an `end_to_end.sh` script will be
added that materialises MRAG-Bench imagery from the upstream
`uclanlp/MRAG-Bench` HuggingFace dataset (**this artifact does not
redistribute imagery**), runs the audited backbone (Qwen2.5-VL-7B or
InternVL2.5-8B) with greedy decoding (T=0) over the 1251 questions ×
8 orders × {official, q-ret-neutral, direct} grids, and writes
freshly-generated prediction-log JSONL files that this scorer should
accept unchanged. Wall-clock at ~1 s/forward on a 48 GB GPU is
roughly 6–8 hours per backbone per condition pair; data-parallel
sharding across N GPUs divides that by N. CPU-only re-scoring (the
path above) is the recommended sanity reproduction.

---

## 5. Manifest re-validation (optional)

```bash
python -m pip install mlcroissant==1.1.0
mlcroissant validate --jsonld croissant.json
```

Should print `Done.` with no errors.

---

## 6. Numerical reproduction note

The point estimates `delta_pp` are deterministic functions of the
bundled prediction logs and the schedule, so they will match the
paper exactly. The 95% paired-qid bootstrap CI bounds depend on the
NumPy RNG used by the resampler; this release pins NumPy's
`default_rng(seed=42)`. The substantive conclusions (CI ⊥ 0 on every
"q-retention" and "direct" row, CI ⊃ 0 on the prompt-only rows) are
invariant under that RNG choice on the bundled prediction logs.
