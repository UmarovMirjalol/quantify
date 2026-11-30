"""
Stage 5a (public, no credentials): company-year patent grants from the open
PatentsView-to-public-firm linkage of Ma (2025), mapped to SEC CIK.

Sources (downloaded once into data/raw/patents/ma_patentsview/, never overwritten):
  * patent_level.csv - Song Ma, "patent-firm-link-share" (GitHub, Git LFS, ~1 GB):
    every US utility patent granted 1976-2025 from PatentsView (release 2026-04-10)
    with its Compustat gvkey when the assignee was matched to a public firm
    (historical names, subsidiaries, fuzzy cascade, manual rescues, KPSS overlay).
    Cite: Ma, S. "Technological Obsolescence." Review of Financial Studies (2025).
  * gvkey_ciks.rda - gvkey <-> CIK links from the `farr` R package (Ian Gow).

Counting: patents by GRANT year (consistent with the BigQuery route). A gvkey linked
to more than one CIK in our universe is assigned year by year to the CIK whose filing
date range covers the grant year (skipped when none or several do); patents of several
gvkeys linked to the same CIK are summed. Forward citations (num_cite_forward from Ma)
are summed the same way for the quality component. Companies without a link are absent
(missing downstream), never zero.

Output: config.PATENTS_PATENTSVIEW_COUNTS
  (company_id, year, patent_count, citation_count).
"""
import argparse
import subprocess

import numpy as np
import pandas as pd

import config
from src.common import get_logger, write_csv

log = get_logger("extract_patents_patentsview")
RAW = config.RAW_PATENTS / "ma_patentsview"
PATENTS_URL = ("https://media.githubusercontent.com/media/songma/patent-firm-link-share/"
               "main/patent_level.csv")
CROSSWALK_URL = "https://raw.githubusercontent.com/iangow/farr/main/data/gvkey_ciks.rda"


def download(url: str, path, offline: bool) -> bool:
    if path.exists() and path.stat().st_size > 0:
        return True
    if offline:
        log.warning("SKIPPED (offline): %s not cached", path.name)
        return False
    RAW.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".part")
    log.info("Downloading %s ...", url)
    subprocess.run(["curl", "-L", "-s", "-f", "-o", str(tmp), url], check=True)
    tmp.replace(path)
    return True


def gvkey_links(master_ids: set) -> pd.DataFrame:
    """Union of farr gvkey_ciks and the cached Ding cik_gvkey table, restricted to master CIKs."""
    import pyreadr
    cw = next(iter(pyreadr.read_r(str(RAW / "gvkey_ciks.rda")).values()))
    cw["gvkey"] = pd.to_numeric(cw["gvkey"], errors="coerce")
    cw = cw.dropna(subset=["gvkey"])
    cw["cik"] = cw["cik"].astype(int)
    cw["gvkey"] = cw["gvkey"].astype(int)
    cw["fy"] = pd.to_datetime(cw["first_date"], errors="coerce").dt.year.fillna(1900)
    cw["ly"] = pd.to_datetime(cw["last_date"], errors="coerce").dt.year.fillna(2100)
    parts = [cw[["gvkey", "cik", "fy", "ly"]]]

    ding_path = config.PATENTS_CIK_GVKEY_DING
    if ding_path.exists():
        d = pd.read_parquet(ding_path)
        d = d.dropna(subset=["gvkey", "cik"])
        d["gvkey"] = pd.to_numeric(d["gvkey"], errors="coerce")
        d["cik"] = pd.to_numeric(d["cik"], errors="coerce")
        d = d.dropna(subset=["gvkey", "cik"])
        d["gvkey"] = d["gvkey"].astype(int)
        d["cik"] = d["cik"].astype(int)
        # Ding is a static snapshot; use the full patent window as the valid span.
        lo, hi = config.PATENT_COUNT_YEARS
        d["fy"], d["ly"] = lo, hi
        parts.append(d[["gvkey", "cik", "fy", "ly"]])
        log.info("Ding cik_gvkey links loaded: %d rows", len(d))
    else:
        log.warning("Ding cik_gvkey cache missing (%s); using farr only.", ding_path)

    all_links = pd.concat(parts, ignore_index=True)
    all_links = all_links[all_links["cik"].isin(master_ids)]
    return (all_links.groupby(["gvkey", "cik"], as_index=False)
            .agg(fy=("fy", "min"), ly=("ly", "max")).astype(int))


def map_to_cik(by_gvkey: pd.DataFrame, links: pd.DataFrame) -> pd.DataFrame:
    """Map gvkey-year patent aggregates to a CIK in our universe.

    1. One CIK for the gvkey → map every year.
    2. Several CIKs → keep the row if exactly one link's date range covers the grant year.
    3. Still ambiguous → prefer the single CIK whose span covers the year with the
       longest (ly-fy) window; otherwise skip (never invent a link).
    """
    n_cik = links.groupby("gvkey")["cik"].transform("nunique")
    single, multi = links[n_cik == 1], links[n_cik > 1]
    a = by_gvkey.merge(single[["gvkey", "cik"]], on="gvkey")
    b = by_gvkey.merge(multi, on="gvkey")
    b = b[(b["grant_year"] >= b["fy"]) & (b["grant_year"] <= b["ly"])]
    sizes = b.groupby(["gvkey", "grant_year"])["cik"].transform("size")
    unique = b[sizes == 1]
    amb = b[sizes > 1].copy()
    if not amb.empty:
        amb["span"] = amb["ly"] - amb["fy"]
        amb = amb.sort_values("span", ascending=False)
        amb = amb.groupby(["gvkey", "grant_year"], as_index=False).first()
    resolved = pd.concat([unique, amb], ignore_index=True) if not amb.empty else unique
    log.info("gvkey->CIK: %d single-CIK gvkeys, %d multi-CIK gvkeys (%d year-rows after resolve)",
             single["gvkey"].nunique(), multi["gvkey"].nunique(), len(resolved))
    # Drop link metadata; keep whatever measure columns the caller passed.
    drop = {"fy", "ly", "span"}
    a_out = a.drop(columns=[c for c in a.columns if c in drop], errors="ignore")
    r_out = resolved.drop(columns=[c for c in resolved.columns if c in drop], errors="ignore")
    out = pd.concat([a_out, r_out], ignore_index=True)
    return out.rename(columns={"cik": "company_id"})


def cpc_category(cpc) -> str:
    if not isinstance(cpc, str) or not cpc:
        return ""
    for prefix, cat in config.CPC_TECHNOLOGY_PREFIXES:
        if cpc.startswith(prefix):
            return cat
    return ""


def main(offline: bool = False) -> None:
    pat, xw = RAW / "patent_level.csv", RAW / "gvkey_ciks.rda"
    if not (download(PATENTS_URL, pat, offline) and download(CROSSWALK_URL, xw, offline)):
        return
    master = pd.read_csv(config.COMPANIES_MASTER, usecols=["company_id"])
    links = gvkey_links(set(master["company_id"]))

    lo, hi = config.PATENT_COUNT_YEARS
    parts, tech_parts = [], []
    cols = ["grant_year", "gvkey", "num_cite_forward", "primary_cpc_class"]
    for chunk in pd.read_csv(pat, usecols=cols, chunksize=2_000_000):
        chunk = chunk.dropna(subset=["gvkey"])
        chunk = chunk[chunk["grant_year"].between(lo, hi + 1)]
        chunk["num_cite_forward"] = pd.to_numeric(chunk["num_cite_forward"],
                                                  errors="coerce").fillna(0)
        chunk["tech_cat"] = chunk["primary_cpc_class"].map(cpc_category)
        g = chunk.groupby(["gvkey", "grant_year"], as_index=False).agg(
            patent_count=("gvkey", "size"), citation_count=("num_cite_forward", "sum"),
            tech_patent_count=("tech_cat", lambda s: int((s != "").sum())))
        parts.append(g)
        t = chunk[chunk["tech_cat"] != ""].groupby(
            ["gvkey", "grant_year", "tech_cat"]).size().rename("n").reset_index()
        if not t.empty:
            tech_parts.append(t)
    by_gvkey = pd.concat(parts).groupby(["gvkey", "grant_year"], as_index=False).sum()
    by_gvkey["gvkey"] = pd.to_numeric(by_gvkey["gvkey"], errors="coerce")
    hit = map_to_cik(by_gvkey.dropna(subset=["gvkey"]).astype({"gvkey": int}), links)
    counts = (hit.groupby(["company_id", "grant_year"], as_index=False)
              .agg(patent_count=("patent_count", "sum"),
                   citation_count=("citation_count", "sum"),
                   tech_patent_count=("tech_patent_count", "sum"))
              .rename(columns={"grant_year": "year"}))
    # explicit zero years only where the company's link is valid (single-CIK gvkey: whole
    # window; multi-CIK gvkey: the link's filing date range)
    n_cik = links.groupby("gvkey")["cik"].transform("nunique")
    span = links.assign(fy=links["fy"].where(n_cik > 1, lo).clip(lower=lo),
                        ly=links["ly"].where(n_cik > 1, hi).clip(upper=hi))
    span = span[span["cik"].isin(counts["company_id"])]
    grid = {(c, y) for c, f, l in zip(span["cik"], span["fy"], span["ly"])
            for y in range(f, l + 1)}
    grid = pd.DataFrame(sorted(grid), columns=["company_id", "year"])
    counts = grid.merge(counts, on=["company_id", "year"], how="outer").fillna(0)
    counts = counts.astype({"company_id": int, "year": int, "patent_count": int,
                            "citation_count": int, "tech_patent_count": int})
    counts["tech_focus"] = np.where(counts["patent_count"] > 0,
                                    counts["tech_patent_count"] / counts["patent_count"], np.nan)
    log.info("Linked patents %d-%d: %d of %d gvkey-matched (%.1f%%) | cites %d | "
             "tech-CPC share mean %.2f -> %d companies",
             lo, hi + 1, hit["patent_count"].sum(), by_gvkey["patent_count"].sum(),
             100 * hit["patent_count"].sum() / by_gvkey["patent_count"].sum(),
             int(counts["citation_count"].sum()),
             float(counts.loc[counts["patent_count"] > 0, "tech_focus"].mean()),
             counts["company_id"].nunique())
    write_csv(counts, config.PATENTS_PATENTSVIEW_COUNTS)

    if tech_parts:
        tech = pd.concat(tech_parts)
        tech["gvkey"] = pd.to_numeric(tech["gvkey"], errors="coerce")
        tech = map_to_cik(tech.dropna(subset=["gvkey"]).astype({"gvkey": int}), links)
        tech = (tech.groupby(["company_id", "grant_year", "tech_cat"], as_index=False)["n"].sum()
                .rename(columns={"grant_year": "year", "tech_cat": "technology"}))
        write_csv(tech, config.PATENTS_CPC_TECH)
        log.info("CPC tech rows: %d company-year-category", len(tech))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--offline", action="store_true")
    main(ap.parse_args().offline)
