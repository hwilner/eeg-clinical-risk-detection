# Methods — Abnormal-EEG Triage and Clinical Risk Detection

**Audience:** new contributors. What exists, what is planned, which decisions are open (and the rule we will use to close them), plus the hygiene rules that are not negotiable.

## Done

- Planning documents: `docs/` (`INTRODUCTION.md`, `EXTENDED_INTRODUCTION.md`, `METHODS.md`, `RESULTS.md`) and the two committed planning figures under `docs/figures/`.
- Repository checks: `tools/` — the consistency checks for these documents and the mutation harness that proves the checks can fail.
- The code this protocol describes — report mining in `src/` and its synthetic tests in `tests/` — is not yet written; it is the deliverable of issues #8 and #7.
- Open issue backlog: the atomic task map with sizes and dependencies is maintained in the [README](../README.md) table (issues #1–#15).
- Inherited from the companion benchmark (`eeg-foundation-benchmark`): the frozen channel×time patch transformer encoder (MAE-style pretraining on TUEG), preprocessing/windowing pipeline, linear-probe vs. fine-tune evaluation pattern, TUAB task wiring, subject-disjoint split harness, synthetic phase-coupling proof (pretrained AUROC 0.97–1.00 vs. from-scratch 0.47–0.58), and the small real eegmmidb demo.

## Intended

Blocked on the Temple University data-use agreement (DUA) for TUEG/TUAB/TUEV. Once unblocked:

1. Mine dementia/depression mention labels from TUEG clinician reports with confidence tiers; validate against structured fields and quantify label noise as a first-class result (issue #1).
2. Train recording-level TUAB triage and event-level TUEV detection heads on the frozen encoder; fine-tune as comparator; train weakly-supervised risk classifiers on the mined labels (issue #4).
3. Full calibration analysis (reliability diagrams, ECE, calibration slope/intercept) before and after post-hoc recalibration; decision-curve analysis across clinically plausible thresholds.
4. External validation on open EEG cohorts (issue #3), then the results package (issue #2).

## Planned decisions and rationale

**Frozen-encoder probes first, fine-tune as comparator.** Same rationale as the companion benchmark: head-only training measures what pretraining bought; fine-tuning is reported separately so representation quality and adaptation are never conflated.

**Calibration is measured before any utility claim.** Reliability diagrams and ECE on validation data come first; recalibration is fitted on validation only; decision-curve analysis uses the recalibrated probabilities. Raw logits are never presented as risk.

**Label noise is a research output, not a footnote.** The report-mining task ships with an explicit label-quality study (agreement with structured fields, per-confidence-tier noise rates). Weak-label results are reported per confidence tier, never pooled silently.

### Open decision 1: ordinal risk scores vs. binary labels

- *Option A — binary:* abnormal/normal and risk/no-risk classifiers. Simple, directly comparable to TUAB literature [10, 12], easy calibration story.
- *Option B — ordinal:* ordered risk levels (e.g., none / possible / probable) reflecting the graded language of clinical reports. Clinically more natural, uses more of the report information; harder to train and calibrate, and threshold semantics are less standard.
- **Rule:** start with **binary** for all benchmark-facing results (comparability wins). Add an ordinal variant only for the report-mined risk task, and only if the mined labels show a reliable middle tier with ≥15% of positives falling in it; otherwise the middle tier is merged and binary stands.

### Open decision 2: recalibration method — Platt vs. isotonic (vs. temperature)

- *Platt scaling:* fits a 2-parameter logistic map on validation scores. Robust with small validation sets; assumes the miscalibration is roughly sigmoid-shaped.
- *Isotonic regression:* fits any monotone map. Flexible; needs more validation data and can overfit small sets.
- *Temperature scaling:* a 1-parameter special case; preserves ranking exactly and is the standard baseline from Guo et al. [13].
- **Rule:** always report temperature scaling as the floor. If the validation set for the target task has **fewer than ~1,000 labeled recordings, use Platt**; with more, compare Platt vs. isotonic on a held-out validation split and pick whichever gives lower ECE on that split — never on test. Choice is pre-registered in the experiment config before the test set is touched.

## Parametric vs. non-parametric: the decision guide

Same field-wide trap as elsewhere in EEG: windows or events from one patient are correlated. **Rule zero: all uncertainty is computed at the subject (recording-patient) level; events and windows are never treated as independent.**

```mermaid
flowchart TD
    Q1{Comparing two models'<br/>AUROC on the same patients?}
    Q1 -- yes --> Q2{DeLong assumptions plausible?<br/>large n, well-behaved scores}
    Q2 -- yes --> A1[DeLong test]
    Q2 -- no / unsure --> A2[Bootstrap by SUBJECT:<br/>resample patients with replacement]
    Q1 -- no: small n, non-AUROC metric,<br/>or label-noise question --> A3[Permutation test at patient level]
    A1 & A2 & A3 --> R[Report CI + p; n = #subjects, not #windows]
```

Rules:

- **DeLong** for paired AUROC comparisons on TUAB-scale data with well-behaved score distributions; standard and expected by reviewers.
- **Bootstrap by subject** as the default for everything else: ECE differences, net-benefit curves, event-level metrics on TUEV (where event counts per patient are wildly unequal), and any external-cohort comparison.
- **Permutation** for small-n tests, e.g., whether the report-mined labels carry any patient-level signal at all before investing in Option B above.
- If DeLong and the subject bootstrap disagree materially, trust the bootstrap and report both.

## Hygiene rules (non-negotiable)

1. **Subject-wise splits.** No window, event, or report from a test patient in train/validation; The companion benchmark's leakage checks run on every experiment. Weak-label mining is fitted on training-split reports only — the mining rules must never see test reports, or label noise leaks into evaluation.
2. **Pretraining hygiene.** The encoder saw TUEG; overlap between pretraining patients and downstream test patients is flagged and reported, not assumed away.
3. **Calibration before deployment-shaped claims.** Recalibration parameters come from validation folds only; test-set calibration is reported as measured, never "fixed" on test data.
4. **Honest demo caveats.** The companion benchmark's numbers are a synthetic proof plus a small eegmmidb demo; every table here carries a provenance note (synthetic / eegmmidb / TUAB-TUEV-under-DUA). No diagnostic claims, ever — triage ordering only.
5. **Prevalence sensitivity.** Decision curves are re-computed under plausible prevalence shifts, because net benefit at 30% abnormality prevalence says little about a clinic at 60%.

## Definition of done for the paper

Issues #1–#15 closed with: TUAB triage + TUEV event results under the companion benchmark's harness, before/after calibration tables, decision curves with prevalence-shift sensitivity, the label-noise study, external-cohort transportability results, and the calibration/utility module packaged for reuse by the fairness and generalizability audit (`eeg-fairness-generalizability-audit`).

## Evaluation protocol detail

For contributors implementing the issues above, the intended scoring loop is as follows. TUAB triage is scored at recording level: one abnormality probability per recording, thresholded only at analysis time. TUEV event detection is scored per second against the six event types, with event-level (not just window-level) matching so a model that fires near an event but not on it is not silently credited. All probabilities — both tasks — pass through the calibration stage before any downstream utility computation.

The calibration stage produces four artifacts per model: a reliability diagram (predicted confidence vs. observed frequency in bins), the ECE number, calibration slope and intercept from a logistic recalibration of observed outcomes on predicted logits (slope far from 1 flags over- or under-confidence), and the post-repair versions of all three. Decision curves are then computed on the recalibrated probabilities across a threshold range chosen to be clinically plausible for triage (roughly 5–50% risk thresholds, since nobody pulls a study to the front of the queue at 90% certainty requirements), with treat-all and treat-none curves always drawn for reference. Curves are re-computed at shifted prevalences (e.g., half and double the observed abnormality rate) because net benefit is prevalence-sensitive and clinics differ.

## Baselines and comparators

Under the identical harness: (1) an EEGNet-style from-scratch convolutional baseline [16]; (2) a reimplementation of the TUAB pathology pipeline of Gemein et al. [10] as the literature reference point (~85% balanced accuracy); (3) published foundation encoders (BIOT, EEGPT, LaBraM [6–8]) under identical preprocessing; and (4) the frozen companion-benchmark encoder with head-only training, with the fine-tuned encoder as the upper-bound comparator. Hyperparameters are frozen from validation results before any test pass.

## Risks and how we handle them

- **Report-mining failure modes.** Negation and hedging are the classic clinical-NLP traps ("no evidence of seizure" must not yield a seizure label). The mining pipeline includes a dedicated negation pass, and 100 mined labels per confidence tier are hand-checked before any classifier is trained on them.
- **Calibration repair overfitting.** Isotonic regression on a small validation set can *look* better on validation and be worse on test; hence the decision rule above capped by validation-set size, and the pre-registered choice.
- **TUAB label provenance.** TUAB labels derive from reports, not re-review; the label-quality caveats from [10, 12] are carried into every table caption.
- **TUEV class imbalance.** Some event types are rare; per-event metrics are reported individually, never pooled into a single "event detection" number that hides a failed class.
- **Negative results.** "Foundation probabilities are miscalibrated and cheap recalibration does not fix them" is a publishable, useful answer; the harness measures it as carefully as a success.

## Contributor workflow notes

- **Config-first experiments.** Every run is described by a versioned config (encoder checkpoint, head, task, recalibration method with its selection rule, thresholds). No number enters the manuscript unless it regenerates from a committed config.
- **Test-set discipline.** The test pass runs once per model family after recalibration choices are pre-registered from validation data. Any forced re-run is logged with its reason in the results package.
- **Where new code goes.** Report-mining and weak-label utilities in `src/`, each with a synthetic test in `tests/` (e.g., mining a planted label out of templated fake reports, including negations) before it touches real reports.
- **Hand-labeling protocol.** The 100-per-tier label audit is done by two reviewers with a written rubric; disagreements are adjudicated and the rubric is versioned alongside the code, because the label-noise numbers are only as credible as the audit that produced them.
- **Issue etiquette.** When an open decision on this page is resolved, this file is edited in the same commit as the implementing code and linked from the closing issue comment.
