# Deeper diagnostics

Pre-specified quintile sorts, heterogeneity slices, and sample-expansion counts for the Tobin's Q association. Predictive only.

## Sample expansion

Index years 2013–2024: **54,065** firm-years / **8,282** firms with Q. Vs 2015–2024 only: 44,518 (+9,547 from adding 2013–2014).

## Quintiles of next-year Tobin's Q by TDI

| Q | N | mean TDI | mean Q |
|---|---|---|---|
| 1 | 11,008 | 0.0 | 28.89 |
| 2 | 10,998 | 7.5 | 29.84 |
| 3 | 11,001 | 26.6 | 18.38 |
| 4 | 10,998 | 43.2 | 16.02 |
| 5 | 11,005 | 70.5 | 33.60 |

High−low (ln Q): 0.167 (+18.2%).

## Heterogeneity (SIC2 × year FE, clustered SEs)

| Slice | coef | 95% CI | % | N |
|---|---|---|---|---|
| Small firms (assets ≤ yearly median) | 0.0291 | [0.0094, 0.0488] | +3.0% | 27,018 |
| Large firms (assets > yearly median) | 0.0365 | [0.0174, 0.0556] | +3.7% | 27,013 |
| Both patent + startup components | 0.0739 | [0.0507, 0.0970] | +7.7% | 25,262 |
| Single component only | 0.0047 | [-0.0163, 0.0257] | +0.5% | 28,769 |
| Manufacturing | 0.0519 | [0.0269, 0.0769] | +5.3% | 22,037 |
| Services | 0.0449 | [0.0203, 0.0695] | +4.6% | 9,304 |
| Early years 2013–2017 | 0.0439 | [0.0250, 0.0629] | +4.5% | 23,430 |
| Late years 2018–2024 | 0.0390 | [0.0202, 0.0579] | +4.0% | 30,601 |
| Has patent score | 0.0731 | [0.0513, 0.0949] | +7.6% | 25,806 |
| Startup-only (no patents) | 0.0054 | [-0.0164, 0.0273] | +0.5% | 28,225 |

## ΔTDI → Δln Q

- `delta_tdi_to_delta_q`: coef 0.0150729010979184, p=0.0912631934328979, N=44,932
- `delta_tdi_to_delta_q_firm`: coef 0.0224937039929079, p=0.0319365186806879, N=44,932
