# Deeper diagnostics

Pre-specified quintile sorts, heterogeneity slices, and sample-expansion counts for the Tobin's Q association. Predictive only.

## Sample expansion

Index years 2013–2024: **54,089** firm-years / **8,291** firms with Q. Vs 2015–2024 only: 44,530 (+9,559 from adding 2013–2014).

## Quintiles of next-year Tobin's Q by TDI

| Q | N | mean TDI | mean Q |
|---|---|---|---|
| 1 | 11,013 | 0.0 | 33.66 |
| 2 | 11,005 | 8.7 | 25.63 |
| 3 | 11,007 | 26.9 | 18.55 |
| 4 | 11,005 | 43.3 | 16.44 |
| 5 | 11,011 | 70.0 | 32.35 |

High−low (ln Q): 0.097 (+10.2%).

## Heterogeneity (SIC2 × year FE, clustered SEs)

| Slice | coef | 95% CI | % | N |
|---|---|---|---|---|
| Small firms (assets ≤ yearly median) | 0.0321 | [0.0121, 0.0521] | +3.3% | 27,028 |
| Large firms (assets > yearly median) | 0.0360 | [0.0162, 0.0559] | +3.7% | 27,023 |
| Both patent + startup components | 0.0721 | [0.0492, 0.0949] | +7.5% | 26,845 |
| Single component only | 0.0079 | [-0.0140, 0.0298] | +0.8% | 27,206 |
| Manufacturing | 0.0526 | [0.0274, 0.0778] | +5.4% | 22,037 |
| Services | 0.0484 | [0.0235, 0.0733] | +5.0% | 9,324 |
| Early years 2013–2017 | 0.0468 | [0.0275, 0.0662] | +4.8% | 23,442 |
| Late years 2018–2024 | 0.0380 | [0.0188, 0.0571] | +3.9% | 30,609 |
| Has patent score | 0.0735 | [0.0518, 0.0951] | +7.6% | 27,409 |
| Startup-only (no patents) | 0.0075 | [-0.0152, 0.0302] | +0.8% | 26,642 |

## ΔTDI → Δln Q

- `delta_tdi_to_delta_q`: coef 0.0160403051000968, p=0.0907274369250652, N=44,947
- `delta_tdi_to_delta_q_firm`: coef 0.0243240691929911, p=0.0296947963097888, N=44,947
