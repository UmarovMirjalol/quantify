# Technology Disruption Index: Research Memo

*Independent quantitative research project. Predictive associations only — not causal estimates. All numbers are produced by the public pipeline.*

## 1. Question

Do equity markets assign higher valuations to firms with greater measured exposure to technological disruption, *before* that exposure shows up as faster revenue growth or higher CAPEX? Operationally: does a company-year Technology Disruption Index (TDI) predict next-year approximate Tobin’s Q, market-to-book, and public float, after controlling for firm size and industry×year conditions?

## 2. Measurement

Universe: **13,825** SEC registrants (tickers + historical XBRL filers + high-patent foreign SEC issuers). Index years **2013–2024**. Patent component: **3.0M** US grants (2000–2024) linked to **4,399** companies via Ma (2025) PatentsView–Compustat links, with volume, momentum, forward-citation quality, and CPC tech-focus. Startup component: accelerator cohorts (~19,820 startups) mapped to industries through documented SIC rules plus exact legal-name matches. TDI is the average of available components on a 0–100 scale. Missing patent links are never coded as zero.

Approximate Tobin’s Q uses SEC EntityPublicFloat as market equity (SEC publishes no prices): Q = (public_float + debt − cash) / assets, winsorized in regressions.

## 3. Design

Main specification (predictive): ln Q_{i,t+1} = β · (TDI_{i,t}/10) + γ ln(assets)_{i,t} + δ_{SIC2×year} + ε_{i,t}, with standard errors clustered by firm. Pre-specified robustness: year FE, SIC2 + year FE, firm + year FE, alternative weights, horizons t+2/t+3, placebo shuffles within industry-year, leave-one-industry-out, dose–response by decile, matched peers, and nested horse races against R&D intensity.

## 4. Main result

With industry×year FE, a 10-point higher TDI is associated with **+4.2%** higher next-year Tobin’s Q (coef 0.0409***, N = 54051, 8277 firms). Public float: +6.3%; market-to-book: +4.9%.

### The result that matters for interpretation

With **firm + year FE**, the association is **-1.6%** (p = 0.10). It is not distinguishable from zero. Between-firm share of TDI variance is about **94%**. The index mostly ranks *which firms* look disrupted, not year-to-year moves inside the same firm. Markets appear to price the cross-section of exposure; they do not appear to reprice firms as the score ticks up.

## 5. Does TDI add anything beyond R&D?

Nested horse race on the same firm-years (SIC2×year FE, size control, winsorized R&D/assets, coefficient on R&D per +10 percentage points):

| Spec | Regressor | Coef | Approx % | N |
|---|---|---|---|---|
| `rd_only` | rd_assets_10pp | 0.0354 | +3.6% | 22,932 |
| `tdi_only_rd_sample` | technology_disruption_index | 0.0499 | +5.1% | 22,932 |
| `tdi_and_rd` | technology_disruption_index | 0.0411 | +4.2% | 22,932 |
| `tdi_and_rd` | rd_assets_10pp | 0.0348 | +3.5% | 22,932 |
| `quality_and_rd` | quality_score | 0.0818 | +8.5% | 18,403 |
| `quality_and_rd` | rd_assets_10pp | 0.0343 | +3.5% | 18,403 |

If TDI survives next to R&D intensity, it is not just a relabeling of research spending. If it collapses, the honest reading is that patents/startups largely proxy the same innovative intensity markets already see in R&D.

## 6. Other diagnostics (pre-specified)

- Matched peers (top vs bottom TDI tercile within industry-year, nearest neighbor on ln assets): **+31.4%** Q gap (12,487 pairs).
- First entry into the top TDI quintile → next-year Δln Q: **+2.2%** (7,436 events).
- Firm-FE AR(1) of TDI: **0.54** (persistent ranks).
- Placebo: TDI shuffled within industry-year; the real coefficient is an extreme outlier in 1,000 draws (see `results/extra_tests.json`).

## 7. Limits (read these)

1. **Not causal.** No instrument, no shock design. Firm FE ≈ 0 is the clearest warning against treating β as an effect of “raising your score.”
2. **Q is approximate.** Public float ≠ full enterprise value; no CRSP prices.
3. **Patent coverage is selected.** Linkage favors Compustat-matched assignees; unlinked firms are missing, not zero.
4. **Startup exposure is mostly industry-level.** Firm-name matches help a little; they do not create a dense firm-specific startup graph.
5. **No p-hacking claim.** Specs and slices were pre-listed in code; every slice is reported, including weak ones.

## 8. What I would do with a Compustat/CRSP seat

Replace public float with CRSP market equity; rebuild true Tobin’s Q; horse-race TDI against KPSS-style citation stocks and Kogan et al. patent values; and look for a plausibly exogenous shifter of industry startup intensity (e.g. accelerator openings) for an event study. Until then, the claim stays predictive and cross-sectional.

## Reproduce

```
python run_pipeline.py --offline
```

Live site: https://quantify-three-zeta.vercel.app · Code: https://github.com/UmarovMirjalol/quantify · Cite Ma (2025) for the patent–firm link; cite this memo for the index construction and predictive tests only.
