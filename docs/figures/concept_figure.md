# Concept Figure — Paper 3: Abnormal-EEG Triage and Clinical Risk Detection

*(Binary figure placeholder: the generated 1536x1024 PNG concept figure could not be
committed because the available GitHub tooling only supports text content. This file
provides a faithful Mermaid rendering of the same pipeline. FigForge/NeurIPS-style
layout: EEG reading queue -> preprocessing -> frozen Paper 1 encoder -> three heads
(TUAB triage, TUEV events, report-mined risk) -> calibration repair -> decision-curve
analysis -> reordered queue.)*

```mermaid
flowchart LR
    Q["EEG reading queue<br/>backlog of recordings,<br/>first-in-first-out"] --> A["Preprocessing<br/>from Paper 1"]
    A --> C["Frozen foundation encoder<br/>TUEG-pretrained (Paper 1)"]
    C --> D1["TUAB head<br/>abnormal vs normal triage"]
    C --> D2["TUEV head<br/>event-level detection<br/>(6 event types)"]
    C --> D3["Risk head<br/>weak labels mined from<br/>clinician text reports"]
    D1 & D2 & D3 --> E["Calibration check + repair<br/>temperature / Platt / isotonic<br/>(validation data only)"]
    E --> F["Decision-curve analysis<br/>net benefit vs treat-all / treat-none"]
    F --> R["Reordered queue:<br/>highest-risk recordings read first"]
```
