"""The archive of the method comparison is also a test: the code still returns its first datasets.

The other tests compare a row with the estimator that it names, or a design with its own true
functions. A changed coefficient of a design, or a row that runs another estimator than its name
says, can pass both. It does not pass here.
"""

import importlib.util
import shutil
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from dml_ts.validation import classical_estimators as classical
from dml_ts.validation.comparison_designs import IMPULSE_RESPONSES
from dml_ts.validation.method_comparison import (
    compare_impulse_responses,
    default_learners,
)

pytestmark = pytest.mark.tier2

ROOT = Path(__file__).resolve().parents[2]
STUDY = ROOT / "docs/audits/2026-12-23_method_comparison"


def script(name: str, folder: Path = STUDY):
    spec = importlib.util.spec_from_file_location(
        f"method_comparison_{name}", folder / f"{name}.py"
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope="module")
def run():
    return script("run")


@pytest.fixture(scope="module")
def first_datasets():
    draws = pd.read_csv(STUDY / "draws.csv.gz")
    return draws[draws["replication"] == 0].fillna({"at": -1})


@pytest.mark.parametrize("learner", ["boosting", "ridge + boosting"])
@pytest.mark.parametrize(
    "family", ["cross_section", "time_series", "impulse_responses", "panel", "dynamic_treatments"]
)
def test_the_first_dataset_of_every_design_gives_the_archived_rows(
    run, first_datasets, family, learner, monkeypatch
):
    """With one learner at a time. The lasso and the forest differ from boosting in the model
    alone. ``ridge + boosting`` is replayed too, because its class is now the package's default
    learner, whose trees stop at a tolerance of zero where the archive was run with
    scikit-learn's 1e-7: no archived row of a first dataset moves by more than the tolerance
    below."""
    monkeypatch.setattr(
        run.comparison,
        "default_learners",
        lambda seed: {learner: default_learners(seed)[learner]},
    )
    cells = [c for c in run.CONFIG["cells"] if c[0] == family and c[3] == run.CONFIG["folds"]]
    for cell in cells:
        new = run.one_dataset(run.CONFIG["master_seed"], cell, 0)
        new = new.assign(at=pd.to_numeric(new["at"]).fillna(-1)).set_index(["at", "method"])
        old = first_datasets
        for key, value in zip(["family", "design", "n", "folds"], cell):
            old = old[old[key] == value]
        old = old.set_index(["at", "method"]).loc[new.index]
        for column in ("estimate", "se"):
            np.testing.assert_allclose(
                new[column], old[column], rtol=1e-6, atol=1e-8, err_msg=f"{cell}, {column}"
            )


def test_the_report_follows_from_the_draws(tmp_path):
    shutil.copy(STUDY / "draws.csv.gz", tmp_path)
    notes = []
    script("report").main(tmp_path, note=notes.append)
    assert (tmp_path / "report.md").read_text() == (STUDY / "report.md").read_text()
    assert len(notes) == 23 and not any("FAILED" in note for note in notes)


def test_the_autoregression_has_the_lags_asked_for():
    """The archive has one lag throughout, so it cannot show this."""
    data = IMPULSE_RESPONSES["linear"](300, np.random.default_rng(0))
    table = compare_impulse_responses(
        data.Y, data.T, data.X, horizons=(1, 4), n_lags=3, learners={}
    ).table
    estimates = table.loc[table["method"] == "Vector autoregression", "estimate"]
    expected = classical.var_impulse_response(data.Y, data.T, data.X, (1, 4), n_lags=3)
    np.testing.assert_allclose(estimates, [e.value for e in expected])


@pytest.mark.parametrize("kind", ["regressor", "classifier"])
def test_the_best_round_predicts_like_a_model_with_that_many_trees(kind):
    """The learner of Experiment 3.9 that leaves out the trees after the best held-out score."""
    source = script("example_compare_interactions", ROOT / "examples")
    Y, T, X = source.draw("same sign", 1000, np.random.default_rng(1))
    target = Y if kind == "regressor" else T
    model = getattr(source.best_round(default_learners()["boosting"]), kind).fit(X, target)
    rounds = int(np.argmax(model.validation_score_[1:])) + 1
    assert rounds < model.n_iter_
    settings = model.get_params() | {"max_iter": rounds, "n_iter_no_change": 1000}
    stopped = type(model).__base__(**settings).fit(X, target)
    np.testing.assert_array_equal(model.predict(X), stopped.predict(X))
    if kind == "classifier":
        np.testing.assert_array_equal(model.predict_proba(X), stopped.predict_proba(X))
