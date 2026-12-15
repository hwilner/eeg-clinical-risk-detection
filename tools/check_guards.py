#!/usr/bin/env python3
"""Prove that the repository's consistency checks can fail.

A check that cannot fail is worse than no check, because it looks like
coverage. This harness copies the repository into a temporary directory,
applies one deliberate defect at a time, and requires the checks to
report that defect.

Two rules keep the result honest:

* a mutation that changes nothing is a failure of the harness, not a
  pass, because it would mean the guard no longer reads the text the
  mutation targets;
* every mutation names the check that must catch it, so the harness
  also shows that each guard has a defect it is responsible for.

Every occurrence of a mutated string is replaced, because a claim that
is written in two places has to be wrong in both of them before the
guard can see it.
"""

import os
import shutil
import subprocess
import sys
import tempfile

CHECKER = os.path.join("tools", "check_docs_consistency.py")

# Every mutation is (path, replacements, the check that must catch it).
# Each replacement is an (old text, new text) pair; the old text must
# occur at least once in the file.
MUTATIONS = (
    (
        "docs/METHODS.md",
        (
            (
                "is not yet written; it is the deliverable of issues #8 and #7.",
                "is already in the tree.",
            ),
        ),
        "methods-done-paths",
    ),
    (
        "docs/METHODS.md",
        (
            ("(issues #1\u2013#15)", "(issues #1\u2013#4)"),
            ("Issues #1\u2013#15 closed with:", "Issues #1\u2013#4 closed with:"),
        ),
        "methods-backlog-coverage",
    ),
    (
        "docs/EXTENDED_INTRODUCTION.md",
        (
            (
                "planning\ndocuments, planning figures and repository checks only.",
                "planning documents, software, and synthetic tests only.",
            ),
        ),
        "scope-claim",
    ),
    (
        "README.md",
        (
            (
                "| \u0060src/\u0060 | Report-mining, weak-label, and risk-classification "
                "utilities. | Planned \u2014 deliverable of issues #8 and #7 |",
                "| \u0060src/\u0060 | Report-mining, weak-label, and risk-classification "
                "utilities. | Committed |",
            ),
        ),
        "readme-layout-table",
    ),
    (
        "docs/RESULTS.md",
        (
            (
                "| NLP label-extraction pipeline (\u0060src/\u0060) | Not started",
                "| NLP label-extraction pipeline (\u0060src/\u0060) | Committed",
            ),
        ),
        "results-status-table",
    ),
    (
        "docs/RESULTS.md",
        (
            (
                "flags abnormal recordings and clinical risk. "
                "(\u0060docs/figures/01-concept-schematic.png\u0060)",
                "flags abnormal recordings and clinical risk? "
                "(\u0060docs/figures/01-concept-schematic.png\u0060)",
            ),
        ),
        "figure1-caption-canonical",
    ),
    (
        "docs/INTRODUCTION.md",
        (
            (
                "![The frozen encoder plus clinician-report label mining turn the EEG "
                "reading queue into an automated triage that flags abnormal recordings "
                "and clinical risk.]",
                "![Concept figure: the weakly-supervised clinical risk-detection "
                "pipeline.]",
            ),
        ),
        "figure1-alt-text",
    ),
    (
        "docs/INTRODUCTION.md",
        (
            (
                "(Committed planning illustration; the editable Mermaid of the planned "
                "pipeline is [figures/concept_figure.md](figures/concept_figure.md).)*",
                "(Editable Mermaid source: "
                "[figures/concept_figure.md](figures/concept_figure.md).)*",
            ),
        ),
        "figure1-source-claim",
    ),
    (
        "docs/figures/concept_figure.md",
        (
            (
                'D3["Risk head on report-mined weak labels"]',
                'D3["Risk head"]',
            ),
        ),
        "planned-pipeline-mermaid-sync",
    ),
    (
        "docs/EXTENDED_INTRODUCTION.md",
        (
            ("\\approx 0.47", "\\approx 0.58"),
        ),
        "entropy-formula",
    ),
    (
        "docs/EXTENDED_INTRODUCTION.md",
        (
            ("log2(54) \u2248 0.47", "log2(54) \u2248 0.58"),
        ),
        "entropy-algebraic-form",
    ),
    (
        "docs/EXTENDED_INTRODUCTION.md",
        (
            ("|0.80 - 0.60| = 0.20", "|0.80 - 0.60| = 0.10"),
        ),
        "expected-calibration-error",
    ),
    (
        "docs/EXTENDED_INTRODUCTION.md",
        (
            (
                "net benefit = 16/100 - 14/100 \u00d7 0.25 = 0.16 - 0.035 = 0.125",
                "net benefit = 16/100 - 14/100 \u00d7 0.25 = 0.16 - 0.035 = 0.135",
            ),
        ),
        "net-benefit-equation",
    ),
    (
        "docs/EXTENDED_INTRODUCTION.md",
        (
            (
                "0.20 \u2212 0.80 \u00d7 0.25 = 0",
                "0.20 \u2212 0.80 \u00d7 0.25 = 0.1",
            ),
        ),
        "treat-all-net-benefit",
    ),
    (
        "docs/EXTENDED_INTRODUCTION.md",
        (
            (
                "At rate 1, treat-all scores\n0.20 \u2212 0.80 = \u22120.60",
                "At rate 1, treat-all scores\n0.20 \u2212 0.80 = \u22120.50",
            ),
        ),
        "treat-all-at-rate-one",
    ),
    (
        "docs/EXTENDED_INTRODUCTION.md",
        (
            (
                "0.16 \u2212 0.14 = 0.02",
                "0.16 \u2212 0.14 = 0.12",
            ),
        ),
        "model-net-benefit-at-rate-one",
    ),
    (
        "docs/EXTENDED_INTRODUCTION.md",
        (
            (
                "not flagged              2              77",
                "not flagged              2              76",
            ),
        ),
        "confusion-table",
    ),
    (
        "docs/EXTENDED_INTRODUCTION.md",
        (
            (
                "Catch rate = 18/20 = 90%",
                "Catch rate = 18/20 = 80%",
            ),
        ),
        "catch-rate",
    ),
    (
        "docs/EXTENDED_INTRODUCTION.md",
        (
            (
                "false-alarm burden = 3 per 80 normals",
                "false-alarm burden = 4 per 80 normals",
            ),
        ),
        "false-alarm-burden",
    ),
    (
        "docs/EXTENDED_INTRODUCTION.md",
        (
            (
                "\\frac{3}{3 + 77} \\approx 0.04",
                "\\frac{3}{3 + 77} \\approx 0.09",
            ),
        ),
        "false-alarm-rate",
    ),
    (
        "docs/EXTENDED_INTRODUCTION.md",
        (
            (
                "\\frac{18}{18 + 3} \\approx 0.86",
                "\\frac{18}{18 + 3} \\approx 0.76",
            ),
        ),
        "precision",
    ),
    (
        "docs/EXTENDED_INTRODUCTION.md",
        (
            (
                "3 \u00d7 3 = 9 pairs; the abnormal wins 8",
                "3 \u00d7 3 = 9 pairs; the abnormal wins 7",
            ),
        ),
        "auroc-pair-count",
    ),
    (
        "docs/EXTENDED_INTRODUCTION.md",
        (
            ("8/9 \\approx 0.89", "8/9 \\approx 0.99"),
        ),
        "auroc-value",
    ),
    (
        "docs/EXTENDED_INTRODUCTION.md",
        (
            ("sqrt(52) \u2248 7.2", "sqrt(52) \u2248 7.9"),
        ),
        "euclidean-distance",
    ),
    (
        "docs/EXTENDED_INTRODUCTION.md",
        (
            (
                "200 checked reports, 174 agree",
                "200 checked reports, 180 agree",
            ),
        ),
        "label-agreement-rate",
    ),
    (
        "docs/EXTENDED_INTRODUCTION.md",
        (
            ("~80/87 \u2248 92%", "~80/87 \u2248 82%"),
        ),
        "label-noise-correction",
    ),
    (
        "docs/EXTENDED_INTRODUCTION.md",
        (
            (
                "values a catch at $\u00600.2/0.8 = 0.25\u0060$ alarms",
                "values a catch at $\u00600.2/0.8 = 0.35\u0060$ alarms",
            ),
        ),
        "exchange-rate-at-twenty-percent",
    ),
    (
        "docs/EXTENDED_INTRODUCTION.md",
        (
            (
                "the rate is 0.5/0.5 = 1",
                "the rate is 0.5/0.5 = 2",
            ),
        ),
        "exchange-rate-at-fifty-percent",
    ),
    (
        "docs/EXTENDED_INTRODUCTION.md",
        (
            (
                "tier 1 = 30 (say 97% truly positive)",
                "tier 1 = 35 (say 97% truly positive)",
            ),
        ),
        "confidence-tier-sizes",
    ),
    (
        ".github/workflows/ci.yml",
        (
            (
                "python-version: ${{ matrix.python-version }}",
                "python-version: ${{ matrix.python-version ${}",
            ),
        ),
        "workflow-expressions",
    ),
    (
        "docs/METHODS.md",
        (
            (
                "- Planning documents:",
                "- Planning documents:\u00a4",
            ),
        ),
        "no-placeholder-markers",
    ),
)


def copy_tree(source, target):
    """Copy the repository into a temporary directory without its history."""
    shutil.copytree(
        source,
        target,
        ignore=shutil.ignore_patterns(".git", "__pycache__", "*.pyc"),
    )


def run_checker(root):
    """Run the consistency checks in the given tree.

    Returns the exit code and the combined output of the run.
    """
    completed = subprocess.run(
        [sys.executable, CHECKER],
        cwd=root,
        capture_output=True,
        text=True,
    )
    return completed.returncode, completed.stdout + completed.stderr


def main():
    """Apply every mutation in turn and report which ones were caught."""
    source = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    failures = []
    caught = 0
    with tempfile.TemporaryDirectory() as workspace:
        root = os.path.join(workspace, "repository")
        copy_tree(source, root)
        subprocess.run(["git", "init", "-q"], cwd=root, check=True)
        subprocess.run(["git", "add", "-A"], cwd=root, check=True)
        code, output = run_checker(root)
        if code != 0:
            print("ERROR: the checks do not pass on the unmodified tree:")
            print(output)
            return 1
        for path, replacements, expected in MUTATIONS:
            target = os.path.join(root, path)
            with open(target, encoding="utf-8") as handle:
                original = handle.read()
            mutated = original
            for old, new in replacements:
                if old not in mutated:
                    failures.append(
                        "%s: the mutation target %r is not in the file, so the "
                        "mutation would not have been applied"
                        % (path, old[:60])
                    )
                    mutated = None
                    break
                mutated = mutated.replace(old, new)
            if mutated is None:
                continue
            with open(target, "w", encoding="utf-8") as handle:
                handle.write(mutated)
            code, output = run_checker(root)
            with open(target, "w", encoding="utf-8") as handle:
                handle.write(original)
            if code == 0:
                failures.append(
                    "%s: the checks still passed after the mutation for %s"
                    % (path, expected)
                )
            elif expected not in output:
                failures.append(
                    "%s: the checks failed, but not on %s" % (path, expected)
                )
            else:
                caught += 1
                print("caught %-36s by %s" % (expected, path))
    total = len(MUTATIONS)
    print("")
    print("%d of %d mutations applied and caught." % (caught, total))
    if failures:
        for failure in failures:
            print("FAIL " + failure)
        return 1
    print("Every check has a defect that makes it fail.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
