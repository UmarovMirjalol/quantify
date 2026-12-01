# Deeper diagnostics

Pre-specified quintile sorts, heterogeneity slices, and sample-expansion counts for the Tobin's Q association. Predictive only.

## Sample expansion

Index years 2013–2024: **54,091** firm-years / **8,293** firms with Q. Vs 2015–2024 only: 44,530 (+9,561 from adding 2013–2014).

## Quintiles of next-year Tobin's Q by TDI

| Q | N | mean TDI | mean Q |
|---|---|---|---|
| 1 | 11,014 | 0.3 | 33.84 |
| 2 | 11,006 | 11.0 | 23.76 |
| 3 | 11,008 | 29.9 | 17.24 |
| 4 | 11,006 | 44.5 | 17.26 |
| 5 | 11,012 | 71.8 | 34.49 |

High−low (ln Q): 0.172 (+18.7%).

## Heterogeneity (SIC2 × year FE, clustered SEs)

| Slice | coef | 95% CI | % | N |
|---|---|---|---|---|
| Small firms (assets ≤ yearly median) | 0.0379 | [0.0164, 0.0594] | +3.9% | 27,031 |
| Large firms (assets > yearly median) | 0.0174 | [-0.0034, 0.0382] | +1.8% | 27,026 |
| Both patent + startup components | 0.0679 | [0.0438, 0.0920] | +7.0% | 26,851 |
| Single component only | 0.0140 | [-0.0097, 0.0377] | +1.4% | 27,206 |
| Manufacturing | 0.0586 | [0.0315, 0.0858] | +6.0% | 22,043 |
| Services | 0.0425 | [0.0156, 0.0695] | +4.3% | 9,324 |
| Early years 2013–2017 | 0.0547 | [0.0350, 0.0743] | +5.6% | 23,448 |
| Late years 2018–2024 | 0.0376 | [0.0172, 0.0580] | +3.8% | 30,609 |
| Has patent score | 0.0695 | [0.0469, 0.0920] | +7.2% | 27,415 |
| Startup-only (no patents) | 0.0163 | [-0.0090, 0.0416] | +1.6% | 26,642 |

## ΔTDI → Δln Q

- `delta_tdi_to_delta_q`: coef 0.0136471710967834, p=0.1536062175552728, N=44,953
- `delta_tdi_to_delta_q_firm`: coef 0.0229264871632043, p=0.0423777353746219, N=44,953
