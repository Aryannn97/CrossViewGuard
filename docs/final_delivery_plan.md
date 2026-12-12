# Agreed final scope and handoff

Aryan supplied the following decisions on December 5, 2026:

- Finish the existing 364-keyframe pilot as a rigorous negative-results study.
- No fresh VLM inference, paid GPU run, semantic-BEV expansion or replacement
  experiment. Local replay and clearly labeled synthetic demonstrations are in scope.
- Internal completion target: **December 14, 2026, Pacific Time**. December 15
  remains an emergency buffer.
- Canvas displays a due date of **Tuesday, December 15, 2026 at 11:59 p.m.**
  and a hard cutoff of **Wednesday, December 16, 2026 at 5:00 p.m.** Verify the
  Canvas account timezone before relying on those displayed times. No report
  page limit is stated in the supplied final-project instructions.
- Use IEEE conference LaTeX, all rubric sections, and vector diagrams/plots.
  Do not infer a page cap from another conference's publication rules.
- Prepare a narrated video no longer than **1 minute 55 seconds**. At least one
  full minute must show a real presenter speaking on camera with a clearly
  visible face and full name displayed. Use picture-in-picture, genuine terminal
  replay, and measured figures rather than passive slide reading. Host on
  unlisted YouTube or accessible Google Drive after permission checks.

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

1. Confirm the Canvas account timezone and retain the displayed deadline/hard
   cutoff above in the team's submission checklist.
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
