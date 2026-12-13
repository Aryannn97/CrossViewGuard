# CrossViewGuard: 2-minute video script (final)

**Target 1:50. Hard limit 2:00.** About 255 spoken words at a relaxed ~140 wpm.
**Full-face, full-screen time: 0:00-0:45 and 1:28-1:50 = 67 seconds.**
That clears the 60-second rule without counting any picture-in-picture.

Every number below matches the final report. Every image shown is a genuine
nuScenes input or a figure generated from recorded scores.

## Before you record

- 1080p, face lit from the front (window or lamp behind the camera, never behind you).
- Frame head and shoulders, eyes on the lens, not the screen.
- Lower third on screen the whole time you are visible: **Harshit Jangam | CrossViewGuard | SJSU CMPE 249**.
  If Aryan speaks any part, swap the name for his segment.
- Read the script twice out loud with a timer before recording. If you run over 1:55, cut the line marked *(cut first)*.
- Record the face segments and the screen segments separately; it makes editing far easier.

---

## 0:00-0:08 | Cold open (full face)

**Screen:** you, full screen. At 0:05 a single caption pops in: `41 of 45 agreements were wrong`.

> Two AI models looked at the same street, agreed on what the car should do, and were both wrong. That happened forty-one times out of forty-five.

## 0:08-0:45 | The problem and the idea (full face)

**Screen:** you, full screen. Two small labels slide in beside you as you say them: `CAMERA VIEW`, `BIRD'S-EYE VIEW`.

> Driving vision-language models can sound confident even when the camera is blurred, dark, or partly missing. We built CrossViewGuard to test a simple safety idea. When the camera answer looks risky, ask a second view of the scene, a bird's-eye map of the surrounding vehicles, to check it. If the two agree, accept. If not, refuse to answer.
>
> The real question was whether that second view actually adds evidence, or just adds a second opinion.

## 0:45-1:00 | What we ran (picture-in-picture, face ~30% of frame)

**Screen:** `paper/figures/real_scene_1077.pdf`, full page. Slow zoom from the clean mosaic to the blurred one, then to the BEV on the right.

> We ran a frozen Qwen vision-language model on three hundred sixty-four real nuScenes frames, under clean, blurred, low-light and lost-camera conditions, plus that bird's-eye view. These are the actual images the model saw.

## 1:00-1:12 | It runs (picture-in-picture)

**Screen:** terminal, large font. Run `python scripts/run_local_demo.py`; cut straight to the finished summary table. Small label: `CPU REPLAY OF RECORDED SCORES`.

> Everything replays on a laptop CPU from the recorded scores, so anyone can reproduce every number in the paper with one command.

## 1:12-1:28 | The finding (picture-in-picture)

**Screen:** `paper/figures/confidence_distribution.pdf`. Highlight the red 0.600 line, then the cluster of bars far to the left of it. Then cut to `paper/figures/real_scene_1100.pdf` and zoom on the BEV answer `ACCELERATE`.

> Here is why it failed. The checker needed sixty percent confidence to approve anything. The model never got above forty-nine percent, on any frame. And when the two views did agree, it was because both had collapsed to the same answer: accelerate. *(cut first:)* Even on a scene where every frame was labelled stop.

## 1:28-1:50 | Takeaway (full face)

**Screen:** you, full screen. At 1:45 fade to `video/end.svg` with both names and the GitHub link.

> So the small improvement we measured came from the system refusing to answer, not from the second view, and a statistical test says even that could be chance. The lesson: two models agreeing is only evidence if they could have disagreed. That is a result we can actually defend, and every number is in the repo.

---

## Final checks before upload

- [ ] Exported length at most 2:00 (aim 1:50).
- [ ] At least 60 seconds of your face, full screen, actively speaking. (Planned: 67 s.)
- [ ] Full name visible on screen whenever you are.
- [ ] No stock or AI-generated road footage. Only the nuScenes panels and generated figures.
- [ ] Terminal segment labelled as CPU replay of recorded scores.
- [ ] Both author names and the GitHub URL on the end card.
- [ ] Upload as YouTube Unlisted (or Drive, "anyone with the link"). Open the link in a private window to confirm it plays.
- [ ] Paste the URL into `paper/main.tex` (the `Video:` line), README, and the Canvas comment box.
