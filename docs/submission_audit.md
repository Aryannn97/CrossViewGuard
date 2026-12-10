# Submission audit - December 9, 2026 (Pacific)

## Verdict

The experiment, analyses, CPU demonstration and six-page report review draft
exist. The project is **not yet fully submitted or publication-ready**. This
audit does not certify a video, team approval, a completed merge or Canvas delivery.

## Remote snapshot inspected

| Reference | Commit | Status |
|---|---|---|
| `main` | `a44553a` | Earlier experiment and handoffs; final report/demo work absent |
| `harshit/report-method-results` | `25c7659` | Technical report draft and ablations |
| `aryan/report-video` | `aa736fd` | Completed report prose/review PDF, replay and video preparation |

PR #1 is open from `aryan/report-video` into `harshit/report-method-results`,
not `main`: https://github.com/Aryannn97/CrossViewGuard/pull/1 .
Consequently, completing that PR alone does not update the default branch.
These are observed references, not instructions to overwrite newer work.

## Checks performed

- Read the final-report sections, bibliography, acceptance checklist, handoffs,
  failure memo, demo/storyboard, recorded results and relevant implementation/tests.
- Replayed the committed scores on CPU. Confirmed B4 accepts 228/292 rows,
  with 163 errors, 64 BEV calls and zero BEV approvals. Matched-coverage
  confidence ranking has 167 errors. Historical results were not rewritten.
- Original 19 unit/integration tests passed. With the provenance regressions,
  all 22 tests passed. Scene splits and four paired conditions match the manifest.
- Regenerated the four report figures successfully; their SVG content was
  unchanged. Discarded PDF timestamp-only changes from this validation run.
- Inspected all six pages of the committed review PDF. Sections, equations,
  vector figures and references are present without visible clipping. The
  pending-video text is real and remains a submission blocker.
- Independently rebuilt the unchanged manuscript successfully with Tectonic.
  The build emitted underfull-box spacing warnings, not compilation errors.
  This is still a review PDF with pending-video text, not a final submission.
- Checked relative Markdown file links in README, docs, paper and storyboard;
  no missing local targets. This does not test public video viewing permissions.
- Both authors have meaningful substantive commits in the inspected history.
  A genuine team review is still needed; this audit cannot impersonate it.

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

These changes are local until explicitly committed and pushed to the PR branch.
No remote branch, PR state, hosted video or Canvas submission was changed.

## Remaining acceptance steps

1. Apply/review these fixes on `aryan/report-video`; rerun the checks below;
   commit and push to that same branch so PR #1 updates.
2. Aryan and Harshit review the paper and technical claims. Merge reviewed PR
   #1 into its existing base, then merge `harshit/report-method-results` into
   `main`. Preserve the actual contribution history; do not silently replace it.
3. Record genuine narration and the working CPU replay. Export at most 120
   seconds (internal target 115), upload to an accessible host, and test playback
   permissions separately. The storyboard and SVG cards are not a finished video.
4. Replace pending-video text in `paper/main.tex`; link the real video in README
   and Canvas; rebuild the final PDF. Review the rebuilt pages and publish/link
   that exact final artifact. The existing review PDF is not automatically final.
5. Verify the public default-branch README/report links, the exact official
   Canvas deadline/timezone/page rules, then submit report PDF + repo URL +
   accessible video URL. Verify the Canvas submission receipt.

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
