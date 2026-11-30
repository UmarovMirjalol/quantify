# Deepest diagnostics

Pre-specified dose–response, horse races, long differences, jump events, matched peers, persistence, and variance shares. Predictive associations only.

## Dose–response (decile vs bottom, SIC2×year FE)

| Decile | coef | 95% CI | % | N | mean TDI |
|---|---|---|---|---|---|
| 2 | 0.0628 | [-0.0492, 0.1748] | +6.5% | 10,815 | 0.0 |
| 3 | 0.1645 | [0.0388, 0.2902] | +17.9% | 10,813 | 5.4 |
| 4 | 0.1230 | [-0.0158, 0.2619] | +13.1% | 10,814 | 12.7 |
| 5 | 0.3054 | [0.1461, 0.4648] | +35.7% | 10,816 | 21.2 |
| 6 | -0.0338 | [-0.2784, 0.2109] | -3.3% | 10,813 | 34.0 |
| 7 | -0.1748 | [-0.5221, 0.1725] | -16.0% | 10,812 | 39.2 |
| 8 | -0.1263 | [-0.4140, 0.1614] | -11.9% | 10,815 | 48.0 |
| 9 | 0.1439 | [-0.1686, 0.4564] | +15.5% | 10,813 | 59.2 |
| 10 | 0.3392 | [0.0300, 0.6483] | +40.4% | 10,820 | 81.2 |

## Horse races

Nested R&D specs (`rd_only`, `tdi_only_rd_sample`, `tdi_and_rd`) share one sample. `rd_assets_10pp` is winsorized R&D/assets × 10 (per +10 percentage points).

### `patent_vs_startup` (N=26,845)
- patent_score: 0.0776 [0.0625, 0.0927] (+8.1%)
- startup_score: 0.0043 [-0.0137, 0.0224] (+0.4%)

### `quality_focus_startup` (N=26,845)
- quality_score: 0.1091 [0.0924, 0.1257] (+11.5%)
- tech_focus_score: -0.0046 [-0.0112, 0.0020] (-0.5%)
- startup_score: 0.0056 [-0.0122, 0.0233] (+0.6%)

### `quality_focus_breadth_startup` (N=11,003)
- quality_score: 0.0892 [0.0666, 0.1119] (+9.3%)
- tech_focus_score: -0.0034 [-0.0186, 0.0118] (-0.3%)
- tech_breadth_score: 0.0141 [-0.0147, 0.0430] (+1.4%)
- startup_score: 0.0078 [-0.0169, 0.0325] (+0.8%)

### `rd_only` (N=22,932)
- rd_assets_10pp: 0.0354 [0.0304, 0.0404] (+3.6%)

### `tdi_only_rd_sample` (N=22,932)
- technology_disruption_index: 0.0499 [0.0270, 0.0729] (+5.1%)

### `tdi_and_rd` (N=22,932)
- technology_disruption_index: 0.0411 [0.0192, 0.0631] (+4.2%)
- rd_assets_10pp: 0.0348 [0.0298, 0.0398] (+3.5%)

### `quality_and_rd` (N=18,403)
- quality_score: 0.0818 [0.0633, 0.1003] (+8.5%)
- rd_assets_10pp: 0.0343 [0.0269, 0.0417] (+3.5%)

### `log_cites_and_rd` (N=18,403)
- log_citation_count: 0.0755 [0.0585, 0.0926] (—)
- rd_assets_10pp: 0.0343 [0.0269, 0.0417] (+3.5%)

## Long difference

- `long_diff_3y_year`: -0.0020 (-0.2%), N=31,550
- `long_diff_3y_firm_year`: -0.0131 (-1.3%), N=31,550

## Jump into top quintile

- Events: 7,436; coef 0.0218 (+2.2%), N=37,470

## Matched peers (top vs bottom tercile)

- 12,487 pairs; gap 0.2733 (+31.4%), caliper |Δln assets| ≤ 0.5

## Persistence & variance

- AR(1) of TDI (firm FE): 0.543 [0.537, 0.549]
- Between-firm share of TDI variance: 93.5%; within: 6.5%
