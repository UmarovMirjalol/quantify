# Deeper diagnostics

Pre-specified quintile sorts, heterogeneity slices, and sample-expansion counts for the Tobin's Q association. Predictive only.

## Sample expansion

Index years 2013–2024: **54,065** firm-years / **8,282** firms with Q. Vs 2015–2024 only: 44,518 (+9,547 from adding 2013–2014).

## Quintiles of next-year Tobin's Q by TDI

| Q | N | mean TDI | mean Q |
|---|---|---|---|
| 1 | 11,008 | 0.0 | 28.28 |
| 2 | 10,998 | 7.1 | 29.46 |
| 3 | 11,001 | 26.1 | 19.32 |
| 4 | 10,998 | 42.8 | 16.07 |
| 5 | 11,005 | 70.3 | 33.58 |

High−low (ln Q): 0.172 (+18.7%).

## Heterogeneity (SIC2 × year FE, clustered SEs)

| Slice | coef | 95% CI | % | N |
|---|---|---|---|---|
| Small firms (assets ≤ yearly median) | 0.0314 | [0.0118, 0.0510] | +3.2% | 27,018 |
| Large firms (assets > yearly median) | 0.0377 | [0.0186, 0.0567] | +3.8% | 27,013 |
| Both patent + startup components | 0.0772 | [0.0540, 0.1004] | +8.0% | 25,262 |
| Single component only | 0.0090 | [-0.0118, 0.0298] | +0.9% | 28,769 |
| Manufacturing | 0.0535 | [0.0285, 0.0785] | +5.5% | 22,037 |
| Services | 0.0450 | [0.0204, 0.0696] | +4.6% | 9,304 |
| Early years 2013–2017 | 0.0444 | [0.0257, 0.0631] | +4.5% | 23,430 |
| Late years 2018–2024 | 0.0432 | [0.0244, 0.0620] | +4.4% | 30,601 |
| Has patent score | 0.0760 | [0.0542, 0.0979] | +7.9% | 25,806 |
| Startup-only (no patents) | 0.0101 | [-0.0115, 0.0318] | +1.0% | 28,225 |

## ΔTDI → Δln Q

- `delta_tdi_to_delta_q`: coef 0.0154726631620439, p=0.0830846051851199, N=44,932
- `delta_tdi_to_delta_q_firm`: coef 0.023191114791653, p=0.0268949900750552, N=44,932
