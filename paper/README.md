# CrossViewGuard report source

The report uses an IEEE conference layout and separate section files so both
team members can work without editing the same prose file.

Build from the repository root:

```bash
mkdir -p paper/build
tectonic -X compile paper/main.tex --outdir paper/build
```

If `tectonic` is not on `PATH`, use any standard LaTeX installation that
provides `IEEEtran`, `amsmath`, `booktabs`, `graphicx`, `hyperref` and `xcolor`.

Source ownership for the first draft:

- Harshit: methodology, experimental setup, quantitative results and technical
  evidence for failure analysis.
- Aryan: introduction, related work, final failure interpretation, conclusion,
  references and video link.
- Joint: abstract, contributions, limitations, claim audit and final PDF.

All quantitative claims must be checked against the committed JSON/CSV files.
Do not describe the gate as calibrated, the actor-box BEV as semantic/map-aware,
or the result as a safety improvement.
