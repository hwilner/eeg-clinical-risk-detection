# Planned-pipeline diagram — editable Mermaid source

> **Note.** This file holds the editable Mermaid source of the **planned
> pipeline** diagram, the one reproduced under "The planned pipeline" in
> section 8 of [`../EXTENDED_INTRODUCTION.md`](../EXTENDED_INTRODUCTION.md).
> It is not the source of [`01-concept-schematic.png`](01-concept-schematic.png):
> that committed planning illustration has no regeneration script yet, and
> figure scripts are the deliverable of issue #11. The two copies of the
> Mermaid are kept byte-identical by `tools/check_docs_consistency.py`.

```mermaid
flowchart LR
    A["Raw EEG"] --> B["Preprocessing<br/>from the companion<br/>benchmark"]
    B --> C["Frozen companion-benchmark<br/>encoder"]
    C --> D1["TUAB abnormal/normal head"]
    C --> D2["TUEV event-detection head"]
    C --> D3["Risk head on report-mined weak labels"]
    D1 & D2 & D3 --> E["Calibration check + repair<br/>on validation data only"]
    E --> F["Decision-curve analysis:<br/>net benefit vs. treat-all / treat-none"]
```
