# Extra diagnostics for the main valuation association

Model: ln(public float)_{t+1} ~ TDI_t (per 10 points) + ln(assets)_t + SIC2 x year FE, SEs clustered by company. Predictive association, not a causal effect.

Re-estimated coefficient: 0.0563 (SE 0.0092), +5.8% per 10 index points; N = 57,669, firms = 8,496.

## Placebo (index shuffled within SIC2 x year)

1000 draws, seed 20240101. Placebo mean 0.0000, SD 0.0045, 5-95% [-0.0072, 0.0071], largest |placebo| 0.0151. Permutation p = 0.0010 (minimum possible 0.0010).

## Year by year (SIC2 FE, HC1 SEs)

| year | coef | 95% CI | % per 10 pts | N |
|---|---|---|---|---|
| 2013 | 0.0437 | [0.0150, 0.0725] | +4.5% | 4,850 |
| 2014 | 0.0661 | [0.0379, 0.0943] | +6.8% | 5,186 |
| 2015 | 0.0361 | [0.0051, 0.0671] | +3.7% | 4,987 |
| 2016 | 0.0555 | [0.0210, 0.0900] | +5.7% | 4,839 |
| 2017 | 0.0860 | [0.0529, 0.1192] | +9.0% | 4,771 |
| 2018 | 0.0795 | [0.0454, 0.1135] | +8.3% | 4,671 |
| 2019 | 0.1025 | [0.0676, 0.1375] | +10.8% | 4,687 |
| 2020 | 0.0951 | [0.0605, 0.1296] | +10.0% | 5,005 |
| 2021 | 0.0329 | [-0.0006, 0.0664] | +3.3% | 5,070 |
| 2022 | 0.0232 | [-0.0121, 0.0585] | +2.3% | 4,770 |
| 2023 | 0.0436 | [0.0115, 0.0757] | +4.5% | 4,539 |
| 2024 | 0.0276 | [-0.0057, 0.0608] | +2.8% | 4,294 |

## Leave one industry out

| dropped | coef | 95% CI | N |
|---|---|---|---|
| Manufacturing | 0.0425 | [0.0189, 0.0661] | 34,268 |
| Services | 0.0494 | [0.0257, 0.0732] | 47,931 |
| Retail Trade | 0.0541 | [0.0356, 0.0726] | 54,839 |
| Transportation, Communications & Utilities | 0.0551 | [0.0369, 0.0734] | 53,790 |
| Mining | 0.0562 | [0.0381, 0.0742] | 54,494 |
| Construction | 0.0564 | [0.0384, 0.0744] | 56,968 |
| Agriculture, Forestry & Fishing | 0.0564 | [0.0385, 0.0744] | 57,327 |
| Wholesale Trade | 0.0584 | [0.0402, 0.0765] | 56,207 |
| Finance, Insurance & Real Estate | 0.0688 | [0.0503, 0.0872] | 45,533 |

Binned scatter and the full specification curve are in extra_tests.json.
