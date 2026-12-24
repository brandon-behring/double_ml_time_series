"""Draw the figures of the chapters.

    python figures.py [NAME ...]

writes ``figures/NAME.pdf`` for the LaTeX edition and ``web/public/figures/NAME.svg`` for the web
edition. Both are committed, because neither build draws them.

Four figures show stored results: ``summary.csv`` of the frozen study and ``rolling.csv``. The other
three explain an idea on one simulated dataset with a fixed seed, drawn anew each time.

Colour never carries a meaning alone: marks also differ in shape or line, because the book may be
printed in grey. Black, greys and white follow the light or dark theme of the web page; the three
colours were checked on both backgrounds for colour-blind readers.
"""

import io
import re
import sys
from collections.abc import Callable
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd
from chapter_studies import example, polynomial_lasso
from sklearn.model_selection import KFold, TimeSeriesSplit
from temporalcv import PurgedKFold

from dml_ts import double_ml
from dml_ts.validation.comparison_designs import CROSS_SECTION, impulse_response

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import font_manager  # noqa: E402
from matplotlib.figure import Figure  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BLUE, ORANGE, AQUA = "#338ced", "#e76624", "#00a888"
INK, AXIS, GRID = "#333333", "#a8a8a8", "#d6d6d6"
THEME = {INK: "ink", AXIS: "grid", GRID: "grid", "#ffffff": "paper"}  # variables of the web page
WIDE = 6.4  # inches: the text column and most of the margin column

for font in font_manager.findSystemFonts():
    if Path(font).name in ("Roboto-Regular.ttf", "Roboto-Bold.ttf", "Roboto-Italic.ttf"):
        font_manager.fontManager.addfont(font)  # the font of the book

plt.rcParams.update(
    {
        "font.family": ["Roboto", "DejaVu Sans"],
        "font.size": 8,
        "axes.titlesize": 8.5,
        "axes.titleweight": "bold",
        "axes.titlelocation": "left",
        "axes.labelsize": 8,
        "axes.edgecolor": AXIS,
        "axes.linewidth": 0.6,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.axisbelow": True,
        "grid.color": GRID,
        "grid.linewidth": 0.5,
        "text.color": INK,
        "axes.labelcolor": INK,
        "axes.titlecolor": INK,
        "xtick.color": AXIS,
        "ytick.color": AXIS,
        "xtick.labelcolor": INK,
        "ytick.labelcolor": INK,
        "xtick.major.size": 0,
        "ytick.major.size": 0,
        "xtick.minor.size": 0,
        "ytick.minor.size": 0,
        "legend.frameon": False,
        "legend.fontsize": 8,
        "lines.linewidth": 1.6,
        "pdf.fonttype": 42,
    }
)
MARK = {"markeredgecolor": "white", "markeredgewidth": 0.8, "markersize": 7}


def study(family: str, design: str, n: int) -> pd.DataFrame:
    """One cell of the frozen study, by method."""
    data = pd.read_csv(HERE / "summary.csv")
    keep = (data["family"] == family) & (data["design"] == design) & (data["n"] == n)
    return data[keep & (data["folds"] == 5)].set_index("method")


def ch01_partialling_out() -> Figure:
    """Raw data, residuals of linear regressions, residuals of cross-fitted learners."""
    rng = np.random.default_rng(1)
    X = rng.normal(size=(500, 2))
    T = X[:, 0] ** 2 + X[:, 1] + rng.normal(size=500)
    Y = 2 * T + X[:, 0] ** 2 + X[:, 1] ** 3 + rng.normal(size=500)
    design = np.column_stack([np.ones(500), X])
    lasso = polynomial_lasso(3).regressor
    learned = double_ml(Y, T, X, outcome_model=lasso, treatment_model=lasso, random_state=0)
    clouds = {
        "Raw data": (T - T.mean(), Y - Y.mean()),
        "Residuals of linear regressions": tuple(
            v - design @ np.linalg.lstsq(design, v, rcond=None)[0] for v in (T, Y)
        ),
        "Residuals of learned predictions": (learned.T_residual, learned.Y_residual),
    }
    figure, panels = plt.subplots(1, 3, figsize=(WIDE, 2.35), sharex=True, sharey=True)
    ends = np.array([-5, 9])
    for panel, (title, (t, y)) in zip(panels, clouds.items()):
        slope = (t @ y) / (t @ t)
        panel.plot(t, y, "o", color=BLUE, alpha=0.3, markersize=2.2, markeredgewidth=0)
        panel.plot(ends, 2 * ends, color=INK, linestyle=(0, (4, 2)), label="true slope 2")
        panel.plot(ends, slope * ends, color=ORANGE, label=f"fitted slope {slope:.2f}")
        panel.set(title=title, xlim=(-6, 14), ylim=(-36, 52), xlabel="treatment")
        panel.set_xticks([-4, 0, 4, 8, 12])
        panel.legend(loc="upper left", handlelength=1.8, borderaxespad=0.1)
    panels[0].set_ylabel("outcome")
    panels[0].set_yticks([-20, 0, 20, 40])
    return figure


def ch02_sizes() -> Figure:
    """Error and coverage by sample size, where two controls confound only together."""
    series = {
        "OLS, linear terms": ("OLS, linear terms", ORANGE, "s", "-"),
        "OLS, spline terms": ("OLS, spline terms", AQUA, "D", "-"),
        "DML-PLR, stack": ("DML, stack", BLUE, "o", "-"),
        "True nuisances, PLR": ("DML, true nuisance functions", INK, "", (0, (4, 2))),
    }
    sizes = [250, 1000, 4000]
    cells = [study("cross_section", "interaction", n) for n in sizes]
    figure, panels = plt.subplots(1, 2, figsize=(WIDE, 2.5))
    for method, (name, colour, marker, line) in series.items():
        for panel, column in zip(panels, ("rmse", "coverage")):
            values = [cell.loc[method, column] for cell in cells]
            panel.plot(sizes, values, marker, color=colour, linestyle=line, label=name, **MARK)
    for panel in panels:
        panel.set_xscale("log")
        panel.set_xticks(sizes, [f"{n:,}" for n in sizes])
        panel.set_xlabel("rows")
        panel.grid(axis="y")
    panels[0].set_yscale("log")
    panels[0].set_yticks([0.03, 0.1, 0.3], ["0.03", "0.10", "0.30"])
    panels[0].set_yticks([], minor=True)
    panels[0].set_title("RMSE")
    panels[1].set_yticks([0, 0.5, 0.95], ["0%", "50%", "95%"])
    panels[1].set_title("Coverage of the 95% interval")
    figure.legend(*panels[0].get_legend_handles_labels(), loc="outside lower center", ncols=4)
    return figure


def ch03_designs() -> Figure:
    """RMSE of four estimators on the seven designs, beside what true nuisance functions reach."""
    designs = {
        "Linear": ("linear", 1000),
        "Smooth": ("smooth", 1000),
        "Interaction": ("interaction", 1000),
        "Effect varies": ("varying effect", 1000),
        "Weak overlap": ("weak overlap", 1000),
        "Many controls": ("many controls", 500),
        "Hidden": ("hidden", 1000),
    }
    methods = {
        "OLS, linear terms": ("OLS, linear terms", ORANGE, "s"),
        "OLS, spline terms": ("OLS, spline terms", AQUA, "D"),
        "DML-PLR, stack": ("DML, slope, stack", BLUE, "o"),
        "DML-AIPW, stack": ("DML, AIPW score, stack", BLUE, "^"),
    }
    figure, panel = plt.subplots(figsize=(WIDE, 3.9))
    middle = []
    for row, key in enumerate(designs.values()):
        cell = study("cross_section", *key)
        best = cell.loc[cell.index.str.startswith("True"), "rmse"].min()
        heights = row + 0.18 * (np.arange(4) - 1.5)
        middle.append(row)
        panel.plot([best, best], [row - 0.4, row + 0.4], color=INK, linewidth=1.2)
        for height, (method, (_, colour, marker)) in zip(heights, methods.items()):
            if method in cell.index:
                error = cell.loc[method, "rmse"]
                panel.plot([best, error], [height, height], color=colour, linewidth=1)
                panel.plot(error, height, marker, color=colour, **MARK | {"markersize": 6.5})
    for name, colour, marker in methods.values():
        panel.plot([], [], marker, color=colour, label=name, **MARK)
    panel.plot([], [], "|", color=INK, markersize=9, label="true nuisance functions")
    panel.set_xscale("log")
    ticks = [0.05, 0.1, 0.2, 0.5, 1.0]
    panel.set_xticks(ticks, [f"{t:g}" for t in ticks])
    panel.set_xticks([], minor=True)
    panel.set_yticks(middle, designs)
    panel.set_ylim(6.6, -0.6)
    panel.spines["left"].set_visible(False)
    panel.grid(axis="x")
    panel.set_xlabel("RMSE around the average effect of 1")
    figure.legend(*panel.get_legend_handles_labels(), loc="outside lower center", ncols=3)
    return figure


def ch05_folds() -> Figure:
    """Which of 40 dates train the learners and which are scored, by scheme."""
    dates = 40
    schemes = {
        "Random folds": KFold(5, shuffle=True, random_state=0),
        "Forward folds": TimeSeriesSplit(5),
        "Two-sided folds, gap 1": PurgedKFold(n_splits=5, purge_gap=1, embargo_pct=0.0),
    }
    figure, panels = plt.subplots(1, 3, figsize=(WIDE, 1.75), sharey=True)
    for panel, (title, scheme) in zip(panels, schemes.items()):
        for fold, (train, scored) in enumerate(scheme.split(np.zeros((dates, 1)))):
            panel.bar(train + 1, 0.42, 0.84, bottom=fold + 0.29, color=BLUE)
            panel.bar(scored + 1, 0.84, 0.84, bottom=fold + 0.08, color=INK)
        panel.set(title=title, xlim=(0, dates + 1), ylim=(5, 0), xlabel="date")
        panel.set_xticks([1, 10, 20, 30, 40])
        panel.set_yticks(np.arange(5) + 0.5, [f"fold {k}" for k in range(1, 6)])
        for side in ("left", "bottom"):
            panel.spines[side].set_visible(False)
    keys = [plt.Rectangle((0, 0), 1, 1, color=c) for c in (INK, BLUE)]
    figure.legend(keys, ["scored", "trains the learners"], loc="outside lower center", ncols=2)
    return figure


def ch05_responses() -> Figure:
    """Mean and spread of 400 estimates of the effect after 0, 1, 4 and 8 periods."""
    methods = {
        "Local projection": ("local projection", ORANGE, "s", -0.28),
        "Vector autoregression": ("vector autoregression", AQUA, "D", 0.0),
        "DML local projection, ridge + boosting": ("DML, ridge + boosting", BLUE, "o", 0.28),
    }
    figure, panels = plt.subplots(1, 2, figsize=(WIDE, 2.6), sharey=True)
    for panel, design in zip(panels, ("linear", "interaction")):
        cell = study("impulse_responses", design, 600)
        every = np.arange(9)
        panel.plot(every, [impulse_response(h) for h in every], color=INK, linewidth=1.2)
        for method, (name, colour, marker, shift) in methods.items():
            rows = cell.loc[method]
            at, mean = rows["at"] + shift, rows["truth"] + rows["bias"]
            spread = 1.96 * rows["sd"]
            panel.vlines(at, mean - spread, mean + spread, color=colour, linewidth=1.4)
            panel.plot(at, mean, marker, color=colour, label=name, **MARK | {"markersize": 6})
        panel.axhline(0, color=AXIS, linewidth=0.6)
        panel.set(title=f"{design.capitalize()} design", xlabel="periods after the treatment")
        panel.set_xticks([0, 1, 4, 8])
        panel.grid(axis="y")
    panels[0].plot([], [], color=INK, linewidth=1.2, label="true effect")
    figure.legend(*panels[0].get_legend_handles_labels(), loc="outside lower center", ncols=4)
    return figure


def ch06_rolling() -> Figure:
    """An effect that rises: mean and spread of the estimates by window, over 100 series."""
    methods = {
        "regression": ("regression by window", ORANGE, "s", -32),
        "DML, boosting": ("DML by window", AQUA, "D", 0),
        "DML, learned once": ("DML, learned once", BLUE, "o", 32),
    }
    data = pd.read_csv(HERE / "rolling.csv").set_index("method")
    figure, panel = plt.subplots(figsize=(4.9, 2.7))
    ends = np.array([0, 1500])
    panel.plot(ends, 0.5 + 2 * ends / 1499, color=INK, linewidth=1.2, label="true effect")
    for method, (name, colour, marker, shift) in methods.items():
        rows = data.loc[method]
        mean = 0.5 + 2 * rows["center"] / 1499 + rows["bias"]
        spread = 1.96 * rows["sd"]
        at = rows["center"] + shift
        panel.vlines(at, mean - spread, mean + spread, color=colour, linewidth=1.4)
        panel.plot(at, mean, marker, color=colour, label=name, **MARK | {"markersize": 6})
    panel.set(xlabel="date at the center of the window", ylabel="effect")
    panel.set_xticks(data.loc["regression", "center"])
    panel.grid(axis="y")
    panel.legend(loc="lower right", handlelength=1.5)
    return figure


def ch09_effect_functions() -> Figure:
    """Six estimates of the function 1 + x0 from one dataset, at 250 new rows."""
    source = example("example_compare_effect_functions")
    rng = np.random.default_rng(0)
    data = CROSS_SECTION["varying effect"](source.ROWS, rng)
    X_new = rng.normal(size=(250, data.X.shape[1]))
    estimates = source.effect_functions(data, X_new)
    estimates.pop("One effect for all")
    figure, panels = plt.subplots(2, 3, figsize=(WIDE, 3.6), sharex=True, sharey=True)
    ends, (low, high) = np.array([-3.2, 3.2]), (-4, 6)
    for panel, (name, estimate) in zip(panels.flat, estimates.items()):
        error = np.sqrt(np.mean((estimate - 1 - X_new[:, 0]) ** 2))
        inside = (estimate > low) & (estimate < high)
        for rows, marker, size in ((inside, "o", 2.6), (~inside, "x", 4)):
            style = {"alpha": 0.45, "mew": 0} if marker == "o" else {"mew": 1}
            shown = estimate[rows].clip(low, high)
            panel.plot(X_new[rows, 0], shown, marker, color=BLUE, markersize=size, **style)
        panel.plot(ends, 1 + ends, color=INK, linestyle=(0, (4, 2)), linewidth=1.2)
        panel.set(title=name, xlim=(-3.4, 3.4), ylim=(-4.4, 6.4))
        panel.text(3.3, -3.6, f"RMSE {error:.2f}", ha="right")
        panel.grid(axis="y")
    for panel in panels[1]:
        panel.set_xlabel("$x_0$")
    for panel in panels[:, 0]:
        panel.set_ylabel("effect")
    return figure


FIGURES: dict[str, Callable[[], Figure]] = {
    f.__name__: f
    for f in (
        *(ch01_partialling_out, ch02_sizes, ch03_designs),
        *(ch05_folds, ch05_responses),
        *(ch06_rolling, ch09_effect_functions),
    )
}


def for_the_web(figure: Figure, name: str) -> str:
    """The figure as SVG that can stand inside a page, beside other figures."""
    with plt.rc_context({"svg.hashsalt": name}):  # ids that differ between figures, not runs
        text = io.StringIO()
        nothing = {"Date": None, "Creator": None, "Format": None, "Type": None}
        figure.savefig(text, format="svg", transparent=True, metadata=nothing)
    svg = text.getvalue()
    svg = svg[svg.index("<svg") :]
    # A style sheet would act on the whole page. The two properties are inherited from the root.
    svg = re.sub(r"<defs>\s*<style.*?</style>\s*</defs>", "", svg, count=1, flags=re.DOTALL)
    svg = svg.replace("<svg ", '<svg style="stroke-linejoin: round; stroke-linecap: butt" ', 1)
    svg = re.sub(r'<g id="[A-Za-z0-9.]+_\d+"/>', "", svg)
    svg = re.sub(r'<g id="[A-Za-z0-9.]+_\d+">', "<g>", svg)
    for colour, role in THEME.items():
        svg = svg.replace(colour, f"var(--diagram-{role}, {colour})")
    return svg


def main() -> None:
    plt.rcParams["figure.constrained_layout.use"] = True
    for name in sys.argv[1:] or FIGURES:
        figure = FIGURES[name]()
        printed = ROOT / "figures" / f"{name}.pdf"
        # No dates or tool versions in the file: drawing the same figure gives the same bytes.
        nothing = {"CreationDate": None, "Creator": None, "Producer": None}
        figure.savefig(printed, transparent=True, metadata=nothing)
        on_screen = ROOT / "web" / "public" / "figures" / f"{name}.svg"
        on_screen.write_text(for_the_web(figure, name), encoding="utf-8")
        plt.close(figure)
        print(f"{name}: {printed.stat().st_size:,} and {on_screen.stat().st_size:,} bytes")


if __name__ == "__main__":
    main()
