# Team contributions

CrossViewGuard is a two-person project by **Harshit Jangam** and
**Aryan Manish Dandwekar**. This record maps the repository history to concrete
artifacts. It summarizes work already present in Git; it does not assign credit
for uncommitted or future work.

The repository-level [`.mailmap`](.mailmap) unifies Aryan's university and
GitHub-generated commit addresses under one contributor identity. It does not
rewrite or conceal the original commits.

## Harshit Jangam

- Implemented and tested the score evaluator, selective routing policy,
  calibration-split error-risk gate, and synthetic stress studies
  (`src/`, `scripts/evaluate_scores.py`, `scripts/run_synthetic_*.py`, `tests/`;
  representative commits `8c52e80`, `877e639`, `1d89d1e`).
- Established real-data feasibility and implemented the nuScenes-mini
  camera/actor-BEV frozen-Qwen pilot, weak future-motion labels, deterministic
  scene splitting, corruptions, and inference export
  (`scripts/run_nuscenes_bev_pilot.py`, `docs/nuscenes_bev_pilot.md`;
  commits `b3f00bb`, `5672f8b`, `0f40899`).
- Ran and recorded the expanded 364-keyframe study and built the post-hoc
  ablation, matched-coverage, verifier, and routing-sweep analyses
  (`results/nuscenes_bev_pilot_full_mini/`,
  `scripts/analyze_nuscenes_ablation.py`; commits `88fde33`, `a374b79`).
- Added genuine nuScenes qualitative evidence with source/output hashes,
  rubric-aligned evidence mapping, and the readable clean/blur/BEV failure
  trace (`scripts/export_nuscenes_evidence.py`, `docs/assets/evidence/`;
  commits `264c88d`, `e00824a`).
- Led technical integration, reproducibility checks, branch integration, and the
  methodology/results accuracy review (`ce9a1f3`, `79c2193`, `9245fd8`).

## Aryan Manish Dandwekar

- Created the initial project scope, proposal, literature survey, novelty
  audit, architecture concept, package skeleton, and routing-policy foundation
  (`proposal/`, `docs/literature_survey.md`,
  `docs/ai_novelty_feasibility_audit.md`, `src/crossviewguard/decision.py`;
  commits `b5826cb`, `38b4693`).
- Produced the first complete conference-style negative-results report and its
  source sections, bibliography, vector figures, failure analysis, delivery
  plan, checklist, and video storyboard (`paper/`, `video/`,
  `docs/pilot_failure_analysis.md`; commit `aa736fd`).
- Added the fail-closed recorded-score provenance verifier, split/accounting
  regressions, repository audit, and refreshed documentation
  (`scripts/verify_recorded_provenance.py`, `tests/test_recorded_provenance.py`,
  `docs/submission_audit.md`; commit `2655e18`).
- Owns final narrative review, references, video recording/editing/upload, and
  final-link publication. Those human-dependent items are recorded as pending
  until the corresponding commits and accessible URL exist.

## Joint review and final delivery

- Both authors are responsible for factual accuracy, academic integrity,
  final paper approval, and verifying that the report, repository, and video
  links submitted to Canvas are accessible.
- The frozen model scores are historical experiment evidence. CPU replay and
  derived tables do not constitute fresh model inference.
- Commit counts are not used here as a proxy for effort; the file/commit mapping
  above is the auditable contribution record.
