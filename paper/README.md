# CrossViewGuard report source

The report uses an IEEE conference layout and separate section files so both
team members can work without editing the same prose file.

The completed prose is a **review draft** of the existing negative-results
study. Its remaining publication blocker is the real narrated video URL and
team review. The old proposal title's calibrated-abstention goal is not
presented as an achieved result in the current title.

Build from the repository root:

```bash
mkdir -p paper/build
tectonic -X compile paper/main.tex --outdir paper/build
```

`paper/IEEEtran.cls` (v1.8b) and `paper/IEEEtran.bst` (v1.14) are vendored
unchanged under the LaTeX Project Public License from the Tectonic/TeX bundle.
Keeping them beside `main.tex` removes the report's IEEE-template dependency on
live CTAN access. Other standard LaTeX packages listed below are still required.

If `tectonic` is not on `PATH`, use any standard LaTeX installation that
provides `IEEEtran`, `amsmath`, `booktabs`, `graphicx`, `hyperref` and `xcolor`.

To regenerate the five evidence PDF/SVG figures from the recorded JSON, install
the optional report dependency and run:

```bash
python -m pip install -r requirements-report.txt
python scripts/generate_report_figures.py
python scripts/generate_real_capture_figures.py
```

This does not run a model. The main demo and tests require no reportlab/GPU
packages. `figures/architecture.svg` and the PDF share the same drawing code.
`docs/assets/crossviewguard_architecture.svg` mirrors the current architecture;
the older PNG and its legacy generator preserve proposal artwork and are not
used in the report or video plan. Four vector figures and one full-width,
result-oriented nuScenes case study appear in the seven-page report. The case
study enlarges the genuine clean camera mosaic, corrupted mosaic, actor-box BEV
and recorded decision trace; `figures/failure_cases.svg` provides an additional
score-level diagnostic for the README/video evidence package.

The qualitative input panel is regenerated separately from the official
nuScenes v1.0-mini archive and the frozen score CSV:

```bash
python scripts/export_nuscenes_evidence.py \
  --dataset-root /path/to/extracted/nuscenes-mini \
  --archive /path/to/v1.0-mini.tgz
```

This command reruns deterministic preprocessing, not VLM inference. It records
the archive, every source camera JPEG, annotation tokens and exported-image
hashes in `docs/assets/evidence/provenance.json`.

Failure records can be regenerated with
`python scripts/extract_failure_cases.py`; their full IDs and declared selection
rule are in the expanded results directory. All numbers in the report refer to
the original stored VLM outputs. No corrected-prompt inference is substituted.

Source ownership for the first draft:

- Harshit: methodology, experimental setup, quantitative results and technical
  evidence for failure analysis.
- Aryan: introduction, related work, final failure interpretation, conclusion,
  references and video link.
- Joint: abstract, contributions, limitations, claim audit and final PDF.

All quantitative claims must be checked against the committed JSON/CSV files.
Do not describe the gate as calibrated, the actor-box BEV as semantic/map-aware,
or the result as a safety improvement.
