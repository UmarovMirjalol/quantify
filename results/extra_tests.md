# Extra diagnostics for the main valuation association

Model: ln(public float)_{t+1} ~ TDI_t (per 10 points) + ln(assets)_t + SIC2 x year FE, SEs clustered by company. Predictive association, not a causal effect.

Re-estimated coefficient: 0.0532 (SE 0.0098), +5.5% per 10 index points; N = 57,696, firms = 8,508.

## Placebo (index shuffled within SIC2 x year)

1000 draws, seed 20240101. Placebo mean 0.0000, SD 0.0046, 5-95% [-0.0077, 0.0076], largest |placebo| 0.0166. Permutation p = 0.0010 (minimum possible 0.0010).

## Year by year (SIC2 FE, HC1 SEs)

| year | coef | 95% CI | % per 10 pts | N |
|---|---|---|---|---|
| 2013 | 0.0572 | [0.0264, 0.0879] | +5.9% | 4,861 |
| 2014 | 0.0709 | [0.0416, 0.1002] | +7.3% | 5,190 |
| 2015 | 0.0438 | [0.0110, 0.0766] | +4.5% | 4,990 |
| 2016 | 0.0592 | [0.0233, 0.0951] | +6.1% | 4,840 |
| 2017 | 0.0889 | [0.0541, 0.1236] | +9.3% | 4,772 |
| 2018 | 0.0895 | [0.0538, 0.1251] | +9.4% | 4,671 |
| 2019 | 0.0952 | [0.0574, 0.1330] | +10.0% | 4,687 |
| 2020 | 0.0747 | [0.0369, 0.1125] | +7.8% | 5,005 |
| 2021 | 0.0202 | [-0.0146, 0.0551] | +2.0% | 5,071 |
| 2022 | 0.0124 | [-0.0237, 0.0485] | +1.3% | 4,772 |
| 2023 | 0.0312 | [-0.0037, 0.0661] | +3.2% | 4,541 |
| 2024 | 0.0206 | [-0.0148, 0.0560] | +2.1% | 4,296 |

## Leave one industry out

| dropped | coef | 95% CI | N |
|---|---|---|---|
| Manufacturing | 0.0314 | [0.0058, 0.0569] | 34,288 |
| Retail Trade | 0.0487 | [0.0286, 0.0689] | 54,866 |
| Transportation, Communications & Utilities | 0.0522 | [0.0327, 0.0717] | 53,817 |
| Mining | 0.0529 | [0.0336, 0.0722] | 54,521 |
| Construction | 0.0533 | [0.0340, 0.0726] | 56,995 |
| Agriculture, Forestry & Fishing | 0.0534 | [0.0341, 0.0727] | 57,354 |
| Services | 0.0546 | [0.0293, 0.0799] | 47,938 |
| Wholesale Trade | 0.0554 | [0.0359, 0.0749] | 56,234 |
| Finance, Insurance & Real Estate | 0.0682 | [0.0486, 0.0878] | 45,560 |

Binned scatter and the full specification curve are in extra_tests.json.
