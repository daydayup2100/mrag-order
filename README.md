# MRAG-Order — anonymous review release

This is the artifact accompanying the NeurIPS 2026 Evaluations & Datasets
Track submission *"MRAG-Order: Auditing Query-Image Retention in MRAG-Bench
Evaluation"*.

MRAG-Order is a matched-protocol audit harness layered on the public
MRAG-Bench benchmark. We do **not** redistribute MRAG-Bench imagery; only
derivative artifacts (evidence-order schedules, ColPali-mined distractor
indices, prediction logs, scoring scripts, paired-bootstrap analyzer, and
release metadata) are released here.

## Repository layout

```
.
├── croissant.json            # Croissant 1.0 manifest (mlcroissant 1.1.0 validated)
├── README.md                 # this file
├── LICENSE                   # CC-BY-4.0 (data manifest) + MIT (code, when added)
├── CHANGELOG.md              # what is in / what is forthcoming
├── SANITY_REPRO.md           # planned 10-minute reproduction path
├── figures/                  # rendered figures referenced by the paper
│   ├── *.pdf / *.png
│   └── *.meta.json           # per-figure provenance (generator script + seed)
├── tables/                   # JSON / Markdown / TeX dumps of result tables
└── scoring/                  # (placeholder) scoring + bootstrap scripts
```

## Status during the review period

This is the **initial-submission snapshot**. Several artifact components
are intentionally staged for delivery during the discussion period; the
URL is stable and will be updated in place.

| Component | Status | Notes |
|---|---|---|
| Croissant 1.0 manifest | **present** | `croissant.json`; SHA-256 placeholders to be filled when the underlying files are frozen |
| Result tables (JSON + Markdown + TeX) | **present** | `tables/`; these are the `Δ M₀ / Δ M₁ / ΔAcc` panels referenced in the paper |
| Figures and provenance metadata | **present** | `figures/`; `*.meta.json` records the generator script, bootstrap seed, and source data |
| 8-order permutation schedules | **forthcoming** | `release/order_schedules/schedule_v1.json` — listed in `croissant.json` |
| ColPali distractor indices (C₂) | **forthcoming** | `release/distractor_index/distractors_v1.json` |
| Prediction-schema JSON Schema | **forthcoming** | `release/schema/prediction_schema_v1.json` |
| Scoring + paired-bootstrap scripts | **forthcoming** | `release/scoring/compute_official_metric.py`, `paired_bootstrap.py` |
| Per-(model, condition, order, qid) prediction logs | **forthcoming** | `release/predictions/*.jsonl` — Qwen2.5-VL-7B, InternVL2.5-8B, Phi-3.5-Vision × C₁ / C₂ / C₃ |
| MRAG-Order-Lite (240-q stratified subset) qid list | **forthcoming** | for continuous-integration use |

`CHANGELOG.md` records each subsequent push to this URL.

## Quick reviewer path

A 10-minute sanity reproduction (one cell of Table 4 in the main paper) will be
executable from `SANITY_REPRO.md` once the scoring scripts and the
corresponding prediction-log file are pushed in the next update. The target
cell is **Qwen2.5-VL-7B × C₂ × q-retention ablation × MRAG-Order-Lite (240q)**,
expected to reproduce `ΔM₀ = +5.36 pp [+2.72, +7.99]`.

## Upstream dependencies

- **MRAG-Bench**: Hu et al., ICLR 2025. Imagery is consumed from the upstream
  release (`uclanlp/MRAG-Bench`); no images are redistributed in this
  artifact. Schedules and indices reference upstream image IDs only.
- **ColPali v1.2** (`vidore/colpali-v1.2`) is the retriever used to mine
  hard distractors for the C₂ condition and to build the C₃ natural top-5
  evidence set.

## License

- **Data manifest, schedules, indices, prediction logs, tables, figures**:
  CC-BY-4.0 (full text linked in `LICENSE`).
- **Scoring + analyzer scripts** (when added): MIT.
- The upstream MRAG-Bench dataset is governed by its own license; nothing
  in this artifact alters or supersedes that license. ColPali model
  weights are governed by the `vidore/colpali-v1.2` license.

## Anonymity

This artifact is hosted under a double-blind review URL. All file
contents have been screened for author / institution / local-path
identifiers. Contributor metadata is not exposed by the hosting platform.
A non-anonymous mirror will be published at the camera-ready deadline if
the paper is accepted.

## Contact

Reviewer questions during the discussion period should be raised through
OpenReview official comments; the authors will respond and update this
release as needed within the platform's allowed scope.
