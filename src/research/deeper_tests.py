"""
Stage 10c: deeper descriptive and heterogeneity checks (pre-specified).

  1. Quintile sorts of next-year Tobin's Q / public float by TDI (within year).
  2. Heterogeneity: small vs large firms, both-components vs startup-only,
     manufacturing vs services, early (2013-2017) vs late (2018-2024) years.
  3. Sample expansion report: obs/firms by index year, vs the old 2015-2024 window.
  4. ΔTDI → Δln Q (already in regression_results; summarized here).

All slices report every group; nothing is selected on significance.
"""
import json

import numpy as np
import pandas as pd

import config
from src.common import get_logger
from src.research.extra_tests import estimate, pct
from src.research.run_regressions import prepare

log = get_logger("deeper_tests")
Y, X, Z = "ln_q", "technology_disruption_index", "ln_assets"


def quintiles(sample: pd.DataFrame) -> dict:
    d = sample.dropna(subset=["technology_disruption_index", "tobins_q_w", "public_float",
                              "year"]).copy()
    d["qtile"] = d.groupby("year")["technology_disruption_index"].transform(
        lambda s: pd.qcut(s.rank(method="first"), 5, labels=False) + 1)
    rows = []
    for q, g in d.groupby("qtile"):
        rows.append({
            "quintile": int(q),
            "n": int(len(g)),
            "tdi_mean": float(g["technology_disruption_index"].mean()),
            "q_mean": float(g["tobins_q_w"].mean()),
            "ln_q_mean": float(np.log(g["tobins_q_w"]).mean()),
            "float_geomean_m": float(np.exp(np.log(g["public_float"].where(g["public_float"] > 0)).mean()) / 1e6),
        })
    # high-minus-low
    hi, lo = rows[-1], rows[0]
    return {"bins": rows,
            "high_minus_low_ln_q": hi["ln_q_mean"] - lo["ln_q_mean"],
            "high_minus_low_q_pct": pct(hi["ln_q_mean"] - lo["ln_q_mean"])}


def slice_estimate(d: pd.DataFrame, label: str):
    if len(d) < 100 or d["company_id"].nunique() < 30:
        return {"slice": label, "note": "insufficient sample", "n_obs": int(len(d))}
    r = estimate(d.rename(columns={"ln_q": "ln_pf_lead1"}) if False else d, ["sic2", "year"])[0]
    # estimate() expects Y=ln_pf_lead1 — reuse by temporarily aligning
    return {"slice": label, **r, "pct": pct(r["coef"])}


def heterogeneity(sample: pd.DataFrame) -> list:
    from src.research.extra_tests import fwl, cluster_se

    base = sample.dropna(subset=["ln_q_lead1", "technology_disruption_index", "ln_assets",
                                 "sic2"]).copy()

    def est2(mask, label):
        sub = base.loc[mask, ["ln_q_lead1", "technology_disruption_index", "ln_assets",
                              "company_id", "year", "sic2"]].replace(
            [np.inf, -np.inf], np.nan).dropna()
        if len(sub) < 100 or sub["company_id"].nunique() < 30:
            return {"slice": label, "note": "insufficient sample", "n_obs": int(len(sub))}
        codes = pd.factorize(pd.MultiIndex.from_frame(sub[["sic2", "year"]]))[0]
        y = sub["ln_q_lead1"].to_numpy(float)
        x = sub["technology_disruption_index"].to_numpy(float) / config.INDEX_SCALE_FOR_REGRESSION
        coef, xr, yr = fwl(y, x, sub["ln_assets"].to_numpy(float), codes)
        e = yr - coef * xr
        se = cluster_se(xr, e, pd.factorize(sub["company_id"])[0], codes.max() + 1)
        return {"slice": label, "coef": float(coef), "se": float(se),
                "ci_low": float(coef - 1.96 * se), "ci_high": float(coef + 1.96 * se),
                "n_obs": int(len(sub)), "n_firms": int(sub["company_id"].nunique()),
                "pct": pct(coef)}

    med = base.groupby("year")["assets"].transform("median")
    return [
        est2(base["assets"] <= med, "Small firms (assets ≤ yearly median)"),
        est2(base["assets"] > med, "Large firms (assets > yearly median)"),
        est2(base["components_available"] == 2, "Both patent + startup components"),
        est2(base["components_available"] == 1, "Single component only"),
        est2(base["industry"] == "Manufacturing", "Manufacturing"),
        est2(base["industry"] == "Services", "Services"),
        est2(base["year"] <= 2017, "Early years 2013–2017"),
        est2(base["year"] >= 2018, "Late years 2018–2024"),
        est2(base["patent_score"].notna(), "Has patent score"),
        est2(base["patent_score"].isna() & base["startup_score"].notna(),
             "Startup-only (no patents)"),
    ]


def expansion_report(sample: pd.DataFrame) -> dict:
    d = sample.dropna(subset=["ln_q_lead1", "technology_disruption_index", "ln_assets"])
    by_year = (d.groupby("year").agg(n_obs=("company_id", "size"),
                                     n_firms=("company_id", "nunique"))
               .reset_index())
    old = d[d["year"].between(2015, 2024)]
    return {
        "index_years": [int(y) for y in sorted(d["year"].unique())],
        "n_obs_full": int(len(d)),
        "n_firms_full": int(d["company_id"].nunique()),
        "n_obs_2015_2024": int(len(old)),
        "n_firms_2015_2024": int(old["company_id"].nunique()),
        "added_obs": int(len(d) - len(old)),
        "by_year": [{"year": int(r.year), "n_obs": int(r.n_obs), "n_firms": int(r.n_firms)}
                    for r in by_year.itertuples(index=False)],
    }


def delta_summary(results: pd.DataFrame) -> dict:
    rows = results[(results["model"] == "M1q") &
                   (results["spec"].isin(["delta_tdi_to_delta_q", "delta_tdi_to_delta_q_firm"]))]
    out = []
    for r in rows.itertuples(index=False):
        out.append({"spec": r.spec, "coef": float(r.coef) if pd.notna(r.coef) else None,
                    "p": float(r.p_value) if pd.notna(r.p_value) else None,
                    "n_obs": int(r.n_obs), "n_firms": int(r.n_firms),
                    "pct": pct(r.coef) if pd.notna(r.coef) else None})
    return {"rows": out}


def write_md(out: dict):
    lines = [
        "# Deeper diagnostics",
        "",
        "Pre-specified quintile sorts, heterogeneity slices, and sample-expansion counts "
        "for the Tobin's Q association. Predictive only.",
        "",
        f"## Sample expansion",
        "",
        f"Index years {out['expansion']['index_years'][0]}–{out['expansion']['index_years'][-1]}: "
        f"**{out['expansion']['n_obs_full']:,}** firm-years / "
        f"**{out['expansion']['n_firms_full']:,}** firms with Q. "
        f"Vs 2015–2024 only: {out['expansion']['n_obs_2015_2024']:,} "
        f"(+{out['expansion']['added_obs']:,} from adding 2013–2014).",
        "",
        "## Quintiles of next-year Tobin's Q by TDI",
        "",
        "| Q | N | mean TDI | mean Q |",
        "|---|---|---|---|",
    ]
    for b in out["quintiles"]["bins"]:
        lines.append(f"| {b['quintile']} | {b['n']:,} | {b['tdi_mean']:.1f} | {b['q_mean']:.2f} |")
    lines += [
        "",
        f"High−low (ln Q): {out['quintiles']['high_minus_low_ln_q']:.3f} "
        f"({out['quintiles']['high_minus_low_q_pct']:+.1f}%).",
        "",
        "## Heterogeneity (SIC2 × year FE, clustered SEs)",
        "",
        "| Slice | coef | 95% CI | % | N |",
        "|---|---|---|---|---|",
    ]
    for r in out["heterogeneity"]:
        if "coef" not in r:
            lines.append(f"| {r['slice']} | — | — | — | {r.get('n_obs', 0):,} |")
            continue
        lines.append(f"| {r['slice']} | {r['coef']:.4f} | [{r['ci_low']:.4f}, {r['ci_high']:.4f}] "
                     f"| {r['pct']:+.1f}% | {r['n_obs']:,} |")
    lines += ["", "## ΔTDI → Δln Q", ""]
    for r in out["delta"]["rows"]:
        lines.append(f"- `{r['spec']}`: coef {r['coef']}, p={r['p']}, N={r['n_obs']:,}")
    lines.append("")
    config.DEEPER_TESTS_MD.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    sample = prepare(pd.read_csv(config.FINAL_PANEL))
    results = pd.read_csv(config.REGRESSION_RESULTS)
    out = {
        "expansion": expansion_report(sample),
        "quintiles": quintiles(sample),
        "heterogeneity": heterogeneity(sample),
        "delta": delta_summary(results),
    }
    config.DEEPER_TESTS_JSON.parent.mkdir(parents=True, exist_ok=True)
    config.DEEPER_TESTS_JSON.write_text(json.dumps(out, indent=1), encoding="utf-8")
    write_md(out)
    log.info("Expansion: %d obs (was %d in 2015-24, +%d) | quintile H-L lnQ %.3f | wrote %s",
             out["expansion"]["n_obs_full"], out["expansion"]["n_obs_2015_2024"],
             out["expansion"]["added_obs"], out["quintiles"]["high_minus_low_ln_q"],
             config.DEEPER_TESTS_JSON)


if __name__ == "__main__":
    main()
