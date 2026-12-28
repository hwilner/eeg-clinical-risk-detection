# Introduction — Abnormal-EEG Triage and Clinical Risk Detection with Foundation Encoders

This work builds directly on the companion benchmark (`eeg-foundation-benchmark`): the frozen encoder, preprocessing, and TUAB abnormality task are inputs. Label mining uses TUEG's clinician text reports, a resource exploited in almost no prior work.

![The frozen encoder plus clinician-report label mining turn the EEG reading queue into an automated triage that flags abnormal recordings and clinical risk.](figures/01-concept-schematic.png)

*Figure 1: The frozen encoder plus clinician-report label mining turn the EEG reading queue into an automated triage that flags abnormal recordings and clinical risk. (Committed planning illustration; the editable Mermaid of the planned pipeline is [figures/concept_figure.md](figures/concept_figure.md).)*

## Background

Clinical EEG is inexpensive, portable, and ubiquitous, but its interpretation is a scarce expert resource. Routine studies must be read by trained neurophysiologists, backlogs are common, and abnormal recordings — which may indicate epilepsy, encephalopathy, or elevated risk of cognitive and psychiatric disease — compete for attention with normal ones [1]. A reliable automated *triage* layer that flags abnormal EEGs and stratifies clinical risk could shorten time-to-read for the studies most likely to change management. This is a different goal from diagnosis: triage systems must be well calibrated and must justify their predictions in terms of clinical utility, not just discrimination.

Machine learning for EEG pathology has a real but narrow track record. Convolutional decoders of raw EEG established that end-to-end learning is feasible [2], and the TUH Abnormal EEG Corpus (TUAB) — a curated subset of the Temple University Hospital EEG Corpus (TUEG, >60,000 clinical recordings [1]) with expert normal/abnormal labels [12] — enabled the benchmark result of Gemein et al., who showed that deep networks decode EEG pathology at roughly 85% balanced accuracy and, strikingly, that models trained on TUAB learn age- and pathology-related structure [10]. Event-level labels from the TUH EEG Events Corpus (TUEV) offer finer granularity: spikes, periodic discharges, and other patterns that drive the abnormal reading [1]. Reviews of the broader EEG deep-learning literature caution that many results do not replicate across sites and preprocessing choices [3, 4].

Foundation models change the equation. Encoders pretrained self-supervised on TUEG — via contrastive learning [9], cross-dataset tokenization [6], or masked modeling [7, 8, 11] — inherit the pretraining paradigm of BERT [5]: learn general representations from massive unlabeled data, then adapt with few labels. The companion benchmark produced exactly such an encoder and a reproducible harness on TUAB/TUSZ/TUEV. What remains untested is whether these representations produce predictions that are *clinically usable*: discrimination metrics such as AUROC say nothing about whether predicted risks match observed frequencies (calibration) or whether acting on the model improves net clinical benefit (decision-curve analysis). Modern neural networks are known to be miscalibrated out of the box [13], and calibration is widely regarded as the Achilles heel of predictive analytics in medicine [14]. Decision curve analysis provides the standard framework for quantifying net benefit across threshold probabilities [15].

## Prior work and gap

Prior abnormal-EEG work is dominated by from-scratch classifiers on TUAB [10, 12] and event detectors on TUEV [1]. Foundation-model papers evaluate on TUAB among other tasks [6–9, 11] but report only discrimination metrics. Three gaps motivate this work: (1) no study jointly evaluates recording-level abnormality triage and event-level risk detection with pretrained representations under one protocol; (2) calibration of EEG pathology models — before and after post-hoc recalibration — is essentially unreported; and (3) no EEG triage study quantifies clinical utility with decision-curve analysis, leaving the "would this help a clinician?" question unanswered.

## Research questions

1. How well do the companion benchmark's pretrained representations support abnormal-EEG triage (TUAB) and event-level risk detection (TUEV) versus from-scratch baselines [2, 10, 16]?
2. Are foundation-model probability estimates calibrated, and how much do recalibration methods (Platt scaling, isotonic regression, temperature scaling [13]) improve them?
3. Under decision-curve analysis [15], across which threshold-probability ranges does model-guided triage yield positive net benefit over treat-all and treat-none strategies?
4. Does clinical utility persist under realistic prevalence shifts and on event-level (rather than recording-level) predictions?

## Data

| Resource | Content | Scale | Access |
|---|---|---|---|
| Frozen encoder + harness (`eeg-foundation-benchmark`) | Frozen TUEG-pretrained representations | internal | Companion repository |
| TUAB [10, 12] | Expert normal/abnormal recording labels | ~3,000 recordings | Free academic license |
| TUEV [1] | Six event types at 1-s resolution | ~500 recordings | Free academic license |
| TUEG + clinician reports [1] | Unlabeled EEG; text reports for risk-label mining | ~60,000+ recordings | Free academic license |

![Data collection and measurement workflow: clinician text reports accompanying TUEG recordings are mined for labels, linking each recording to diagnostic text](figures/02-data-collection.png)

*Figure 2: Data-collection workflow — clinician text reports accompanying TUEG recordings are mined for labels, linking each recording to diagnostic text.*

## Methods

Classification heads are trained on the frozen companion-benchmark encoder for (a) recording-level abnormal/normal triage on TUAB and (b) event-level detection on TUEV; full fine-tuning is a comparator. Weak labels mined from TUEG clinician reports with confidence tiers provide an additional risk-detection task, with label noise treated explicitly. Calibration is assessed with reliability diagrams, expected calibration error, and calibration slope/intercept [14]; recalibration uses temperature scaling, Platt scaling, and isotonic regression fitted on validation data only [13]. Clinical utility is quantified with decision-curve analysis across clinically plausible threshold ranges [15], with net benefit reported alongside sensitivity/specificity at operating points relevant to triage (e.g., high-sensitivity rule-out). All evaluation follows the companion benchmark's subject-disjoint harness with bootstrap confidence intervals; baselines include EEGNet [16], the TUAB pathology pipeline of Gemein et al. [10], and published foundation encoders under identical preprocessing [6–8].

## Expected contributions

- The first joint evaluation of pretrained EEG foundation representations for abnormality triage *and* event-level risk detection with full calibration analysis.
- A decision-curve-based assessment of when automated EEG triage actually helps, including prevalence-shift sensitivity analyses.
- An open calibration/utility evaluation module added to the companion benchmark's harness, for reuse in later auditing work.

## Scope and boundary

This repository contains planning documents, software, and synthetic-data tests. All outputs are research-grade screening signals, not diagnoses; no clinical-deployment claims are made. Label noise from report mining is reported prominently, and TUEG data are used strictly under license.

## References

[1] Obeid I, Picone J. The Temple University Hospital EEG Data Corpus. *Frontiers in Neuroscience* 10:196, 2016. doi:10.3389/fnins.2016.00196.

[2] Schirrmeister RT, Springenberg JT, Fiederer LDJ, Glasstetter M, Eggensperger K, Tangermann M, Hutter F, Burgard W, Ball T. Deep learning with convolutional neural networks for EEG decoding and visualization. *Human Brain Mapping* 38(11):5391–5420, 2017. doi:10.1002/hbm.23730.

[3] Craik A, He Y, Contreras-Vidal JL. Deep learning for electroencephalogram (EEG) classification tasks: a review. *Journal of Neural Engineering* 16(3):031001, 2019. doi:10.1088/1741-2552/ab0ab5.

[4] Roy Y, Banville H, Albuquerque I, Gramfort A, Falk TH, Faubert J. Deep learning-based electroencephalography analysis: a systematic review. *Journal of Neural Engineering* 16(5):051001, 2019. doi:10.1088/1741-2552/ab260c.

[5] Devlin J, Chang MW, Lee K, Toutanova K. BERT: Pre-training of deep bidirectional transformers for language understanding. *Proceedings of NAACL-HLT*, 2019. arXiv:1810.04805. doi:10.18653/v1/N19-1423.

[6] Yang C, Westover MB, Sun J. BIOT: Biosignal transformer for cross-data learning in the wild. *Advances in Neural Information Processing Systems* 36:78240–78260, 2023. arXiv:2305.10351.

[7] Wang G, Liu W, He Y, Xu C, Ma L, Li H. EEGPT: Pretrained transformer for universal and reliable representation of EEG signals. *Advances in Neural Information Processing Systems* 37:39249–39280, 2024.

[8] Jiang WB, Zhao LM, Lu BL. Large brain model for learning generic representations with tremendous EEG data in BCI (LaBraM). *International Conference on Learning Representations (ICLR)*, 2024. arXiv:2405.18765.

[9] Kostas D, Aroca-Ouellette S, Rudzicz F. BENDr: Using transformers and a contrastive self-supervised learning task to learn from massive amounts of EEG data. *Frontiers in Human Neuroscience* 15:653659, 2021. doi:10.3389/fnhum.2021.653659.

[10] Gemein LAW, Schirrmeister RT, Chrabąszcz P, Wilson D, Boedecker J, Schulze-Bonhage A, Hutter F, Ball T. Machine-learning-based diagnostics of EEG pathology. *NeuroImage* 220:117021, 2020. doi:10.1016/j.neuroimage.2020.117021.

[11] Wang J, Zhao S, Luo Z, Zhou Y, Jiang H, Li S, Li T, Pan G. CBraMod: A criss-cross brain foundation model for EEG decoding. *International Conference on Learning Representations (ICLR)*, 2025. arXiv:2412.07236.

[12] López de Diego S. Automated interpretation of abnormal adult electroencephalograms. MS Thesis, Temple University, 2017.

[13] Guo C, Pleiss G, Sun Y, Weinberger KQ. On calibration of modern neural networks. *Proceedings of the 34th International Conference on Machine Learning (ICML)*, PMLR 70:1321–1330, 2017.

[14] Van Calster B, McLernon DJ, van Smeden M, Wynants L, Steyerberg EW. Calibration: the Achilles heel of predictive analytics. *BMC Medicine* 17:230, 2019. doi:10.1186/s12916-019-1466-7.

[15] Vickers AJ, Elkin EB. Decision curve analysis: a novel method for evaluating prediction models. *Medical Decision Making* 26(6):565–574, 2006. doi:10.1177/0272989X06295361. PMID:17099194.

[16] Lawhern VJ, Solon AJ, Waytowich NR, Gordon SM, Hung CP, Lance BJ. EEGNet: a compact convolutional neural network for EEG-based brain–computer interfaces. *Journal of Neural Engineering* 15(5):056013, 2018. doi:10.1088/1741-2552/aace8c.
