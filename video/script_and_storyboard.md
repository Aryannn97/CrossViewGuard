# CrossViewGuard two-minute video plan

**Target duration: 1:55 (115 seconds).** The course hard limit is 2:00.
The final edit must contain at least **60 full seconds of a real person speaking
on camera**, with the presenter's face clearly visible and full name displayed.
This plan keeps a presenter visible for approximately 102 seconds, including
picture-in-picture segments, so small edits do not violate the rule.

Use the recorded nuScenes/Qwen evidence throughout. The terminal replay is real
CPU execution over frozen model scores; say that plainly. Do not show stock road
footage or generated scenes as if they were experiment inputs.

## Recording layout

- Record one presenter at 1080p in a quiet, well-lit location; frame head and
  shoulders and look at the camera rather than reading from the screen.
- Keep a lower third visible during every face-camera segment:
  `Full Name | CrossViewGuard`. If speakers switch, change the displayed name.
- For evidence segments, keep the presenter in a large picture-in-picture box
  occupying roughly 25-30% of the frame; do not reduce the face to a tiny icon.
- Use genuine terminal capture plus the committed vector figures. Animate a
  crop or highlight, not a sequence of static full-screen slides.
- Record both teammates if practical. If only one teammate records, that person
  may deliver the complete script, but both authors remain credited on the end card.

## 0:00-0:05 - Visual hook (5 seconds, face optional)

Visual: `video/title.svg`. Brief sound cue or quick zoom into `41 / 45`.

Spoken line:

> Two models can agree and still be wrong.

## 0:05-0:38 - Problem and research question (33 seconds on camera)

Visual: presenter full screen. Display the presenter's full name. Briefly hold up
or point to two labels added in editing: `CAMERA VIEW` and `BIRD'S-EYE VIEW`.

> Driving vision-language models can give plausible actions even when cameras
> are blurred, dark, or missing. We built CrossViewGuard to test a simple idea:
> accept low-risk camera decisions, ask a bird's-eye-view branch to verify
> high-risk cases, and abstain when the two views cannot support the same action.
> Our question was not whether BEV sounds useful. It was whether this second view
> actually provides independent evidence under camera failure.

## 0:38-0:52 - Implemented pipeline (14 seconds on camera, picture-in-picture)

Visual: presenter remains clearly visible with name displayed. Show a readable
crop of `paper/figures/architecture.pdf`; highlight camera scoring, risk gate,
BEV scoring, and abstention in order.

> We ran frozen Qwen2.5-VL on 364 real nuScenes-mini keyframes: four camera
> conditions and one annotation-derived actor-box BEV per frame. A logistic gate
> was fit only on calibration scenes, thresholds were chosen on validation
> scenes, and the final results came from two held-out scenes.

## 0:52-1:08 - Working reproducibility demo (16 seconds on camera, picture-in-picture)

Visual: keep the presenter visible. Run this command in a large terminal:

```bash
python scripts/run_local_demo.py
```

Cut from launch to the completed summary if needed. Add a small label:
`CPU REPLAY OF RECORDED QWEN SCORES`. Never imply replay time is VLM latency.

> This command verifies the frozen score archive, refits the gate, evaluates all
> five policies, and regenerates the ablations and vector plots on CPU. It is a
> reproducibility replay of recorded Qwen outputs, not fresh model inference.

## 1:08-1:29 - Quantitative evidence (21 seconds on camera, picture-in-picture)

Visual: presenter stays visible. Move between `paper/figures/accuracy.pdf`, the
B0/B4 terminal rows, and `paper/figures/feature_ablation.pdf`. Large overlays:
`73 held-out keyframes / 2 scenes`, `26/26 tests`, `7.22 GiB peak GPU memory`.

> Clean camera accuracy was 38.4 percent and fell to 8.2 percent under blur.
> Actor-box BEV reached only 9.6 percent. Conditional routing used BEV on 21.9
> percent of cases and reported 71.5 percent accepted error at 78.1 percent
> coverage. Because coverage differs, that is not proof of improvement over the
> 75 percent full-coverage camera error.

## 1:29-1:47 - Negative result and diagnosis (18 seconds on camera)

Visual: presenter remains visible beside
`docs/assets/evidence/050b2d9c4bb647b7ab4ee94bdb538e1d_result_case_study.png`.
Label it `OFFICIAL nuScenes INPUT + FROZEN RECORDED SCORES`; zoom from the real
clean mosaic to the blurred condition, the actor-box BEV, and the recorded
decision trace.

> The important result is zero approvals among 64 triggered cases. Camera and
> BEV agreed 45 times, but 41 agreements were wrong. The apparent benefit came
> from abstention, not successful verification. The actor-only BEV lacked maps,
> route, signals, velocity, and history, so its agreement did not earn trust.

## 1:47-1:55 - Takeaway and end card (8 seconds; first 4 on camera)

Visual: presenter for the first sentence, then `video/end.svg` with both author
names and the repository URL.

> A second view is not automatically a safety check; it must demonstrate
> complementary evidence. This is a reproducible negative result, not a vehicle
> safety claim.

## Evidence assets

- `paper/figures/architecture.pdf`: implemented recorded-inference/replay path.
- `paper/figures/accuracy.pdf`: real held-out condition accuracies.
- `paper/figures/feature_ablation.pdf`: measured failure-ranking ablation.
- `paper/figures/trigger_sweep.pdf`: coverage/error/latency trade-off.
- `docs/assets/evidence/*_evidence.png`: genuine official nuScenes inputs joined
  to frozen recorded score rows; source and output hashes are in `provenance.json`.
- `video/title.svg`, `video/negative_result.svg`, `video/end.svg`: vector cards
  generated from recorded diagnostics.
- `docs/measured_run_evidence.md`: exact replay transcript, artifact map, and
  deterministic failure examples.

## Final compliance checks

- [ ] Exported duration is at most 2:00; internal target is at most 1:55.
- [ ] At least 60 full seconds show a real person actively speaking on camera.
- [ ] The visible person is well lit, their face is clear, and their full name is displayed.
- [ ] The video is not passive Zoom slide reading; it uses direct explanation,
  picture-in-picture, genuine terminal execution, and animated evidence crops.
- [ ] Every number matches `docs/measured_run_evidence.md` and the report.
- [ ] Synthetic corruptions are described as controlled corruptions; no generated
  or stock road scene is presented as an experiment sample.
- [ ] The terminal segment is labeled as CPU replay of recorded Qwen scores.
- [ ] Both author names and the GitHub URL appear before the video ends.
- [ ] Upload to public/unlisted YouTube or accessible Google Drive and verify the
  link from a logged-out or permitted SJSU session.
- [ ] Add the verified URL to `paper/main.tex`, README, and the Canvas submission.
