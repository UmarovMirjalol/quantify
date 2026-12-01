"""
Build a Zenodo-ready zip of the research snapshot (no raw 1GB Ma dump).

  python scripts/pack_zenodo_archive.py

Uploads: create a Zenodo deposit, attach dist/tdi_research_archive.zip,
publish → you get a DOI. Update CITATION.cff with the DOI when you have it.
"""
import sys
import zipfile
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import config

OUT = config.ROOT / "dist" / "tdi_research_archive.zip"

INCLUDE = [
    "readme.md",
    "CITATION.cff",
    ".zenodo.json",
    "config.py",
    "run_pipeline.py",
    "requirements.txt",
    "paper/tdi_research_memo.md",
    "paper/tdi_research_memo.pdf",
    "paper/technology_disruption_index.md",
    "admissions/common_app_activity.md",
    "admissions/research_statement.md",
    "admissions/zenodo_deposit.md",
    "results/regression_results.csv",
    "results/research_report.md",
    "results/extra_tests.json",
    "results/extra_tests.md",
    "results/deeper_tests.json",
    "results/deeper_tests.md",
    "results/deepest_tests.json",
    "results/deepest_tests.md",
    "data/technology_index/company_technology_index_latest.csv",
    "data/technology_index/coverage_report.csv",
    "data/companies_patent_supplement.csv",
    "data/validation/validation_report.md",
    "docs/index.html",
]


def main() -> None:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    missing = [p for p in INCLUDE if not (config.ROOT / p).exists()]
    with zipfile.ZipFile(OUT, "w", compression=zipfile.ZIP_DEFLATED) as z:
        readme = (
            f"Technology Disruption Index — research archive ({date.today().isoformat()})\n"
            "Predictive associations only. Reproduce with: python run_pipeline.py --offline\n"
            "Site: https://quantify-three-zeta.vercel.app\n"
            "Code: https://github.com/UmarovMirjalol/quantify\n"
        )
        z.writestr("ARCHIVE_README.txt", readme)
        for rel in INCLUDE:
            path = config.ROOT / rel
            if path.exists():
                z.write(path, arcname=rel.replace("\\", "/"))
    print(f"Wrote {OUT} ({OUT.stat().st_size / 1e6:.1f} MB)")
    if missing:
        print("Missing (skipped):", ", ".join(missing))
    print("Next: upload to https://zenodo.org/deposit/new → publish → paste DOI into CITATION.cff")


if __name__ == "__main__":
    main()
