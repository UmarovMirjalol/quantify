# Zenodo deposit — get a DOI (10 minutes)

You already have the archive. Publishing it is the only step that needs your
Zenodo login; the agent cannot create the DOI for you.

## 1. Build the zip (if you rebuilt results)

```
python scripts/pack_zenodo_archive.py
```

Output: `dist/tdi_research_archive.zip` (~0.4 MB research snapshot, no raw Ma dump).

## 2. Upload

1. Open https://zenodo.org/deposit/new (sign in with GitHub/ORCID).
2. **Upload files** → attach `dist/tdi_research_archive.zip`.
3. Fill metadata (or paste from `.zenodo.json` in the repo root):
   - **Title:** Technology Disruption Index
   - **Creators:** Mirjalol Umarov
   - **Description:** Open company-year proxy of technology-disruption exposure for SEC registrants (patents + startup ecosystems), with predictive panel tests for approximate Tobin’s Q. Associations are not causal; firm fixed effects ≈ 0.
   - **Keywords:** technological disruption, patents, Tobin's Q, startups, SEC
   - **License:** MIT / open
   - **Related identifiers:** GitHub repo `https://github.com/UmarovMirjalol/quantify` (isSupplementTo); site `https://quantify-three-zeta.vercel.app`
4. **Save** → **Publish**. Zenodo mints `10.5281/zenodo.XXXXXXX`.

## 3. Wire the DOI back into the project

In `CITATION.cff`, uncomment and set:

```yaml
doi: 10.5281/zenodo.XXXXXXX
```

Then rebuild the dashboard (`python -m src.dashboard.build_dashboard`) and push so the site shows the DOI.

## What *not* to claim in the deposit

- Not causal. Not investment advice.
- Public float ≈ market equity for approximate Tobin’s Q (SEC has no prices).
- Cite Ma (2025) for the patent–firm link separately.
