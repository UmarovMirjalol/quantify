# Deepest diagnostics

Pre-specified dose–response, horse races, long differences, jump events, matched peers, persistence, and variance shares. Predictive associations only.

## Dose–response (decile vs bottom, SIC2×year FE)

| Decile | coef | 95% CI | % | N | mean TDI |
|---|---|---|---|---|---|
| 2 | 0.1095 | [-0.0028, 0.2219] | +11.6% | 10,816 | 0.8 |
| 3 | 0.1755 | [0.0409, 0.3102] | +19.2% | 10,815 | 7.7 |
| 4 | 0.3568 | [0.1806, 0.5329] | +42.9% | 10,815 | 14.9 |
| 5 | 0.1694 | [-0.0161, 0.3549] | +18.5% | 10,818 | 25.3 |
| 6 | -0.0560 | [-0.3763, 0.2643] | -5.4% | 10,815 | 35.5 |
| 7 | -0.1531 | [-0.4868, 0.1806] | -14.2% | 10,813 | 39.7 |
| 8 | -0.1402 | [-0.4485, 0.1680] | -13.1% | 10,817 | 50.1 |
| 9 | 0.2955 | [-0.0367, 0.6277] | +34.4% | 10,814 | 61.0 |
| 10 | 0.3892 | [0.0490, 0.7293] | +47.6% | 10,822 | 83.0 |

## Horse races

Nested R&D specs (`rd_only`, `tdi_only_rd_sample`, `tdi_and_rd`) share one sample. `rd_assets_10pp` is winsorized R&D/assets × 10 (per +10 percentage points).

### `patent_vs_startup` (N=26,851)
- patent_score: 0.0790 [0.0638, 0.0941] (+8.2%)
- startup_score: -0.0046 [-0.0241, 0.0149] (-0.5%)

### `quality_focus_startup` (N=26,851)
- quality_score: 0.1095 [0.0928, 0.1261] (+11.6%)
- tech_focus_score: -0.0039 [-0.0105, 0.0027] (-0.4%)
- startup_score: -0.0037 [-0.0230, 0.0156] (-0.4%)

### `quality_focus_breadth_startup` (N=11,009)
- quality_score: 0.0915 [0.0689, 0.1141] (+9.6%)
- tech_focus_score: -0.0007 [-0.0158, 0.0144] (-0.1%)
- tech_breadth_score: 0.0138 [-0.0150, 0.0426] (+1.4%)
- startup_score: -0.0104 [-0.0376, 0.0168] (-1.0%)

### `rd_only` (N=22,937)
- rd_assets_10pp: 0.0354 [0.0304, 0.0404] (+3.6%)

### `tdi_only_rd_sample` (N=22,937)
- technology_disruption_index: 0.0545 [0.0299, 0.0791] (+5.6%)

### `tdi_and_rd` (N=22,937)
- technology_disruption_index: 0.0454 [0.0218, 0.0690] (+4.6%)
- rd_assets_10pp: 0.0348 [0.0298, 0.0398] (+3.5%)

### `quality_and_rd` (N=18,408)
- quality_score: 0.0818 [0.0634, 0.1003] (+8.5%)
- rd_assets_10pp: 0.0343 [0.0269, 0.0417] (+3.5%)

### `log_cites_and_rd` (N=18,408)
- log_citation_count: 0.0756 [0.0585, 0.0926] (—)
- rd_assets_10pp: 0.0343 [0.0269, 0.0417] (+3.5%)

## Long difference

- `long_diff_3y_year`: -0.0040 (-0.4%), N=31,550
- `long_diff_3y_firm_year`: -0.0128 (-1.3%), N=31,550

## Jump into top quintile

- Events: 7,404; coef 0.0237 (+2.4%), N=37,470

## Matched peers (top vs bottom tercile)

- 12,191 pairs; gap 0.3445 (+41.1%), caliper |Δln assets| ≤ 0.5

## Persistence & variance

- AR(1) of TDI (firm FE): 0.541 [0.535, 0.547]
- Between-firm share of TDI variance: 93.9%; within: 6.1%
