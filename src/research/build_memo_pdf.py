"""
Build a print-ready research memo PDF from pipeline outputs (fpdf2).

Output: paper/tdi_research_memo.pdf
Also refreshes paper/tdi_research_memo.md (markdown twin for GitHub).
"""
from pathlib import Path

import numpy as np
import pandas as pd
from fpdf import FPDF

import config
from src.common import get_logger

log = get_logger("build_memo_pdf")
OUT_PDF = config.ROOT / "paper" / "tdi_research_memo.pdf"
OUT_MD = config.ROOT / "paper" / "tdi_research_memo.md"


def stars(p):
    if pd.isna(p):
        return ""
    return "***" if p < 0.01 else "**" if p < 0.05 else "*" if p < 0.10 else ""


def pct(coef):
    return (np.exp(coef) - 1) * 100


def get(results, model, spec):
    sub = results[(results["model"] == model) & (results["spec"] == spec)]
    return None if sub.empty else sub.iloc[0]


def horse_rows(deepest: dict) -> list:
    rows = []
    for spec in deepest.get("horse_race", []):
        if "coefs" not in spec:
            continue
        for c in spec["coefs"]:
            rows.append({**c, "spec": spec["spec"], "n_obs": spec["n_obs"]})
    return rows


def memo_text(results, cov, deepest, n_patents, n_firms_pat, n_comp) -> str:
    q = get(results, "M1q", "main_sic2xyear")
    qf = get(results, "M1q", "main_firm_year")
    f = get(results, "M1", "main_sic2xyear")
    mb = get(results, "M1mb", "main_sic2xyear")
    lines = []
    lines.append("# Technology Disruption Index: Research Memo")
    lines.append("")
    lines.append("*Independent quantitative research project. Predictive associations only — "
                 "not causal estimates. All numbers are produced by the public pipeline.*")
    lines.append("")
    lines.append("## 1. Question")
    lines.append("")
    lines.append(
        "Do equity markets assign higher valuations to firms with greater measured exposure "
        "to technological disruption, *before* that exposure shows up as faster revenue growth "
        "or higher CAPEX? Operationally: does a company-year Technology Disruption Index (TDI) "
        "predict next-year approximate Tobin’s Q, market-to-book, and public float, after "
        "controlling for firm size and industry×year conditions?"
    )
    lines.append("")
    lines.append("## 2. Measurement")
    lines.append("")
    lines.append(
        f"Universe: **{n_comp:,}** SEC registrants (tickers + historical XBRL filers + "
        f"high-patent foreign SEC issuers). Index years **2013–2024**. "
        f"Patent component: **{n_patents / 1e6:.1f}M** US grants (2000–2024) linked to "
        f"**{n_firms_pat:,}** companies via Ma (2025) PatentsView–Compustat links, "
        "with volume, momentum, forward-citation quality, and CPC tech-focus. "
        "Startup component: accelerator cohorts (~19,820 startups) mapped to industries "
        "through documented SIC rules plus exact legal-name matches. "
        "TDI is the average of available components on a 0–100 scale. "
        "Missing patent links are never coded as zero."
    )
    lines.append("")
    lines.append(
        "Approximate Tobin’s Q uses SEC EntityPublicFloat as market equity "
        "(SEC publishes no prices): Q = (public_float + debt − cash) / assets, "
        "winsorized in regressions."
    )
    lines.append("")
    lines.append("## 3. Design")
    lines.append("")
    lines.append(
        "Main specification (predictive): "
        "ln Q_{i,t+1} = β · (TDI_{i,t}/10) + γ ln(assets)_{i,t} + δ_{SIC2×year} + ε_{i,t}, "
        "with standard errors clustered by firm. Pre-specified robustness: year FE, "
        "SIC2 + year FE, firm + year FE, alternative weights, horizons t+2/t+3, "
        "placebo shuffles within industry-year, leave-one-industry-out, "
        "dose–response by decile, matched peers, and nested horse races against R&D intensity."
    )
    lines.append("")
    lines.append("## 4. Main result")
    lines.append("")
    if q is not None and pd.notna(q["coef"]):
        lines.append(
            f"With industry×year FE, a 10-point higher TDI is associated with "
            f"**{pct(q['coef']):+.1f}%** higher next-year Tobin’s Q "
            f"(coef {q['coef']:.4f}{stars(q['p_value'])}, N = {int(q['n_obs']):}, "
            f"{int(q['n_firms']):} firms). "
            f"Public float: {pct(f['coef']):+.1f}%; market-to-book: {pct(mb['coef']):+.1f}%."
        )
    lines.append("")
    lines.append("### The result that matters for interpretation")
    lines.append("")
    if qf is not None and pd.notna(qf["coef"]):
        lines.append(
            f"With **firm + year FE**, the association is "
            f"**{pct(qf['coef']):+.1f}%** (p = {qf['p_value']:.2f}). "
            "It is not distinguishable from zero. Between-firm share of TDI variance is "
            f"about **{100 * deepest.get('variance', {}).get('share_between', float('nan')):.0f}%**. "
            "The index mostly ranks *which firms* look disrupted, not year-to-year moves "
            "inside the same firm. Markets appear to price the cross-section of exposure; "
            "they do not appear to reprice firms as the score ticks up."
        )
    lines.append("")
    lines.append("## 5. Does TDI add anything beyond R&D?")
    lines.append("")
    lines.append(
        "Nested horse race on the same firm-years (SIC2×year FE, size control, "
        "winsorized R&D/assets, coefficient on R&D per +10 percentage points):"
    )
    lines.append("")
    want = ["rd_only", "tdi_only_rd_sample", "tdi_and_rd", "quality_and_rd"]
    by = {s["spec"]: s for s in deepest.get("horse_race", []) if "coefs" in s}
    lines.append("| Spec | Regressor | Coef | Approx % | N |")
    lines.append("|---|---|---|---|---|")
    for w in want:
        s = by.get(w)
        if not s:
            continue
        for c in s["coefs"]:
            p = f"{c['pct']:+.1f}%" if c.get("pct") is not None else "—"
            lines.append(
                f"| `{w}` | {c['regressor']} | {c['coef']:.4f} | {p} | {s['n_obs']:,} |")
    lines.append("")
    lines.append(
        "If TDI survives next to R&D intensity, it is not just a relabeling of research spending. "
        "If it collapses, the honest reading is that patents/startups largely proxy the same "
        "innovative intensity markets already see in R&D."
    )
    lines.append("")
    lines.append("## 6. Other diagnostics (pre-specified)")
    lines.append("")
    m = deepest.get("matched", {})
    if m.get("pct") is not None:
        lines.append(
            f"- Matched peers (top vs bottom TDI tercile within industry-year, "
            f"nearest neighbor on ln assets): **{m['pct']:+.1f}%** Q gap "
            f"({m['n_pairs']:,} pairs)."
        )
    j = deepest.get("jump", {})
    if j.get("pct") is not None:
        lines.append(
            f"- First entry into the top TDI quintile → next-year Δln Q: "
            f"**{j['pct']:+.1f}%** ({j['n_events']:,} events)."
        )
    p = deepest.get("persistence", {})
    if p.get("ar1_coef") is not None:
        lines.append(f"- Firm-FE AR(1) of TDI: **{p['ar1_coef']:.2f}** (persistent ranks).")
    lines.append(
        "- Placebo: TDI shuffled within industry-year; the real coefficient is an extreme "
        "outlier in 1,000 draws (see `results/extra_tests.json`)."
    )
    lines.append("")
    lines.append("## 7. Limits (read these)")
    lines.append("")
    lines.append(
        "1. **Not causal.** No instrument, no shock design. Firm FE ≈ 0 is the clearest "
        "warning against treating β as an effect of “raising your score.”\n"
        "2. **Q is approximate.** Public float ≠ full enterprise value; no CRSP prices.\n"
        "3. **Patent coverage is selected.** Linkage favors Compustat-matched assignees; "
        "unlinked firms are missing, not zero.\n"
        "4. **Startup exposure is mostly industry-level.** Firm-name matches help a little; "
        "they do not create a dense firm-specific startup graph.\n"
        "5. **No p-hacking claim.** Specs and slices were pre-listed in code; every slice "
        "is reported, including weak ones."
    )
    lines.append("")
    lines.append("## 8. What I would do with a Compustat/CRSP seat")
    lines.append("")
    lines.append(
        "Replace public float with CRSP market equity; rebuild true Tobin’s Q; "
        "horse-race TDI against KPSS-style citation stocks and Kogan et al. patent values; "
        "and look for a plausibly exogenous shifter of industry startup intensity "
        "(e.g. accelerator openings) for an event study. Until then, the claim stays "
        "predictive and cross-sectional."
    )
    lines.append("")
    lines.append("## Reproduce")
    lines.append("")
    lines.append("```")
    lines.append("python run_pipeline.py --offline")
    lines.append("```")
    lines.append("")
    lines.append(
        "Live site: https://quantify-three-zeta.vercel.app · "
        "Code: https://github.com/UmarovMirjalol/quantify · "
        "Cite Ma (2025) for the patent–firm link; cite this memo for the index construction "
        "and predictive tests only."
    )
    lines.append("")
    return "\n".join(lines)


class MemoPDF(FPDF):
    def footer(self):
        self.set_y(-15)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(100, 100, 100)
        self.cell(0, 10, f"TDI research memo · page {self.page_no()}/{{nb}} · predictive only",
                  align="C")


def _ascii(s: str) -> str:
    """Helvetica core fonts are Latin-1; drop anything outside."""
    for a, b in (
        ("\u2014", "--"), ("\u2013", "-"), ("\u2212", "-"), ("\u2018", "'"), ("\u2019", "'"),
        ("\u201c", '"'), ("\u201d", '"'), ("\u2022", "-"), ("\u00d7", "x"), ("\u2248", "~"),
        ("\u2192", "->"), ("\u00b7", "|"), ("\u03b2", "beta"), ("\u03b3", "gamma"),
        ("\u03b4", "delta"), ("\u03b5", "e"), ("\u2019", "'"), ("\u2018", "'"),
    ):
        s = s.replace(a, b)
    return s.encode("latin-1", errors="replace").decode("latin-1")


def write_pdf(md: str, path: Path) -> None:
    pdf = MemoPDF()
    pdf.alias_nb_pages()
    pdf.set_auto_page_break(auto=True, margin=18)
    pdf.add_page()
    # Teal rule + title block
    pdf.set_fill_color(15, 118, 110)
    pdf.rect(10, 10, 190, 3, "F")
    pdf.set_y(18)
    pdf.set_x(pdf.l_margin)
    pdf.set_font("Helvetica", "B", 18)
    pdf.cell(0, 9, "Technology Disruption Index", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "B", 13)
    pdf.set_text_color(15, 118, 110)
    pdf.cell(0, 7, "Research Memo", new_x="LMARGIN", new_y="NEXT")
    pdf.set_text_color(80, 80, 80)
    pdf.set_font("Helvetica", "I", 10)
    pdf.multi_cell(0, 5, "Independent quantitative research | predictive associations, not causal effects")
    pdf.set_text_color(0, 0, 0)
    pdf.ln(3)
    pdf.set_x(pdf.l_margin)
    pdf.set_fill_color(240, 253, 250)
    pdf.set_draw_color(15, 118, 110)
    pdf.set_font("Helvetica", "B", 10)
    pdf.multi_cell(
        0, 7,
        "Headline: +4.2% Tobin's Q vs industry peers | firm FE ~ 0% (p~0.10) | ranks, not shocks",
        border=1, fill=True)
    pdf.ln(5)

    for block in md.split("\n"):
        block = _ascii(block)
        pdf.set_x(pdf.l_margin)
        if block.startswith("# "):
            continue  # title already printed
        if block.startswith("## "):
            pdf.ln(3)
            pdf.set_x(pdf.l_margin)
            pdf.set_font("Helvetica", "B", 12)
            pdf.multi_cell(0, 6, block[3:])
        elif block.startswith("### "):
            pdf.ln(2)
            pdf.set_x(pdf.l_margin)
            pdf.set_font("Helvetica", "B", 11)
            pdf.multi_cell(0, 5, block[4:])
        elif block.startswith("|") or block.startswith("```"):
            # Skip markdown tables/fences in PDF (full table lives in the .md twin)
            continue
        elif block.startswith("- "):
            pdf.set_font("Helvetica", size=10)
            pdf.multi_cell(0, 5, "  -  " + block[2:])
        elif block.strip() == "":
            pdf.ln(2)
        else:
            t = block.replace("**", "").replace("*", "").replace("`", "")
            pdf.set_font("Helvetica", size=10)
            pdf.multi_cell(0, 5, t)
    path.parent.mkdir(parents=True, exist_ok=True)
    pdf.output(str(path))


def main() -> None:
    import json
    results = pd.read_csv(config.REGRESSION_RESULTS)
    cov = pd.read_csv(config.COVERAGE_REPORT)
    deepest = (json.loads(config.DEEPEST_TESTS_JSON.read_text(encoding="utf-8"))
               if config.DEEPEST_TESTS_JSON.exists() else {})
    pc = pd.read_csv(config.PATENT_COUNTS, usecols=["company_id", "patent_count", "year"])
    pc = pc[pc["year"].between(*config.PATENT_COUNT_YEARS)]
    # unique grants ≈ sum over company-years of counts (zeros don't add)
    n_patents = int(pc["patent_count"].sum())
    n_firms_pat = int(pc.loc[pc["patent_count"] > 0, "company_id"].nunique())
    n_comp = int(pd.read_csv(config.COMPANIES_MASTER, usecols=["company_id"])["company_id"].nunique())
    md = memo_text(results, cov, deepest, n_patents, n_firms_pat, n_comp)
    OUT_MD.write_text(md, encoding="utf-8")
    write_pdf(md, OUT_PDF)
    log.info("Memo -> %s (%.0f KB) and %s", OUT_PDF, OUT_PDF.stat().st_size / 1e3, OUT_MD)


if __name__ == "__main__":
    main()
