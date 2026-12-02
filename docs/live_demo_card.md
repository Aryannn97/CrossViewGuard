# Tomorrow's live demo run card

This is a 4-minute speaking/demo outline for a two-person team. It is a cue sheet, not a slide deck. Use your own words and label every reported result **synthetic**.

## Before class

From the repository root, run:

```bash
python scripts/run_synthetic_stress_test.py
```

It finishes in a few seconds on CPU and prints a compact summary. It rewrites the reproducible artifacts under `results/synthetic_stress_test/`. Keep these two vector plots ready to open:

- `results/synthetic_stress_test/risk_by_error_dependence.svg`
- `results/synthetic_stress_test/risk_coverage_rho_0.4.svg`

The script exercises the same `evaluate_guard` policy function covered by the existing unit tests. Do not describe the generated samples as Qwen outputs, DriveBench data, nuScenes data, or vehicle results.

## Four-minute flow

| Time | Speaker / goal | Key content |
|---|---|---|
| 0:00-0:40 | Aryan: problem and scope | Driving VLM answers may remain plausible when camera evidence is degraded. The research question is whether a second view should be used only for high-risk cases. This is offline research, not vehicle control. |
| 0:40-1:20 | Harshit: method | Camera action and a risk gate; low estimated risk accepts the camera action; high risk requests a BEV opinion; disagreement or low verifier confidence abstains. Show the code's run command. |
| 1:20-2:40 | Harshit: experiment/result | Scene-disjoint calibration/validation/test simulation; quality-aware logistic gate; confidence-only baseline; three shared-error settings; thresholds selected before test scoring. At rho=0.4, B4 has 78.3% coverage, 8.2% selective risk, and 30.6% simulated BEV calls; B1's risk at matched coverage is 10.6%. |
| 2:40-3:25 | Both: diagnosis | Quality raises synthetic failure AUROC from 0.768 to 0.787 at rho=0.4, but reduces it from 0.839 to 0.812 at rho=0.8. Always-on agreement has lower simulated risk but uses BEV for all samples. |
| 3:25-4:00 | Harshit: limitations / next step | All outputs are simulated. No VLM, licensed driving data, BEV rendering, GPU profile, or safety outcome was measured. The next gate is Aryan's check for accessible DriveBench images and exact nuScenes matches. |

## If asked about validity

Say: “These numbers validate our simulator and policy plumbing under stated assumptions. They do not establish a real VLM performance improvement. Our main result so far is the sensitivity and failure analysis; a paired real-data pilot remains the next step.”

Do not claim the proposal's 20% target, 95% clean-retention target, or latency target has been met. None of those claims has been measured on real model outputs.
