# Extra diagnostics for the main valuation association

Model: ln(public float)_{t+1} ~ TDI_t (per 10 points) + ln(assets)_t + SIC2 x year FE, SEs clustered by company. Predictive association, not a causal effect.

Re-estimated coefficient: 0.0608 (SE 0.0094), +6.3% per 10 index points; N = 57,689, firms = 8,501.

## Placebo (index shuffled within SIC2 x year)

1000 draws, seed 20240101. Placebo mean 0.0001, SD 0.0048, 5-95% [-0.0075, 0.0081], largest |placebo| 0.0171. Permutation p = 0.0010 (minimum possible 0.0010).

## Year by year (SIC2 FE, HC1 SEs)

| year | coef | 95% CI | % per 10 pts | N |
|---|---|---|---|---|
| 2013 | 0.0646 | [0.0352, 0.0940] | +6.7% | 4,854 |
| 2014 | 0.0838 | [0.0549, 0.1127] | +8.7% | 5,190 |
| 2015 | 0.0380 | [0.0065, 0.0695] | +3.9% | 4,990 |
| 2016 | 0.0574 | [0.0225, 0.0924] | +5.9% | 4,840 |
| 2017 | 0.0880 | [0.0545, 0.1214] | +9.2% | 4,772 |
| 2018 | 0.0864 | [0.0521, 0.1206] | +9.0% | 4,671 |
| 2019 | 0.1056 | [0.0702, 0.1410] | +11.1% | 4,687 |
| 2020 | 0.0932 | [0.0583, 0.1281] | +9.8% | 5,005 |
| 2021 | 0.0303 | [-0.0035, 0.0642] | +3.1% | 5,071 |
| 2022 | 0.0242 | [-0.0118, 0.0603] | +2.5% | 4,772 |
| 2023 | 0.0487 | [0.0164, 0.0810] | +5.0% | 4,541 |
| 2024 | 0.0305 | [-0.0030, 0.0639] | +3.1% | 4,296 |

## Leave one industry out

| dropped | coef | 95% CI | N |
|---|---|---|---|
| Manufacturing | 0.0446 | [0.0203, 0.0689] | 34,288 |
| Services | 0.0528 | [0.0283, 0.0773] | 47,931 |
| Retail Trade | 0.0585 | [0.0396, 0.0775] | 54,859 |
| Transportation, Communications & Utilities | 0.0596 | [0.0409, 0.0782] | 53,810 |
| Mining | 0.0603 | [0.0419, 0.0787] | 54,514 |
| Construction | 0.0609 | [0.0425, 0.0793] | 56,988 |
| Agriculture, Forestry & Fishing | 0.0609 | [0.0426, 0.0793] | 57,347 |
| Wholesale Trade | 0.0630 | [0.0444, 0.0815] | 56,227 |
| Finance, Insurance & Real Estate | 0.0760 | [0.0573, 0.0947] | 45,553 |

Binned scatter and the full specification curve are in extra_tests.json.
