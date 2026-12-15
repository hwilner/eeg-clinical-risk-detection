# EEG Clinical Risk Detection (Paper 3)

This independent research repository plans and tracks EEG-based detection of dementia and depression risk using the Paper 1 encoder, with labels mined from TUEG clinical reports and external validation.

## Series position

This is **Paper 3** of the clinical EEG foundation-model series (4 papers). **It builds on Paper 1** (`eeg-foundation-benchmark`): the frozen encoder and preprocessing pipeline are its inputs. NLP-mined report labels are validated against Paper 1's TUAB task.

## Introduction

Clinical EEG reports contain expert impressions — mentions of cognitive decline, dementia, or depression — that are not captured by structured metadata. This project asks whether those impressions, mined with NLP and treated as *weak labels*, are sufficient to train risk-detection classifiers on top of a frozen EEG foundation encoder, and whether the result transports to external cohorts. Label noise is treated as a core research theme, not a footnote. The full background, research questions, and data description are in [docs/INTRODUCTION.md](docs/INTRODUCTION.md).

![The frozen encoder plus clinician-report label mining turn the EEG reading queue into an automated triage that flags abnormal recordings and clinical risk.](docs/figures/01-concept-schematic.png)

*Figure 1: The frozen encoder plus clinician-report label mining turn the EEG reading queue into an automated triage that flags abnormal recordings and clinical risk. (Committed planning illustration; see [`docs/figures/`](docs/figures/).)*

## Extended introduction

The extended introduction covers the prior-work gap (structured EEG labels vs. free-text clinical impressions), the case for weak supervision on a frozen encoder rather than end-to-end retraining, the role of label-noise quantification as a first-class research question, and the external-validation design on open EEG cohorts. See [docs/EXTENDED_INTRODUCTION.md](docs/EXTENDED_INTRODUCTION.md) and the editable Mermaid of the planned pipeline in [docs/figures/](docs/figures/).

## Materials and methods

In brief: (1) mine dementia/depression labels from TUEG clinician reports with versioned NLP extraction rules, developed against synthetic/de-identified fixture reports until TUEG access is confirmed; (2) assign confidence tiers and validate a manual sample against structured fields, publishing per-tier label-noise estimates in-repo; (3) train noise-aware risk classifiers on the frozen Paper 1 encoder against a pre-registered noise model and evaluation split, reporting calibration alongside discrimination; (4) evaluate transportability on OpenNeuro/EMBARC cohorts that remain untouched until the model is frozen. The full protocol is in [docs/METHODS.md](docs/METHODS.md).

The plan is tracked as atomic GitHub issues with dependency notes:

| # | Task | Size | Depends on |
|---|---|---|---|
| #1 | Mine weak clinical labels from TUEG reports (umbrella) | L | `eeg-foundation-benchmark` TUEG license + preprocessing (external) |
| #8 | Implement versioned NLP label extraction from TUEG reports | S | external TUEG license + preprocessing |
| #6 | Confidence tiers and manual validation sample for mined labels | S | #8 |
| #5 | Publish label-noise estimates in-repo | XS | #6 |
| #4 | Weakly-supervised risk classifier training (umbrella) | L | #1; `eeg-foundation-benchmark` encoder (external) |
| #10 | Pre-register noise model and evaluation split | XS | #1; external encoder |
| #7 | Implement noise-aware training on frozen encoder | S | #10 |
| #9 | Run weakly-supervised vs from-scratch comparison with calibration | S | #7 |
| #3 | External validation on open EEG cohorts (umbrella) | M | #4 |
| #13 | Run transportability evaluation on OpenNeuro/EMBARC cohorts | S | #4 |
| #15 | Degradation analysis with hypothesized causes | XS | #13 |
| #2 | Assemble results package and manuscript outline (umbrella) | L | #3 |
| #11 | Figure scripts for results package | S | #3 |
| #12 | Reproducibility re-run of tables and figures | XS | #11 |
| #14 | Draft manuscript outline | XS | #11 |

Dependency chains: external(Paper 1 encoder/license) → #1 → #4 → #3 → #2; #8 → #6 → #5; #10 → #7 → #9; #13 → #15; #11 → {#12, #14}.

## Results

Paper-style results are tracked in [docs/RESULTS.md](docs/RESULTS.md): a completed repository-status table, pre-registered captioned result-table shells linked to the issues that authorize them (#5, #9, #13, #15, #12), committed planning figures, and a validation record. No empirical result tables exist yet — the repository is at the planning stage and the label-mining/training chain is blocked on the Paper 1 encoder and TUEG access.

## Research plan

| Planned work | Expected outcome |
|---|---|
| NLP mining of TUEG clinician text reports for dementia/depression labels | Versioned weak-label set with confidence tiers. |
| Weak-label quality study vs. structured fields | Label-noise quantification (a research theme, not a footnote). |
| Train risk classifiers on Paper 1 encoder | Detection performance with calibration. |
| External validation (OpenNeuro / EMBARC EEG) | Transportability report. |

**Current status:** planning stage; blocked on Paper 1 encoder; label noise is an acknowledged core limitation.

## Repository layout

| Path | Contents | Status |
|---|---|---|
| `README.md` | This file. | Committed |
| `docs/` | Research status, methods scope, results tracking, and contribution guidance. | Committed |
| `src/` | Report-mining, weak-label, and risk-classification utilities. | Planned — deliverable of issues #8 and #7 |
| `tests/` | Synthetic/fixture tests. | Planned — accompany first code (issues #8, #7); run with `python -m pytest -q` once committed |
| `configs/` | Pre-registered training configuration. | Planned — deliverable of issue #10 |
| `results/` | Committed result tables. | Planned — deliverable of issues #9 and #13 |
| `tools/` | Repository consistency checks and their mutation harness. | Committed |

## Checks

The documents of this repository make claims that a machine can check: what
the repository contains, what Figure 1 shows, and what the worked examples
add up to. The checks live in `tools/` and use the standard library only.

| Command | What it does |
|---|---|
| `python tools/check_docs_consistency.py` | Runs every consistency check against the tracked files. |
| `python tools/check_guards.py` | Mutates the documents one defect at a time and requires the checks to catch each one. |

The first command exits 0 when every check passes, 1 when a claim is wrong,
and 2 when a claim could not be verified at all: a check that cannot run
never reports success. The second command is the proof that the checks can
fail; a mutation that changes nothing is reported as a failure of the
harness rather than as a pass.

## Keywords

EEG, dementia, depression, clinical NLP, weak supervision, foundation models, reproducible research.

## Documentation

- [Introduction for new readers](docs/INTRODUCTION.md)
- [Extended introduction](docs/EXTENDED_INTRODUCTION.md)
- [Materials and methods](docs/METHODS.md)
- [Results tracking](docs/RESULTS.md)
- [Verification record](docs/VERIFICATION.md)
