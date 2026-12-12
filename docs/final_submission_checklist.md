# Final submission acceptance checklist

Source: the final-project rubric supplied in chat and updated with the Canvas
instructions shown on December 11, 2026. Deliver exactly three submission items:
compiled LaTeX report PDF (50
points), GitHub repository link (30 points), and accessible video link, at most
120 seconds (20 points). Put repository and video links at the top of the
report and/or in the Canvas submission text. This is a readiness checklist,
not a claim that incomplete items have been delivered.

## Report PDF - 50 points

- [x] Standard conference LaTeX source: IEEEtran and separate section files.
- [x] Both authors and clickable GitHub link in the report header.
- [ ] Final video link in the report header and submission text.
- [x] Abstract draft within the 150-250-word requirement.
- [x] Introduction: application context, problem, challenge, prior limitations
  and an explicit bulleted list of contributions actually supported by the pilot.
- [x] Related work: literature, SOTA/open-source comparisons and bounded novelty.
- [x] Methodology draft, equations, data preparation and design choices.
- [x] Correct the speed-change label description and align the architecture
  illustration with the implemented actor-box pilot.
- [x] Experimental setup, baseline, latency and memory results drafted.
- [x] Reproducible feature/condition/coverage/verifier/trigger-rate ablations.
- [x] Traceable score-level qualitative examples and independent interpretation.
- [x] Reconstruct genuine held-out camera/actor-BEV inputs from the official
  nuScenes mini archive by exact token; commit source/output SHA-256 provenance
  and avoid invented visual scene descriptions.
- [x] Quantitative plots and architecture figure available as vector PDFs.
- [x] Refresh the architecture figure and check label readability at paper size.
- [x] Complete conclusion, concrete future work and formatted references.
- [x] Enable bibliography, resolve citations/cross-references, remove prose handoff
  placeholders, and compile the complete seven-page review draft. The real video
  URL is still pending and is explicitly marked in the header.
- [x] Inspect every review PDF page for clipping, missing glyphs and layout errors.
- [x] Verify bibliography entries against primary publication pages; correct
  BEV-InMLLM authorship/venue and DriveLM's ECCV publication metadata.
- [x] Confirm source claims distinguish proposal, implementation, measurements
  and future work. State two test scenes, weak labels, annotation-derived BEV,
  uncalibrated candidate scores and zero verifier approvals.

Aryan leads introduction, related work, references, failure interpretation and
conclusion. Harshit leads methodology, experiment details and result correctness.
Abstract, contributions, final figures and PDF review are joint work.

## GitHub repository and contributions - 30 points

- [x] Public access verified without authentication in the December 5 review.
- [x] Downloaded and refreshed all three current remote branches.
- [x] Working local branch based on `harshit/report-method-results`.
- [x] CPU replay command documented: `python scripts/run_local_demo.py`.
- [x] Original core tests pass in an isolated environment.
- [x] Dataset/model links and separate fresh-inference instructions exist.
- [x] CPU replay reproduces the expanded pilot and zero-acceptance error is
  represented as undefined; evaluator regression check added.
- [x] Record known GPU software values and explicitly mark missing original
  driver/Python/model revision; label the proposal config as historical.
- [x] Explain prompt/render, category, label-rule and timing inconsistencies;
  retain the measured inference code/results as recorded.
- [ ] Add final report and video links to README.
- [x] Both teammates review and make meaningful commits for work actually done.
- [x] Review staged changes and merge without erasing substantive authorship.
- [x] Verify the default-branch README, local artifact links and public access.
- [x] Add a measured-run evidence map, genuine vector outputs, exact replay
  transcript and artifact-to-paper traceability to the repository documentation.
- [x] Replace the small qualitative panel with a full-width, readable genuine
  nuScenes clean/blur/actor-BEV case study and recorded decision trace.

The pilot keeps the VLM frozen, so there is no full-model training command or
trained checkpoint to submit. The logistic gate is refitted by evaluation.
Never describe recorded-score replay as fresh image inference.

## Video - 20 points

- [x] Choose narration/visual style and write a timed script/storyboard (1:55).
- [x] Script opens with a clear visual hook and explains the reliability problem.
- [x] Storyboard includes pipeline, working local replay and quantitative results.
- [x] Script includes the negative result and main limitations.
- [x] Title/end-card assets name the project, GitHub and both teammates.
- [x] Revise the storyboard for the mandatory real-presenter requirement: at
  least 60 seconds on camera, face visible, and full name displayed.
- [ ] Record/edit/export; measure duration and ensure it is at most 120 seconds.
- [ ] Confirm the final edit contains at least 60 full seconds of real-person
  on-camera speaking with the presenter's full name visible on screen.
- [ ] Upload to YouTube Public/Unlisted or accessible Google Drive.
- [ ] Check viewing permissions from a logged-out or permitted SJSU session.
- [ ] Place the final accessible link in the report/README/submission text.

Aryan leads script, storyboard, recording/editing and upload. Harshit reviews
technical accuracy. No live cloud session is required for the demonstration.

## Agreed constraints and remaining verification

- Finish the existing negative-results pilot; no new VLM inference or semantic BEV.
- Internal completion target December 14, 2026 Pacific Time. Canvas displays
  December 15 at 11:59 p.m. as the due date and December 16 at 5:00 p.m. as the
  hard cutoff; confirm the Canvas account timezone before submission.
- IEEE conference format, with no invented page cap.
- Narrated video, target <=115 seconds, with at least 60 seconds of real-person
  on-camera speaking, face visible, and full name displayed. Final host: unlisted
  YouTube or accessible Google Drive; real URL pending.

## Working order

1. Run the local replay and freeze the evidence used by the paper.
2. Complete Aryan's failure memo, introduction, related work and references;
   resolve technical inconsistencies with Harshit.
3. Finish conclusion, revise the vector diagram, compile and review all pages.
4. Record the two-minute demo using the same frozen numbers and figures.
5. Publish reviewed artifacts, verify access and submit all three items.

## December 9 repository acceptance record

- Default branch: public `main`, containing validated integration and repository
  acceptance record `9245fd8`.
- Authorship preserved: Aryan's report/demo commit `aa736fd`; Harshit's method,
  results, provenance and integration commits remain separate in history.
- Verification: 26 unit/integration tests pass; CPU replay succeeds; local
  Markdown links resolve; report source builds to a visually inspected seven-page
  PDF with genuine qualitative evidence.
- Still open: final on-camera video recording/upload/permission check, real video
  URL in report and README, final PDF rebuild, Canvas timezone confirmation and
  submission. These items must not be marked complete until performed.
