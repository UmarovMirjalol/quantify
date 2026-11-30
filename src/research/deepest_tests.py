"""
Stage 10d: deepest pre-specified diagnostics (predictive only).

  1. Dose–response: SIC2×year FE coefficients by within-year TDI decile (vs bottom).
  2. Horse race: patent vs startup; quality / focus / breadth / startup; + R&D intensity.
  3. Long difference: Δ_h TDI → Δ_h ln Q (h = LONG_DIFF_YEARS), year FE and firm FE.
  4. Jump events: first entry into the top within-year TDI quintile → subsequent Δln Q.
  5. Matched peers: high vs low TDI within SIC2×year, nearest neighbor on ln(assets).
  6. Persistence: AR(1) of the index (firm FE).
  7. Variance shares: between- vs within-firm share of TDI variance.

Nothing here is selected on its p-value; every pre-specified slice is reported.
"""
import json

import numpy as np
import pandas as pd

import config
from src.common import get_logger
from src.research.extra_tests import cluster_se, fwl, pct
from src.research.run_regressions import prepare

log = get_logger("deepest_tests")


def _sic2xyear_codes(d: pd.DataFrame) -> np.ndarray:
    return pd.factorize(pd.MultiIndex.from_frame(d[["sic2", "year"]]))[0]


def _ols_one(y, x, z, codes, clusters) -> dict:
    coef, xr, yr = fwl(y, x, z, codes)
    e = yr - coef * xr
    se = cluster_se(xr, e, clusters, int(codes.max()) + 1)
    return {"coef": float(coef), "se": float(se),
            "ci_low": float(coef - 1.96 * se), "ci_high": float(coef + 1.96 * se),
            "pct": pct(coef)}


def dose_response(sample: pd.DataFrame) -> dict:
    d = sample.dropna(subset=["ln_q_lead1", "technology_disruption_index", "ln_assets",
                              "sic2"]).copy()
    d["decile"] = d.groupby("year")["technology_disruption_index"].transform(
        lambda s: pd.qcut(s.rank(method="first"), 10, labels=False) + 1)
    base = d[d["decile"] == 1]
    rows = []
    for k in range(2, 11):
        sub = pd.concat([base, d[d["decile"] == k]], ignore_index=True)
        sub = sub.replace([np.inf, -np.inf], np.nan).dropna(
            subset=["ln_q_lead1", "ln_assets", "sic2"])
        if len(sub) < 200 or sub["company_id"].nunique() < 40:
            rows.append({"decile": k, "note": "insufficient sample", "n_obs": int(len(sub))})
            continue
        # indicator for being in decile k (vs bottom), residualised on size + SIC2×year
        y = sub["ln_q_lead1"].to_numpy(float)
        x = (sub["decile"] == k).to_numpy(float)
        z = sub["ln_assets"].to_numpy(float)
        codes = _sic2xyear_codes(sub)
        cl = pd.factorize(sub["company_id"])[0]
        est = _ols_one(y, x, z, codes, cl)
        rows.append({"decile": k, **est, "n_obs": int(len(sub)),
                     "n_firms": int(sub["company_id"].nunique()),
                     "tdi_mean": float(d.loc[d["decile"] == k, "technology_disruption_index"].mean())})
    means = [{"decile": int(k),
              "tdi_mean": float(g["technology_disruption_index"].mean()),
              "ln_q_mean": float(g["ln_q_lead1"].mean()),
              "n": int(len(g))}
             for k, g in d.groupby("decile")]
    return {"vs_bottom": rows, "means": means}


def _scale_x(name: str, xv: np.ndarray) -> np.ndarray:
    if name == "technology_disruption_index" or name.endswith("_score"):
        return xv / config.INDEX_SCALE_FOR_REGRESSION
    # rd_assets_10pp already scaled; log counts stay as-is
    return xv


def _pct_label(name: str, coef: float):
    if name in {"rd_assets", "rd_assets_w", "rd_assets_10pp"}:
        return pct(coef)  # still an approx % effect on Q for a +1 unit move
    if name.startswith("log_"):
        return None
    return pct(coef)


def horse_race(sample: pd.DataFrame) -> list:
    """Multiple regressors residualised on ln(assets) + SIC2×year; report each coef.

    Nested R&D comparisons use the same firm-years (listwise deletion on the union
    of columns) so TDI-alone, R&D-alone, and both are comparable.
    """
    specs = [
        ("patent_vs_startup", ["patent_score", "startup_score"]),
        ("quality_focus_startup", ["quality_score", "tech_focus_score", "startup_score"]),
        ("quality_focus_breadth_startup",
         ["quality_score", "tech_focus_score", "tech_breadth_score", "startup_score"]),
        # Nested vs R&D (winsorized, per 10pp): same sample for all three
        ("rd_only", ["rd_assets_10pp"]),
        ("tdi_only_rd_sample", ["technology_disruption_index"]),
        ("tdi_and_rd", ["technology_disruption_index", "rd_assets_10pp"]),
        ("quality_and_rd", ["quality_score", "rd_assets_10pp"]),
        ("log_cites_and_rd", ["log_citation_count", "rd_assets_10pp"]),
    ]
    # Force nested R&D specs onto one common sample
    rd_cols = ["ln_q_lead1", "ln_assets", "sic2", "company_id", "year",
               "technology_disruption_index", "rd_assets_10pp", "quality_score",
               "log_citation_count"]
    rd_sample = sample[rd_cols].replace([np.inf, -np.inf], np.nan).dropna(
        subset=["ln_q_lead1", "ln_assets", "sic2", "technology_disruption_index",
                "rd_assets_10pp"])
    nested = {"rd_only", "tdi_only_rd_sample", "tdi_and_rd"}

    out = []
    for name, regs in specs:
        if name in nested:
            d = rd_sample.copy()
        elif name == "quality_and_rd":
            d = rd_sample.dropna(subset=["quality_score"]).copy()
        elif name == "log_cites_and_rd":
            d = rd_sample.dropna(subset=["log_citation_count"]).copy()
        else:
            cols = ["ln_q_lead1", "ln_assets", "sic2", "company_id", "year"] + regs
            d = sample[cols].replace([np.inf, -np.inf], np.nan).dropna()
        if len(d) < 200 or d["company_id"].nunique() < 40:
            out.append({"spec": name, "note": "insufficient sample", "n_obs": int(len(d))})
            continue
        codes = _sic2xyear_codes(d)
        y = d["ln_q_lead1"].to_numpy(float)
        z = d["ln_assets"].to_numpy(float)
        from src.research.extra_tests import demean
        yd = demean(y, codes)
        zd = demean(z, codes)
        zz = zd @ zd
        yr = yd - (yd @ zd / zz) * zd
        Xr = []
        for r in regs:
            xv = _scale_x(r, d[r].to_numpy(float))
            xd = demean(xv, codes)
            Xr.append(xd - (xd @ zd / zz) * zd)
        X = np.column_stack(Xr)
        try:
            beta = np.linalg.lstsq(X, yr, rcond=None)[0]
        except np.linalg.LinAlgError:
            out.append({"spec": name, "note": "singular", "n_obs": int(len(d))})
            continue
        e = yr - X @ beta
        cl = pd.factorize(d["company_id"])[0]
        n_groups = int(codes.max()) + 1
        coefs = []
        for j, r in enumerate(regs):
            xr = X[:, j]
            se = cluster_se(xr, e, cl, n_groups)
            coef = float(beta[j])
            coefs.append({
                "regressor": r, "coef": coef, "se": float(se),
                "ci_low": float(coef - 1.96 * se), "ci_high": float(coef + 1.96 * se),
                "pct": _pct_label(r, coef),
            })
        out.append({"spec": name, "coefs": coefs, "n_obs": int(len(d)),
                    "n_firms": int(d["company_id"].nunique())})
    return out


def long_difference(sample: pd.DataFrame) -> list:
    h = config.LONG_DIFF_YEARS
    d = sample.sort_values(["company_id", "year"]).copy()
    g = d.groupby("company_id")
    d["d_tdi_long"] = d["technology_disruption_index"] - g["technology_disruption_index"].shift(h)
    d["d_ln_q_long"] = d["ln_q"] - g["ln_q"].shift(h)
    d["ln_assets_lag"] = g["ln_assets"].shift(h)
    rows = []
    for fe, label in [(["year"], "year"), (["company_id", "year"], "firm_year")]:
        sub = d[["d_ln_q_long", "d_tdi_long", "ln_assets_lag", "company_id", "year", "sic2"]].replace(
            [np.inf, -np.inf], np.nan).dropna()
        if len(sub) < 200:
            rows.append({"spec": f"long_diff_{h}y_{label}", "note": "insufficient",
                         "n_obs": int(len(sub))})
            continue
        if fe == ["year"]:
            codes = pd.factorize(sub["year"])[0]
        else:
            codes = pd.factorize(pd.MultiIndex.from_frame(sub[["company_id", "year"]]))[0]
            # firm+year on long-diff is over-saturated; use firm FE only (absorb company)
            codes = pd.factorize(sub["company_id"])[0]
        y = sub["d_ln_q_long"].to_numpy(float)
        x = sub["d_tdi_long"].to_numpy(float) / config.INDEX_SCALE_FOR_REGRESSION
        z = sub["ln_assets_lag"].to_numpy(float)
        cl = pd.factorize(sub["company_id"])[0]
        est = _ols_one(y, x, z, codes, cl)
        rows.append({"spec": f"long_diff_{h}y_{label}", **est,
                     "n_obs": int(len(sub)), "n_firms": int(sub["company_id"].nunique()),
                     "horizon": h})
    return rows


def jump_events(sample: pd.DataFrame) -> dict:
    """First year a firm enters the top within-year TDI quintile → next-year Δln Q."""
    d = sample.dropna(subset=["technology_disruption_index", "ln_q", "d_ln_q", "sic2",
                              "ln_assets"]).copy()
    d["qtile"] = d.groupby("year")["technology_disruption_index"].transform(
        lambda s: pd.qcut(s.rank(method="first"), 5, labels=False) + 1)
    top = config.JUMP_QUINTILE
    d = d.sort_values(["company_id", "year"])
    g = d.groupby("company_id")
    d["in_top"] = d["qtile"] == top
    d["was_top"] = g["in_top"].shift(1).fillna(False)
    d["enter_top"] = d["in_top"] & ~d["was_top"]
    # outcome: change in ln Q from t to t+1 (already d_ln_q at t+1 = ln_q_{t+1}-ln_q_t;
    # use lead of d_ln_q)
    d["d_ln_q_fwd"] = g["d_ln_q"].shift(-1)
    event = d[d["enter_top"]].dropna(subset=["d_ln_q_fwd", "ln_assets"])
    # controls: non-entrants in same years with same size/industry FE
    ctrl = d[~d["enter_top"]].dropna(subset=["d_ln_q_fwd", "ln_assets"])
    both = pd.concat([
        event.assign(treat=1.0),
        ctrl.assign(treat=0.0),
    ], ignore_index=True)
    both = both.replace([np.inf, -np.inf], np.nan).dropna(
        subset=["d_ln_q_fwd", "treat", "ln_assets", "sic2"])
    if len(event) < 50 or both["company_id"].nunique() < 40:
        return {"n_events": int(len(event)), "note": "insufficient sample"}
    codes = _sic2xyear_codes(both)
    y = both["d_ln_q_fwd"].to_numpy(float)
    x = both["treat"].to_numpy(float)
    z = both["ln_assets"].to_numpy(float)
    cl = pd.factorize(both["company_id"])[0]
    est = _ols_one(y, x, z, codes, cl)
    return {"n_events": int(len(event)), "n_control": int(len(ctrl)),
            "mean_d_ln_q_event": float(event["d_ln_q_fwd"].mean()),
            "mean_d_ln_q_control": float(ctrl["d_ln_q_fwd"].mean()),
            **est, "n_obs": int(len(both)), "n_firms": int(both["company_id"].nunique())}


def matched_peers(sample: pd.DataFrame) -> dict:
    """Within SIC2×year: top vs bottom TDI tercile, nearest neighbor on ln(assets)."""
    d = sample.dropna(subset=["ln_q_lead1", "technology_disruption_index", "ln_assets",
                              "sic2"]).copy()
    d["tercile"] = d.groupby("year")["technology_disruption_index"].transform(
        lambda s: pd.qcut(s.rank(method="first"), 3, labels=False) + 1)
    hi = d[d["tercile"] == 3]
    lo = d[d["tercile"] == 1]
    cal = config.MATCH_CALIPER_LN_ASSETS
    pairs = []
    # index low firms by (sic2, year)
    lo_groups = {k: g for k, g in lo.groupby(["sic2", "year"])}
    for rec in hi.itertuples(index=False):
        key = (rec.sic2, rec.year)
        pool = lo_groups.get(key)
        if pool is None or pool.empty:
            continue
        dist = (pool["ln_assets"] - rec.ln_assets).abs()
        j = dist.idxmin()
        if dist.loc[j] > cal:
            continue
        pairs.append({
            "hi_ln_q": float(rec.ln_q_lead1),
            "lo_ln_q": float(pool.loc[j, "ln_q_lead1"]),
            "gap_ln_assets": float(dist.loc[j]),
            "company_id": rec.company_id,
            "year": int(rec.year),
        })
    if len(pairs) < 100:
        return {"n_pairs": len(pairs), "note": "insufficient matches"}
    pdf = pd.DataFrame(pairs)
    diff = pdf["hi_ln_q"] - pdf["lo_ln_q"]
    mean = float(diff.mean())
    cl = pd.factorize(pdf["company_id"])[0]
    e = diff.to_numpy() - mean
    score = np.bincount(cl, weights=e)
    g = max(len(score), 1)
    n = len(diff)
    # cluster-robust SE of the mean: sqrt( (G/(G-1)) * Σ_g s_g² ) / n
    se = float(np.sqrt((g / max(g - 1, 1)) * (score @ score)) / n)
    return {
        "n_pairs": int(len(pdf)),
        "mean_gap_ln_q": mean,
        "pct": pct(mean),
        "se": se,
        "ci_low": float(mean - 1.96 * se),
        "ci_high": float(mean + 1.96 * se),
        "mean_caliper": float(pdf["gap_ln_assets"].mean()),
        "caliper": cal,
    }


def persistence(sample: pd.DataFrame) -> dict:
    d = sample.dropna(subset=["technology_disruption_index"]).copy()
    d = d.sort_values(["company_id", "year"])
    d["tdi_lag"] = d.groupby("company_id")["technology_disruption_index"].shift(1)
    sub = d[["technology_disruption_index", "tdi_lag", "company_id", "year"]].dropna()
    if len(sub) < 200:
        return {"note": "insufficient"}
    codes = pd.factorize(sub["company_id"])[0]
    y = sub["technology_disruption_index"].to_numpy(float)
    x = sub["tdi_lag"].to_numpy(float)
    # residualise on firm FE only (no size control for AR)
    from src.research.extra_tests import demean
    yr, xr = demean(y, codes), demean(x, codes)
    coef = float((xr @ yr) / (xr @ xr))
    e = yr - coef * xr
    year_codes = pd.factorize(sub["year"])[0]
    # SE clustered by firm; n_groups for DoF uses year FE count ≈ 0 absorbed extras
    se = cluster_se(xr, e, codes, int(year_codes.max()) + 1)
    return {"ar1_coef": coef, "se": float(se),
            "ci_low": float(coef - 1.96 * se), "ci_high": float(coef + 1.96 * se),
            "n_obs": int(len(sub)), "n_firms": int(sub["company_id"].nunique())}


def variance_shares(sample: pd.DataFrame) -> dict:
    d = sample.dropna(subset=["technology_disruption_index"]).copy()
    overall = float(d["technology_disruption_index"].var())
    firm_means = d.groupby("company_id")["technology_disruption_index"].transform("mean")
    between = float(firm_means.var())
    within = float((d["technology_disruption_index"] - firm_means).var())
    return {
        "var_total": overall,
        "var_between_firm": between,
        "var_within_firm": within,
        "share_between": float(between / overall) if overall else None,
        "share_within": float(within / overall) if overall else None,
        "n_obs": int(len(d)),
        "n_firms": int(d["company_id"].nunique()),
    }


def write_md(out: dict) -> None:
    lines = [
        "# Deepest diagnostics",
        "",
        "Pre-specified dose–response, horse races, long differences, jump events, "
        "matched peers, persistence, and variance shares. Predictive associations only.",
        "",
        "## Dose–response (decile vs bottom, SIC2×year FE)",
        "",
        "| Decile | coef | 95% CI | % | N | mean TDI |",
        "|---|---|---|---|---|---|",
    ]
    for r in out["dose_response"]["vs_bottom"]:
        if "coef" not in r:
            lines.append(f"| {r['decile']} | — | — | — | {r.get('n_obs', 0):,} | — |")
            continue
        lines.append(
            f"| {r['decile']} | {r['coef']:.4f} | [{r['ci_low']:.4f}, {r['ci_high']:.4f}] "
            f"| {r['pct']:+.1f}% | {r['n_obs']:,} | {r.get('tdi_mean', float('nan')):.1f} |")
    lines += ["", "## Horse races", ""]
    lines += [
        "Nested R&D specs (`rd_only`, `tdi_only_rd_sample`, `tdi_and_rd`) share one sample. "
        "`rd_assets_10pp` is winsorized R&D/assets × 10 (per +10 percentage points).",
        "",
    ]
    for spec in out["horse_race"]:
        if "coefs" not in spec:
            lines.append(f"- `{spec['spec']}`: {spec.get('note', 'n/a')} (N={spec.get('n_obs', 0):,})")
            continue
        lines.append(f"### `{spec['spec']}` (N={spec['n_obs']:,})")
        for c in spec["coefs"]:
            p = f"{c['pct']:+.1f}%" if c.get("pct") is not None else "—"
            lines.append(f"- {c['regressor']}: {c['coef']:.4f} [{c['ci_low']:.4f}, {c['ci_high']:.4f}] ({p})")
        lines.append("")
    lines += ["## Long difference", ""]
    for r in out["long_difference"]:
        if "coef" not in r:
            lines.append(f"- `{r['spec']}`: {r.get('note')}")
            continue
        lines.append(f"- `{r['spec']}`: {r['coef']:.4f} ({r['pct']:+.1f}%), N={r['n_obs']:,}")
    lines += ["", "## Jump into top quintile", ""]
    j = out["jump"]
    if "coef" in j:
        lines.append(
            f"- Events: {j['n_events']:,}; coef {j['coef']:.4f} ({j['pct']:+.1f}%), "
            f"N={j['n_obs']:,}")
    else:
        lines.append(f"- {j.get('note', 'n/a')} (events={j.get('n_events', 0)})")
    lines += ["", "## Matched peers (top vs bottom tercile)", ""]
    m = out["matched"]
    if "mean_gap_ln_q" in m:
        lines.append(
            f"- {m['n_pairs']:,} pairs; gap {m['mean_gap_ln_q']:.4f} ({m['pct']:+.1f}%), "
            f"caliper |Δln assets| ≤ {m['caliper']}")
    else:
        lines.append(f"- {m.get('note', 'n/a')}")
    lines += ["", "## Persistence & variance", ""]
    p = out["persistence"]
    if "ar1_coef" in p:
        lines.append(f"- AR(1) of TDI (firm FE): {p['ar1_coef']:.3f} "
                     f"[{p['ci_low']:.3f}, {p['ci_high']:.3f}]")
    v = out["variance"]
    if v.get("share_between") is not None:
        lines.append(f"- Between-firm share of TDI variance: {100 * v['share_between']:.1f}%; "
                     f"within: {100 * v['share_within']:.1f}%")
    lines.append("")
    config.DEEPEST_TESTS_MD.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    sample = prepare(pd.read_csv(config.FINAL_PANEL, low_memory=False))
    if "rd_assets_10pp" not in sample.columns:
        if "rd_assets_w" not in sample.columns:
            sample["rd_assets"] = sample["rd"] / sample["assets"].where(sample["assets"] > 0)
            sample["rd_assets_w"] = sample.groupby("year")["rd_assets"].transform(
                lambda s: s.clip(s.quantile(0.01), s.quantile(0.99)))
        sample["rd_assets_10pp"] = sample["rd_assets_w"] * 10.0
    for col in ("tech_breadth_score", "quality_score", "tech_focus_score",
                "patent_score", "startup_score", "log_citation_count"):
        if col not in sample.columns:
            sample[col] = np.nan
    out = {
        "dose_response": dose_response(sample),
        "horse_race": horse_race(sample),
        "long_difference": long_difference(sample),
        "jump": jump_events(sample),
        "matched": matched_peers(sample),
        "persistence": persistence(sample),
        "variance": variance_shares(sample),
    }
    config.DEEPEST_TESTS_JSON.parent.mkdir(parents=True, exist_ok=True)
    config.DEEPEST_TESTS_JSON.write_text(json.dumps(out, indent=1), encoding="utf-8")
    write_md(out)
    m = out["matched"]
    log.info("Deepest: dose deciles=%d | matched pairs=%s | long-diff rows=%d | wrote %s",
             len(out["dose_response"]["vs_bottom"]),
             m.get("n_pairs", m.get("note")),
             len(out["long_difference"]),
             config.DEEPEST_TESTS_JSON)


if __name__ == "__main__":
    main()
