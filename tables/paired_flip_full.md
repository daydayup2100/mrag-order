# Comparable-core M0 / M1 on C2 noisy (full 1251-qid)

Numerical data underlying the M0 column of paper Table 3
(Comparable-core order sensitivity). Per-backbone per-qid
prediction-flip rate (M0), correctness-flip rate (M1), and
noisy-order error rate, computed from the bundled
`predictions/*_c2_official_full1251.jsonl` files via the bundled
scorer with paired-qid bootstrap (B = 5000, seed = 42, 95 %
percentile CI).

## C2 noisy, official protocol (1251 qids x 8 orders)

| Backbone | M0 prediction-flip [95 % CI] | M1 correctness-flip [95 % CI] | pair-disagreement (corr) [95 % CI] | noisy-order error rate [95 % CI] |
|---|---|---|---|---|
| Qwen2.5-VL-7B   | 23.98 % [21.58, 26.30] | 19.50 % [17.35, 21.74] |  6.79 % [6.00, 7.60] | 34.21 % [31.86, 36.65] |
| InternVL2.5-8B  | 26.78 % [24.38, 29.34] | 19.98 % [17.83, 22.30] |  6.90 % [6.11, 7.75] | 44.99 % [42.50, 47.48] |
| Phi-3.5-Vision  | 31.02 % [28.46, 33.57] | 22.78 % [20.46, 25.10] |  8.10 % [7.24, 9.00] | 52.80 % [50.25, 55.25] |

The first column (M0) is the comparable-core entry of paper Table 3.

## Metric definitions

- **M0 (prediction-flip rate)**: per-qid fraction with any-pair
  disagreement on the predicted option letter across the 8 matched
  orders.
- **M1 (correctness-flip rate)**: per-qid fraction with any-pair
  disagreement on correctness across the 8 matched orders.
- **pair-disagreement (corr)**: mean fraction of `(k, k')` order
  pairs disagreeing on correctness per qid.
- **noisy-order error rate**: mean fraction of orders the model gets
  wrong per qid.
