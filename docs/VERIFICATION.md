# Verification record — repository consistency checks

**Date:** 2026-12-15
**Merged into `main` at:** `9b58794`
**Issues:** #16 (repository-status claims), #17 (the Figure 1 description), #18
(the checks and the workflow)

## What was executed

| Run | Command | Outcome |
|---|---|---|
| Working tree | `python tools/check_docs_consistency.py` | 31 checks, all pass (exit 0) |
| Working tree | `python tools/check_guards.py` | 31 of 31 mutations applied and caught (exit 0) |
| Fresh clone of `main` at `9b58794` | `python tools/check_docs_consistency.py` | 31 checks, all pass (exit 0) |
| Fresh clone of `main` at `9b58794` | `python tools/check_guards.py` | 31 of 31 mutations applied and caught (exit 0) |
| Continuous integration, run 49487750829 | `python tools/check_docs_consistency.py` on Python 3.10, 3.11 and 3.12 | 3 jobs green |
| Continuous integration, run 49487750829 | `python tools/check_guards.py` on Python 3.12 | 1 job green |

The fresh clone was made with `git clone --depth 1` from
`https://github.com/hwilner/eeg-clinical-risk-detection` at commit
`9b587942233393400a0e978cfde2a6a5a930c6a1`, and both commands were run in
that clone; the counts above are the counts those runs reported. The local
runs used Python 3.11.2.

## What the checks cover

- the paths the documents list as committed exist in the tree, and the
  paths they list as planned do not exist yet;
- every copy of the Figure 1 caption is the same string, the alternative
  text repeats it, and no document claims the Mermaid renders the committed
  raster;
- the two copies of the planned-pipeline Mermaid are byte-identical;
- every recomputable number in the extended introduction follows from the
  counts printed beside it: the entropy of the queue, the expected
  calibration error, the net benefit at each threshold, the confusion
  table, the AUROC pair count, the distance of the outlier point, the
  label agreement, the exchange rates and the confidence tiers;
- no committed file carries a placeholder, and every workflow expression is
  closed and balanced.

The mutation harness proves that each of those checks can fail: it applies
one deliberate defect at a time and requires the matching check to report
it.

## What the checks do NOT cover

- **No scientific claim.** The checks say nothing about EEG, about the
  label-mining chain or about any model. The pre-registered tables 2 to 5
  of `docs/RESULTS.md` remain empty; no number was entered into them.
- **No data was processed.** TUEG and TUAB are still behind the Temple
  University data-use agreement (issue #1), and nothing in this repository
  reads them.
- **No figure was regenerated.** The two committed rasters have no
  generation script — figure scripts are the deliverable of issue #11. The
  checks read the Mermaid source and the captions, not the pixels of the
  rasters.
- **No program was reviewed.** The repository has no `src/` and no
  `tests/`; these checks cover the documents, not code.
- **The first continuous-integration run was red.** The workflow file was
  written from a template whose placeholder was substituted wrongly, so the
  two matrix expressions were malformed and the workflow stopped before any
  job started: run `49486677226` failed with no job and no step to
  inspect, and no check had ever run. The expressions were repaired, the
  two guards above were added, and run `49487750829` is green. The
  failed run is recorded here rather than removed.

## Negative and unverified results

- A check cannot read the pixels of a raster, so the committed figures are
  verified only through their captions and their surrounding text.
- A check whose claim cannot be found reports itself unverifiable and the
  script exits 2, but it cannot tell a reader whether the claim was removed
  deliberately.
- The mutation harness copies the repository into a temporary directory and
  initializes a Git repository there. It exercises the commands the workflow
  runs, not the workflow itself.
