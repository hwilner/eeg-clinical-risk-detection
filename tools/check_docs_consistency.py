#!/usr/bin/env python3
"""Check that this repository's documents agree with the repository itself.

The documents make three kinds of claim that can be verified mechanically:

* what the repository contains (a status table is a claim about the tree);
* what Figure 1 shows (the caption, the alternative text and the figure
  register must name the same stages, and the Mermaid source must not be
  advertised as the source of the committed raster);
* what the worked examples add up to (every number in the extended
  introduction is recomputable from the counts printed beside it).

Each check is independent and prints its own verdict. The script exits 0
when every check passes, 1 when at least one check finds a wrong claim, and
2 when a check could not verify its claim at all. A check that cannot run
never reports success: a silent pass looks like coverage and is not.
"""

import math
import os
import re
import subprocess
import sys

EXIT_OK = 0
EXIT_WRONG_CLAIM = 1
EXIT_CANNOT_VERIFY = 2

# The one caption every document must use for Figure 1. It is defined here
# so that a copy cannot drift away from the other copies without the drift
# being reported.
FIGURE1_CAPTION = (
    "The frozen encoder plus clinician-report label mining turn the EEG reading "
    "queue into an automated triage that flags abnormal recordings and clinical "
    "risk."
)

# Documents that display Figure 1 and therefore must carry the caption.
FIGURE1_DOCUMENTS = (
    "README.md",
    "docs/INTRODUCTION.md",
    "docs/EXTENDED_INTRODUCTION.md",
    "docs/RESULTS.md",
)

# A path that a document may claim exists. Only tokens in backticks are
# considered, so prose that merely mentions a name is not a claim.
PATH_TOKEN = re.compile(r"`([A-Za-z0-9_][A-Za-z0-9_./-]*)`")

# A fenced Mermaid block in a Markdown document.
MERMAID_BLOCK = re.compile(r"```mermaid\s(.*?)```", re.DOTALL)

# Words that turn a path mention into a statement about the future. A path
# mentioned on a line that carries one of these is not claimed to exist.
PLANNED_MARKERS = (
    "planned",
    "not started",
    "not yet",
    "deliverable of",
    "future",
    "will be",
    "to be added",
    "once committed",
)


def normalize(text):
    """Return the text in a form that regular expressions can match.

    The documents wrap sentences across lines, spell multiplication as the
    LaTeX command or as a Unicode sign, and escape backslashes
    inconsistently between inline and fenced mathematics. Normalizing all
    of that in one place keeps the individual patterns readable.
    """
    text = text.replace("\r\n", "\n")
    # Horizontal whitespace is collapsed but the line breaks are kept, because
    # the table checks need the row structure of the document.
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r" *\n *", "\n", text)
    text = text.replace("\\\\", "\\")
    text = text.replace("\\times", "*")
    text = text.replace("\u2212", "-")  # Minus sign.
    text = text.replace("\u00d7", "*")  # Multiplication sign.
    text = text.replace("\u00b7", "*")  # Middle dot.
    text = text.replace("\u00b2", "^2")  # Superscript two.
    text = text.replace("\u2248", "~")  # Almost equal to.
    text = text.replace("\u2260", "!=")  # Not equal to.
    text = text.replace("\u2192", "->")  # Rightwards arrow.
    text = text.replace("\u2014", "-")  # Em dash.
    text = text.replace("\u2013", "-")  # En dash.
    text = text.replace("\u201c", '"').replace("\u201d", '"')
    text = text.replace("\u2019", "'")
    # The inline-math delimiters are dropped, but the code span they wrap
    # keeps its backticks so that path tokens survive normalization.
    text = text.replace("$`", "`").replace("`$", "`")
    # The LaTeX spelling of the approximation sign states the same claim as
    # the Unicode sign, so both normalize to the same marker.
    text = text.replace("\\approx", "~")
    return text


def flatten(text):
    """Return the text as a single line.

    A sentence may wrap across lines, so a claim that is matched in prose is
    matched in a flattened copy of the document.
    """
    return re.sub(r"\s+", " ", text)


def plain(text):
    """Return the text without its code-span markers.

    Prose claims are matched without the backticks, so a claim written
    inside or outside inline mathematics is matched the same way.
    """
    return text.replace("`", "")


class Report:
    """Collects the verdict of every check and prints them in order."""

    def __init__(self):
        self.failures = 0
        self.unverifiable = 0
        self.lines = []

    def ok(self, name, detail):
        """Record a check that passed."""
        self.lines.append("PASS %s: %s" % (name, detail))

    def fail(self, name, detail):
        """Record a check that found a claim to be wrong."""
        self.failures += 1
        self.lines.append("FAIL %s: %s" % (name, detail))

    def cannot_verify(self, name, detail):
        """Record a check that could not find the claim it must verify."""
        self.unverifiable += 1
        self.lines.append("UNVERIFIABLE %s: %s" % (name, detail))

    def finish(self):
        """Print the collected verdicts and return the process exit code."""
        for line in self.lines:
            print(line)
        if self.unverifiable:
            print(
                "%d check(s) could not verify their claim; review the guard "
                "before trusting the run." % self.unverifiable
            )
        if self.failures:
            print("%d check(s) found a wrong claim." % self.failures)
            return EXIT_WRONG_CLAIM
        if self.unverifiable:
            return EXIT_CANNOT_VERIFY
        print("All %d checks passed." % len(self.lines))
        return EXIT_OK


class Repository:
    """The repository tree, its tracked files and its document texts."""

    def __init__(self, root):
        self.root = root
        self.tracked = self._tracked_files()
        self._texts = {}
        self._raw = {}

    def _tracked_files(self):
        """Return the tracked file paths, relative to the repository root.

        Only tracked files count: a file that exists only on disk does not
        make a committed claim true.
        """
        try:
            output = subprocess.run(
                ["git", "ls-files", "-z"],
                cwd=self.root,
                check=True,
                capture_output=True,
            ).stdout
        except (OSError, subprocess.CalledProcessError):
            return None
        if output is None:
            return None
        return [
            name.decode("utf-8")
            for name in output.split(b"\0")
            if name
        ]

    def exists(self, path):
        """Return whether the given repository-relative path is tracked."""
        if self.tracked is None:
            return False
        if path.endswith("/"):
            prefix = path
            return any(name.startswith(prefix) for name in self.tracked)
        return path in self.tracked

    def raw(self, path):
        """Return the file content exactly as it is stored."""
        if path not in self._raw:
            try:
                with open(
                    os.path.join(self.root, path), encoding="utf-8"
                ) as handle:
                    self._raw[path] = handle.read()
            except OSError:
                raise LookupError("cannot read %s" % path)
        return self._raw[path]

    def text(self, path):
        """Return the normalized text of a tracked document."""
        if path not in self._texts:
            self._texts[path] = normalize(self.raw(path))
        return self._texts[path]

    def prose(self, path):
        """Return the document as one line, without its code markers."""
        return plain(flatten(self.text(path)))


def find_root():
    """Return the repository root, or None when it cannot be determined."""
    try:
        output = subprocess.run(
            ["git", "rev-parse", "--show-toplevel"],
            cwd=os.path.dirname(os.path.abspath(__file__)),
            check=True,
            capture_output=True,
        ).stdout.decode("utf-8").strip()
    except (OSError, subprocess.CalledProcessError):
        return None
    return output or None


def sentence_around(text, index):
    """Return the sentence that contains the given offset.

    A path that a sentence marks as future work is not claimed to exist,
    so the exemption is scoped to one sentence rather than to the whole
    document.
    """
    begin = 0
    for match in re.finditer(r"\.", text[:index]):
        begin = match.end()
    end = len(text)
    match = re.search(r"\.", text[index:])
    if match:
        end = index + match.end()
    return text[begin:end]


def issue_numbers(text):
    """Return the issue numbers a document names, with ranges expanded.

    A range such as #1-#15 names every issue in between, so the range is
    expanded before two documents are compared.
    """
    numbers = set()
    for start, end in re.findall(r"#(\d+)\s*[-\u2013\u2014]\s*#(\d+)", text):
        first, last = int(start), int(end)
        if first <= last and last - first < 200:
            numbers.update(range(first, last + 1))
    for value in re.findall(r"#(\d+)", text):
        numbers.add(int(value))
    return numbers


# Characters that were used as placeholders while the files of this
# repository were written. A placeholder that reaches a committed file means
# the file was produced from a broken template.
PLACEHOLDER_MARKERS = ("\u00a4", "\u00a7")


def check_no_placeholders(report, repo):
    """No committed file may carry a placeholder from its own generation."""
    wrong = []
    for path in repo.tracked:
        if path.endswith(".png"):
            continue
        try:
            text = repo.raw(path)
        except LookupError:
            continue
        for marker in PLACEHOLDER_MARKERS:
            if marker in text:
                wrong.append("%s carries %r" % (path, marker))
    if wrong:
        report.fail("no-placeholder-markers", "; ".join(wrong))
    else:
        report.ok(
            "no-placeholder-markers", "no committed file carries a placeholder"
        )


def check_workflow_expressions(report, repo):
    """Every workflow expression must be closed and balanced.

    A malformed expression stops the workflow before any job starts, so the
    run reports a failure with no steps to inspect.
    """
    wrong = []
    for path in repo.tracked:
        if not path.startswith(".github/workflows/"):
            continue
        text = repo.raw(path)
        for match in re.finditer(r"\$\{\{", text):
            start = match.end()
            finish = text.find("}}", start)
            if finish < 0:
                wrong.append(
                    "%s has an expression that is never closed" % path
                )
                continue
            expression = text[start:finish]
            if expression.count("{") != expression.count("}"):
                wrong.append(
                    "%s has an unbalanced expression %r"
                    % (path, expression.strip())
                )
            if "${{" in expression:
                wrong.append(
                    "%s has a nested expression %r" % (path, expression.strip())
                )
    if wrong:
        report.fail("workflow-expressions", "; ".join(wrong))
    else:
        report.ok(
            "workflow-expressions",
            "every workflow expression is closed and balanced",
        )


def table_rows(body):
    """Return the rows of the first table in the given text.

    Only the contiguous run of table lines is read, so a table that follows
    another one cannot be mistaken for part of it.
    """
    rows = []
    for line in body.split("\n"):
        stripped = line.strip()
        if stripped.startswith("|"):
            rows.append(stripped)
        elif rows:
            break
    return rows


def section(text, start, end):
    """Return the slice of text between two headings, or None."""
    begin = text.find(start)
    if begin < 0:
        return None
    finish = text.find(end, begin + len(start))
    if finish < 0:
        return text[begin:]
    return text[begin:finish]


def check_methods_done(report, repo):
    """Every path the methods document lists as done must exist.

    The Done section used to claim a src/ and a tests/ tree that was never
    committed.
    """
    text = repo.text("docs/METHODS.md")
    body = section(text, "## Done", "## Intended")
    if body is None:
        report.cannot_verify(
            "methods-done-paths", "the Done section is missing from METHODS.md"
        )
        return
    missing = []
    for match in PATH_TOKEN.finditer(body):
        path = match.group(1)
        if "/" not in path:
            continue
        sentence = sentence_around(body, match.start())
        if any(marker in sentence.lower() for marker in PLANNED_MARKERS):
            continue
        if not repo.exists(path):
            missing.append(path)
    if missing:
        report.fail(
            "methods-done-paths",
            "METHODS.md lists as done paths that are not in the tree: %s"
            % ", ".join(sorted(set(missing))),
        )
    else:
        report.ok("methods-done-paths", "every path listed as done exists")


def check_methods_backlog(report, repo):
    """The methods document must cover the same issues as the README table.

    The README carries the canonical issue map; the methods document used
    to enumerate only four of the fifteen cards.
    """
    methods = repo.prose("docs/METHODS.md")
    readme = repo.text("README.md")
    table = section(readme, "| # | Task | Size | Depends on |", "Dependency chains")
    if table is None:
        report.cannot_verify(
            "methods-backlog-coverage", "the README issue table is missing"
        )
        return
    methods_issues = issue_numbers(methods)
    readme_issues = issue_numbers(table)
    if not readme_issues:
        report.cannot_verify(
            "methods-backlog-coverage", "the README issue table lists no issues"
        )
        return
    if methods_issues != readme_issues:
        report.fail(
            "methods-backlog-coverage",
            "METHODS.md names issues %s but the README table names %s"
            % (
                ", ".join(str(value) for value in sorted(methods_issues)),
                ", ".join(str(value) for value in sorted(readme_issues)),
            ),
        )
    else:
        report.ok(
            "methods-backlog-coverage",
            "both documents name the same %d issues" % len(readme_issues),
        )


def check_scope_claim(report, repo):
    """The honest-scope section must not claim files that do not exist.

    The section used to say the repository contains planning, software,
    and synthetic tests, while the tree holds documents only.
    """
    body = section(
        repo.prose("docs/EXTENDED_INTRODUCTION.md"),
        "## 10. Honest scope: triage must never diagnose",
        "## Learn more",
    )
    if body is None:
        report.cannot_verify(
            "scope-claim", "the honest-scope section is missing"
        )
        return
    match = re.search(
        r"the repository currently contains ([^.]*)\.", body, re.IGNORECASE
    )
    if not match:
        report.cannot_verify(
            "scope-claim",
            "no statement of what the repository contains was found",
        )
        return
    claimed = match.group(1)
    candidates = {
        "planning": ("docs/",),
        "planning documents": ("docs/",),
        "planning figures": ("docs/figures/",),
        "software": ("src/",),
        "code": ("src/",),
        "synthetic tests": ("tests/",),
        "tests": ("tests/",),
        "repository checks": ("tools/",),
    }
    items = [
        item.strip()
        for item in re.split(r",| and ", claimed)
        if item.strip()
    ]
    unknown = []
    absent = []
    for item in items:
        key = re.sub(r"\s+only$", "", item.strip()).lower()
        if key not in candidates:
            unknown.append(item)
            continue
        if not any(repo.exists(path) for path in candidates[key]):
            absent.append(item)
    if unknown:
        report.cannot_verify(
            "scope-claim",
            "cannot verify the claimed content %s; extend the checker"
            % ", ".join(unknown),
        )
    elif absent:
        report.fail(
            "scope-claim",
            "the scope section claims the repository contains %s, which is "
            "not in the tree" % ", ".join(absent),
        )
    else:
        report.ok("scope-claim", "every claimed part of the repository exists")


def check_readme_layout(report, repo):
    """The README layout table must match the tree in both directions.

    A row marked committed must exist, and a row marked planned must not
    exist yet, so the table cannot silently go stale.
    """
    body = section(
        repo.text("README.md"), "## Repository layout", "## Keywords"
    )
    if body is None:
        report.cannot_verify(
            "readme-layout-table", "the repository layout table is missing"
        )
        return
    wrong = []
    for row in table_rows(body):
        cells = [cell.strip() for cell in row.strip("|").split("|")]
        if len(cells) != 3:
            continue
        path = cells[0].strip("`")
        status = cells[2]
        if "/" not in path:
            continue
        committed = status.lower().startswith("committed")
        planned = "planned" in status.lower()
        if committed and not repo.exists(path):
            wrong.append("%s is marked committed but is not tracked" % path)
        if planned and repo.exists(path):
            wrong.append("%s is marked planned but is already tracked" % path)
    if wrong:
        report.fail("readme-layout-table", "; ".join(wrong))
    else:
        report.ok("readme-layout-table", "every row agrees with the tree")


def check_results_table_one(report, repo):
    """The completed status table must agree with the tree."""
    body = section(
        repo.text("docs/RESULTS.md"),
        "**Table 1.",
        "*Caption: Component-by-component",
    )
    if body is None:
        report.cannot_verify(
            "results-status-table", "Table 1 is missing from RESULTS.md"
        )
        return
    wrong = []
    for row in table_rows(body):
        cells = [cell.strip() for cell in row.strip("|").split("|")]
        if len(cells) != 3:
            continue
        component, status = cells[0], cells[1]
        paths = [
            token.strip("`")
            for token in PATH_TOKEN.findall(component)
            if "/" in token
        ]
        for path in paths:
            if status.lower().startswith("committed") and not repo.exists(path):
                wrong.append("%s is marked committed but is not tracked" % path)
            if status.lower().startswith("not started") and repo.exists(path):
                wrong.append("%s is marked not started but is tracked" % path)
    if wrong:
        report.fail("results-status-table", "; ".join(wrong))
    else:
        report.ok("results-status-table", "every row agrees with the tree")


def check_figure1_caption(report, repo):
    """Every copy of the Figure 1 caption must be the canonical one."""
    wrong = []
    for path in FIGURE1_DOCUMENTS:
        if FIGURE1_CAPTION not in repo.prose(path):
            wrong.append(path)
    if wrong:
        report.fail(
            "figure1-caption-canonical",
            "the canonical Figure 1 caption is missing from %s"
            % ", ".join(wrong),
        )
    else:
        report.ok(
            "figure1-caption-canonical",
            "all %d documents carry the same caption" % len(FIGURE1_DOCUMENTS),
        )


def check_figure1_alt_text(report, repo):
    """The alternative text must repeat the caption it describes.

    A screen reader reads the alternative text, so it is a copy of the
    caption and must name the same stages.
    """
    wrong = []
    for path in (
        "README.md",
        "docs/INTRODUCTION.md",
        "docs/EXTENDED_INTRODUCTION.md",
    ):
        text = repo.text(path)
        match = re.search(
            r"!\[[^\]]*\]\([^)]*01-concept-schematic\.png\)", text
        )
        if not match:
            wrong.append("%s has no alternative text" % path)
            continue
        alt = plain(match.group(0)[2:].split("](")[0]).strip()
        if alt != FIGURE1_CAPTION:
            wrong.append("%s has a different alternative text" % path)
    if wrong:
        report.fail("figure1-alt-text", "; ".join(wrong))
    else:
        report.ok(
            "figure1-alt-text",
            "both alternative texts repeat the canonical caption",
        )


def check_figure1_source_claim(report, repo):
    """No document may advertise the Mermaid as the raster's source.

    The Mermaid in the figures folder is the planned-pipeline diagram; the
    committed raster is a separate planning illustration with no
    regeneration script.
    """
    forbidden = (
        "the Mermaid source of the same diagram",
        "Editable Mermaid source",
    )
    wrong = []
    for path in (
        "README.md",
        "docs/INTRODUCTION.md",
        "docs/EXTENDED_INTRODUCTION.md",
    ):
        text = repo.prose(path)
        for phrase in forbidden:
            if phrase in text:
                wrong.append("%s still claims %r" % (path, phrase))
    source = repo.prose("docs/figures/concept_figure.md")
    if "is not the source of" not in source:
        wrong.append("docs/figures/concept_figure.md does not say what it holds")
    if wrong:
        report.fail("figure1-source-claim", "; ".join(wrong))
    else:
        report.ok(
            "figure1-source-claim",
            "no document claims the Mermaid renders the committed raster",
        )


def check_figure1_mermaid_sync(report, repo):
    """The two copies of the planned-pipeline Mermaid must be identical."""
    source_blocks = MERMAID_BLOCK.findall(repo.raw("docs/figures/concept_figure.md"))
    extended_blocks = MERMAID_BLOCK.findall(repo.raw("docs/EXTENDED_INTRODUCTION.md"))
    if not source_blocks:
        report.cannot_verify(
            "planned-pipeline-mermaid-sync",
            "docs/figures/concept_figure.md holds no Mermaid block",
        )
        return
    if len(extended_blocks) < 2:
        report.cannot_verify(
            "planned-pipeline-mermaid-sync",
            "the extended introduction holds fewer than two Mermaid blocks",
        )
        return
    if source_blocks[0] != extended_blocks[1]:
        report.fail(
            "planned-pipeline-mermaid-sync",
            "the Mermaid in docs/figures/concept_figure.md differs from the "
            "planned-pipeline Mermaid in the extended introduction",
        )
    else:
        report.ok(
            "planned-pipeline-mermaid-sync",
            "both copies of the planned pipeline are byte-identical",
        )


def parse_number(text):
    """Return the number at the start of the text, or None.

    A claim that ends in a sentence period is common in the documents, so
    the trailing character must not be part of the number.
    """
    match = re.match(r"-?[0-9]+(?:\.[0-9]+)?", text.strip())
    if not match:
        return None
    return float(match.group(0))


def number_after(text, pattern, name, report, expected=None, tolerance=0.005):
    """Check the number that follows a pattern against an expected value.

    When the pattern is absent the claim cannot be verified, which is
    reported as unverifiable rather than as a pass.
    """
    match = re.search(pattern, text)
    if not match:
        report.cannot_verify(
            name, "the claim is not stated in the expected form any more"
        )
        return
    claimed = parse_number(match.group(1))
    if claimed is None or expected is None:
        return
    if abs(expected - claimed) > tolerance:
        report.fail(
            name,
            "the document claims %s but the counts give %s"
            % (claimed, round(expected, 6)),
        )
    else:
        report.ok(name, "%s matches the recomputed value" % claimed)


def percent_after(text, pattern, name, report, expected=None, tolerance=0.005):
    """Check a percentage claim against an expected fraction."""
    match = re.search(pattern, text)
    if not match:
        report.cannot_verify(
            name, "the claim is not stated in the expected form any more"
        )
        return
    parsed = parse_number(match.group(1))
    if parsed is None or expected is None:
        return
    claimed = parsed / 100.0
    if abs(expected - claimed) > tolerance:
        report.fail(
            name,
            "the document claims %s%% but the counts give %s"
            % (claimed * 100, round(expected * 100, 4)),
        )
    else:
        report.ok(
            name, "%s%% matches the recomputed value" % (claimed * 100)
        )


def check_arithmetic(report, repo):
    """Recompute every worked example in the extended introduction."""
    text = repo.prose("docs/EXTENDED_INTRODUCTION.md")

    # The entropy of a queue of 60 recordings with 6 abnormal ones.
    entropy = -(6 / 60) * math.log2(6 / 60) - (54 / 60) * math.log2(54 / 60)
    number_after(
        text,
        r"H = -\(6/60\)\\log_2\(6/60\) - \(54/60\)\\log_2\(54/60\) ~ ([0-9.]+)",
        "entropy-formula",
        report,
        expected=entropy,
    )
    algebraic = (
        math.log2(60)
        - (6 / 60) * math.log2(6)
        - (54 / 60) * math.log2(54)
    )
    number_after(
        text,
        r"costs log2\(60\) - \(6/60\)\*log2\(6\) - \(54/60\)\*log2\(54\) ~ ([0-9.]+)",
        "entropy-algebraic-form",
        report,
        expected=algebraic,
    )

    # The expected calibration error of a single bucket.
    number_after(
        text,
        r"\|0\.80 - 0\.60\| = ([0-9.]+)",
        "expected-calibration-error",
        report,
        expected=abs(0.80 - 0.60),
    )

    # The net benefit of the model at the 20% threshold.
    match = re.search(
        r"net benefit = 16/100 - 14/100 \* 0\.25 = ([0-9.]+) - ([0-9.]+) = ([0-9.]+)",
        text,
    )
    if not match:
        report.cannot_verify(
            "net-benefit-equation", "the net-benefit worked example is missing"
        )
    else:
        first, second, third = (float(value) for value in match.groups())
        recomputed = 16 / 100 - (14 / 100) * 0.25
        if abs(recomputed - third) > 0.0005 or abs((first - second) - third) > 0.0005:
            report.fail(
                "net-benefit-equation",
                "the document claims %s but 16/100 - 14/100 * 0.25 is %s"
                % (third, round(recomputed, 6)),
            )
        else:
            report.ok(
                "net-benefit-equation",
                "the net benefit %s follows from the counts" % third,
            )

    # The two free strategies at the same threshold.
    number_after(
        text,
        r"causes 80 false alarms -> 0\.20 - 0\.80 \* 0\.25 = ([0-9.]+)",
        "treat-all-net-benefit",
        report,
        expected=0.20 - (0.80 * 0.25),
    )
    number_after(
        text,
        r"At rate 1, treat-all scores 0\.20 - 0\.80 = (-?[0-9.]+), treat-none 0",
        "treat-all-at-rate-one",
        report,
        expected=0.20 - 0.80,
    )
    number_after(
        text,
        r"16 catches, 14 alarms ledger reads 0\.16 - 0\.14 = ([0-9.]+)",
        "model-net-benefit-at-rate-one",
        report,
        expected=0.16 - 0.14,
    )

    # The confusion table of the worked example.
    table = re.search(
        r"truly abnormal truly normal flagged ([0-9]+) ([0-9]+) not flagged ([0-9]+) ([0-9]+)",
        text,
    )
    if not table:
        report.cannot_verify(
            "confusion-table", "the worked-example confusion table is missing"
        )
    else:
        tp, fp, fn, tn = (int(value) for value in table.groups())
        total = tp + fp + fn + tn
        if total != 100:
            report.fail(
                "confusion-table",
                "the table holds %d recordings, not the 100 it claims" % total,
            )
        else:
            report.ok(
                "confusion-table",
                "the table holds 100 recordings and %d normals" % (fp + tn),
            )
        percent_after(
            text,
            r"Catch rate = 18/20 = ([0-9.]+)%",
            "catch-rate",
            report,
            expected=tp / (tp + fn),
        )
        burden = re.search(
            r"false-alarm burden = ([0-9]+) per ([0-9]+) normals", text
        )
        if not burden:
            report.cannot_verify(
                "false-alarm-burden", "the false-alarm burden is missing"
            )
        elif int(burden.group(1)) != fp or int(burden.group(2)) != fp + tn:
            report.fail(
                "false-alarm-burden",
                "the document claims %s false alarms per %s normals, the table "
                "holds %d and %d"
                % (burden.group(1), burden.group(2), fp, fp + tn),
            )
        else:
            report.ok(
                "false-alarm-burden",
                "%s false alarms per %s normals match the table"
                % (fp, fp + tn),
            )
        number_after(
            text,
            r"\\frac\{3\}\{3 \+ 77\} ~ ([0-9.]+)",
            "false-alarm-rate",
            report,
            expected=3 / 80,
            tolerance=0.005,
        )
        number_after(
            text,
            r"\\frac\{18\}\{18 \+ 3\} ~ ([0-9.]+)",
            "precision",
            report,
            expected=18 / 21,
        )

    # The pairwise ranking count behind the AUROC example.
    pairs = re.search(
        r"3 \* 3 = ([0-9]+) pairs; the abnormal wins ([0-9]+)", text
    )
    if not pairs:
        report.cannot_verify(
            "auroc-pair-count", "the AUROC pair count is missing"
        )
    else:
        counted, wins = int(pairs.group(1)), int(pairs.group(2))
        if counted != 9 or wins != 8:
            report.fail(
                "auroc-pair-count",
                "the document counts %d pairs and %d wins, three abnormals "
                "against three normals give 9 pairs and 8 wins"
                % (counted, wins),
            )
        else:
            report.ok(
                "auroc-pair-count", "%d pairs and %d wins, as counted" % (counted, wins)
            )
    number_after(
        text,
        r"= 8/9 ~ ([0-9.]+)",
        "auroc-value",
        report,
        expected=8 / 9,
    )

    # The distance of the outlier point from the normal cloud.
    number_after(
        text,
        r"sqrt\(\(8-2\)\^2\+\(6-2\)\^2\) = sqrt\(52\) ~ ([0-9.]+)",
        "euclidean-distance",
        report,
        expected=math.sqrt(52),
        tolerance=0.05,
    )

    # The label-agreement arithmetic of the weak-label example.
    match = re.search(
        r"([0-9]+) checked reports, ([0-9]+) agree - ([0-9.]+)% label accuracy",
        text,
    )
    if not match:
        report.cannot_verify(
            "label-agreement-rate", "the label-agreement example is missing"
        )
    else:
        checked = int(match.group(1))
        agree = int(match.group(2))
        claimed = float(match.group(3)) / 100.0
        if abs(agree / checked - claimed) > 0.005:
            report.fail(
                "label-agreement-rate",
                "%d of %d reports is %.4f, not %s"
                % (agree, checked, agree / checked, claimed),
            )
        else:
            report.ok(
                "label-agreement-rate",
                "%d of %d reports agree, as claimed" % (agree, checked),
            )
        percent_after(
            text,
            r"may be ~80/87 ~ ([0-9.]+)%",
            "label-noise-correction",
            report,
            expected=80 / 87,
        )

    # The exchange rates of the two thresholds.
    number_after(
        text,
        r"values a catch at 0\.2/0\.8 = ([0-9.]+) alarms",
        "exchange-rate-at-twenty-percent",
        report,
        expected=0.2 / 0.8,
    )
    number_after(
        text,
        r"the rate is 0\.5/0\.5 = ([0-9.]+)",
        "exchange-rate-at-fifty-percent",
        report,
        expected=0.5 / 0.5,
    )

    # The confidence tiers of the weak-label example.
    match = re.search(
        r"([0-9]+) mined positives: tier 1 = ([0-9]+) .*? tier 2 = ([0-9]+) .*? tier 3 = ([0-9]+)",
        text,
    )
    if not match:
        report.cannot_verify(
            "confidence-tier-sizes", "the confidence-tier example is missing"
        )
    else:
        total = int(match.group(1))
        tiers = sum(int(match.group(index)) for index in (2, 3, 4))
        if tiers != total:
            report.fail(
                "confidence-tier-sizes",
                "the tiers hold %d positives but the example claims %d"
                % (tiers, total),
            )
        else:
            report.ok(
                "confidence-tier-sizes",
                "the three tiers hold %d positives" % tiers,
            )


def main():
    """Run every check and return the process exit code."""
    root = find_root()
    if root is None:
        print(
            "UNVERIFIABLE repository-root: the repository root could not be "
            "determined; refusing to report a pass."
        )
        return EXIT_CANNOT_VERIFY
    repo = Repository(root)
    if repo.tracked is None:
        print(
            "UNVERIFIABLE tracked-files: the tracked file list could not be "
            "read; refusing to report a pass."
        )
        return EXIT_CANNOT_VERIFY
    report = Report()
    check_methods_done(report, repo)
    check_methods_backlog(report, repo)
    check_scope_claim(report, repo)
    check_readme_layout(report, repo)
    check_results_table_one(report, repo)
    check_figure1_caption(report, repo)
    check_figure1_alt_text(report, repo)
    check_figure1_source_claim(report, repo)
    check_figure1_mermaid_sync(report, repo)
    check_no_placeholders(report, repo)
    check_workflow_expressions(report, repo)
    check_arithmetic(report, repo)
    return report.finish()


if __name__ == "__main__":
    sys.exit(main())
