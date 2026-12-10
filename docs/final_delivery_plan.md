# Agreed final scope and handoff

Aryan supplied the following decisions on December 5, 2026:

- Finish the existing 364-keyframe pilot as a rigorous negative-results study.
- No fresh VLM inference, paid GPU run, semantic-BEV expansion or replacement
  experiment. Local replay and clearly labeled synthetic demonstrations are in scope.
- Internal completion target: **December 14, 2026, Pacific Time**. December 15
  remains an emergency buffer. No time of day was specified for the internal target.
- The team currently understands the course deadline as December 15, but the
  official Canvas time/timezone and any page limit remain unverified.
- Use IEEE conference LaTeX, all rubric sections, and vector diagrams/plots.
  Do not infer a page cap from another conference's publication rules.
- Prepare a narrated screen recording no longer than **1 minute 55 seconds**.
  Both teammates should speak briefly if practical. Host on unlisted YouTube or
  accessible Google Drive after recording and permission checks.

## Prepared in this checkout

The `aryan/report-video` branch starts from Harshit's `25c7659` report branch.
It includes completed report prose/references, a corrected vector architecture,
report-sized vector quantitative plots, an independent failure memo and
deterministically selected score records. The local wrapper has an integration
test and preserves the recorded score archive. No inference/labeling logic was
changed to make old results look corrected.

`video/script_and_storyboard.md` contains the timed recording plan. The report
PDF is a review draft until the real video URL is available and both teammates
complete their technical/prose review. Placeholder video text is explicit; no
fake hosted link is supplied.

## Actions remaining for people

1. Check the actual Canvas assignment for deadline/timezone and any page limit.
   Record the exact text and assignment URL in this document after verification.
2. Aryan and Harshit read/review their sections, figures and limitations. Verify
   the contribution record against work actually performed and reviewed.
3. Record narration/screen capture using the script, measure the exported file
   duration, upload and verify logged-out/SJSU access.
4. Put the real video URL at the top of `paper/main.tex` and in README/Canvas;
   rebuild and inspect the final PDF.
5. Review the diff, make meaningful commits under the actual contributor's
   configured identity, merge reviewed work and submit all three required items.

No upload, commit, push or course submission is implied by this handoff. No
teammate messages were sent. The deadline entries above are planning constraints,
not a verification of Canvas.
