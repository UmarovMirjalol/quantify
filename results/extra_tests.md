# Extra diagnostics for the main valuation association

Model: ln(public float)_{t+1} ~ TDI_t (per 10 points) + ln(assets)_t + SIC2 x year FE, SEs clustered by company. Predictive association, not a causal effect.

Re-estimated coefficient: 0.0599 (SE 0.0091), +6.2% per 10 index points; N = 57,669, firms = 8,496.

## Placebo (index shuffled within SIC2 x year)

1000 draws, seed 20240101. Placebo mean -0.0000, SD 0.0045, 5-95% [-0.0071, 0.0071], largest |placebo| 0.0153. Permutation p = 0.0010 (minimum possible 0.0010).

## Year by year (SIC2 FE, HC1 SEs)

| year | coef | 95% CI | % per 10 pts | N |
|---|---|---|---|---|
| 2013 | 0.0429 | [0.0148, 0.0710] | +4.4% | 4,850 |
| 2014 | 0.0656 | [0.0381, 0.0930] | +6.8% | 5,186 |
| 2015 | 0.0394 | [0.0085, 0.0703] | +4.0% | 4,987 |
| 2016 | 0.0684 | [0.0351, 0.1016] | +7.1% | 4,839 |
| 2017 | 0.0876 | [0.0546, 0.1205] | +9.2% | 4,771 |
| 2018 | 0.0813 | [0.0472, 0.1154] | +8.5% | 4,671 |
| 2019 | 0.1072 | [0.0723, 0.1422] | +11.3% | 4,687 |
| 2020 | 0.1010 | [0.0663, 0.1357] | +10.6% | 5,005 |
| 2021 | 0.0366 | [0.0029, 0.0702] | +3.7% | 5,070 |
| 2022 | 0.0270 | [-0.0083, 0.0623] | +2.7% | 4,770 |
| 2023 | 0.0466 | [0.0144, 0.0788] | +4.8% | 4,539 |
| 2024 | 0.0329 | [-0.0002, 0.0661] | +3.3% | 4,294 |

## Leave one industry out

| dropped | coef | 95% CI | N |
|---|---|---|---|
| Manufacturing | 0.0463 | [0.0230, 0.0696] | 34,268 |
| Services | 0.0560 | [0.0325, 0.0794] | 47,931 |
| Retail Trade | 0.0578 | [0.0394, 0.0762] | 54,839 |
| Transportation, Communications & Utilities | 0.0588 | [0.0407, 0.0769] | 53,790 |
| Mining | 0.0596 | [0.0417, 0.0775] | 54,494 |
| Wholesale Trade | 0.0598 | [0.0417, 0.0778] | 56,207 |
| Agriculture, Forestry & Fishing | 0.0600 | [0.0421, 0.0779] | 57,327 |
| Construction | 0.0600 | [0.0421, 0.0779] | 56,968 |
| Finance, Insurance & Real Estate | 0.0727 | [0.0543, 0.0912] | 45,533 |

Binned scatter and the full specification curve are in extra_tests.json.
