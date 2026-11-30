"""Compare the measured tables in both editions with their archived observations."""

import hashlib
import json
import math
import re
from pathlib import Path
from statistics import NormalDist

import numpy as np
import pandas as pd
import pytest
from scipy import stats
from sklearn.preprocessing import PolynomialFeatures

pytestmark = pytest.mark.tier2
ROOT = Path(__file__).resolve().parents[2]
ARCHIVE = ROOT / "docs/audits/2026-11-19_time_series_dml"
PROTOCOL = ROOT / "docs/plans/active/2026-11-29_chapter_tables_protocol.md"
Z = NormalDist().inv_cdf(0.975)


def csv(name):
    return pd.read_csv(ARCHIVE / f"{name}.csv")


def interval(theta, se, digits):
    return f"[{theta - Z * se:.{digits}f}, {theta + Z * se:.{digits}f}]"


def retail_tables():
    archive = csv("retail-results").set_index(["sample", "controls", "folds"])
    assert archive.index.is_unique
    all_rows = archive.loc["all"]
    pooled = all_rows.loc["base", "shuffled"]
    dependence = [
        ("Independent rows", f"{pooled.rows:,.0f}", pooled.se_row),
        ("Store", f"{pooled.stores:.0f}", pooled.se_store),
        ("Week", f"{pooled.weeks:.0f}", pooled.se_week),
        ("Store and week", f"{pooled.stores:.0f} and {pooled.weeks:.0f}", pooled.se_store_week),
    ]
    yield (
        "Dependence|Groups|SE|95% interval",
        [
            (label, groups, f"{se:.4f}", interval(pooled.theta, se, 4))
            for label, groups, se in dependence
        ],
    )
    yield (
        "Folds|Brand indicators|Rows|Weeks|Slope|Two-way SE",
        [
            (
                fold.title(),
                {"base": "No", "brand": "Yes"}[controls],
                f"{r.rows:,.0f}",
                f"{r.weeks:.0f}",
                f"{r.theta:.4f}",
                f"{r.se_store_week:.4f}",
            )
            for (controls, fold), r in all_rows.iterrows()
        ],
    )
    groups = {
        "dominicks": "Dominick's",
        "minute.maid": "Minute Maid",
        "tropicana": "Tropicana",
        "low_income": "Lower income",
        "high_income": "Higher income",
    }
    subgroup_rows = []
    for group, label in groups.items():
        r = archive.loc[group, "base", "shuffled"]
        subgroup_rows.append(
            (
                label,
                f"{r.rows:,.0f}",
                f"{r.theta:.4f}",
                f"{r.se_store_week:.4f}",
                interval(r.theta, r.se_store_week, 4),
            )
        )
    yield "Subgroup|Rows|Slope|Two-way SE|95% interval", subgroup_rows


def draw_metrics(group, truth, expected_seeds):
    assert sorted(group.index) == list(expected_seeds)
    estimate, se = group["theta"], group["se"]
    assert np.isfinite(estimate).all() and np.isfinite(se).all() and (se > 0).all()
    covered = (estimate - truth).abs() <= Z * se
    np.testing.assert_array_equal(covered.astype(int), group["covered"])
    p = covered.mean()
    moments = (f"{estimate.mean() - truth:+.4f}", f"{estimate.std(ddof=1):.4f}", f"{se.mean():.4f}")
    proportion = (f"{p:.1%}", f"{100 * math.sqrt(p * (1 - p) / len(group)):.2f}")
    return moments, f"{covered.sum()}/{len(group)}", proportion


def chapter5_table(edition):
    labels = {
        "chapter/shuffled-iid": (
            "Chapter generator, random forests / Shuffled, i.i.d.",
            "Chapter, shuffled forest, i.i.d.",
        ),
        "chapter/forward/lag0": (
            "Chapter generator, random forests / Forward, lag zero",
            "Chapter, forward forest, zero lag",
        ),
        "chapter/forward/auto": (
            "Chapter generator, random forests / Forward, HAC",
            "Chapter, same fit, Bartlett HAC",
        ),
        "persistent/forward/lag0": (
            "Persistent scores, ridge regressions / Forward, lag zero",
            "Persistent scores, forward ridge, zero lag",
        ),
        "persistent/forward/auto": (
            "Persistent scores, ridge regressions / Forward, HAC",
            "Persistent scores, same fit, Bartlett HAC",
        ),
    }
    rows = []
    draws = csv("chapter5-draws").set_index("replication")
    for fit, group in draws.groupby("fit"):
        moments, _, proportion = draw_metrics(group, 2, range(200))
        assert group.n_used.nunique() == 1
        tex_label, web_label = labels[fit]
        label = tex_label if edition == "tex" else web_label
        rows.append((label, str(group.n_used.iloc[0]), *moments, *proportion))
    header = (
        "Fit and SE|Scored|Bias|Emp. SD|Mean SE|Coverage|MCSE"
        if edition == "tex"
        else "Design, fit and standard error|Scored rows|Mean bias|Empirical SD|Mean SE|Coverage|MC SE (pp)"
    )
    yield header, rows


def covered_t(group, truth):
    """Coverage with t critical values on one fewer degrees of freedom than the clusters."""
    (units,) = group.n_units.unique()
    q = stats.t.ppf(0.975, units - 1)
    covered = ((group.theta - truth).abs() <= q * group.se).astype(int)
    np.testing.assert_array_equal(covered, group.covered_t)
    return int(units), covered.sum()


def panel_table(edition):
    labels = {"pooled": "Pooled", "individual": "Individual FE", "twoway": "Two-way FE"}
    rows = []
    for method, group in csv("panel-draws").set_index("seed").groupby("method"):
        assert group.error.isna().all() and (group.n_scored == 600).all()
        moments, covered, _ = draw_metrics(group, 2, range(1000, 1100))
        if method == "pooled":
            assert group.covered_t.isna().all()
            with_t = "—"
        else:
            units, n = covered_t(group, 2)
            assert units == 40
            with_t = f"{n}/{len(group)}"
        rows.append((labels[method], *moments, covered, with_t))
    sd = "Emp. SD" if edition == "tex" else "Empirical SD"
    yield f"Method|Bias|{sd}|Mean SE|Covered|With t_{{39}}", rows


def dictionary_columns(nuisance, controls):
    """What the learners see: the cubic dictionary, or the controls and their unit means."""
    if nuisance == "basis_within":
        return (
            PolynomialFeatures(3, include_bias=False)
            .fit(np.zeros((1, controls)))
            .n_output_features_
        )
    return 2 * controls


def insurance_tables():
    controls = {
        "lag": "lag",
        "lag+firm": "lag, firm",
        "lag+macro": "lag, macro",
        "lag+firm+macro": "lag, firm, macro",
    }
    draws = csv("insurance-panel-draws").rename(columns={"estimate": "theta"}).set_index("seed")
    rows = []
    for nuisance in ("basis_within", "cre"):
        for design, label in controls.items():
            group = draws[(draws.nuisance == nuisance) & (draws.design == design)]
            # A failed fit would stay a row and count as not covered; none failed.
            assert group.failure.isna().all() and (group.target == -0.8).all()
            assert (group.n_used == 1190).all()
            warned = group.not_validated_warnings.sum()
            assert warned == (len(group) if nuisance == "cre" else 0)
            moments, _, _ = draw_metrics(group, -0.8, range(42, 242))
            units, n_t = covered_t(group, -0.8)
            assert units == 10
            (p,) = group.n_controls.unique()
            rows.append(
                (
                    nuisance,
                    label,
                    str(dictionary_columns(nuisance, p)),
                    *moments,
                    str(group.covered.sum()),
                    str(n_t),
                )
            )
    yield "Treatment|Controls|Columns|Bias|Emp. SD|Mean SE|Covered|With t_9", rows
    windows = csv("insurance-rolling-draws")
    assert windows.failure.isna().all()
    rolling = []
    for label, regime in (("Before the break", "pre"), ("After the break", "post")):
        group = windows[windows.regime == regime]
        error = group.estimate - group.truth
        covered = ((group.estimate - group.truth).abs() <= Z * group.se).astype(int)
        np.testing.assert_array_equal(covered, group.covered)
        rolling.append(
            (
                label,
                str(len(group)),
                f"{group.estimate.mean():.4f}",
                f"{group.se.mean():.4f}",
                f"{error.mean():+.4f}",
                f"{error.std(ddof=1):.4f}",
                f"{covered.mean():.1%}",
            )
        )
    group = windows[windows.regime == "mixed"]
    rolling.append(
        (
            "Across it",
            str(len(group)),
            f"{group.estimate.mean():.4f}",
            f"{group.se.mean():.4f}",
            "—",
            "—",
            "—",
        )
    )
    yield "Windows|Count|Mean estimate|Mean SE|Mean error|Error SD|Covered", rolling


def retention_table():
    labels = {
        "Price in tens of dollars": "Ten-dollar price change",
        "Price in dollars": "One-dollar price change",
        "Offer": "Renewal offer",
        "Offer with outcome offset": "Offer, outcome plus 100",
    }
    yield (
        "Contrast|Truth|Estimate|SE|95% interval",
        [
            (
                labels[r.specification],
                f"{r.target:.4f}",
                f"{r.estimate:.4f}",
                f"{r.se:.4f}",
                interval(r.estimate, r.se, 4),
            )
            for r in csv("chapter10-pipeline").itertuples()
        ],
    )


def source(chapter, edition):
    if edition == "tex":
        path = ROOT / f"chapters/chapter_{chapter}.tex"
    else:
        (path,) = (ROOT / "web/src/content/chapters").glob(f"chapter{chapter}-*.mdx")
    return path.read_text()


def read_table(text, header, edition):
    """Locate the table by column labels and retain the group label of each TeX row."""
    columns = tuple(header.split("|"))
    section = ""
    in_table = False
    rows = []
    label = ""
    for line in text.splitlines():
        line = line.strip()
        if edition == "tex":
            if in_table and line.startswith(r"\end{tabular}"):
                break
            if in_table and line.startswith(r"\multicolumn"):
                section = re.search(r"\\textit\{([^}]*)\}", line)[1] + " / "
            if "&" not in line or not line.endswith(r"\\"):
                continue
            fields = line[:-2].split("&")
        else:
            if not line.startswith("|"):
                if in_table:
                    break
                continue
            fields = line.strip("|").split("|")
            if all(re.fullmatch(r"\s*:?-+:?\s*", field) for field in fields):
                continue
        cells = tuple(
            re.sub(r"\\texttt\{([^{}]*)\}", r"\1", field.strip())
            .replace("`", "")
            .replace(r"\_", "_")
            .replace("$", "")
            .replace(r"\%", "%")
            .replace(r"\ ", " ")
            .replace("---", "—")
            .replace("−", "-")
            .replace("–", "-")
            .replace("--", "-")
            for field in fields
        )
        if cells == columns:
            in_table = True
        elif in_table:
            # A row whose first cell is empty continues the group of the row above it.
            label = cells[0] or label
            rows.append((section + label, *cells[1:]))
    assert in_table, f"Missing {edition} table with columns {columns}"
    return rows


def check_cells(text, header, expected, edition):
    actual = read_table(text, header, edition)
    columns = header.split("|")
    # Each row has one label except the crossed designs: folds and brands, treatment and controls.
    n_keys = 2 if columns[0] in ("Folds", "Treatment") else 1
    by_label = {row[:n_keys]: row for row in actual}
    assert len(by_label) == len(actual) == len(expected), (header, "row count or duplicate labels")
    for row in expected:
        label = row[:n_keys]
        assert label in by_label, (header, label)
        for column, observed, reference in zip(columns, by_label[label], row, strict=True):
            assert observed == reference, f"{edition} {label} {column}: {observed} vs {reference}"


@pytest.mark.parametrize("chapter", ["04", "05", "06", "08", "10"])
@pytest.mark.parametrize("edition", ["tex", "mdx"])
def test_measured_chapter_tables_match_archives(chapter, edition):
    tables = {
        "04": retail_tables,
        "05": lambda: chapter5_table(edition),
        "06": lambda: panel_table(edition),
        "08": insurance_tables,
        "10": retention_table,
    }
    text = source(chapter, edition)
    expected = list(tables[chapter]())
    row_counts = {"04": 13, "05": 5, "06": 3, "08": 11, "10": 4}
    assert sum(len(rows) for _, rows in expected) == row_counts[chapter]
    for header, rows in expected:
        check_cells(text, header, rows, edition)


@pytest.mark.parametrize("edition", ["tex", "mdx"])
def test_detects_corrupted_coverage_in_second_forward_design(edition):
    original = source("05", edition)
    # Mutate the second design only, even when its published percentage changes.
    if edition == "tex":
        marker = r"\textit{Persistent scores, ridge regressions}"
        prefix, section = original.split(marker, 1)
        prefix += marker
        row_label = "Forward, lag zero &"
    else:
        prefix, section = "", original
        row_label = "| Persistent scores, forward ridge, zero lag |"
    line = next(line for line in section.splitlines() if line.startswith(row_label))
    wrong_line, replacements = re.subn(r"\d+\.\d+(?=\\?%)", "999.9", line, count=1)
    assert replacements == 1
    mutated = prefix + section.replace(line, wrong_line, 1)
    header, rows = next(chapter5_table(edition))
    with pytest.raises(AssertionError, match="Persistent scores.*Coverage"):
        check_cells(mutated, header, rows, edition)


@pytest.mark.parametrize("edition", ["tex", "mdx"])
def test_detects_corrupted_t_coverage_in_the_second_treatment(edition):
    """The cre rows repeat the basis_within rows' control labels; only the treatment tells them apart."""
    original = source("08", edition)
    header, rows = next(insurance_tables())
    if edition == "tex":
        start = original.index(r"\texttt{cre} & lag &")
    else:
        start = original.index("| `cre` | lag |")
    prefix, section = original[:start], original[start:]
    line = next(line for line in section.splitlines() if "lag, firm, macro" in line)
    wrong_line, replacements = re.subn(r"\d+(?=\s*(?:\\\\|\|)\s*$)", "199", line, count=1)
    assert replacements == 1
    mutated = prefix + section.replace(line, wrong_line, 1)
    check_cells(original, header, rows, edition)
    with pytest.raises(AssertionError, match=r"\('cre', 'lag, firm, macro'\) With t_9"):
        check_cells(mutated, header, rows, edition)


def test_provenance_matches_the_frozen_protocol():
    """Each run's configuration is the protocol's; its script and outputs are the files hashed."""
    (block,) = re.findall(r"```json\n(.*?)```", PROTOCOL.read_text(), re.S)
    protocol = json.loads(block)

    def sha(path):
        return hashlib.sha256(path.read_bytes()).hexdigest()

    for name, key in (("panel", "chapter_6"), ("insurance", "chapter_8")):
        provenance = json.loads((ARCHIVE / f"{name}-provenance.json").read_text())
        assert provenance["config"] == protocol[key], name
        assert provenance["pilot"] is False, name
        assert sha(ROOT / provenance["script"]) == provenance["script_sha256"], name
        for output, digest in provenance["outputs"].items():
            assert sha(ARCHIVE / output) == digest, output
