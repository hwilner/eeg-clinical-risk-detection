# Introduction — Paper 3: EEG-Based Dementia and Depression Risk Detection

**Series note:** This is **Paper 3 of 4** in the clinical EEG foundation-model series. **It builds directly on Paper 1** (`eeg-foundation-benchmark`): the frozen encoder, preprocessing, and TUAB abnormality task are inputs. Label mining uses TUEG's clinician text reports, a resource exploited in almost no prior work.

## Background

Cheap, deployable cognitive-risk screening is a major unmet need. TUEG links ~60–70k clinical EEGs to clinician text reports from which dementia- and depression-related labels can be mined with NLP. Label noise is unavoidable and is treated here as a first-class research object (confidence tiers, noise modeling), not hidden. External validation uses open resting-EEG cohorts (OpenNeuro, EMBARC).

## Research questions

1. Can weak labels mined from clinical reports support EEG-based dementia/depression detection?
2. How does the Paper 1 foundation encoder perform vs. training from scratch under weak supervision?
3. Does performance transport to external cohorts?

## Data

| Resource | Scale | Access |
|---|---|---|
| TUEG + text reports | ~60–70k EEGs | Free license |
| OpenNeuro / EMBARC EEG | hundreds | Open / DUA |
| Paper 1 encoder | internal | This series |

## Methods

NLP label extraction with confidence tiers, weak-supervision training, calibration analysis, external transportability evaluation.

## Expected contributions

- The first large-scale weakly-supervised EEG risk-detection study with explicit label-noise treatment.

## Scope and boundary

Planning, software, and synthetic tests live here. Screening research only — no diagnostic claims; noisy-label limitations are stated prominently.
