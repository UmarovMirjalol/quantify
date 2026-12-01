# Short research statement (for Additional Information / mentor / AO)

~350–450 words. Voice: what I asked, what broke, what I would do next.
Not a feature list.

---

I wanted to know whether public markets already price a firm’s exposure to technological
disruption before that exposure shows up in revenue or investment. That is a measurement
problem first: “disruption” is not in Compustat. I built an open Technology Disruption
Index for the SEC registrant universe — now about 13,870 companies, 2013–2024 — by
combining two imperfect signals I could defend in public data: US patent grants linked to
firms (about 3.2 million grants after expanding the window, the gvkey–CIK map, and more
high-patent SEC filers) and accelerator startup activity in the technology domains of
each firm’s industry, plus a small set of exact legal-name matches. Missing patent links
stay missing; I never code them as zero.

The predictive test is simple on purpose. Index at t, approximate Tobin’s Q at t+1
(SEC public float standing in for market equity), control for size, absorb
industry×year conditions, cluster by firm. A ten-point higher index lines up with about
**+4.5%** higher next-year Q versus industry peers. Public float and market-to-book move
the same way. Placebos that shuffle the index inside industry-years do not reproduce the
result.

The finding that changed how I talk about the project is the one that *failed*. When I
add firm fixed effects — asking whether a firm’s *own* score rising predicts its *own* Q
rising — the association falls to about zero. Most of the index’s variance is between
firms, not within them. So the honest claim is cross-sectional ranking, not a trading
rule and not a causal effect of “becoming more disrupted.” Nested horse races against
winsorized R&D intensity ask a second adult question: is the index just R&D with extra
steps? Those specs live in the memo and on the site; I report them whether or not they
flatter the index.

If I had a Compustat/CRSP seat I would rebuild true Tobin’s Q, horse-race the index
against established patent-value measures, and look for a real shock to industry startup
intensity. Until then I keep the claim narrow, the code public, and the null results in
the first paragraph — not the footnote.

Live site: https://quantify-three-zeta.vercel.app  
Memo: `paper/tdi_research_memo.pdf`  
Reproduce: `python run_pipeline.py --offline`
