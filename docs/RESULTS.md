# Results — EEG Clinical Risk Detection

Paper-style results tracking for this repository. Completed tables report only what is verifiable from committed artifacts; pre-registered tables are structural placeholders whose captions and columns are fixed in advance, each linked to the issue that authorizes filling it. No number may be entered into a pre-registered table except by the authorizing issue, and null or negative results are reported, not omitted (see `docs/METHODS.md`).

## 1. Completed tables

**Table 1. Repository component status as of 2026-11-21 (planning stage).**

| Component | Status | Deliverable of |
|---|---|---|
| Documentation (`docs/INTRODUCTION.md`, `docs/EXTENDED_INTRODUCTION.md`, `docs/METHODS.md`, `docs/VERIFICATION.md`, `docs/figures/`) | Committed | — |
| Repository consistency checks (`tools/`) | Committed | Issue #18 |
| NLP label-extraction pipeline (`src/`) | Not started — blocked on `eeg-foundation-benchmark` TUEG license + preprocessing | Issue #8 |
| Confidence tiers + manual validation sample | Not started — blocked on #8 | Issue #6 |
| Label-noise estimates (`docs/LABEL_NOISE.md`) | Not started — blocked on #6 | Issue #5 |
| Pre-registered training plan (`docs/ANALYSIS_PLAN.md`, `configs/`) | Not started — blocked on #1 + the companion-benchmark encoder | Issue #10 |
| Noise-aware / from-scratch training arms (`src/`) | Not started — blocked on #10 | Issue #7 |
| Result tables (`results/`) | Not started — blocked on #7 | Issue #9 |
| External transportability tables (`results/`) | Not started — blocked on #4 | Issue #13 |
| Figure scripts (`figures/` or `src/figures/`) | Not started — blocked on #3 | Issue #11 |

*Caption: Component-by-component status of the repository at the planning stage. No empirical results exist yet; every empirical component is blocked on the companion-benchmark encoder and/or TUEG access, as recorded in the issue backlog (#1–#15).*

## 2. Pre-registered result tables (shells)

The following tables are registered in advance with fixed captions and columns. They remain empty until the linked issue is completed; the issue number is part of the registration.

**Table 2. Per-tier label-noise estimates for NLP-mined clinical labels.** *(Authorized by issue #5; depends on #6 → #8 → external TUEG access.)*

| Label | Confidence tier | n in validation sample | Estimated noise rate | Inter-rater statistic |
|---|---|---|---|---|
| — | — | — | — | — |

*Caption: Per-label, per-confidence-tier noise rates derived from the manual validation sample of mined labels against structured TUEG fields, with inter-rater statistics. Methodology notes to be committed as `docs/LABEL_NOISE.md` (issue #5).*

**Table 3. Weakly-supervised vs from-scratch risk detection with calibration.** *(Authorized by issue #9; depends on #7 → #10 → #1.)*

| Model arm | AUROC | AUPRC | ECE | Calibration-curve reference |
|---|---|---|---|---|
| Frozen-encoder, noise-aware | — | — | — | — |
| From scratch | — | — | — | — |

*Caption: Discrimination and calibration of the noise-aware frozen-encoder classifier versus training from scratch on the pre-registered evaluation split (issue #10). Calibration is reported alongside discrimination per the acceptance criteria of issues #4 and #9. Screening research only; no diagnostic claims.*

**Table 4. External transportability to OpenNeuro/EMBARC cohorts.** *(Authorized by issue #13; depends on #4.)*

| Cohort | n | AUROC | AUPRC | ECE | Notes on cohort shift |
|---|---|---|---|---|---|
| — | — | — | — | — | — |

*Caption: Performance of the frozen risk classifier applied untouched to external EEG cohorts, using the pre-registered metrics. External cohorts remain untouched until the model is frozen (issue #13 acceptance criterion).*

**Table 5. Internal-to-external degradation with hypothesized causes.** *(Authorized by issue #15; depends on #13.)*

| Metric | Internal | External | Delta (with uncertainty) | Hypothesized causes |
|---|---|---|---|---|
| — | — | — | — | — |

*Caption: Performance degradation from the internal evaluation split to external cohorts, with uncertainty and hypothesized causes (montage shift, population shift, labeling differences) as an analysis note committed under `docs/` (issue #15).*

## 3. Figures

| Figure | Description | Status |
|---|---|---|
| Figure 1 | The frozen encoder plus clinician-report label mining turn the EEG reading queue into an automated triage that flags abnormal recordings and clinical risk. (`docs/figures/01-concept-schematic.png`) | Committed (planning figure) |
| Figure 2 | Data-collection diagram (`docs/figures/02-data-collection.png`) | Committed (planning figure) |
| Figures 3+ | Result figures for the results package, one script per figure regenerating from committed results | Planned — deliverable of issue #11, blocked on #3 |

## 4. Validation record

**Table 6. Validation and test record.**

| Date | Scope | Branch | Outcome |
|---|---|---|---|
| 2026-11-21 | Programme-standards audit + documentation restructure (this file, README paper sections) | main | Docs-only commits; no code or test suite committed — nothing to run |
| 2026-12-15 | Repository consistency checks and their mutation harness (issues #16–#18), run locally and in a fresh clone of main | main @ `9b58794` | 31 checks pass; 31 of 31 mutations applied and caught — see `docs/VERIFICATION.md` |
| 2026-12-15 | The same two commands in continuous integration | main @ `9b58794` | Run 49487750829 green: the checks on Python 3.10, 3.11 and 3.12, and the mutation harness |
| — | Reproducibility re-run of tables and figures from a clean checkout | — | Deferred — deliverable of issue #12, blocked on #11 |
| — | Synthetic smoke test of training arms | — | Deferred — acceptance criterion of issue #7; no `src/` or `tests/` committed yet |

*Caption: Record of validation activity. Heavy compute (TUEG mining, training runs, external-cohort evaluation) is deferred: it needs the companion-benchmark encoder artifact and TUEG data access (external dependency, issue #1).*
