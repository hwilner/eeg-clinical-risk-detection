# Extended Introduction — Paper 3: Triage and Risk Detection, From Tiny Examples Up

**Audience:** readers with no medical or machine-learning background. Every
technical term is first built on a tiny concrete example, then named.
**Builds on:** Paper 1 (`eeg-foundation-benchmark`) — its frozen pretrained
encoder, preprocessing, and the TUAB normal/abnormal task are inputs here.
Citations refer to [INTRODUCTION.md](INTRODUCTION.md) in this repository.

**Concept figure:** the triage pipeline — reading queue → frozen Paper 1
encoder → three heads → calibration repair → decision-curve analysis —
rendered in Mermaid at [figures/concept_figure.md](figures/concept_figure.md).

---

## 1. A signal is a list of numbers; a queue is a list of recordings

Here is a whole brain-wave stand-in, eight numbers:

```
time:   1   2   3   4   5   6   7   8
value:  0   3   0  -3   0   3   0  -3
```

A wiggle: up, down, up, down. An **EEG** is one such wiggly list per scalp
sensor, hundreds of numbers per second. (The pattern repeats every 4 steps;
if the 8 steps span one second, that's "2 repeats per second" — the only
thing the word *frequency* means.) Hospitals order EEGs constantly — after
a suspected seizure, a confused spell, unexplained memory problems. Every
recording must be read by a specialist, and there are not enough
specialists: backlogs stretch for days.

The catch: most recordings are normal, but abnormal ones — possible
encephalopathy, dangerous electrical patterns — sit behind them in line.
**Triage** means letting a computer sort the queue: not to diagnose, but to
answer *which recording needs the expert first* — exactly what an emergency
room's triage nurse does.

## 2. A tiny classifier, by hand

Suppose we score each of 8 recordings by one number — how "spiky" it is —
and a doctor told us the truth:

```
spikiness:  1   2   2   3   6   7   8   9
label:      N   N   N   N   A   A   A   A    (N=normal, A=abnormal)
```

The rule writes itself: *"spikiness above 4 → flag as abnormal."* A
**classifier** is such a rule; **training** is finding it from labeled
examples. Real EEGs can't be reduced to one hand-picked number, so the
model must learn which aspects of the wiggles matter — that is what "deep
learning" adds [2]. Beyond the whole-recording call (the TUAB benchmark
[10, 12]), experts also look for specific **events** inside the recording —
spikes, slowing, periodic discharges — which the TUEV corpus labels at
one-second resolution [1]. A useful system flags both the recording and the
moments that made it suspicious.

## 3. Where the encoder comes from: fill in the blank

Labels are expensive; unlabeled EEG is abundant. Paper 1's encoder learned
from 60,000+ unlabeled hospital recordings [1] with a game you can play on
our toy wiggle: hide a number — `0, 3, 0, -3, ?, 3, 0, -3` — and you can
guess the missing 0, because you saw the pattern. **Hiding pieces and
learning to fill them in forces understanding of structure**, and the
hidden piece is its own answer key. This is **self-supervised pretraining**
(masked reconstruction plus a contrastive "tell apart what belongs
together" objective), the recipe popularized by BERT [5] and adapted to EEG
by BENDr, BIOT, EEGPT, and LaBraM [6–9]. Prior from-scratch work already
reached ~85% balanced accuracy decoding pathology on TUAB [10] — but
accuracy was all it reported. This paper asks the next questions.

## 4. Question one: does it rank correctly? AUROC from six recordings

A triage model gives each recording an "abnormality score":

```
score:  .05  .15  .35  .60  .75  .90
truth:    N    N    A    N    A    A
```

Pick one abnormal and one normal recording at random: what are the odds the
abnormal one scored higher? 3 × 3 = 9 pairs; the abnormal wins 8 (only the
.35 abnormal loses to the .60 normal). ~89%. That number is the **AUROC** —
the probability a random positive outranks a random negative; 0.5 is
coin-flip, 1.0 perfect. It summarizes ranking at every threshold at once.

## 5. Question two: is the number honest? Calibration from ten recordings

Suppose the model says "80% sure" on ten recordings, and the truth comes
back:

```
said ~80% on:  R1 R2 R3 R4 R5 R6 R7 R8 R9 R10
actually abnormal: yes yes yes yes yes yes no  no  no  no   -> 6 of 10
```

It said 80%; reality delivered 60%. The number is *overconfident* — and no
accuracy score would have told you, because the ranking could be perfect
while the probabilities are inflated. **Calibration** is the property that
"80% sure" means 80% in reality. It matters because people act on the
number: a doctor who sees "95%" reads the study now; "15%", after lunch.
Modern neural networks are famously accurate and miscalibrated at once
[13], and calibration is called the Achilles heel of medical prediction
[14].

To measure it, group predictions into confidence buckets and compare
"said" vs. "was right"; the weighted average gap is the **expected
calibration error (ECE)** — 0 is perfect. To repair it, simple post-hoc
adjustments (temperature scaling, Platt scaling, isotonic regression [13])
re-map the scores using held-out validation data. This paper measures
calibration before and after repair — essentially unreported in prior EEG
pathology work.

## 6. Question three: does acting on it help? Net benefit from 100 patients

Even an accurate, calibrated model can be useless. Two free strategies need
no model: **treat all** (read everything urgently — impossible in practice)
and **treat none** (first-come-first-served). The model earns its place
only if following it beats both.

A tiny decision-curve calculation [15]. Among 100 recordings, 20 are truly
abnormal. At a threshold where the clinician acts on risk ≥ 20%, suppose
the model flags 30 recordings: 16 truly abnormal (true positives), 14 false
alarms. The threshold says one caught abnormality is worth
0.2/0.8 = 0.25 false alarms. So:

```
net benefit = 16/100 - 14/100 × 0.25 = 0.16 - 0.035 = 0.125
```

Compare: treat-all catches all 20 but causes 80 false alarms →
0.20 − 0.80 × 0.25 = 0. Treat-none catches nothing → 0. The model's 0.125
beats both, so at this threshold using it genuinely helps. **Decision-curve
analysis** repeats this across all reasonable thresholds and plots the
curves; wherever the model sits above both free strategies, triage is worth
doing. That is the full content of the formula
`net benefit = TP/N − FP/N × p_t/(1−p_t)`: catches minus penalized false
alarms, with the threshold encoding how much risk justifies acting.

## 7. The weak-label adventure: learning from what doctors wrote

TUEG includes the free-text reports clinicians dictated about each
recording [1] — tens of thousands — and almost no prior work has exploited
them. The plan: mine reports for mentions of dementia or depression risk,
sort extracted labels into confidence tiers ("explicit diagnosis" vs.
"vague possibility"), and train risk classifiers on the result. Scale can
compensate for noise — sixty thousand imperfect labels can teach what three
thousand perfect ones cannot — *provided the noise is measured*. Mined
labels fail in interesting ways (negations, hedges, family history), so the
label-quality study is a first-class output: how often do mined labels
agree with structured records, and how does performance change at higher
confidence tiers? If the answer is "never enough to trust," that is a
publishable, honest result too.

## 8. Diagrams

**The concept — sorting the reading queue:**

```mermaid
flowchart TB
    Q["Today's EEG queue:<br/>60 recordings, FIFO order"] --> M["Paper 3 triage model"]
    M --> R1["1. Recording #41 — 96% abnormal<br/>read NOW"]
    M --> R2["2. Recording #7 — 88% abnormal"]
    M --> R3["3. Recording #52 — 81% abnormal"]
    M --> RN["... 4-60. likely-normal recordings<br/>read in normal course"]
```

**The planned pipeline:**

```mermaid
flowchart LR
    A["Raw EEG"] --> B["Preprocessing<br/>from Paper 1"]
    B --> C["Frozen Paper 1 encoder"]
    C --> D1["TUAB abnormal/normal head"]
    C --> D2["TUEV event-detection head"]
    C --> D3["Risk head on report-mined weak labels"]
    D1 & D2 & D3 --> E["Calibration check + repair<br/>on validation data only"]
    E --> F["Decision-curve analysis:<br/>net benefit vs. treat-all / treat-none"]
```

**Where this paper sits in the series:**

```mermaid
flowchart TB
    P1["eeg-foundation-benchmark<br/>Paper 1: pretrained encoder"] --> P3["eeg-clinical-risk-detection<br/>Paper 3: THIS REPO"]
    P1 --> P2["eeg-seizure-forecasting<br/>Paper 2"]
    P1 --> P4["eeg-fairness-generalizability-audit<br/>Paper 4"]
    P3 -.calibration module reused by.-> P4
    P3 -.audit subject.-> P4
```

## 9. Worked example: one recording's journey

A 68-year-old has a routine EEG after a confused episode; the backlog means
it would be read on Thursday. The frozen Paper 1 encoder summarizes it; the
triage head outputs 0.87. Three questions decide whether that number helps:
(1) *ranking* — do abnormal studies generally score higher (AUROC)? (2)
*honesty* — among recordings scored ~0.87, are ~87% abnormal (calibration,
repaired if not)? (3) *utility* — at this hospital's action threshold, does
following the model beat reading everything or nothing urgently (net
benefit)? Only three "yes"es make triage real. Most published EEG models
answer only question one; this paper answers all three on one harness.

## 10. Honest scope: triage must never diagnose

Triage reorders attention; diagnosis assigns meaning. Every output here is
a research-grade screening signal, never a diagnosis; the final reading
always belongs to the specialist. Report-mined labels are noisy by design
and we say so prominently. All real-data experiments wait on the Temple
University data-use agreement; the repository currently contains planning,
software, and synthetic tests only.

## References

Citations [1], [2], [5]–[10], [12]–[15] are reused verbatim from
[INTRODUCTION.md](INTRODUCTION.md) in this repository (Obeid & Picone 2016;
Schirrmeister 2017; Devlin 2019; Yang 2023; Wang 2024; Jiang 2024; Kostas
2021; Gemein 2020; López de Diego 2017; Guo 2017; Van Calster 2019;
Vickers & Elkin 2006). No new citations are introduced here.
