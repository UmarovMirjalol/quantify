"""
Add SEC CIKs that hold many Ma-linked patents but are absent from the ticker/XBRL
universe (typically foreign issuers / ADRs). Names come from the cached Ding
gvkey↔CIK table; relationships are documented links, not invented.

Writes config.PATENT_SUPPLEMENT_COMPANIES and appends rows to companies_master.
"""
from collections import defaultdict
from pathlib import Path

import pandas as pd
import pyreadr

import config
from src.common import get_logger, write_csv

log = get_logger("add_patent_filers")
RAW = config.RAW_PATENTS / "ma_patentsview"


def ding_table() -> pd.DataFrame:
    path = config.PATENTS_CIK_GVKEY_DING
    if not path.exists():
        raise FileNotFoundError(f"Missing {path}; cache the Ding cik_gvkey parquet first.")
    d = pd.read_parquet(path)
    d = d.dropna(subset=["gvkey", "cik"])
    d["gvkey"] = pd.to_numeric(d["gvkey"], errors="coerce")
    d["cik"] = pd.to_numeric(d["cik"], errors="coerce")
    d = d.dropna(subset=["gvkey", "cik"])
    d["gvkey"] = d["gvkey"].astype(int)
    d["cik"] = d["cik"].astype(int)
    return d


def farr_table() -> pd.DataFrame:
    cw = next(iter(pyreadr.read_r(str(RAW / "gvkey_ciks.rda")).values()))
    cw["gvkey"] = pd.to_numeric(cw["gvkey"], errors="coerce")
    cw = cw.dropna(subset=["gvkey"])
    cw["gvkey"] = cw["gvkey"].astype(int)
    cw["cik"] = cw["cik"].astype(int)
    return cw


def patent_counts_by_gvkey() -> dict:
    lo, hi = config.PATENT_COUNT_YEARS
    pat = RAW / "patent_level.csv"
    counts: dict[int, int] = {}
    for chunk in pd.read_csv(pat, usecols=["grant_year", "gvkey"], chunksize=2_000_000):
        c = chunk[chunk["grant_year"].between(lo, hi) & chunk["gvkey"].notna()].copy()
        c["gvkey"] = pd.to_numeric(c["gvkey"], errors="coerce")
        c = c.dropna(subset=["gvkey"])
        c["gvkey"] = c["gvkey"].astype(int)
        for g, n in c.groupby("gvkey").size().items():
            counts[int(g)] = counts.get(int(g), 0) + int(n)
    return counts


def main() -> None:
    master = pd.read_csv(config.COMPANIES_MASTER)
    ids = set(master["company_id"].astype(int))
    ding = ding_table()
    farr = farr_table()
    g2c: dict[int, set[int]] = defaultdict(set)
    for g, c in zip(ding["gvkey"], ding["cik"]):
        g2c[int(g)].add(int(c))
    for g, c in zip(farr["gvkey"], farr["cik"]):
        g2c[int(g)].add(int(c))

    gcounts = patent_counts_by_gvkey()
    cik_pats: dict[int, int] = defaultdict(int)
    for g, n in gcounts.items():
        ciks = g2c.get(g)
        if not ciks:
            continue
        in_m = [c for c in ciks if c in ids]
        cik = sorted(in_m)[0] if in_m else sorted(ciks)[0]
        cik_pats[cik] += n

    names = (ding.dropna(subset=["sec_company_name"])
             .drop_duplicates("cik")
             .set_index("cik")["sec_company_name"])
    min_p = config.PATENT_SUPPLEMENT_MIN_PATENTS
    rows = []
    for cik, n in sorted(cik_pats.items(), key=lambda x: -x[1]):
        if cik in ids or n < min_p:
            continue
        name = names.get(cik)
        if not isinstance(name, str) or not name.strip():
            continue
        rows.append({
            "company_id": cik,
            "company_name": name.strip(),
            "ticker": pd.NA,
            "exchange": pd.NA,
            "n_tickers": 0,
            "tickers": "",
            "universe_source": "sec_patent_filer",
            "patent_grants_window": n,
        })
    supp = pd.DataFrame(rows)
    write_csv(supp, config.PATENT_SUPPLEMENT_COMPANIES)
    log.info("Patent-filer supplement: %d CIKs (>= %d grants %d-%d) -> %s",
             len(supp), min_p, config.PATENT_COUNT_YEARS[0], config.PATENT_COUNT_YEARS[1],
             config.PATENT_SUPPLEMENT_COMPANIES.name)
    if supp.empty:
        return

    # Append to master with the columns master already has; leave SIC etc. for industries step.
    add = supp.drop(columns=["patent_grants_window"], errors="ignore")
    for col in master.columns:
        if col not in add.columns:
            add[col] = pd.NA
    if "cik" in master.columns:
        add["cik"] = add["company_id"]
    add = add[master.columns]
    out = pd.concat([master, add], ignore_index=True)
    write_csv(out, config.COMPANIES_MASTER)
    log.info("companies_master: %d -> %d (+%d patent filers)",
             len(master), len(out), len(add))


if __name__ == "__main__":
    main()
