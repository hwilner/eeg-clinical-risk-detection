# Concept Figure — Paper 3: Abnormal-EEG Triage and Clinical Risk Detection

> **Note.** The rendered concept figure is [`01-concept-schematic.png`](01-concept-schematic.png) in this folder — a generated scientific illustration. This file keeps the Mermaid source of the same diagram so it remains editable and re-renderable.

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
