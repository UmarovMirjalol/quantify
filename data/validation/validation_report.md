# Validation report

Generated 2026-11-30 20:44. Summary: {'PASS': 39, 'WARN': 8, 'FAIL': 1}

| Dataset | Check | Status | Flagged | Total | Detail |
|---|---|---|---|---|---|
| companies_master | duplicate company_id | PASS | 0 | 13825 |  |
| companies_master | missing CIK | FAIL | 123 | 13825 |  |
| companies_master | missing ticker (listed companies) | PASS | 0 | 7385 |  |
| companies_master | missing ticker (historical XBRL filers, expected) | WARN | 6287 | 6440 | delisted/historical filers often have no current ticker |
| companies_master | missing SIC | WARN | 1056 | 13825 | SEC submissions without SIC (mostly foreign/non-operating filers) |
| companies_master | missing country | WARN | 1099 | 13825 |  |
| startups_clean | duplicate dedupe_key | PASS | 0 | 19820 |  |
| startups_clean | duplicate normalized startup names (distinct websites) | WARN | 797 | 19820 | kept: same name, different domain = different startup |
| startups_clean | impossible cohort years | PASS | 0 | 19820 |  |
| patent_counts | duplicate company-year observations | PASS | 0 | 113974 |  |
| patent_counts | negative patent counts | PASS | 0 | 113974 |  |
| patent_counts | impossible years | PASS | 0 | 113974 |  |
| patent_counts | companies without patent data (treated as missing) | WARN | 9351 | 13825 | BigQuery extraction not yet run for the full universe |
| technology_index | duplicate company-year rows | PASS | 0 | 165900 |  |
| technology_index | years outside INDEX_YEARS | PASS | 0 | 165900 |  |
| technology_index | patent_score outside [0,100] | PASS | 0 | 165900 |  |
| technology_index | startup_score outside [0,100] | PASS | 0 | 165900 |  |
| technology_index | technology_disruption_index outside [0,100] | PASS | 0 | 165900 |  |
| technology_index | infinite values in patent_score | PASS | 0 | 165900 |  |
| technology_index | infinite values in startup_score | PASS | 0 | 165900 |  |
| technology_index | infinite values in technology_disruption_index | PASS | 0 | 165900 |  |
| technology_index | NaN propagation: component present but index NaN | PASS | 0 | 165900 |  |
| technology_index | index present without any component | PASS | 0 | 165900 |  |
| technology_index | components_available inconsistent | PASS | 0 | 165900 |  |
| technology_index | universe companies missing from index | PASS | 0 | 13825 |  |
| technology_index | company-years without any component | WARN | 12903 | 165900 | kept in file with NaN index |
| financials | duplicate company-year rows | PASS | 0 | 96904 |  |
| financials | impossible years | PASS | 0 | 96904 |  |
| financials | infinite values in revenue | PASS | 0 | 96904 |  |
| financials | infinite values in assets | PASS | 0 | 96904 |  |
| financials | negative assets | PASS | 0 | 96904 |  |
| financials | infinite values in rd | PASS | 0 | 96904 |  |
| financials | negative rd | PASS | 0 | 96904 |  |
| financials | infinite values in capex | PASS | 0 | 96904 |  |
| financials | negative capex | PASS | 0 | 96904 |  |
| financials | infinite values in cash | PASS | 0 | 96904 |  |
| financials | negative cash | PASS | 0 | 96904 |  |
| financials | infinite values in debt | PASS | 0 | 96904 |  |
| financials | negative debt | PASS | 0 | 96904 |  |
| financials | infinite values in public_float | PASS | 0 | 96904 |  |
| financials | negative public_float | PASS | 0 | 96904 |  |
| financials | zero assets (division by zero risk in ratios) | WARN | 751 | 96904 | ratios use assets > 0 only |
| financials | market_cap unavailable | WARN | 96904 | 96904 | no reliable SEC price source; public_float used instead |
| final_panel | duplicate company-year rows | PASS | 0 | 179725 |  |
| final_panel | universe companies missing from panel | PASS | 0 | 13825 |  |
| final_panel | infinite values in technology_disruption_index | PASS | 0 | 179725 |  |
| final_panel | infinite values in revenue | PASS | 0 | 179725 |  |
| final_panel | infinite values in assets | PASS | 0 | 179725 |  |