# Extended Introduction — Paper 3: Triage and Risk Detection, From Tiny Examples Up

**Audience:** readers with no medical or machine-learning background. Every
technical term is first built on a tiny concrete example, then named.
**Builds on:** Paper 1 (`eeg-foundation-benchmark`) — its frozen pretrained
encoder, preprocessing, and the TUAB normal/abnormal task are inputs here.
Citations refer to [INTRODUCTION.md](INTRODUCTION.md) in this repository.

**New in this version:** each core concept now comes with **several
independent mathematical doors** — sets, counting tables, geometry,
information-by-counting, adversarial thinking — none requiring calculus.
Take whichever matches how you think.

![The frozen encoder plus clinician-report label mining turn the EEG reading queue into an automated triage that flags abnormal recordings and clinical risk.](figures/01-concept-schematic.png)

*Figure 1: The frozen encoder plus clinician-report label mining turn the EEG reading queue into an automated triage that flags abnormal recordings and clinical risk. (Committed planning illustration; the editable Mermaid of the planned pipeline is [figures/concept_figure.md](figures/concept_figure.md).)*

---

![Data collection and measurement workflow: clinician text reports accompanying TUEG recordings are mined for labels, linking each recording to diagnostic text](figures/02-data-collection.png)

*Data workflow: Clinician text reports accompanying TUEG recordings are mined for labels, linking each recording to diagnostic text.*

## Start here: the math toolkit from zero

Every idea below is built from these pieces. Each is defined in plain words
with a tiny example; the symbols are only shorthand for the words.

- **Variable** — a letter standing in for a number not yet fixed. "The model
  scored $`0.87`$ on recording $`r`$" — $`r`$ is the variable.
- **Probability as a fraction of cases** — count favorable cases, divide by
  all cases. 6 abnormal in a queue of 60: probability $`6/60 = 0.1`$.
- **log2 (logarithm base 2)** — the number of yes/no questions needed to
  find one option among $`n`$ equally likely ones: $`\log_2(4) = 2`$ questions.
- **Entropy** — the average number of yes/no questions needed to pin down a
  random answer, in bits. A 50/50 coin flip costs 1 bit; a sure thing
  costs 0 bits.
- **Sensitivity (catch rate)** — of all truly abnormal cases, the fraction
  flagged: $`\mathrm{TP}/(\mathrm{TP}+\mathrm{FN})`$. Catch 18 of 20:
  sensitivity $`= 0.9`$.
- **Precision** — of all flagged cases, the fraction truly abnormal:
  $`\mathrm{TP}/(\mathrm{TP}+\mathrm{FP})`$. 18 real of 21 flags:
  precision $`\approx 0.86`$.
- **AUROC** — the probability that a random abnormal case outranks a random
  normal one; count winning pairs, divide by all pairs. 8 of 9 pairs:
  AUROC $`= 8/9 \approx 0.89`$.
- **Calibration** — predicted probabilities match reality: among cases the
  model calls "80% sure," about 80% should turn out abnormal. 6 of 10
  right at "80%" is overconfidence, not calibration.
- **Expected calibration error (ECE)** — the weighted average gap between
  "said" and "was right" across confidence buckets. One bucket saying 0.80
  and delivering 0.60 contributes $`|0.80 - 0.60| = 0.20`$.
- **Net benefit** — catches minus penalized false alarms, where the penalty
  is an exchange rate chosen by the clinician. 16 catches and 14 alarms at
  rate 0.25: $`0.16 - 14/100 \times 0.25 = 0.125`$.
- **Threshold / exchange rate** — the risk level at which you act, and
  equivalently how many false alarms one catch is worth. Acting at 20%
  risk values a catch at $`0.2/0.8 = 0.25`$ alarms.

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

### The many roads to a signal

**Road 1 — Automata: the wiggle as a transition table.** Bin values into
states L (< 0), M (= 0), H (> 0); the toy wiggle is the walk M,H,M,L,M,H,M,L
with table: H→M always, L→M always, M→{H half, L half}. A rhythm is a loop
in the table; suspicious EEG is a table with rows you rarely see in healthy
recordings. *Worked example:* in M,H,M,L, state M is followed once by H and
once by L — one tally per cell. *What it buys you:* "abnormal pattern"
becomes "rare row in a countable table." *What it costs you:* binning
forgets amplitudes, and rare is not the same as dangerous.

**Road 2 — Geometry: a recording as one point.** Summarize each recording by
two numbers (say, spikiness and slowing) so the whole queue becomes a scatter
of points; "abnormal" is a region of the map. *Worked example:* normals sit
near (1,1),(2,2),(3,1); abnormals near (6,5),(7,6),(8,6); the queue sorted
by distance from the normal cloud's center — e.g. (8,6) is
sqrt((8-2)²+(6-2)²) = sqrt(52) ≈ 7.2 away — is already a primitive triage.
In symbols, that distance is the Euclidean formula

```math
d(A, B) = \sqrt{\sum_i (A_i - B_i)^2}
```

which here reads $`\sqrt{(8-2)^2 + (6-2)^2} = \sqrt{36 + 16} = \sqrt{52} \approx 7.2`$.
*What it buys you:* "which recording first" becomes "which point is
farthest out," visible at a glance. *What it costs you:* two summaries
cannot carry everything; the encoder's job is to pick better coordinates
than a human can.

**Road 3 — Information by counting: what one recording is worth.** A queue
of 60 recordings, 6 abnormal: guessing "is this one abnormal?" with no
information costs log2(60) − (6/60)·log2(6) − (54/60)·log2(54) ≈ 0.47
yes/no questions on average. That average is the entropy formula

```math
H = -\sum_i p_i \log_2 p_i
```

applied to the two outcomes: $`H = -(6/60)\log_2(6/60) - (54/60)\log_2(54/60) \approx 0.47`$ bits.
A triage model that hands you a shortlist of
10 containing 5 abnormals shrinks the question to nearly a coin flip per
shortlist member — the model *answered most of the question for free*.
*What it buys you:* triage value measured in questions saved, independent
of any accuracy jargon. *What it costs you:* bits ignore stakes — a missed
encephalopathy and a missed trivial blip count the same in bits.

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

### The many roads to a classifier

**Road 1 — Sets: a flag as membership.** The rule carves out the subset
S = {recordings with spikiness > 4} = {6,7,8,9}, which here equals the true
abnormal set exactly. Errors are set differences: false alarms are S minus
truth; misses are truth minus S. *Worked example:* if the threshold were 7,
S = {7,8,9}, the miss set is {6} (size 1), the false-alarm set is empty —
every threshold choice is a choice of subset. *What it buys you:* error
analysis becomes set arithmetic. *What it costs you:* hard membership
erases "borderline," and borderline is where all the clinical argument
lives.

**Road 2 — Frequencies: the 2×2 table as the whole evaluation.** Flag 100
recordings and count:

```
                   truly abnormal   truly normal
flagged                 18               3
not flagged              2              77
```

Catch rate = 18/20 = 90%; false-alarm burden = 3 per 80 normals; "when it
flags, is it right?" = 18/21 ≈ 86%. Every detection metric in this paper is
a ratio of these four counts. In symbols, with TP = true positives,
FP = false alarms, FN = misses, TN = true negatives:

```math
\text{sensitivity} = \frac{\mathrm{TP}}{\mathrm{TP} + \mathrm{FN}} = \frac{18}{18 + 2} = 0.90, \qquad
\text{false-alarm rate} = \frac{\mathrm{FP}}{\mathrm{FP} + \mathrm{TN}} = \frac{3}{3 + 77} \approx 0.04, \qquad
\text{precision} = \frac{\mathrm{TP}}{\mathrm{TP} + \mathrm{FP}} = \frac{18}{18 + 3} \approx 0.86
```

*Worked example:* moving the threshold up
migrates counts down the left column and up the right — nothing else
changes, ever. *What it buys you:* full auditability; every claim in the
paper can be traced to counts. *What it costs you:* the ratios shift with
prevalence — the same model flags more liars (proportionally) where
abnormality is rarer, which is why Section 6 insists on net benefit.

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

### The many roads to learning without labels

**Road 1 — Automata: grammar as tallied transitions.** Filling the `?`
works because L is always followed by M in the visible data (tally 1/1) —
prediction is a lookup, and learning is tallying the table over 60,000
recordings. *What it buys you:* "the encoder knows EEG grammar" is
concrete: it knows which states follow which, everywhere. *What it costs
you:* one-step tables miss slow structure; the transformer's contribution
is conditioning on the whole window at once.

**Road 2 — Geometry: pretraining as arranging a map.** The encoder places
each window as a point so that structurally similar windows are neighbors;
the three downstream heads (Section 8) then just draw fences on this one
shared map. *Worked example:* two windows from similar recordings land at
(1,1) and (1.1,0.9), distance ≈ 0.14, versus a dissimilar one at (4,4),
distance ≈ 4.2 — "belongs together" made literal. *What it buys you:*
reuse becomes visible — one map, three fences (TUAB, TUEV, risk). *What it
costs you:* the map can be smooth and still lack the exact direction
(risk-relevant structure) a head needs.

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
coin-flip, 1.0 perfect. In symbols, with $`S_{+}`$ a random abnormal score
and $`S_{-}`$ a random normal one:

```math
\mathrm{AUROC} = P\left(S_{+} > S_{-}\right)
```

and our 8 winning pairs out of 9 are the counted estimate $`8/9 \approx 0.89`$.
It summarizes ranking at every threshold at once.

### The many roads to ranking

**Road 1 — Counting pairs: the tournament.** The 8/9 count is the complete
definition: every abnormal plays every normal; AUROC is the win rate.
*Worked example:* the .35 abnormal wins 2 (against .05, .15), loses 1 (to
.60); the .75 and .90 abnormals win 3 each — 8 of 9 total. *What it buys
you:* a threshold-free grade by pure counting. *What it costs you:* with
rare positives, hundreds of easy wins drown the few hard losses — a 0.95
AUROC can still mean a useless shortlist, which is why questions two and
three exist.

**Road 2 — Geometry: the score line.** Plot each class's scores as dots on
one line; AUROC is how rarely the stacks interleave. *Worked example:*
normals pile at .05–.60, abnormals at .35–.90, overlapping only in the
.35–.60 band — exactly the one lost match of Road 1, visible without
counting. *What it buys you:* instant sight of where errors live (the
overlap band is where thresholds will hurt). *What it costs you:* the line
hides *confidence* — two models with identical dots can believe very
different things about them, which is the next section.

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
"80% sure" means 80% in reality — in symbols,

```math
P\big(\text{abnormal} \,\big|\, \hat{p} = 0.8\big) = 0.8
```

and our bucket fails it: $`6/10 = 0.6 \neq 0.8`$.
It matters because people act on the
number: a doctor who sees "95%" reads the study now; "15%", after lunch.
Modern neural networks are famously accurate and miscalibrated at once
[13], and calibration is called the Achilles heel of medical prediction
[14].

To measure it, group predictions into confidence buckets and compare
"said" vs. "was right"; the weighted average gap is the **expected
calibration error (ECE)** — 0 is perfect. In symbols, for buckets $`k`$
holding $`n_k`$ of $`N`$ cases, with average prediction $`\bar{p}_k`$ and
observed frequency $`\bar{y}_k`$:

```math
\mathrm{ECE} = \sum_k \frac{n_k}{N} \, \big|\, \bar{p}_k - \bar{y}_k \,\big|
```

— here one bucket holds all 10 cases, so $`\mathrm{ECE} = (10/10) \times |0.80 - 0.60| = 0.20`$.
To repair it, simple post-hoc
adjustments (temperature scaling, Platt scaling, isotonic regression [13])
re-map the scores using held-out validation data. This paper measures
calibration before and after repair — essentially unreported in prior EEG
pathology work.

### The many roads to calibration

**Road 1 — Frequencies: bucket recounting (the repair, literally).** Bucket
the outputs (50–60%, 60–70%, ...), count how often each bucket was right,
and *relabel* each bucket with its counted frequency. *Worked example:* the
"80%" bucket above was right 6/10, so every future 0.80 is re-issued as
0.60 — that relabeling *is* isotonic-style recalibration, done by hand.
ECE is then the weighted average gap: here (10/10)×|0.80 − 0.60| = 0.20
before repair, 0 after (on this data). *What it buys you:* the entire
calibration module reduces to counts and relabels you could do on paper.
*What it costs you:* the repair learns the validation set's quirks too —
recount on a shifted population and the buckets lie again (Paper 4 audits
this per group).

**Road 2 — Geometry: the reliability diagram.** Plot each bucket as a
point: x = what we said, y = what happened. Perfect calibration is the
diagonal line y = x; overconfidence is a cloud sagging below it. *Worked
example:* our bucket is the point (0.80, 0.60), sagging 0.20 below the
diagonal; repair drags the point onto the line by renaming x. *What it
buys you:* one glance separates "overconfident everywhere" (cloud below)
from "timid" (cloud above) — different diseases, different repairs. *What
it costs you:* with few recordings per bucket the points jitter wildly; a
pretty diagonal on 200 recordings can hide a bad tail.

**Road 3 — Information by counting: honesty as the value of the number.**
A calibrated number changes what you should do; a miscalibrated one
actively misleads. Ask: how many yes/no questions about the truth does the
*reported* probability answer? *Worked example:* the model says 80% but
delivers 60% — acting on "80%" is like reading a map whose scale is off by
a quarter; every decision threshold drawn on it lands in the wrong place,
which is exactly the failure Section 6's net-benefit check will catch.
*What it buys you:* links calibration directly to downstream decisions
rather than treating it as a cosmetic nicety. *What it costs you:* the
"questions answered" view is abstract; clinicians reasonably prefer the
bucket table.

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
alarms, with the threshold encoding how much risk justifies acting. In
symbols, with threshold probability $`p_t`$:

```math
\text{net benefit} = \frac{\mathrm{TP}}{N} - \frac{\mathrm{FP}}{N} \cdot \frac{p_t}{1 - p_t}
```

and plugging in our numbers: $`\frac{16}{100} - \frac{14}{100} \times \frac{0.2}{0.8} = 0.16 - 0.035 = 0.125`$.

### The many roads to "is it worth using?"

**Road 1 — Frequencies: the ledger.** Net benefit is a two-line ledger:
credit = caught abnormals, debit = false alarms × the exchange rate
p_t/(1−p_t). *Worked example:* at threshold 50% the rate is 0.5/0.5 = 1 —
alarms cost full price — and the same model's 16 catches, 14 alarms ledger
reads 0.16 − 0.14 = 0.02: barely worth it. At 20% the rate is 0.25 and the
ledger reads 0.125. Same model, different thresholds, different verdicts —
the curve is the ledger swept over thresholds. *What it buys you:* every
ingredient is a count or a chosen exchange rate; the clinician supplies the
rate, the model supplies the counts. *What it costs you:* the exchange
rate is a value judgment wearing a number's clothing.

**Road 2 — Game theory: the model must beat the house strategies.**
Treat-all and treat-none are two fixed players who never learn; the model
enters only if it can out-score both at the same exchange rate. *Worked
example:* at rate 0.25, treat-all scores 0, treat-none scores 0, model
scores 0.125 — the model wins the seat. At rate 1, treat-all scores
0.20 − 0.80 = −0.60, treat-none 0, model 0.02 — treat-none wins and the
model adds nothing. *What it buys you:* "clinically useful" becomes a
win condition against named opponents, not a vibe. *What it costs you:*
the game ignores everything not in the ledger (time saved, alarm fatigue,
equity of who gets flagged — Paper 4's question).

**Road 3 — Geometry: the decision curve as a race between lines.** Plot
net benefit (y) against threshold (x): the model is one curve, treat-all a
falling diagonal, treat-none the flat zero line. *Worked example:* our two
points — 0.125 at x = 0.2 and 0.02 at x = 0.5 — sketch a hump; wherever the
hump floats above both reference lines, triage pays. *What it buys you:*
the *range* of useful thresholds is visible as the width of the hump —
narrow humps warn that small disagreements about the exchange rate flip
the verdict. *What it costs you:* curves from finite data wobble; the
bootstrap band around the hump matters as much as the hump.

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

### The many roads to a noisy label

**Road 1 — Sets: labels as fuzzy membership.** A gold label says "in the
set"; a mined label says "probably in the set, with a confidence tier."
Training on tier-1 (explicit) labels uses the crisp core; adding tier-3
(vague) labels enlarges the set but blurs its border. *Worked example:* 100
mined positives: tier 1 = 30 (say 97% truly positive), tier 2 = 40 (85%),
tier 3 = 30 (60%) — the "positive set" is really three nested sets of
decaying purity, and the tier study measures the decay. *What it buys
you:* "label quality" becomes measurable set purity per tier. *What it
costs you:* purity is estimated against structured records that have their
own errors — the ruler is not perfect either.

**Road 2 — Frequencies: noise as an error rate you can correct for.**
If mined labels are wrong 15% of the time *at random*, a classifier's
measured accuracy is deflated in a predictable way — and agreement tables
between mined labels and structured records estimate exactly that 15%.
*Worked example:* 200 checked reports, 174 agree — 87% label accuracy —
so a model scoring 80% against mined labels may be ~80/87 ≈ 92% right
against truth (the optimistic arithmetic; honest reporting shows both).
*What it buys you:* converts "our labels are noisy" from apology into a
number with a correction. *What it costs you:* the correction fails when
errors are *systematic* (negations misread in one disease more than
another) rather than random — which is why we study failure modes, not
just rates.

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
University data-use agreement; the repository currently contains planning
documents, planning figures and repository checks only.

## Learn more (verified links)

- [Electroencephalography (Wikipedia)](https://en.wikipedia.org/wiki/Electroencephalography) — what EEG recordings contain and how hospitals use them.
- [Receiver operating characteristic (Wikipedia)](https://en.wikipedia.org/wiki/Receiver_operating_characteristic) — ROC curves and why AUROC equals the pairwise win probability of Section 4.
- [Calibration (statistics) (Wikipedia)](https://en.wikipedia.org/wiki/Calibration_(statistics)) — the "80% sure means 80%" property and the standard repair methods of Section 5.
- [Entropy (information theory) (Wikipedia)](https://en.wikipedia.org/wiki/Entropy_(information_theory)) — the counting-questions measure behind the "questions saved" view of triage value.
- [Self-supervised learning (Wikipedia)](https://en.wikipedia.org/wiki/Self-supervised_learning) — the fill-in-the-blank pretraining recipe that produced the encoder reused here.
- [3Blue1Brown: Neural Networks](https://www.3blue1brown.com/topics/neural-networks) — gentle animated lessons on how neural networks learn, no prerequisites.

## Choosing your road

- If you think in **counts and base rates**, take the frequency road: every
  metric is a ratio of cells, calibration is bucket recounting, net benefit
  is a ledger.
- If you think in **pictures**, take the geometry road: recordings are
  points, ranking is overlap on a line, calibration is sag off a diagonal,
  utility is a hump over two reference lines.
- If you think in **membership and subsets**, take the set road: flags are
  subsets, weak labels are nested sets of decaying purity.
- If you think in **state machines**, take the automata road: signals are
  transition tables and pretraining is tallying them at scale.
- If you think in **opponents and win conditions**, take the game road: a
  model earns its seat only by beating treat-all and treat-none at the same
  exchange rate.
- If you think in **information**, take the counting-information road: ask
  how many questions about the truth each number actually answers.

## References

Citations [1], [2], [5]–[10], [12]–[15] are reused verbatim from
[INTRODUCTION.md](INTRODUCTION.md) in this repository (Obeid & Picone 2016;
Schirrmeister 2017; Devlin 2019; Yang 2023; Wang 2024; Jiang 2024; Kostas
2021; Gemein 2020; López de Diego 2017; Guo 2017; Van Calster 2019;
Vickers & Elkin 2006). No new citations are introduced here.