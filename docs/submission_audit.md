# Submission audit - December 12, 2026 (Pacific)

## Verdict

The experiment, analyses, CPU demonstration and seven-page report review draft
exist. The project is **not yet fully submitted or publication-ready**. This
audit does not certify a video, final team approval or Canvas delivery.

## Repository state

PR #1 (https://github.com/Aryannn97/CrossViewGuard/pull/1) and the report/demo
work are on `main`. These audit fixes were first prepared on branch
`audit/submission-fixes` and then reapplied to current `main` as Aryan commit
`2655e18`. The checks below describe that current-main version.

## Checks performed

- Read the final-report sections, bibliography, acceptance checklist, handoffs,
  failure memo, demo/storyboard, recorded results and relevant implementation/tests.
- Replayed the committed scores on CPU. Confirmed B4 accepts 228/292 rows,
  with 163 errors, 64 BEV calls and zero BEV approvals. Matched-coverage
  confidence ranking has 167 errors. Historical results were not rewritten.
- Original 20 unit/integration tests passed. With the provenance, evidence, and
  report-export regressions, all 29 tests passed. Scene splits and four paired conditions
  match the manifest.
- Regenerated the four report figures successfully; their SVG content was
  unchanged. Discarded PDF timestamp-only changes from this validation run.
- Inspected all seven pages of the committed review PDF. Sections, equations,
  vector figures and references are present without visible clipping. The
  pending-video text is real and remains a submission blocker.
- Independently rebuilt the current manuscript successfully with Tectonic.
  The build emitted underfull-box spacing warnings, not compilation errors.
  This is still a review PDF with pending-video text, not a final submission.
- Checked relative Markdown file links in README, docs, paper and storyboard;
  no missing local targets. This does not test public video viewing permissions.
- Both authors have meaningful substantive commits in the inspected history.
  A genuine team review is still needed; this audit cannot impersonate it.
- Downloaded the official 4,168,148,189-byte nuScenes v1.0-mini archive, passed
  gzip integrity validation, and reconstructed two held-out samples by exact
  token. The evidence manifest pins the archive, all 12 source camera JPEGs,
  annotation tokens, frozen score archive and exported visuals with SHA-256.
- Visually inspected the genuine wrong-agreement and correct-camera panels.
  The report now includes a full-width, result-oriented camera/actor-BEV case
  study with a legible recorded decision trace, clearly labeled as a
  preprocessing reconstruction joined to frozen model scores.

## Corrections prepared by this audit

1. Correct `scores_sha256` in `configs/measured_pilot_manifest.json` to
   `78b9cb59edfddd4ab21ef3806a6840bca6ca9e65024aa2bbc10bea99ac990833`.
   The measured CSV itself is unchanged.
2. Add a standalone provenance verifier and invoke it before the CPU demo
   writes outputs. A changed archive now fails rather than being silently used.
3. Add regressions for manifest agreement, archive tampering, scene separation
   and paired-condition accounting. Protect the CSV from Git newline conversion.
4. Update README structure with paper, video, failure extraction, figure generation,
   manifest and all tests. Distinguish the old 80-frame results from the final
   364-frame study; correct the stale final-status checklist.
5. Add an evidence exporter and hash regression for genuine qualitative inputs;
   do not substitute AI-generated or hand-drawn road scenes.
6. Add seven provenance-pinned report exports for per-scene accuracy, split
   priors, prediction/confidence distributions, the clean confusion matrix,
   reliability bins, and the exact matched-coverage selection test.

`main` already carried the corrected hash. Its hash test still failed on a
Windows checkout with newline conversion, which the `.gitattributes` rule fixes.
An existing checkout may need the score CSV checked out again, or a fresh clone.
No hosted video or Canvas submission was changed.

## Remaining acceptance steps

1. Aryan and Harshit review the paper and technical claims. Preserve the actual
   contribution history; do not silently replace it.
2. Record the revised on-camera video and working CPU replay. Export at most 120
   seconds (internal target 115); at least 60 seconds must show a real presenter
   speaking with a clearly visible face and displayed full name. Upload to an
   accessible host and test playback permissions separately. The storyboard and
   SVG cards are not a finished video.
3. Replace pending-video text in `paper/main.tex`; link the real video in README
   and Canvas; rebuild the final PDF. Review the rebuilt pages and publish/link
   that exact final artifact. The existing review PDF is not automatically final.
4. Verify the public default-branch README/report links and the Canvas account
   timezone. Canvas displays December 15, 2026 at 11:59 p.m. as the due date and
   December 16 at 5:00 p.m. as the hard cutoff. Submit report PDF + repo URL +
   accessible video URL, then verify the Canvas submission receipt.

## Recheck commands

```bash
python scripts/verify_recorded_provenance.py
PYTHONPATH=src python -m unittest discover -s tests -v
python scripts/run_local_demo.py
git diff --check
```

For report builds, use `paper/README.md`. A fresh Tectonic environment may first
download its TeX bundle; having a committed PDF is not proof that a new build
has finished. No new GPU inference is needed for the agreed final scope.
