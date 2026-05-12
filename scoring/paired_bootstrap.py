"""
Paired-qid bootstrap for matched-protocol audit statistics.

Given two arrays of per-qid statistics (treatment_per_qid, control_per_qid) of
equal length aligned on qids, compute the paired Delta = treatment - control,
its bootstrap mean, and a 95% percentile confidence interval.

Bootstrap protocol used by the paper:
  - resample qids with replacement, B = 5000 resamples, seed = 42
  - for each resample, compute the resampled paired Delta mean
  - report the central estimate (sample paired mean) plus the
    2.5/97.5 percentile of the bootstrap distribution as the 95% CI.

SPDX-License-Identifier: MIT
"""
from __future__ import annotations

from typing import Tuple

import numpy as np


def paired_bootstrap_delta(
    treatment_per_qid: np.ndarray,
    control_per_qid: np.ndarray,
    n_boot: int = 5000,
    seed: int = 42,
    ci_lo_q: float = 2.5,
    ci_hi_q: float = 97.5,
) -> Tuple[float, float, float, np.ndarray]:
    """Return (mean_delta, ci_lo, ci_hi, boot_means).

    Inputs are length-N arrays of per-qid statistics (one float per qid)
    aligned on qid order. The function does NOT do alignment for you; the
    caller must pass arrays in the same qid order.

    Returns the unbootstrapped sample paired-mean (treatment - control), the
    lower / upper 95% percentile CI from B=n_boot resamples with the given
    seed, and the raw bootstrap means array (length n_boot) for downstream
    diagnostics.
    """
    t = np.asarray(treatment_per_qid, dtype=np.float64)
    c = np.asarray(control_per_qid, dtype=np.float64)
    if t.shape != c.shape:
        raise ValueError(f"shape mismatch: treatment {t.shape} vs control {c.shape}")
    if t.ndim != 1:
        raise ValueError(f"expected 1-D per-qid arrays, got shape {t.shape}")
    n = t.shape[0]
    if n == 0:
        raise ValueError("empty per-qid arrays")

    delta = t - c
    mean_delta = float(delta.mean())

    rng = np.random.default_rng(seed)
    boot_means = np.empty(n_boot, dtype=np.float64)
    for b in range(n_boot):
        idx = rng.integers(0, n, size=n)
        boot_means[b] = delta[idx].mean()

    ci_lo = float(np.percentile(boot_means, ci_lo_q))
    ci_hi = float(np.percentile(boot_means, ci_hi_q))
    return mean_delta, ci_lo, ci_hi, boot_means


def paired_bootstrap_mean(
    per_qid: np.ndarray,
    n_boot: int = 5000,
    seed: int = 42,
    ci_lo_q: float = 2.5,
    ci_hi_q: float = 97.5,
) -> Tuple[float, float, float]:
    """Bootstrap the mean of a single per-qid statistic. Returns (mean, ci_lo, ci_hi)."""
    x = np.asarray(per_qid, dtype=np.float64)
    if x.ndim != 1:
        raise ValueError(f"expected 1-D per-qid array, got shape {x.shape}")
    n = x.shape[0]
    rng = np.random.default_rng(seed)
    boot = np.empty(n_boot, dtype=np.float64)
    for b in range(n_boot):
        idx = rng.integers(0, n, size=n)
        boot[b] = x[idx].mean()
    return float(x.mean()), float(np.percentile(boot, ci_lo_q)), float(np.percentile(boot, ci_hi_q))
