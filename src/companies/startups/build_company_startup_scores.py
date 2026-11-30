"""
Stage 4b: company-level startup-ecosystem exposure signal.

  1. Exposure weights w_i,c in {0, 0.5, 1}:
       - SIC -> category rules (config.SIC_TECHNOLOGY_RULES), industry level;
       - weak evidence from the company's own legal name (weight 0.5);
       combined by taking the max per category.
  2. Firm-level name links (documented, not invented): accelerator startups whose
     normalized legal name exactly matches a unique SEC registrant (min length
     FIRM_STARTUP_NAME_MIN_LEN). Each matched cohort year adds FIRM_STARTUP_MATCH_WEIGHT
     to raw activity for that company in years >= cohort year.
  3. Raw activity   a_i,t = sum_c w_i,c * intensity_c,t  +  firm match boost
  4. startup_score_i,t = within-year percentile of a_i,t among firms with a_i,t > 0.
  5. startup_score_within_sic2 = within-(year, SIC2) percentile of the same raw activity
     among peers with a_i,t > 0 (firm ranking inside the industry).

Missing SIC / uninformative SIC / unlinked industry policies are unchanged:
never invent zeros for firms that cannot be scored.
"""
import re

import numpy as np
import pandas as pd

import config
from src.common import get_logger, normalize_company_name, write_csv

log = get_logger("company_startup_scores")
CATS = config.TECHNOLOGY_CATEGORIES


def sic_informative(sic) -> bool:
    return not pd.isna(sic) and int(sic) not in config.UNINFORMATIVE_SIC


def sic_weights(sic) -> dict:
    weights = {}
    if not sic_informative(sic):
        return weights
    sic = int(sic)
    for lo, hi, cats, _ in config.SIC_TECHNOLOGY_RULES:
        if lo <= sic <= hi:
            for cat, w in cats.items():
                weights[cat] = max(weights.get(cat, 0.0), w)
    return weights


def name_weights(name) -> dict:
    text = str(name).lower()
    weights = {}
    for cat, patterns in config.COMPANY_NAME_TECH_PATTERNS.items():
        if any(re.search(p, text) for p in patterns):
            weights[cat] = config.COMPANY_NAME_EVIDENCE_WEIGHT
    return weights


def exposure_table(master: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for rec in master.itertuples(index=False):
        by_sic = sic_weights(rec.sic)
        by_name = name_weights(rec.company_name)
        combined = {c: max(by_sic.get(c, 0.0), by_name.get(c, 0.0)) for c in CATS}
        if by_sic and by_name:
            flag = "sic_linked+name"
        elif by_sic:
            flag = "sic_linked"
        elif by_name:
            flag = "name_only"
        elif sic_informative(rec.sic):
            flag = "industry_unlinked"
        elif not pd.isna(rec.sic):
            flag = "uninformative_sic"
        else:
            flag = "missing_sic"
        row = {"company_id": rec.company_id, "coverage_flag": flag}
        row.update({f"w_{c}": combined[c] for c in CATS})
        rows.append(row)
    exp = pd.DataFrame(rows)
    wcols = [f"w_{c}" for c in CATS]
    exp["technology_exposure"] = exp[wcols].sum(axis=1)
    exp["technology_categories"] = exp[wcols].apply(
        lambda r: "; ".join(f"{c}={r[f'w_{c}']:.1f}" for c in CATS if r[f"w_{c}"] > 0), axis=1)
    exp["startup_confidence"] = exp["coverage_flag"].map({
        "sic_linked+name": "high", "sic_linked": "high", "name_only": "low",
        "industry_unlinked": "medium", "uninformative_sic": "none", "missing_sic": "none"})
    return exp


def firm_startup_matches(master: pd.DataFrame, startups: pd.DataFrame) -> pd.DataFrame:
    """Documented name links startup -> unique company.

    1. Exact normalized-name equality (key length >= FIRM_STARTUP_NAME_MIN_LEN).
    2. Containment: startup key is a whole-token substring of a unique company key
       (or reverse), only when the shorter key has length >= 8 (stricter than exact).
    Short / ambiguous keys are skipped; relationships are never invented beyond the name.
    """
    m = master[["company_id", "company_name"]].copy()
    m["name_key"] = m["company_name"].map(normalize_company_name)
    m = m[m["name_key"].str.len() >= config.FIRM_STARTUP_NAME_MIN_LEN]
    counts = m["name_key"].value_counts()
    m = m[m["name_key"].isin(counts[counts == 1].index)]
    s = startups[["startup_id", "name", "year"]].copy()
    s["name_key"] = s["name"].map(normalize_company_name)
    s = s[s["name_key"].str.len() >= config.FIRM_STARTUP_NAME_MIN_LEN]
    exact = s.merge(m[["company_id", "name_key"]], on="name_key")
    exact["match_method"] = "exact"

    # token containment (stricter length >= 8): startup key equals a company-name token,
    # or the startup key appears as a whole-word substring of a unique company key.
    from collections import defaultdict
    token_to_cids = defaultdict(list)
    for cid, ck in zip(m["company_id"], m["name_key"]):
        for tok in set(ck.split()):
            if len(tok) >= 8:
                token_to_cids[tok].append(cid)
    company_keys = list(zip(m["company_id"].tolist(), m["name_key"].tolist()))
    used = set(exact["startup_id"])
    s2 = s[~s["startup_id"].isin(used) & (s["name_key"].str.len() >= 8)]
    contain_rows = []
    for rec in s2.itertuples(index=False):
        hits = token_to_cids.get(rec.name_key, [])
        method = "token_containment"
        if len(hits) != 1:
            # whole-word substring of the company name key (unique firm only)
            sk = rec.name_key
            sub = [cid for cid, ck in company_keys
                   if sk == ck or f" {sk} " in f" {ck} " or ck.startswith(sk + " ")
                   or ck.endswith(" " + sk)]
            hits = list(dict.fromkeys(sub))
            method = "substring_containment"
        if len(hits) == 1:
            contain_rows.append({"startup_id": rec.startup_id, "name": rec.name, "year": rec.year,
                                 "name_key": rec.name_key, "company_id": hits[0],
                                 "match_method": method})
    contain = pd.DataFrame(contain_rows)
    hit = pd.concat([exact, contain], ignore_index=True) if not contain.empty else exact
    hit = hit.dropna(subset=["year"])
    hit["year"] = hit["year"].astype(int)
    log.info("Firm-startup name matches: %d startups -> %d companies "
             "(exact %d, containment %d; key len >= %d)",
             hit["startup_id"].nunique(), hit["company_id"].nunique(),
             int((hit["match_method"] == "exact").sum()),
             int((hit["match_method"] == "token_containment").sum()),
             config.FIRM_STARTUP_NAME_MIN_LEN)
    return hit[["company_id", "startup_id", "year", "name_key", "match_method"]]


def firm_match_boost(matches: pd.DataFrame, year: int, company_ids) -> pd.Series:
    """Cumulative matched startups with cohort year <= t, scaled by FIRM_STARTUP_MATCH_WEIGHT."""
    boost = pd.Series(0.0, index=company_ids)
    if matches.empty:
        return boost
    past = matches[matches["year"] <= year]
    if past.empty:
        return boost
    n = past.groupby("company_id")["startup_id"].nunique()
    boost.loc[n.index] = config.FIRM_STARTUP_MATCH_WEIGHT * n
    return boost


def score_year(exp: pd.DataFrame, intensity: pd.Series, boost: pd.Series,
               sic2: pd.Series) -> pd.DataFrame:
    wcols = [f"w_{c}" for c in CATS]
    raw = exp[wcols].to_numpy() @ intensity.reindex(CATS).fillna(0).to_numpy()
    out = exp[["company_id", "coverage_flag"]].copy()
    out["firm_match_boost"] = out["company_id"].map(boost).fillna(0.0).to_numpy()
    out["startup_activity_raw"] = raw + out["firm_match_boost"]
    out["sic2"] = out["company_id"].map(sic2)
    positive = out["startup_activity_raw"] > 0
    n_pos = positive.sum()
    out["startup_score"] = np.nan
    out["startup_score_within_sic2"] = np.nan
    if n_pos:
        ranks = out.loc[positive, "startup_activity_raw"].rank(method="average")
        out.loc[positive, "startup_score"] = ranks / n_pos * 100
        def within(g):
            if len(g) < 5:
                return pd.Series(np.nan, index=g.index)
            return g.rank(method="average") / len(g) * 100
        out.loc[positive, "startup_score_within_sic2"] = (
            out.loc[positive].groupby("sic2")["startup_activity_raw"].transform(within))
    linked_no_activity = ~positive & out["coverage_flag"].isin(
        ["sic_linked", "sic_linked+name", "name_only"])
    out.loc[linked_no_activity, "startup_score"] = 0.0
    unlinked = out["coverage_flag"] == "industry_unlinked"
    out.loc[unlinked, "startup_activity_raw"] = 0.0
    out.loc[unlinked, "startup_score"] = 0.0 if config.UNLINKED_INDUSTRY_POLICY == "zero" else np.nan
    missing = out["coverage_flag"].isin(["missing_sic", "uninformative_sic"])
    out.loc[missing, ["startup_activity_raw", "startup_score",
                      "startup_score_within_sic2"]] = np.nan
    # firm name match alone is enough to score a firm that otherwise lacks SIC link
    name_only_hit = (out["firm_match_boost"] > 0) & missing
    if name_only_hit.any():
        out.loc[name_only_hit, "coverage_flag"] = "firm_name_match"
        out.loc[name_only_hit, "startup_activity_raw"] = out.loc[name_only_hit, "firm_match_boost"]
        ranks = out.loc[out["startup_activity_raw"] > 0, "startup_activity_raw"].rank(method="average")
        n = (out["startup_activity_raw"] > 0).sum()
        out.loc[name_only_hit, "startup_score"] = ranks.reindex(out.index) / n * 100
    return out.drop(columns=["sic2"])


def export_sic_map(master: pd.DataFrame) -> None:
    sics = master[["sic", "sic_description"]].dropna(subset=["sic"]).drop_duplicates("sic")
    rows = []
    for rec in sics.itertuples(index=False):
        w = sic_weights(rec.sic)
        rules = [r[3] for r in config.SIC_TECHNOLOGY_RULES if r[0] <= int(rec.sic) <= r[1]]
        rows.append({"sic": int(rec.sic), "sic_description": rec.sic_description,
                     "n_companies": int((master["sic"] == rec.sic).sum()),
                     "categories": "; ".join(f"{c}={v:.1f}" for c, v in w.items()),
                     "rules": " | ".join(rules)})
    write_csv(pd.DataFrame(rows).sort_values("sic"), config.SIC_TECHNOLOGY_MAP_OUT)


def main() -> None:
    master = pd.read_csv(config.COMPANIES_MASTER)
    activity = pd.read_csv(config.STARTUP_CATEGORY_ACTIVITY)
    startups = pd.read_csv(config.STARTUPS_CLEAN, usecols=["startup_id", "name", "year"])
    matches = firm_startup_matches(master, startups)
    write_csv(matches, config.DATA / "startups" / "firm_startup_name_matches.csv")
    exp = exposure_table(master)
    export_sic_map(master)
    sic2 = master.set_index("company_id")["sic2"]

    frames = []
    for year in config.INDEX_YEARS:
        intensity = activity[activity["year"] == year].set_index("technology")["activity_intensity"]
        boost = firm_match_boost(matches, year, exp["company_id"])
        scored = score_year(exp, intensity, boost, sic2)
        scored["year"] = year
        frames.append(scored)
    by_year = pd.concat(frames, ignore_index=True)
    for col in ["startup_score", "startup_score_within_sic2"]:
        by_year[col] = by_year[col].round(config.SCORE_DECIMALS)
    by_year = by_year.merge(master[["company_id", "company_name", "ticker"]], on="company_id")
    by_year = by_year[["company_id", "company_name", "ticker", "year", "startup_activity_raw",
                       "firm_match_boost", "startup_score", "startup_score_within_sic2",
                       "coverage_flag"]]
    write_csv(by_year, config.COMPANY_STARTUP_SCORES_BY_YEAR)

    latest = by_year[by_year["year"] == max(config.INDEX_YEARS)]
    snap = master[["company_id", "company_name", "ticker", "sic", "sic_description"]].merge(
        exp.drop(columns=["coverage_flag"]), on="company_id").merge(
        latest.drop(columns=["company_name", "ticker", "year"]), on="company_id", how="left")
    snap["startup_activity_score"] = (100 * snap["startup_activity_raw"]).round(1)
    snap["startup_confidence"] = snap["coverage_flag"].map({
        "sic_linked+name": "high", "sic_linked": "high", "name_only": "low",
        "firm_name_match": "medium", "industry_unlinked": "medium",
        "uninformative_sic": "none", "missing_sic": "none"})
    cols = ["company_id", "company_name", "ticker", "sic", "sic_description",
            "technology_exposure", "startup_activity_score", "startup_score",
            "startup_score_within_sic2", "firm_match_boost",
            "technology_categories", "coverage_flag", "startup_confidence", "year"] + \
           [f"w_{c}" for c in CATS]
    snap = snap.assign(year=max(config.INDEX_YEARS))[cols].rename(columns={"year": "reference_year"})
    snap["reference_year"] = max(config.INDEX_YEARS)
    write_csv(snap, config.COMPANY_STARTUP_SCORES)

    counts = snap["coverage_flag"].value_counts()
    have = snap["startup_score"].notna().sum()
    n_firm = int((snap["firm_match_boost"] > 0).sum())
    log.info("Companies: %d | startup component available: %d (%.1f%%) | firm name matches: %d",
             len(snap), have, 100 * have / len(snap), n_firm)
    log.info("Coverage flags: %s", counts.to_dict())
    log.info("Company-year rows: %d -> %s", len(by_year), config.COMPANY_STARTUP_SCORES_BY_YEAR.name)


if __name__ == "__main__":
    main()
