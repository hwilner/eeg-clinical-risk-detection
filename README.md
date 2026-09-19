# EEG Clinical Risk Detection (Paper 3)

This independent research repository plans and tracks EEG-based detection of dementia and depression risk using the Paper 1 encoder, with labels mined from TUEG clinical reports and external validation. It provides clinical-evaluation utilities for transparent review and extension.

## Series position

This is **Paper 3** of the clinical EEG foundation-model series (4 papers). **It builds on Paper 1** (`eeg-foundation-benchmark`): the frozen encoder and preprocessing pipeline are its inputs. NLP-mined report labels are validated against Paper 1's TUAB task.

## Research plan

| Planned work | Expected outcome |
|---|---|
| NLP mining of TUEG clinician text reports for dementia/depression labels | Versioned weak-label set with confidence tiers. |
| Weak-label quality study vs. structured fields | Label-noise quantification (a research theme, not a footnote). |
| Train risk classifiers on Paper 1 encoder | Detection performance with calibration. |
| External validation (OpenNeuro / EMBARC EEG) | Transportability report. |

**Current status:** planning stage; blocked on Paper 1 encoder; label noise is an acknowledged core limitation.

## What is included

| Path | Contents |
|---|---|
| `src/` | Report-mining, weak-label, and risk-classification utilities. |
| `tests/` | Synthetic tests. |
| `docs/` | Research status, methods scope, and contribution guidance. |

## Use and validation

```bash
python -m pytest -q
```

## Keywords

EEG, dementia, depression, clinical NLP, weak supervision, foundation models, reproducible research.

## Documentation

- [Introduction for new readers](docs/INTRODUCTION.md)
