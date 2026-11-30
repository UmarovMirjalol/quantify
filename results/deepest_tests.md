# Deepest diagnostics

Pre-specified dose–response, horse races, long differences, jump events, matched peers, persistence, and variance shares. Predictive associations only.

## Dose–response (decile vs bottom, SIC2×year FE)

| Decile | coef | 95% CI | % | N | mean TDI |
|---|---|---|---|---|---|
| 2 | 0.0270 | [-0.0782, 0.1321] | +2.7% | 10,810 | 0.0 |
| 3 | 0.1655 | [0.0581, 0.2728] | +18.0% | 10,810 | 3.7 |
| 4 | 0.1955 | [0.0700, 0.3209] | +21.6% | 10,812 | 11.7 |
| 5 | 0.2891 | [0.1479, 0.4302] | +33.5% | 10,813 | 20.6 |
| 6 | 0.0872 | [-0.1381, 0.3125] | +9.1% | 10,810 | 33.8 |
| 7 | -0.1829 | [-0.4838, 0.1180] | -16.7% | 10,810 | 38.6 |
| 8 | -0.0258 | [-0.2939, 0.2423] | -2.5% | 10,812 | 48.2 |
| 9 | 0.2109 | [-0.0810, 0.5027] | +23.5% | 10,808 | 59.8 |
| 10 | 0.3471 | [0.0513, 0.6429] | +41.5% | 10,818 | 81.7 |

## Horse races

### `patent_vs_startup` (N=25,262)
- patent_score: 0.0736 [0.0582, 0.0891] (+7.6%)
- startup_score: 0.0073 [-0.0112, 0.0258] (+0.7%)

### `quality_focus_startup` (N=25,262)
- quality_score: 0.0988 [0.0819, 0.1157] (+10.4%)
- tech_focus_score: -0.0019 [-0.0088, 0.0051] (-0.2%)
- startup_score: 0.0080 [-0.0102, 0.0263] (+0.8%)

### `quality_focus_breadth_startup` (N=10,799)
- quality_score: 0.0925 [0.0693, 0.1156] (+9.7%)
- tech_focus_score: -0.0006 [-0.0158, 0.0147] (-0.1%)
- tech_breadth_score: 0.0067 [-0.0228, 0.0361] (+0.7%)
- startup_score: 0.0107 [-0.0140, 0.0355] (+1.1%)

### `with_rd` (N=22,929)
- technology_disruption_index: 0.0505 [0.0277, 0.0733] (+5.2%)
- rd_assets: 0.0000 [-0.0001, 0.0001] (—)

## Long difference

- `long_diff_3y_year`: -0.0047 (-0.5%), N=31,546
- `long_diff_3y_firm_year`: -0.0024 (-0.2%), N=31,546

## Jump into top quintile

- Events: 7,433; coef 0.0330 (+3.4%), N=37,460

## Matched peers (top vs bottom tercile)

- 12,530 pairs; gap 0.2648 (+30.3%), caliper |Δln assets| ≤ 0.5

## Persistence & variance

- AR(1) of TDI (firm FE): 0.534 [0.528, 0.540]
- Between-firm share of TDI variance: 93.2%; within: 6.8%
