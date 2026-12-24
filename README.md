# Supplier Scorecard

A feature for manufacturing software that scores suppliers only on the problems they caused, shows how much data is behind every score, and gives each supplier a clear call: keep ordering, look closer, or act now.

- **[Supplier_Scorecard_proposal.pdf](Supplier_Scorecard_proposal.pdf)**: the 6-page proposal (problem, solution, prototype, measuring success, rollout and risks)
- **[supplier_scorecard.html](supplier_scorecard.html)**: the clickable prototype. Download it and open it in any browser; nothing is sent anywhere.
- [proposal.html](proposal.html): source of the proposal
- [interview_notes.md](interview_notes.md): buyer conversations (summarized) and the prototype test with 3 operations teams
- [brief.md](brief.md): product brief

## Try it
- **Quick look (opens in your browser):** https://lesesnec.github.io/supplier-scorecard/supplier_scorecard.html
- **Also on claude.ai:** https://claude.ai/artifact/6T2ZDLDSqveTNNdEvAhdmP

Both are the same app; the scorecard needs no AI, so they work the same.

1. Click **Supplier D** ("Act now").
2. Open "See each report" and change a few causes to "Our design". The call softens.
3. Click **Supplier F** to see "Too early to judge".
4. "Undo my changes" resets everything.

## Build
`python build_app.py` builds `supplier_scorecard.html` from `app_template.html` and `data/`. Standard library only.

`scorecard.html`, `build_scorecard.py`, `scorecard.sql` and `tests/` are an earlier technical version (`python generate_sample.py`, `python build_scorecard.py`, `python -m pytest tests`).

**All suppliers, parts and numbers are made up.** Don't load real, confidential or export-controlled company data into a shared copy.
