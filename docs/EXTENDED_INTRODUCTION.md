# Extended Introduction — Paper 3: Abnormal-EEG Triage and Clinical Risk Detection

**Audience:** readers with no medical or machine-learning background.
**Builds on:** Paper 1 (`eeg-foundation-benchmark`) — its frozen pretrained encoder, preprocessing, and the TUAB normal/abnormal benchmark task are the inputs here. All citations are reused from `docs/INTRODUCTION.md` in this repository.

---

## 1. The problem: a queue of brain recordings and too few experts

An **EEG** is a recording of the brain's electrical activity, captured by sensors on the scalp. Hospitals order EEGs constantly — after a suspected seizure, a confused spell, a head injury, unexplained memory problems. Every recording must be read by a specialist doctor (a neurophysiologist), and there are not nearly enough of them. In many hospitals the reading backlog stretches for days.

Here is the catch: most recordings in the queue are normal, but they sit in line ahead of the abnormal ones. A recording showing early signs of encephalopathy or dangerous electrical patterns might be 40th in the queue behind 39 unremarkable studies. **Triage** is the idea of letting a computer sort the queue: not to diagnose anyone, but to answer one question — *which recording needs the expert first?* This is exactly how emergency rooms work: the triage nurse does not treat you; she makes sure the patient who needs the doctor most urgently is seen first.

For triage to help, the computer's judgment has to be *trustworthy in a specific way* that goes beyond being "usually right." That is what this paper is about.

## 2. What "abnormal" looks like

Beyond the whole-recording normal/abnormal call (the TUAB benchmark from the TUH corpus [10, 12]), experts look for specific **events** inside the recording: sharp **spikes** associated with epilepsy, **slowing** of background rhythms associated with brain dysfunction, and periodic discharge patterns. The TUEV corpus labels six such event types at one-second resolution [1]. A useful system flags both the recording ("this one is abnormal — read it soon") and the moments inside it ("here is the spike train that made me think so").

This paper also plans a third, more ambitious task: mining the *written reports* doctors dictated alongside tens of thousands of TUEG recordings [1] for mentions of dementia and depression risk, and testing whether EEG patterns carry signal about those conditions. Because those labels come from text mining rather than expert re-review, they are noisy by construction — and quantifying that noise honestly is itself part of the research.

## 3. Calibration: why "80% sure" must mean 80%

Suppose the model says: "I am 80% sure this EEG is abnormal." What should that sentence mean? It should mean: *out of every 100 recordings where the model says 80%, about 80 really are abnormal.* That property is called **calibration**.

It matters because people make decisions with the number. A doctor who sees "95% abnormal" reads that study now; one who sees "15%" reads it after lunch. If the model is overconfident — says 95% but is right only 70% of the time — the queue gets sorted wrong, and nobody can tell from accuracy alone that this is happening. Alarmingly, modern neural networks are famous for exactly this flaw: they can be highly accurate and badly miscalibrated at the same time [13]. Calibration is often called the Achilles heel of medical prediction models [14].

The good news is that miscalibration can often be *repaired after training* with simple statistical adjustments (temperature scaling, Platt scaling, isotonic regression [13]) fitted on held-out validation data. This paper measures calibration before and after repair — something essentially no prior EEG pathology study has reported.

**The formula.** The **expected calibration error (ECE)** is:

$$\text{ECE} = \sum_{b=1}^{B} \frac{n_b}{N}\, \big|\, \text{acc}(b) - \text{conf}(b) \,\big|$$

*Plain sentence:* group predictions into buckets by confidence ("around 80%"), and in each bucket compare how confident the model was against how often it was actually right; ECE is the weighted average gap, so a perfectly calibrated model scores 0.
(Gentle background: [Seeing Theory — probability foundations](https://seeing-theory.brown.edu/).)

## 4. Decision-curve analysis: is using the model actually better than not using it?

Even a well-calibrated model might not be *useful*. Imagine triage where the model flags recordings as "read first." There are two free strategies that need no model at all: **treat everyone** (read every recording urgently — impossible in practice, but a baseline) and **treat no one** (first-come-first-served, ignore risk). The model only earns its place if, at the threshold of risk where a clinician would actually act, following the model produces more benefit than either free strategy.

**Decision-curve analysis** [15] computes exactly this. Its key quantity, **net benefit**, is:

$$\text{Net benefit} = \frac{TP}{N} - \frac{FP}{N} \cdot \frac{p_t}{1 - p_t}$$

*Plain sentence:* count the true problems the model catches, subtract the false alarms it causes — with each false alarm penalized more heavily the *less* worried the clinician is (the threshold $p_t$ encodes how much risk justifies acting) — and plot this across all reasonable thresholds; wherever the model's curve sits above both "treat all" and "treat none," using the model genuinely helps.
(Gentle background on trade-offs: [StatQuest — ROC and AUC](https://www.youtube.com/watch?v=4jRBRDbJemM).)

## 5. Why foundation models, and why this might work

Paper 1 trained a foundation encoder on more than 60,000 unlabeled TUEG recordings [1], using the "learn general patterns first, specialize later" recipe popularized in language AI [5] and adapted to EEG by systems like BENDr [9], BIOT [6], EEGPT [7], and LaBraM [8]. Prior work showed deep networks can already decode EEG pathology at roughly 85% balanced accuracy when trained from scratch on TUAB [10] — but accuracy was all they reported. This paper asks the next questions: are a foundation model's *probabilities* trustworthy, and does acting on them beat doing nothing? The encoder, preprocessing, and subject-disjoint evaluation harness come frozen from Paper 1, so every result here is directly comparable to the rest of the series.

## 6. Diagrams

**The concept — sorting the reading queue:**

```mermaid
flowchart TB
    Q[Today's EEG queue:<br/>60 recordings, FIFO order] --> M[Paper 3 triage model]
    M --> R1[1. Recording #41 — 96% abnormal<br/>read NOW]
    M --> R2[2. Recording #7 — 88% abnormal]
    M --> R3[3. Recording #52 — 81% abnormal]
    M --> RN[... 4-60. likely-normal recordings<br/>read in normal course]
```

**The planned pipeline:**

```mermaid
flowchart LR
    A[Raw EEG] --> B[Preprocessing<br/>from Paper 1]
    B --> C[Frozen Paper 1 encoder]
    C --> D1[TUAB abnormal/normal head]
    C --> D2[TUEV event-detection head]
    C --> D3[Risk head on report-mined weak labels]
    D1 & D2 & D3 --> E[Calibration check + repair<br/>on validation data only]
    E --> F[Decision-curve analysis:<br/>net benefit vs. treat-all / treat-none]
```

**Where this paper sits in the series:**

```mermaid
flowchart TB
    P1[eeg-foundation-benchmark<br/>Paper 1: pretrained encoder] --> P3[eeg-clinical-risk-detection<br/>Paper 3: THIS REPO]
    P1 --> P2[eeg-seizure-forecasting<br/>Paper 2]
    P1 --> P4[eeg-fairness-generalizability-audit<br/>Paper 4]
    P3 -.calibration module reused by.-> P4
    P3 -.audit subject.-> P4
```

## 7. Honest scope

Every output here is a research-grade screening signal, never a diagnosis. Report-mined dementia/depression labels are noisy by design and we say so prominently. And all real-data experiments wait on the Temple University data-use agreement; the repository currently contains planning, software, and synthetic tests only.

## References

Citations [1], [5]–[10], [12]–[15] are reused verbatim from `docs/INTRODUCTION.md` in this repository (Obeid & Picone 2016; Devlin 2019; Yang 2023; Wang 2024; Jiang 2024; Kostas 2021; Gemein 2020; López de Diego 2017; Guo 2017; Van Calster 2019; Vickers & Elkin 2006). No new citations are introduced here.

## 8. Worked example: one recording's journey through triage

Consider a concrete (fictional but realistic) case. A 68-year-old patient has a routine EEG after a confused episode. The hospital's neurophysiologist has a three-day backlog, so without triage this recording would be read on Thursday. The recording runs through the pipeline in the diagram above: the frozen Paper 1 encoder summarizes it, the triage head outputs a probability — say, 0.87 — that the study is abnormal.

Three questions now decide whether that number helps anyone. First, *is the ranking right?* (Discrimination: do abnormal studies generally get higher scores than normal ones? Measured by AUROC.) Second, *is the number honest?* (Calibration: among all recordings scored around 0.87, are roughly 87% actually abnormal? If not, the recalibration step repairs the number before anyone acts on it.) Third, *is acting on it better than the alternatives?* (Net benefit: at the risk level where this hospital would pull a study to the front of the queue, does following the model catch more true abnormalities per false alarm than simply reading everything urgently or nothing urgently?) Only a "yes" to all three makes triage real. Most published EEG models answer only the first question; this paper exists to answer all three on the same harness.

## 9. The weak-label adventure: learning from what doctors wrote

TUEG includes the free-text reports clinicians dictated about each recording — tens of thousands of them [1] — and almost no prior work has exploited them. The plan is to mine these reports for mentions suggesting dementia or depression risk, sort the extracted labels into confidence tiers ("explicit diagnosis mentioned" vs. "vague possibility mentioned"), and train risk classifiers on the result.

Why bother, when the labels are noisy? Because scale compensates for noise: sixty thousand imperfect labels can teach patterns that three thousand perfect labels cannot, provided the noise is measured rather than ignored. That proviso is doing real work. A text-mined label can be wrong in interesting ways — negations ("no evidence of dementia"), hedges, family history mentions — so the project treats the label-quality study as a first-class scientific output: how often do mined labels agree with the structured fields hospitals already have, and how does performance change as we restrict to higher-confidence tiers? If the answer is "never enough to trust," that is a publishable result too, and the honest one.

## 10. Why a triage system must never diagnose

Triage reorders attention; diagnosis assigns meaning. This repository's outputs are deliberately confined to the first. A recording flagged "96% abnormal, read first" tells the expert where to look next — it does not tell the patient what they have, and the final reading always belongs to the specialist. Keeping that boundary sharp is not just ethics; it is engineering discipline, because systems evaluated as screeners fail differently than systems evaluated as diagnosticians, and mixing the two produces numbers that satisfy neither purpose.
