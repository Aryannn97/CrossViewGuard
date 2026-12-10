# CrossViewGuard narrated screen recording

**Target duration: 1:55 (115 seconds).** Export below this internal cap; the
course hard limit is 2:00. Use the real cached nuScenes results throughout.
Record both teammates if practical; Aryan can narrate the whole script if a
joint recording cannot be coordinated. The speaker split below is a proposal,
not a claim that recording has occurred.

## 0:00-0:12 - Hook - Aryan

Visual: project name and both authors, then large `41 / 45 wrong agreements`.
Do not show an invented road scene. Use the actual terminal/figure evidence.

> Two models can agree and still be wrong. CrossViewGuard asks whether a
> bird's-eye-view second opinion can help a driving vision-language model know
> when to abstain.

## 0:12-0:32 - Pipeline - Harshit

Visual: `paper/figures/architecture.pdf`, cropped to the pipeline. Highlight
separate recorded inference and CPU policy replay. Keep labels readable.

> Our pilot uses frozen Qwen, six camera views, and a top-down image of annotated
> actor boxes. An error-risk gate chooses which camera decisions need checking.
> Agreement and sufficient BEV confidence permit acceptance; otherwise the
> system abstains.

## 0:32-0:52 - Reproducible command - Aryan

Visual: a real terminal recording from the repository root:

```powershell
.\.venv\Scripts\python.exe scripts\run_local_demo.py
```

> This local command refits the gate and regenerates evaluation, ablations, and
> vector plots from committed model scores. It runs on CPU. It does not rerun
> Qwen. The output also records the source-score hash for traceability.

Record the command beforehand. If it exceeds this slot, use a clearly labeled
accelerated segment or cut from command launch to completion; do not present
an edited sequence as a real-time latency measurement. Use the summary output
at a large terminal font and hide irrelevant desktop content.

## 0:52-1:16 - Measured results - Harshit

Visual: `paper/figures/accuracy.pdf`, then B0/B4 rows in the terminal or report.
On screen: `73 keyframes / 2 test scenes`, `weak motion-proxy labels`.

> On seventy-three held-out keyframes from two scenes, clean camera accuracy is
> thirty-eight percent, dropping to eight percent under blur. Actor-box BEV
> reaches ten percent. Conditional routing has seventy-one-point-five percent
> accepted error at seventy-eight-point-one percent coverage. Those are weak
> results, with different coverage from forced prediction.

## 1:16-1:39 - Central negative result - Harshit

Visual: `BEV approvals 0 / 64`, then `Wrong agreements 41 / 45`. Show the
matching terminal lines. Briefly highlight the actor-only input in the diagram.

> The key finding is zero BEV approvals among sixty-four triggered cases.
> Camera and BEV agree forty-five times, but forty-one agreements are wrong.
> B4's lower accepted error comes from gate-based abstention. In this pilot,
> the verifier adds cost without validating a decision.

## 1:39-1:55 - Limits and takeaway - Aryan

Visual: `2 test scenes | proxy labels | actor boxes only`, followed by both
names and `github.com/Aryannn97/CrossViewGuard`. Keep the URL visible to the end.

> These are weak motion labels, only two test scenes, and actor boxes without
> maps or history. This is a reproducible negative result, not a safety claim.
> A second view must demonstrate useful evidence before its agreement deserves trust.

## Recording and delivery checks

- Rehearse with a timer; shorten wording if a speaker cannot finish comfortably.
  Timestamps are editing targets, not verified narration duration.
- Use committed/reviewed vector figures and one genuine terminal recording.
  The manuscript and recording must use the same frozen score evidence.
- No synthetic result is needed. If a synthetic script is shown, label the
  entire segment `SYNTHETIC DEMONSTRATION` and separate it from real results.
- Avoid an artificial voice impersonating either teammate. Record genuine
  narration and credit the actual speakers.
- Measure the final exported media duration; enforce <=115 seconds internally.
- Upload unlisted/public to YouTube or to Google Drive with appropriate link/SJSU
  access, and verify viewing in a separate logged-out/permitted session.
- Add that real URL to the report header, README and submission text. Until
  then, the paper remains a review draft and the video deliverable is pending.
