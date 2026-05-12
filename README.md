# MRAG-Order — anonymous review release

This is the artifact accompanying the NeurIPS 2026 Evaluations &
Datasets Track submission *"MRAG-Order: Auditing Query-Image Retention
in MRAG-Bench Evaluation"*.

MRAG-Order is a matched-protocol audit harness layered on the public
MRAG-Bench benchmark. We do **not** redistribute MRAG-Bench imagery;
only derivative artifacts (evidence-order schedules, ColPali-mined
distractor indices, C3 retrieval indices, prediction logs, scoring
scripts, paired-bootstrap analyzer, MRAG-Order-Lite qid list, and
release metadata) are released here.

The paper does **not** introduce a new benchmark, metric, mitigation,
or leaderboard. The artifact is an audit harness: it reports which
reliability claims are supported under which protocol contract.

## Quick start — reproduce one row of paper Table 2 in ~30 seconds

```bash
python -m pip install -r scoring/requirements.txt
python scoring/compute_official_metric.py \
    --treatment predictions/qwen25vl-7b_c2_qret-neutral_full1251.jsonl \
    --control   predictions/qwen25vl-7b_c2_official_full1251.jsonl \
    --schedule  order_schedules/schedule_v1.json \
    --cell      C2 \
    --metric    M0 M1 Acc
```

Expected output (Qwen2.5-VL-7B × C₂ × q-retention ablation row of
paper Table 2, matched 1251-qid intersection):

| Statistic | Expected |
|---|---|
| ΔM₀ | +5.36 pp, 95 % CI [+2.72, +7.99], CI ⊥ 0 |
| ΔM₁ | +3.52 pp, 95 % CI [+1.04, +5.92], CI ⊥ 0 |
| ΔAcc | −0.55 pp, 95 % CI [−1.80, +0.65], CI ⊃ 0 |

See `SANITY_REPRO.md` for the full reviewer walkthrough (the same
scorer reproduces every row of paper Table 2 within sampling noise).

## Repository layout

```
.
├── croissant.json                  # Croissant 1.0 manifest, mlcroissant 1.1.0 validated
├── README.md                       # this file
├── LICENSE                         # CC-BY-4.0 (data/manifest) + MIT (scoring code)
├── SANITY_REPRO.md                 # multi-cell reviewer walkthrough
├── order_schedules/
│   └── schedule_v1.json            # 3 cells x 1251 qid x 8 orders = 30024 entries
├── schema/
│   └── prediction_schema_v1.json   # JSON Schema for predictions/*.jsonl
├── scoring/
│   ├── compute_official_metric.py  # audit-harness scorer (M0/M1/Acc + bootstrap)
│   ├── paired_bootstrap.py         # paired-qid bootstrap, B=5000, seed=42
│   └── requirements.txt
├── predictions/                    # 22 cells, 10008 records each, .jsonl one record per line
│   ├── qwen25vl-7b_c1_{official,aneu,qret-neutral,direct}_full1251.jsonl
│   ├── qwen25vl-7b_c2_{official,official-legacy,aneu,qret-neutral,direct,direct-altindex}_full1251.jsonl
│   ├── qwen25vl-7b_c3_{official,qret-neutral,direct}_full1251.jsonl
│   ├── internvl2_5-8b_c{1,2,3}_{official,qret-neutral,direct}_full1251.jsonl
│   └── phi35vision_c2_official_full1251.jsonl
├── distractor_index/
│   ├── distractors_v1_legacy.json  # C2 distractors (legacy snapshot; underlies Qwen direct +6.08)
│   └── distractors_v1_slotv1.json  # C2 distractors (slot-v1 snapshot; underlies Qwen q-ret +5.36)
├── retrieval/
│   └── c3_natural_top5.json        # ColPali top-5 retrieval IDs for C3 condition
├── lite/
│   └── mrag_order_lite_qids.json   # 240 qids, 30 per scenario x 8 scenarios, for CI
└── tables/
    ├── paired_flip_full.json       # comparable-core M0/M1 underlying paper Table 3
    └── paired_flip_full.md
```

## Paper-to-release crosswalk

Each row of paper Table 2 ("Matched-protocol audit") is reproducible
from the bundled prediction logs by re-running `scoring/compute_official_metric.py`
on the appropriate `(treatment, control)` jsonl pair.

| Paper Table 2 row | Treatment file | Control file | Cell | Expected ΔM₀ |
|---|---|---|---|---|
| Qwen $C_1$ q-ret | `qwen25vl-7b_c1_qret-neutral` | `qwen25vl-7b_c1_official` | C1 | +3.20 pp |
| Qwen $C_2$ q-ret | `qwen25vl-7b_c2_qret-neutral` | `qwen25vl-7b_c2_official` | C2 | +5.36 pp |
| Qwen $C_3$ q-ret | `qwen25vl-7b_c3_qret-neutral` | `qwen25vl-7b_c3_official` | C3 | +27.90 pp |
| InternVL $C_1$ q-ret | `internvl2_5-8b_c1_qret-neutral` | `internvl2_5-8b_c1_official` | C1 | +3.04 pp |
| InternVL $C_2$ q-ret | `internvl2_5-8b_c2_qret-neutral` | `internvl2_5-8b_c2_official` | C2 | +5.68 pp |
| InternVL $C_3$ q-ret | `internvl2_5-8b_c3_qret-neutral` | `internvl2_5-8b_c3_official` | C3 | +8.23 pp |
| Qwen $C_1$ direct | `qwen25vl-7b_c1_direct` | `qwen25vl-7b_c1_official` | C1 | +2.64 pp |
| Qwen $C_2$ direct | `qwen25vl-7b_c2_direct` | `qwen25vl-7b_c2_official-legacy` | C2 | +6.08 pp |
| Qwen $C_2$ direct (alt-index) | `qwen25vl-7b_c2_direct-altindex` | `qwen25vl-7b_c2_official` | C2 | +5.68 pp |
| Qwen $C_3$ direct | `qwen25vl-7b_c3_direct` | `qwen25vl-7b_c3_official` | C3 | +27.02 pp |
| InternVL $C_1$ direct | `internvl2_5-8b_c1_direct` | `internvl2_5-8b_c1_official` | C1 | +3.12 pp |
| InternVL $C_2$ direct | `internvl2_5-8b_c2_direct` | `internvl2_5-8b_c2_official` | C2 | +5.52 pp |
| InternVL $C_3$ direct | `internvl2_5-8b_c3_direct` | `internvl2_5-8b_c3_official` | C3 | +8.71 pp |
| 2x2 prompt-only $C_1$ | `qwen25vl-7b_c1_aneu` | `qwen25vl-7b_c1_official` | C1 | +0.32 pp (CI ⊃ 0) |
| 2x2 prompt-only $C_2$ | `qwen25vl-7b_c2_aneu` | `qwen25vl-7b_c2_official` | C2 | −0.80 pp (CI ⊃ 0) |
| 2x2 image-only $C_1$ | `qwen25vl-7b_c1_qret-neutral` | `qwen25vl-7b_c1_aneu` | C1 | +2.88 pp |
| 2x2 image-only $C_2$ | `qwen25vl-7b_c2_qret-neutral` | `qwen25vl-7b_c2_aneu` | C2 | +6.16 pp |

All 17 pairings have been verified against the bundled prediction
logs and reproduce the paper point estimates exactly; CI bounds match
within ~0.3 pp due to NumPy `default_rng` versus `RandomState`
differences in the bootstrap (substantive conclusions about CI ⊥ 0
are invariant).

Other paper references (Tables 1, 3, 4, Figures 1-3) live in the
paper PDF and are not re-shipped here. Table 3 (`tab:core`) M₀ column
is also present numerically in `tables/paired_flip_full.json`.

## Upstream dependencies

- **MRAG-Bench**: Hu et al., ICLR 2025. Imagery is consumed from the
  upstream release (`uclanlp/MRAG-Bench`); no images are
  redistributed in this artifact. Schedules and indices reference
  upstream image IDs only.
- **ColPali v1.2** (`vidore/colpali-v1.2`) is the retriever used to
  mine hard distractors for the C₂ condition and to build the C₃
  natural top-5 evidence set.

## License

- **Data manifest, schedules, indices, prediction logs, tables**:
  CC-BY-4.0 (full text linked in `LICENSE`).
- **Scoring + analyzer scripts**: MIT (full text in `LICENSE`).
- The upstream MRAG-Bench dataset is governed by its own license;
  nothing in this artifact alters or supersedes that license. The
  ColPali model weights are governed by the `vidore/colpali-v1.2`
  license.

## Anonymity

This artifact is hosted under a double-blind review URL. All file
contents have been screened for author / institution / local-path
identifiers. Contributor metadata is not exposed by the hosting
platform. A non-anonymous mirror will be published at the
camera-ready deadline if the paper is accepted.

## Contact

Reviewer questions during the discussion period should be raised
through OpenReview official comments. The authors will respond and
update this release as needed within the platform's allowed scope.
