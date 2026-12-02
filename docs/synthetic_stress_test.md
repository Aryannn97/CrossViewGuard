# Synthetic shared-error stress test

## Why this experiment exists

The first policy demo used hand-set accuracies and independent branch errors conditioned on the same simulated label. That setup made agreement look too good and did not test whether a risk gate could be fit. This stress test makes failure dependence explicit, fits the gate on a separate calibration split, selects score thresholds on validation scenes, and keeps entire scenes together in all splits.

## Reproduce

From the repository root:

```bash
python scripts/run_synthetic_stress_test.py
```

The conditional branch routes each sample through the same `evaluate_guard` function used by the policy module and its unit tests. The script prints a compact table for live inspection and saves the full metrics, test predictions, and plots.

The default run evaluates three shared-error settings (`rho = 0.0, 0.4, 0.8`), with 36 scenes per split and 10 frames per scene. This setting controls both Gaussian-copula dependence between camera/BEV error events and the chance that jointly wrong branches emit the same wrong action. It is not a pure empirical correlation estimate. Camera and BEV error probabilities vary with scene difficulty and corruption severity; confidence becomes less reliable under degradation; measured quality is a noisy corruption proxy. The exact generation rules are in the script. It fits a logistic camera-error gate using synthetic camera confidence and noisy quality. Validation scenes set the top-risk trigger budget near 30% and operating thresholds near 80% coverage. Test labels are used only for final summaries. Confidence intervals resample whole test scenes, not individual frames.

## Observed outputs from the default seed

| Shared-error setting | B1 test coverage / risk | B4 test coverage / risk | B4 BEV trigger rate | Matched-coverage 95% CI for risk difference (B1 − B4) |
|---:|---:|---:|---:|---:|
| 0.0 | 80.3% / 8.3% | 76.7% / 6.5% | 29.7% | [0.3, 2.9] percentage points |
| 0.4 | 80.8% / 11.3% | 78.3% / 8.2% | 30.6% | [1.0, 4.6] percentage points |
| 0.8 | 81.7% / 7.1% | 84.2% / 4.6% | 29.2% | [0.7, 5.2] percentage points |

These particular simulations show modestly lower selective risk for B4 than B1 at test coverage near the validation target, with about 30% of samples triggering BEV. They also show that camera and BEV errors can agree on the same wrong class. The always-on agreement baseline has lower risk than the conditional method here, at the cost of triggering every sample. Do not turn these observations into claims about real VLMs.

Because finite validation and test splits differ, policy test coverages vary around the 80% validation target. The reported risk-difference intervals use **matched test coverage**: B1's highest-confidence camera predictions are ranked to the number of B4 accepted predictions, then both risks are scored. This is a test risk-coverage comparison, not test-label threshold tuning. Intervals are conditional on one simulator seed and its assumptions. `rho` is set by the experimenter and does not estimate real camera/BEV dependence. A positive interval shows behavior under the simulator assumptions; it does not validate those assumptions.

The synthetic failure-detection ablation compares AUROC for confidence alone against a logistic gate using confidence plus the noisy quality feature. At `rho = 0.0`, AUROC is 0.814 versus 0.825; at `rho = 0.4`, 0.768 versus 0.787; and at `rho = 0.8`, 0.839 versus 0.812. This is a useful negative result: a quality feature helps in two generated regimes but hurts in the high-dependence regime, illustrating that feature value is assumption-sensitive. None of these AUROCs is measured on a VLM or image.

## Limitations and allowed interpretation

- All labels, camera/BEV outputs, confidence values, and corruption effects are synthetic.
- The gate is trained on simulated errors. It is not a calibrated estimate for Qwen or any real driving model.
- The quality score is a noisy simulated proxy; it is not calculated from image pixels.
- No camera frames, BEV annotations, VLM inference, GPU latency, memory, vehicle, or real-world safety outcome is measured.
- The simulation is useful to inspect routing, threshold separation, shared-error failure modes, and uncertainty accounting before data integration. It cannot support an empirical-results claim by itself.

Per-scenario metrics, thresholds, test predictions, the risk-versus-error-dependence chart, and risk-coverage curves are in `results/synthetic_stress_test/`. All plots are vector SVG.
