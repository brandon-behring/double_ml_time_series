"""The small studies behind the comparison tables of the ten chapters.

    python chapter_studies.py [NAME ...] [--jobs 4]

Each study writes <name>.csv beside this script, and all of them add an entry to
chapter_studies.json. The seeds are fixed, so a second run gives the same numbers. The larger
simulation study, whose protocol was frozen before it ran, is run.py.

    nonlinear  Chapter 1's example: a square confounds, a cube only moves the outcome
    learners   Chapter 2's example with 20 controls, drawn many times
    splitting  Exercises 2.3 and 2.4: five learners, with and without cross-fitting
    instrument Section 2.7's hidden confounder: methods with and without the instrument
    baselines  Experiment 3.1: the package's validators at five strengths of confounding
    nuisance   Experiment 3.4: four learners in a linear and a nonlinear design
    cate       Experiment 3.5: a varying effect, drawn many times
    shapes     Chapter 3: which learners find a corner, two signs, a product, three signs
    patience   what more time for boosting costs in the frozen study's designs for independent rows
    runtime    Experiment 3.7: seconds per dataset, one thread
    learner_runtime  the same for double_ml, by learner and number of rows
    pension    401(k) eligibility and net financial assets, medians over 11 sample splits
    pension_logit  why the methods with a linear logit fail on them
    participation  participation in the plan, with eligibility as its instrument
    gasoline   Chapter 4's simulated demand, drawn many times
    retail     Chapter 4's orange juice sales, slopes by method (downloads the pinned extract)
    slow       Chapter 5's design with slow controls: is it their slowness or their spread that
               defeats the trees?
    horizons   Chapter 5's effects on later outcomes: DML with forward and with two-sided folds
    rolling    Chapter 6's rising effect: rolling windows with DML and with a regression
    dynamics   Chapter 6's treatments in three periods, with regressions and EconML beside it
    macro      an effect planted on quarterly macroeconomic series, and the response of
               unemployment to the Treasury bill rate
    pricing    Chapter 8's panels: ordinary panel regressions beside PanelDML, why its cubic
               dictionary fails with ten controls, and what a check without a known effect shows
    effects    Chapter 9's effect functions: eight estimators with the same boosted trees
               and what two of them do with the true nuisance functions
    insurance  Chapter 9's insurance application: a causal forest beside two regressions
    retention  Chapter 10's two retention studies: the pipeline beside two regressions
    quoted     simulation results that the chapters quote in a sentence, without a table
    weights    what the stack of Chapter 2's five learners is made of
"""

import argparse
import importlib.util
import json
import platform
import time
import warnings
from concurrent.futures import ProcessPoolExecutor
from importlib.metadata import version
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import pandas as pd
import statsmodels.api as sm
from econml.dml import CausalForestDML, LinearDML
from nsw import over_splits
from sklearn.base import clone
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import LassoCV, LinearRegression, LogisticRegression, Ridge, RidgeCV
from sklearn.model_selection import KFold, TimeSeriesSplit
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures, StandardScaler
from sklearn.tree import DecisionTreeRegressor
from statsmodels.stats.sandwich_covariance import cov_cluster_2groups
from temporalcv import PurgedKFold, newey_west_se
from xgboost import XGBRegressor

from dml_ts import PanelDML, TemporalPLRDML, double_ml
from dml_ts.data import OJDataLoader, create_synthetic_fred_data
from dml_ts.dml import double_ml_interactive, fit_econml_reference
from dml_ts.dml._utils import cross_fit_predictions, get_nuisance_model
from dml_ts.dml.interactive import interactive_estimate
from dml_ts.production import InsuranceDMLPipeline, PipelineConfig
from dml_ts.validation import DynamicTreatmentDGP, comparison_designs, create_insurance_dgp
from dml_ts.validation import classical_estimators as classical
from dml_ts.validation.baseline_comparison import BaselineComparison
from dml_ts.validation.comparison_designs import (
    CROSS_SECTION,
    IMPULSE_RESPONSES,
    TIME_SERIES,
    impulse_response,
)
from dml_ts.validation.dgp_generator import DGPGenerator
from dml_ts.validation.method_comparison import (
    Learner,
    TrueNuisances,
    compare_cross_section,
    compare_dynamic_treatments,
    compare_impulse_responses,
    compare_panel,
    compare_time_series,
    default_learners,
    stacking_weights,
)

HERE = Path(__file__).parent
ROOT = HERE.parents[2]


def example(name: str):
    """An example script as a module, so that the book and the example share one computation."""
    spec = importlib.util.spec_from_file_location(name, ROOT / "examples" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def polynomial_lasso(degree: int) -> Learner:
    lasso = LassoCV(cv=5, max_iter=20_000)
    return Learner(make_pipeline(PolynomialFeatures(degree), StandardScaler(), lasso))


def summarize(draws: pd.DataFrame, by: list[str]) -> pd.DataFrame:
    """Mean error, spread and coverage; a fit that raised counts as not covering."""
    draws = draws.assign(square=draws["error"] ** 2, failed=draws["note"].fillna("") != "")
    groups = draws.groupby(by, sort=False)
    return pd.DataFrame(
        {
            "bias": groups["error"].mean(),
            "sd": groups["error"].std(),
            "rmse": np.sqrt(groups["square"].mean()),
            "coverage": groups["covers"].mean(),
            "datasets": groups.size(),
            "failed": groups["failed"].sum(),
        }
    ).reset_index()


def dml_row(
    name: str, learner: Learner, Y, T, X, *, truth: float, random_state: int = 0
) -> dict[str, object]:
    """The partially linear fit with one learner, as compare_cross_section makes it."""
    treatment = learner.for_treatment(set(np.unique(T)) == {0.0, 1.0})
    models = {"outcome_model": learner.regressor, "treatment_model": treatment}
    fit = double_ml(Y, T, X, **models, random_state=random_state)
    covers = fit.ci_lower <= truth <= fit.ci_upper
    return {"method": f"DML-PLR, {name}", "error": fit.theta - truth, "covers": covers, "note": ""}


# --------------------------------------------------------------------------- Chapter 1


def one_nonlinear(job: tuple[int, int]) -> pd.DataFrame:
    n, seed = job
    rng = np.random.default_rng([1, n, seed])
    X = rng.normal(size=(n, 2))
    T = X[:, 0] ** 2 + X[:, 1] + rng.normal(size=n)
    Y = 2 * T + X[:, 0] ** 2 + X[:, 1] ** 3 + rng.normal(size=n)
    every = default_learners()
    learners = {name: every[name] for name in ("forest", "boosting")}
    learners["cubic lasso"] = polynomial_lasso(3)
    return compare_cross_section(Y, T, X, truth=2.0, learners=learners).table.assign(n=n)


def nonlinear(pool: ProcessPoolExecutor) -> pd.DataFrame:
    jobs = [(n, seed) for n in (1000, 4000) for seed in range(200)]
    return summarize(pd.concat(pool.map(one_nonlinear, jobs)), ["n", "method"])


# --------------------------------------------------------------------------- Chapter 2


def shallow_forest() -> RandomForestRegressor:
    return RandomForestRegressor(
        n_estimators=100, max_depth=5, min_samples_leaf=20, random_state=42
    )


def chapter_2(seed: int) -> tuple[np.ndarray, np.ndarray, np.ndarray, TrueNuisances, dict]:
    """The chapter's listing for any seed; 42 gives the dataset that the chapter prints."""
    rng, n = np.random.RandomState(seed), 2000
    X = rng.randn(n, 20)
    treatment = X[:, 0] ** 2 + X[:, 1] ** 2 + 0.5 * X[:, 2] * X[:, 3]
    T = treatment + rng.randn(n)
    rest = np.sin(X[:, 0]) + np.exp(X[:, 1] / 2) + X[:, 2] ** 2
    Y = 2.5 * T + rest + rng.randn(n)
    trees = GradientBoostingRegressor(
        n_estimators=100, max_depth=3, learning_rate=0.1, random_state=42
    )
    learners = {
        "lasso": Learner(LassoCV(cv=5, random_state=42)),
        "ridge": Learner(RidgeCV(cv=5)),
        "forest": Learner(shallow_forest()),
        "boosting": Learner(trees),
        "lasso on squares and products": polynomial_lasso(2),
    }
    return Y, T, X, TrueNuisances(outcome=2.5 * treatment + rest, treatment=treatment), learners


def one_learners(seed: int) -> pd.DataFrame:
    Y, T, X, truth, models = chapter_2(seed)
    return compare_cross_section(Y, T, X, truth=2.5, learners=models, nuisances=truth).table


def learners(pool: ProcessPoolExecutor) -> pd.DataFrame:
    return summarize(pd.concat(pool.map(one_learners, range(200))), ["method"])


def one_splitting(seed: int) -> pd.DataFrame:
    """The exercises' data for any seed (they use 123), and each learner on all rows at once."""
    rng, n = np.random.RandomState(seed), 1000
    X = rng.randn(n, 10)
    T = X[:, 0] ** 2 + X[:, 1] + rng.randn(n)
    Y = 3.0 * T + X[:, 0] ** 2 + X[:, 1] ** 3 + rng.randn(n)
    models = {
        "Ridge": Ridge(),
        "Shallow tree": DecisionTreeRegressor(max_depth=2, random_state=42),
        "Deep tree": DecisionTreeRegressor(max_depth=10, random_state=42),
        "Forest, depth 5": RandomForestRegressor(n_estimators=50, max_depth=5, random_state=42),
        "Forest, full depth": RandomForestRegressor(n_estimators=50, random_state=42),
    }
    rows = []
    for name, model in models.items():
        fit = double_ml(Y, T, X, outcome_model=model, treatment_model=model, random_state=42)
        u, v = Y - clone(model).fit(X, Y).predict(X), T - clone(model).fit(X, T).predict(X)
        slope = v @ u / (v @ v)
        se = np.std(v * (u - slope * v)) / np.mean(v**2) / np.sqrt(n)
        for folds, value, error in (("five", fit.theta, fit.se), ("none", slope, se)):
            covers = abs(value - 3.0) < 1.96 * error
            rows.append({"method": name, "folds": folds, "error": value - 3.0, "covers": covers})
    return pd.DataFrame(rows).assign(note="")


def splitting(pool: ProcessPoolExecutor) -> pd.DataFrame:
    return summarize(pd.concat(pool.map(one_splitting, range(200))), ["method", "folds"])


def one_instrument(seed: int) -> pd.DataFrame:
    source = example("example_compare_instrument")
    models = {
        "lasso on squares and products": polynomial_lasso(2).regressor,
        "forest": get_nuisance_model("random_forest", 0),
        "boosting": default_learners()["boosting"].regressor,
    }
    rows = source.compare(*source.draw(np.random.default_rng([2, seed])), models)
    draws = pd.DataFrame([[k, e.value - source.EFFECT, e.se] for k, e in rows.items()])
    draws.columns = ["method", "error", "se"]
    return draws.assign(covers=draws["error"].abs() <= 1.959964 * draws["se"], note="")


def instrument(pool: ProcessPoolExecutor) -> pd.DataFrame:
    return summarize(pd.concat(pool.map(one_instrument, range(200))), ["method"])


# --------------------------------------------------------------------------- Chapter 3


def one_baseline(job: tuple[float, str]) -> dict[str, object]:
    """One method of ``BaselineComparison``. Every method gets its own copy of the generator, so
    the draws, and the results, are those of a run with all methods."""
    gamma, method = job
    comparison = BaselineComparison(n_simulations=100, random_state=42)
    comparison.methods = {method: comparison.methods[method]}
    dgp = DGPGenerator(n=1000, p=5, true_effect=2.0, confounding_strength=gamma, random_state=42)
    result = comparison.compare(dgp)[method]
    return {
        "gamma": gamma,
        "method": method,
        "bias": result.bias,
        "rmse": result.mse**0.5,
        "coverage": result.coverage,
        "bias_p_value": result.bias_p_value,
        "bias_status": result.bias_status,
        "coverage_status": result.coverage_status,
        "status": result.status,
    }


def baselines(pool: ProcessPoolExecutor) -> pd.DataFrame:
    methods = list(BaselineComparison(n_simulations=100, random_state=42).methods)
    jobs = [(gamma, method) for gamma in (0.0, 0.5, 1.0, 1.5, 2.0) for method in methods]
    return pd.DataFrame(pool.map(one_baseline, jobs))


def one_nuisance(job: tuple[str, int]) -> pd.DataFrame:
    design, seed = job
    data = DGPGenerator(
        n=1000,
        p=10,
        true_effect=2.0,
        treatment_model=design,
        outcome_model=design,
        random_state=seed,
    ).generate()
    models = {
        "Lasso": LassoCV(cv=5, random_state=42),
        "Lasso, squares and products": polynomial_lasso(2).regressor,
        "RandomForest": shallow_forest(),
        "XGBoost": XGBRegressor(n_estimators=100, max_depth=3, learning_rate=0.1, random_state=42),
    }
    rows = []
    for name, model in models.items():
        fit = double_ml(data.Y, data.T, data.X, outcome_model=model, treatment_model=model)
        error, covers = fit.theta - 2.0, fit.ci_lower <= 2.0 <= fit.ci_upper
        rows.append({"design": design, "method": name, "error": error, "covers": covers})
    return pd.DataFrame(rows).assign(note="")


def nuisance(pool: ProcessPoolExecutor) -> pd.DataFrame:
    jobs = [(design, seed) for design in ("linear", "nonlinear") for seed in range(100)]
    return summarize(pd.concat(pool.map(one_nuisance, jobs)), ["design", "method"])


def one_cate(seed: int) -> pd.DataFrame:
    """The chapter's listing for any seed, with the interval at each point."""
    rng, n = np.random.RandomState(seed), 3000
    X = rng.randn(n, 10)
    T = (X[:, 0] > 0).astype(float) + 0.3 * rng.randn(n)
    T = (T > 0.5).astype(int)
    Y = (2.0 + 1.5 * X[:, 0]) * T + X[:, 1] ** 2 + np.sin(X[:, 2]) + rng.randn(n)
    points = np.zeros((5, 10))
    points[:, 0] = (-2, -1, 0, 1, 2)
    truth = 2.0 + 1.5 * points[:, 0]
    forest = RandomForestRegressor(n_estimators=100, max_depth=5, random_state=42)
    fit = LinearDML(model_y=forest, model_t=forest, cv=5, random_state=42).fit(Y, T, X=X)
    low, high = fit.effect_interval(points, alpha=0.05)
    return pd.DataFrame(
        {
            "x0": points[:, 0],
            "truth": truth,
            "error": fit.effect(points) - truth,
            "covers": (low <= truth) & (truth <= high),
            "note": "",
        }
    )


def cate(pool: ProcessPoolExecutor) -> pd.DataFrame:
    return summarize(pd.concat(pool.map(one_cate, range(100))), ["x0", "truth"])


def one_shape(job: tuple[str, int, int]) -> pd.DataFrame:
    shape, n, seed = job
    source = example("example_compare_interactions")
    data = source.draw(shape, n, np.random.default_rng([3, n, seed]))
    every = default_learners()
    learners = {name: every[name] for name in ("forest", "boosting", "ridge + boosting")}
    learners |= {f"{k} with products": source.with_products(every[k]) for k in list(learners)[1:]}
    rows = compare_cross_section(*data, truth=1.0, learners=learners).table
    # Other settings of the same trees. They are fitted apart, so the stack keeps its five members.
    others = {
        "patient boosting": source.patient(every["boosting"]),
        "patient boosting, best round": source.best_round(every["boosting"]),
    }
    if n == 4000:
        others["deep forest"] = Learner(
            RandomForestRegressor(min_samples_leaf=5, random_state=0, n_jobs=1)
        )
    apart = [dml_row(name, learner, *data, truth=1.0) for name, learner in others.items()]
    return pd.concat([rows, pd.DataFrame(apart)]).assign(shape=shape, n=n)


def shapes(pool: ProcessPoolExecutor) -> pd.DataFrame:
    names = example("example_compare_interactions").SHAPES
    jobs = [(shape, n, seed) for n in (4000, 1000) for seed in range(100) for shape in names]
    return summarize(pd.concat(pool.map(one_shape, jobs)), ["shape", "n", "method"])


def one_patience(job: tuple[str, int, int]) -> pd.DataFrame:
    """A dataset of the frozen study or of the study of shapes, with the boosted trees used there and
    with patient ones, which predict from all their trees or from the best round. The augmented
    score has two models, and either of them can be the patient one."""
    design, n, seed = job
    source = example("example_compare_interactions")
    if design in source.SHAPES:
        values, truth = source.draw(design, n, np.random.default_rng([3, n, seed])), 1.0
    else:
        stream = [20261223, 0, list(CROSS_SECTION).index(design), n, seed]
        data = CROSS_SECTION[design](n, np.random.default_rng(stream))
        values, truth = (data.Y, data.T, data.X), data.truth
    usual = default_learners(seed)["boosting"]
    patient, best = source.patient(usual), source.best_round(usual)
    names = "boosting", "patient boosting", "patient boosting, best round"
    rows = [
        dml_row(name, learner, *values, truth=truth, random_state=seed)
        for name, learner in zip(names, (usual, patient, best), strict=True)
    ]
    if design != "many controls":  # the others have a 0/1 treatment
        for name, outcome, propensity in (
            *zip(names, (usual, patient, best), (usual, patient, best), strict=True),
            ("only the outcome model patient", patient, usual),
            ("only the propensity patient", usual, patient),
        ):
            fit = double_ml_interactive(
                *values,
                outcome_model=outcome.regressor,
                propensity_model=propensity.classifier,
                random_state=seed,
            )
            covers = fit.ci_lower <= truth <= fit.ci_upper
            error = fit.theta - truth
            row = {"method": f"DML-AIPW, {name}", "error": error, "covers": covers, "note": ""}
            rows.append(row)
    return pd.DataFrame(rows).assign(design=design, n=n)


def patience(pool: ProcessPoolExecutor) -> pd.DataFrame:
    cells = [("same sign", 4000), ("product", 4000), ("same sign", 1000), ("product", 1000)]
    cells += [(design, 500 if design == "many controls" else 1000) for design in CROSS_SECTION]
    jobs = [(*cell, seed) for seed in range(100) for cell in cells]
    return summarize(pd.concat(pool.map(one_patience, jobs)), ["design", "n", "method"])


def runtime(_: ProcessPoolExecutor) -> pd.DataFrame:
    comparison = BaselineComparison(n_simulations=2, random_state=42, include_ml=True)
    dgp = DGPGenerator(n=2000, p=10, true_effect=2.0, random_state=42)
    seconds = {}
    for name, method in comparison.methods.items():
        start = time.perf_counter()
        method.validate(dgp)
        seconds[name] = (time.perf_counter() - start) / 2
    return pd.DataFrame({"method": seconds.keys(), "seconds_per_dataset": seconds.values()})


def learner_runtime(_: ProcessPoolExecutor) -> pd.DataFrame:
    """Seconds for one call of double_ml with five folds: the fastest of three, or the only one."""
    every = {"ridge": get_nuisance_model("ridge", 0)}
    every |= {name: default_learners()[name].regressor for name in ("lasso", "boosting", "forest")}
    rows = []
    for n, repeats in ((1_000, 3), (10_000, 3), (100_000, 1)):
        data = DGPGenerator(n=n, p=10, true_effect=2.0, random_state=42).generate()
        for name, model in every.items():
            seconds = []
            for _repeat in range(repeats):
                start = time.perf_counter()
                double_ml(data.Y, data.T, data.X, model=model)
                seconds.append(time.perf_counter() - start)
            rows.append({"method": name, "n": n, "seconds": min(seconds)})
        start = time.perf_counter()
        classical.ols_effect(data.Y, data.T, data.X)
        rows.append({"method": "OLS", "n": n, "seconds": time.perf_counter() - start})
    return pd.DataFrame(rows)


def one_pension(job: tuple[str, int]) -> pd.DataFrame:
    target, seed = job
    source = example("example_compare_401k")
    data = pd.read_csv(source.DATA)
    assets, controls = data["net_tfa"] / 1000, data[source.CONTROLS]
    result = compare_cross_section(assets, data["e401"], controls, target=target, random_state=seed)
    return result.table.assign(target=target)


def pension(pool: ProcessPoolExecutor) -> pd.DataFrame:
    jobs = [(target, seed) for target in ("ate", "att") for seed in range(11)]
    draws = pd.concat(pool.map(one_pension, jobs))
    keys = ["target", "method"]
    return (
        draws.groupby(keys, sort=False)[["estimate", "se", "note"]].apply(over_splits).reset_index()
    )


def one_participation(seed: int) -> pd.DataFrame:
    """The example's second table, with a forest beside the boosted trees, for one partition."""
    source = example("example_compare_instrument")
    data = pd.read_csv(source.DATA).astype(float)
    Y, T, Z = (data[c].to_numpy() for c in ("net_tfa", "p401", "e401"))
    X = data[source.CONTROLS].to_numpy()
    rows, every = {}, default_learners()
    for name in ("forest", "boosting"):  # for the forest, compliers() takes the default classifier
        learner = every[name]
        rows |= source.compare(Y, T, Z, X, {name: learner.regressor}, random_state=seed)
        rows[f"DML for the compliers, {name}"] = source.compliers(Y, T, Z, X, learner, seed)
        models = {"outcome_model": learner.regressor, "treatment_model": learner.regressor}
        first = double_ml(T, Z, X, random_state=seed, **models)
        rows[f"Participation on eligibility, {name}"] = classical.Estimate(first.theta, first.se)
    lines = [[name, estimate.value, estimate.se, ""] for name, estimate in rows.items()]
    return pd.DataFrame(lines, columns=["method", "estimate", "se", "note"])


def participation(pool: ProcessPoolExecutor) -> pd.DataFrame:
    draws = pd.concat(pool.map(one_participation, range(11)))
    columns = ["estimate", "se", "note"]
    return draws.groupby("method", sort=False)[columns].apply(over_splits).reset_index()


def pension_logit(_: ProcessPoolExecutor) -> pd.DataFrame:
    """Weighting and AIPW on the same data: linear terms, linear terms without the ineligible
    household that carries the largest weighted assets, and spline terms."""
    source = example("example_compare_401k")
    data = pd.read_csv(source.DATA)
    Y = data["net_tfa"].to_numpy() / 1000
    T = data["e401"].to_numpy(dtype=float)
    X = data[source.CONTROLS].to_numpy(dtype=float)
    terms = StandardScaler().fit_transform(X)
    propensity = (
        LogisticRegression(C=np.inf, max_iter=10_000).fit(terms, T).predict_proba(terms)[:, 1]
    )
    weighted = np.where(T == 0, np.abs(Y) * propensity / (1 - propensity), 0)
    largest = int(np.argmax(weighted))
    others = np.arange(len(Y)) != largest
    rows = []
    for name, keep, controls in (
        ("linear", others | True, X),
        ("linear, one household left out", others, X),
        ("spline", others | True, classical.spline_terms(X)),
    ):
        for method, fit in (
            ("Inverse propensity weighting", classical.propensity_weighting),
            ("AIPW, linear and logit", classical.parametric_aipw),
        ):
            for target in ("ate", "att"):
                estimate = fit(Y[keep], T[keep], controls[keep], target=target)
                rows.append(
                    {
                        "terms": name,
                        "method": method,
                        "target": target,
                        "estimate": estimate.value,
                        "se": estimate.se,
                    }
                )
    table = pd.DataFrame(rows)
    table["household_income"] = data["inc"].iloc[largest] / 1000
    table["household_assets"] = Y[largest]
    table["household_propensity"] = propensity[largest]
    return table


# --------------------------------------------------------------------------- Chapter 4


def gasoline_market(seed: int) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Chapter 4's listing, for any seed: log demand, log price, and income, density and oil."""
    rng, n = np.random.RandomState(seed), 5000
    income, urban = rng.normal(50, 15, n), rng.normal(0.6, 0.2, n)
    oil = rng.normal(80, 20, n)
    t = np.log(2.50 + 0.015 * oil + 0.005 * income + rng.normal(0, 0.15, n))
    y = 3.0 - 0.35 * t + 0.008 * income - 0.3 * urban - 0.004 * oil + rng.normal(0, 0.3, n)
    return y, t, np.column_stack([income, urban, oil])


def one_gasoline(seed: int) -> pd.DataFrame:
    y, t, controls = gasoline_market(seed)
    every = default_learners()
    learners = {name: every[name] for name in ("lasso", "boosting", "ridge + boosting")}
    learners["forest of the listing"] = Learner(get_nuisance_model("random_forest", 42))
    tables = [
        compare_cross_section(y, t, controls[:, :k], truth=-0.35, learners=learners).table.assign(
            controls=name
        )
        for k, name in ((2, "without oil"), (3, "with oil"))
    ]
    return pd.concat(tables)


def gasoline(pool: ProcessPoolExecutor) -> pd.DataFrame:
    return summarize(pd.concat(pool.map(one_gasoline, range(100))), ["controls", "method"])


def one_retail(job: tuple[bool, str]) -> dict[str, object]:
    """One slope of log sales on log price, with the two-way standard error of the chapter."""
    with_brand, method = job
    data = OJDataLoader(cache_dir=CACHE).load()
    frame, X = data.raw_df, data.X
    if with_brand:
        brand = frame["brand"].to_numpy()[:, None] == np.array(["minute.maid", "tropicana"])
        X = np.column_stack([X, brand])
    if method.startswith("OLS"):
        terms = np.empty((len(X), 0)) if method == "OLS, price only" else X
        if method == "OLS, squares and products":
            terms = PolynomialFeatures(2, include_bias=False).fit_transform(
                StandardScaler().fit_transform(X)
            )
        design = np.column_stack([data.T, np.ones(len(X)), terms])
        # Squares of 0/1 indicators repeat the indicators; the pseudo-inverse leaves them out.
        final = sm.OLS(data.Y, design).fit()
    else:
        every = default_learners(42)
        learner = {
            "DML, lasso on squares and products": polynomial_lasso(2).regressor,
            "DML, random forest": every["forest"].regressor,
            "DML, boosted trees": every["boosting"].regressor,
        }[method]
        fit = double_ml(
            data.Y, data.T, X, outcome_model=learner, treatment_model=learner, random_state=42
        )
        final = sm.OLS(fit.Y_residual, fit.T_residual, hasconst=False).fit()
    both, _, _ = cov_cluster_2groups(final, frame["store"].to_numpy(), frame["week"].to_numpy())
    return {
        "brand": with_brand,
        "method": method,
        "slope": final.params[0],
        "se_two_way": float(np.sqrt(np.atleast_2d(both)[0, 0])),
    }


def retail(pool: ProcessPoolExecutor) -> pd.DataFrame:
    methods = (
        "OLS, price only",
        "OLS, linear terms",
        "OLS, squares and products",
        "DML, lasso on squares and products",
        "DML, random forest",
        "DML, boosted trees",
    )
    jobs = [(brand, m) for brand in (False, True) for m in methods if not (brand and "only" in m)]
    return pd.DataFrame(pool.map(one_retail, jobs))


# --------------------------------------------------------------------------- Chapter 7


def folds_of_a_series() -> dict[str, object]:
    """The three fold schemes of ``compare_time_series`` with one lag."""
    return {
        "shuffled": KFold(5, shuffle=True, random_state=42),
        "forward": TimeSeriesSplit(5),
        "two-sided": PurgedKFold(n_splits=5, purge_gap=1, embargo_pct=0.0),
    }


def slow_series(persistence: float, sd: float, seed: int) -> comparison_designs.ComparisonData:
    """600 periods of the linear design, with controls of this persistence and standard deviation."""
    scale = sd * np.sqrt(1 - persistence**2) / 0.8  # the shocks of the designs are 0.8 * normal
    draw = comparison_designs._series(
        lambda x: scale * comparison_designs._linear_dose(x),
        lambda x: scale * comparison_designs._linear_level(x),
        persistence=persistence,
    )
    return draw(600, np.random.default_rng([5, seed]))


def thousand_trees() -> dict[str, Learner]:
    """Boosting without early stopping, and with ten times as many trees as the default allows."""
    usual = default_learners()["boosting"].regressor
    many = clone(usual).set_params(early_stopping=False, max_iter=1000)
    return {"1,000 boosted trees": Learner(many)}


def one_slow(job: tuple[float, bool, int]) -> pd.DataFrame:
    """The linear design. Slow controls have the coefficient 0.98, fast ones 0.6.

    With equal shocks the slow controls have four times the standard deviation of the fast ones.
    Here both kinds are drawn with the standard deviations 1 and 4. ``outside`` is the share of
    the scored dates on which a confounder lies beyond its range in the training rows.
    """
    persistence, wide, seed = job
    sd = 4.0 if wide else 1.0
    data = slow_series(persistence, sd, seed)
    learners = {name: default_learners()[name] for name in ("lasso", "forest", "boosting")}
    rows = compare_time_series(data.Y, data.T, data.X, truth=1.0, learners=learners).table
    # They are fitted apart, so the stack keeps its three members.
    more = compare_time_series(data.Y, data.T, data.X, truth=1.0, learners=thousand_trees()).table
    rows = pd.concat([rows, more[more["method"].str.endswith("folds, 1,000 boosted trees")]])
    rows = rows.assign(persistence=persistence, sd_controls=sd, outside=np.nan)
    confounders = data.X[:, :2]
    for name, scheme in folds_of_a_series().items():
        beyond = [
            (confounders[scored] < confounders[train].min(axis=0))
            | (confounders[scored] > confounders[train].max(axis=0))
            for train, scored in scheme.split(confounders)
        ]
        of_scheme = rows["method"].str.startswith(f"DML, {name} folds")
        rows.loc[of_scheme, "outside"] = np.concatenate(beyond).any(axis=1).mean()
    return rows


def slow(pool: ProcessPoolExecutor) -> pd.DataFrame:
    jobs = [(p, wide, seed) for p in (0.6, 0.98) for wide in (False, True) for seed in range(100)]
    rows = pd.concat(pool.map(one_slow, jobs))
    by = ["persistence", "sd_controls", "method"]
    outside = rows.groupby(by, sort=False)["outside"].mean().reset_index(drop=True)
    return summarize(rows, by).assign(outside=outside)


def one_slow_zero(job: tuple[float, bool, int]) -> pd.DataFrame:
    """The series of ``slow`` with the effect taken out of the outcome.

    Noise in the treatment model pulls an estimate toward 0. An effect of 1 is therefore
    estimated too low, which can hide confounding that the trees did not learn. An effect of 0
    cannot be pulled, and shows that confounding alone.
    """
    persistence, wide, seed = job
    sd = 4.0 if wide else 1.0
    data = slow_series(persistence, sd, seed)
    rows = [
        compare_time_series(data.Y - data.T, data.T, data.X, truth=0.0, learners=learner).table
        for learner in ({"boosting": default_learners()["boosting"]}, thousand_trees())
    ]
    table = pd.concat(rows)
    return table[table["method"].str.contains("boost")].assign(
        persistence=persistence, sd_controls=sd
    )


def slow_zero(pool: ProcessPoolExecutor) -> pd.DataFrame:
    jobs = [(p, wide, seed) for p in (0.6, 0.98) for wide in (False, True) for seed in range(100)]
    rows = pd.concat(pool.map(one_slow_zero, jobs))
    return summarize(rows, ["persistence", "sd_controls", "method"])


def one_horizon(job: tuple[str, int]) -> pd.DataFrame:
    """A series of the frozen study, with the folds of ``TemporalPLRDML`` and with two-sided ones."""
    design, replication = job
    position = list(IMPULSE_RESPONSES).index(design)
    rng = np.random.default_rng([20261223, 2, position, 600, replication])
    data = IMPULSE_RESPONSES[design](600, rng)
    at = (0, 1, 4, 8)
    truth = [impulse_response(h) for h in at]
    learners = {k: v for k, v in default_learners().items() if k != "forest"}
    rows = [
        compare_impulse_responses(
            data.Y, data.T, data.X, horizons=at, truth=truth, learners=learners
        ).table
    ]
    past = np.column_stack([v[:-1] for v in (data.X, data.T, data.Y)])
    history = np.column_stack([data.X[1:], past])
    for h, effect in zip(at, truth):
        kept = len(history) - h
        Y, T, X = data.Y[1 + h :], data.T[1:][:kept], history[:kept]
        folds = PurgedKFold(n_splits=5, purge_gap=h + 1, embargo_pct=0.0)
        for name, learner in learners.items():
            model = learner.regressor
            Y_hat, T_hat = cross_fit_predictions(X, Y, T, folds.split(X), model, model)
            y, t = Y - Y_hat, T - T_hat
            slope = t @ y / (t @ t)
            scores = t * (y - slope * t) / np.mean(t**2)
            se = newey_west_se(scores, bandwidth=max(h, int(np.cbrt(kept)))).se
            row = {"horizon": h, "method": f"DML, two-sided folds, {name}", "note": ""}
            row |= {"error": slope - effect, "covers": abs(slope - effect) <= 1.959964 * se}
            rows.append(pd.DataFrame([row]))
    return pd.concat(rows).assign(design=design)


def horizons(pool: ProcessPoolExecutor) -> pd.DataFrame:
    """The first 100 series of each design. The rows with forward folds repeat the frozen study."""
    jobs = [(design, r) for design in IMPULSE_RESPONSES for r in range(100)]
    return summarize(pd.concat(pool.map(one_horizon, jobs)), ["design", "horizon", "method"])


def one_macro(job: tuple[bool, int]) -> pd.DataFrame:
    joint, seed = job
    source = example("example_compare_macro_data")
    controls = source.quarterly()[["inflation", "growth", "unemployment"]]
    table = source.planted(controls, joint, np.random.default_rng([7, joint, seed])).table
    return table.assign(confounding="joint" if joint else "linear")


def responses(_: None) -> pd.DataFrame:
    source = example("example_compare_macro_data")
    data = source.quarterly()
    return source.compare_impulse_responses(
        data["unemployment"],
        data["bill rate"],
        data[["inflation", "growth"]],
        horizons=(1, 4, 8, 12),
        n_lags=2,
        learners=source.LEARNERS,
    ).table


def macro(pool: ProcessPoolExecutor) -> pd.DataFrame:
    later = pool.submit(responses, None)
    jobs = [(joint, seed) for joint in (False, True) for seed in range(200)]
    planted = summarize(pd.concat(pool.map(one_macro, jobs)), ["confounding", "method"])
    columns = ["horizon", "method", "estimate", "se"]
    later.result()[columns].round(4).to_csv(HERE / "macro_responses.csv", index=False)
    return planted


# --------------------------------------------------------------------------- Chapter 9


PRICING_SEEDS = range(42, 242)  # the panels of scripts/mc_insurance_pricing.py


def one_pricing(seed: int) -> pd.DataFrame:
    """One panel of Chapter 8's table, with the macro series, or these and the firm controls."""
    dgp = create_insurance_dgp(
        realism="moderate", n_periods=120, n_products=10, true_tau=-0.8, seed=seed
    )
    kept, lag = dgp.treatment_history(1)
    firm, macro = dgp.X[kept, :4], dgp.X[kept, 4:]
    Y, T, product, month = (v[kept] for v in (dgp.Y, dgp.T, dgp.product_index, dgp.time_index))
    own = RidgeCV(alphas=np.logspace(-3, 3, 13))
    penalties = (1, 10, 100, 1_000, 10_000)
    learners = {"a penalty for each model": (own, own)}
    learners["no penalty"] = (LinearRegression(), LinearRegression())
    learners |= {f"penalty {p:,} for both": (Ridge(alpha=p), Ridge(alpha=p)) for p in penalties}
    learners |= {
        f"penalties {y:,} and {t:,}": (Ridge(alpha=y), Ridge(alpha=t))
        for y, t in ((10, 1_000), (1_000, 10))
    }
    tables = []
    for controls, extra in (("lag, macro", []), ("lag, firm, macro", [firm])):
        X = np.column_stack([*extra, macro, lag])
        # Within a month the macro series are constant, so the effects of months absorb them.
        for effects, columns in (("individual", X), ("twoway", np.column_stack([*extra, lag]))):
            fits = compare_panel(
                Y, T, columns, product, month, fixed_effects=effects, truth=-0.8, learners={}
            )
            tables.append(fits.table.assign(controls=controls, effects=effects))
        rows = []
        for name, (model_y, model_t) in learners.items():
            model = PanelDML(
                nuisance="basis_within", model_y=model_y, model_t=model_t, random_state=0
            )
            fit = model.fit(Y, T, X, product, month)
            row = {
                "method": f"PanelDML, {name}",
                "estimate": fit.theta,
                "error": fit.theta + 0.8,
                "covers": fit.ci_lower <= -0.8 <= fit.ci_upper,
            }
            if name in ("a penalty for each model", "penalty 100 for both"):
                row["moved"] = model.fit(Y + T, T, X, product, month).theta - fit.theta
            rows.append(row)
        tables.append(pd.DataFrame(rows).assign(controls=controls, effects="individual"))
    return pd.concat(tables).assign(seed=seed)


CHOSEN: dict[tuple[str, int], float] = {}


class FirstPenalty(Ridge):
    """Ridge with the penalty that cross-validation chose for the first outcome on the same rows."""

    def __init__(self, role: str = "outcome", alpha: float = 1.0):
        self.role = role
        super().__init__(alpha=alpha)

    def fit(self, X, y):
        rows = self.role, hash(np.asarray(X).tobytes())
        if rows not in CHOSEN:
            CHOSEN[rows] = RidgeCV(alphas=np.logspace(-3, 3, 13)).fit(X, y).alpha_
        self.alpha = CHOSEN[rows]
        return super().fit(X, y)


def one_rise(job: tuple[float, int]) -> dict[str, float]:
    """Add the treatment to the outcome once: by how much does the estimate rise?

    ``rise`` lets cross-validation choose the penalties again, as any user's second fit does, and
    ``kept`` uses the penalties of the first fit.
    """
    effect, seed = job
    dgp = create_insurance_dgp(
        realism="moderate", n_periods=120, n_products=10, true_tau=effect, seed=seed
    )
    kept, lag = dgp.treatment_history(1)
    T, X = dgp.T[kept], np.column_stack([dgp.X[kept], lag])
    data = T, X, dgp.product_index[kept], dgp.time_index[kept]
    CHOSEN.clear()
    fits = {}
    own = RidgeCV(alphas=np.logspace(-3, 3, 13))
    for name, model_y, model_t in (
        ("again", own, own),
        ("first", FirstPenalty("outcome"), FirstPenalty("treatment")),
    ):
        model = PanelDML(nuisance="basis_within", model_y=model_y, model_t=model_t, random_state=0)
        fits[name] = [model.fit(Y, *data) for Y in (dgp.Y[kept], dgp.Y[kept] + T)]
    fit = fits["again"][0]
    np.testing.assert_allclose(fits["first"][0].theta, fit.theta, atol=1e-9)
    return {
        "effect": effect,
        "error": fit.theta - effect,
        "covers": fit.ci_lower <= effect <= fit.ci_upper,
        "rise": fits["again"][1].theta - fit.theta,
        "kept": fits["first"][1].theta - fit.theta,
    }


def pricing(pool: ProcessPoolExecutor) -> pd.DataFrame:
    """The chapter's own fits are read from its archive. Those that this study repeats must be equal.

    ``pricing_checks.csv`` holds what can be looked at without a known effect: how far the estimate
    rises when the treatment is added to the outcome once (it should rise by 1), and how far
    ``nuisance="cre"`` lies from the regression with product effects. ``pricing_rise.csv`` holds
    that rise for three true effects, with the panels whose rise is within 0.1 of 1.
    """
    draws = pd.concat(pool.map(one_pricing, PRICING_SEEDS))
    archive = pd.read_csv(ROOT / "docs/audits/2026-11-19_time_series_dml/insurance-panel-draws.csv")
    archive = archive.set_index(["nuisance", "design", "seed"])["estimate"]
    checks = {}
    for controls, design in (("lag, macro", "lag+macro"), ("lag, firm, macro", "lag+firm+macro")):
        fits = {
            m: g.set_index("seed") for m, g in draws[draws.controls == controls].groupby("method")
        }
        own = fits["PanelDML, a penalty for each model"]
        chapter = archive["basis_within", design]
        np.testing.assert_allclose(own["estimate"], chapter[own.index], atol=1e-9)
        for method in ("a penalty for each model", "penalty 100 for both"):
            checks[controls, f"rise, {method}"] = fits[f"PanelDML, {method}"]["moved"]
        regression = fits["Unit effects, linear terms"]["estimate"]
        checks[controls, "cre minus the regression"] = archive["cre", design] - regression
        checks[controls, "correlation of rise and error"] = pd.Series(
            own["moved"].corr(own["error"])
        )
    table = pd.DataFrame(
        {k: v.agg(["mean", "std", "min", "max", "size"]) for k, v in checks.items()}
    )
    table.T.rename_axis(["controls", "quantity"]).round(4).to_csv(HERE / "pricing_checks.csv")

    jobs = [(effect, seed) for effect in (-0.8, 0.0, 0.8) for seed in PRICING_SEEDS]
    rises = pd.DataFrame(pool.map(one_rise, jobs, chunksize=5))
    rises = rises.assign(near=(rises["rise"] - 1).abs() < 0.1)
    lines = []
    for effect, rows in rises.groupby("effect"):
        near = rows[rows["near"]]
        line = {"effect": effect, "panels": len(rows)}
        for name, some in (("", rows), ("near: ", near)):
            line |= {f"{name}bias": some["error"].mean(), f"{name}coverage": some["covers"].mean()}
        line |= {"near: panels": len(near)}
        for name in ("rise", "kept"):
            line |= {name: rows[name].mean(), f"{name}: sd": rows[name].std()}
            line |= {f"{name}: correlation with the error": rows[name].corr(rows["error"])}
        lines.append(line)
    pd.DataFrame(lines).round(4).to_csv(HERE / "pricing_rise.csv", index=False)
    return summarize(draws, ["controls", "effects", "method"])


def one_effects(job: tuple[str, int]) -> tuple[list[dict], list[dict]]:
    design, seed = job
    source = example("example_compare_effect_functions")
    rng = np.random.default_rng([9, seed])
    d = CROSS_SECTION[design](source.ROWS, rng)
    X_new = rng.normal(size=d.X.shape)
    truth = source.DESIGNS[design](X_new)
    forest = CausalForestDML(
        model_y=source.TREES.regressor,
        model_t=source.TREES.classifier,
        discrete_treatment=True,
        cv=5,
        n_estimators=500,
        inference=False,
        random_state=seed,
        n_jobs=1,
    ).fit(d.Y, d.T.astype(int), X=d.X)
    estimates = source.effect_functions(d, X_new) | {"Causal forest": forest.effect(X_new)}
    # With the true nuisance functions only the last regression is left to go wrong.
    true, residual = d.nuisances, d.T - d.nuisances.treatment
    arms = true.outcome_treated, true.outcome_control
    theta, _, influence = interactive_estimate(d.Y, d.T, *arms, true.treatment)
    slopes = (d.Y - true.outcome) / residual
    estimates |= {
        "DR-learner, true nuisances": source.fit(d.X, theta + influence).predict(X_new),
        "R-learner, true nuisances": source.fit(d.X, slopes, residual**2).predict(X_new),
    }
    recipes = [
        {
            "design": design,
            "recipe": recipe,
            "error": float(np.sqrt(np.mean((estimate - truth) ** 2))),
            "spread": float(estimate.std()),
        }
        for recipe, estimate in estimates.items()
    ]
    lines = []
    if design == "varying effect":
        for name, learner in source.LEARNERS.items():
            _, signal = source.interactive(d, learner)
            line = sm.OLS(signal, sm.add_constant(d.X[:, 0])).fit(cov_type="HC1")
            slope, se = float(line.params[1]), float(line.bse[1])
            lines.append({"learner": name, "slope": slope, "covers": abs(slope - 1) < 1.96 * se})
    return recipes, lines


def effects(pool: ProcessPoolExecutor) -> pd.DataFrame:
    jobs = [(design, seed) for design in ("varying effect", "interaction") for seed in range(100)]
    results = list(pool.map(one_effects, jobs))
    lines = pd.DataFrame([row for _, rows in results for row in rows])
    groups = lines.groupby("learner", sort=False)
    pd.DataFrame(
        {
            "mean_slope": groups["slope"].mean(),
            "sd": groups["slope"].std(),
            "coverage": groups["covers"].mean(),
            "datasets": groups.size(),
        }
    ).round(4).to_csv(HERE / "effects_slope.csv")
    recipes = pd.DataFrame([row for rows, _ in results for row in rows])
    table = recipes.groupby(["design", "recipe"], sort=False)[["error", "spread"]]
    return table.mean().assign(datasets=table.size()).reset_index()


def one_rolling(seed: int) -> pd.DataFrame:
    """The example's series for one seed: error and interval of every window, by method."""
    source = example("example_rolling_window_dml")
    data = source.draw(np.random.default_rng([6, seed]))
    table = source.windows(*data).rename_axis(None)
    whole = classical.ols_effect(*data[:3], hac=True)
    table["one regression"], table["one regression: se"] = whole.value, whole.se
    names = [name for name in table if name != "effect" and not name.endswith("se")]

    def against(effect: pd.Series, name: str, label: str) -> pd.DataFrame:
        error = table[name] - effect
        covers = error.abs() < 1.96 * table[f"{name}: se"]
        return pd.DataFrame(
            {"center": table.index, "method": label, "error": error, "covers": covers}
        )

    rows = [against(table["effect"], name, name) for name in names]
    # The first 75 rows of a window only train, so its estimate belongs to the others
    scored = pd.Series({c: data[3][c - 75 : c + 150].mean() for c in table.index})
    for name in ("DML, boosting", "DML, no early stop"):
        rows.append(against(scored, name, f"{name}, effect of its scored rows"))
    return pd.concat(rows).assign(note="")


def rolling(pool: ProcessPoolExecutor) -> pd.DataFrame:
    """One line per method and window, set against the effect at the center of the window. The
    last two are set against the mean effect of the rows that they score."""
    rows = pd.concat(pool.map(one_rolling, range(100)))
    return summarize(rows, ["method", "center"])


def one_dynamics(seed: int) -> pd.DataFrame:
    """The chapter's listing for any seed (it uses seed 7), and other methods on the same data."""
    data = DynamicTreatmentDGP(
        n_periods=3,
        theta_t=[1.0, 0.5, 1.5],
        n_units=1500,
        p=3,
        state_feedback=True,
        treatment_state_coef=0.8,
        random_state=seed,
    ).generate()
    ridge = RidgeCV(alphas=np.logspace(-3, 3, 13))
    learners = {"ridge": Learner(ridge)}
    truth = np.asarray(data.theta_t)
    fitted = compare_dynamic_treatments(
        data.Y, data.T, data.X, data.groups, truth=truth, learners=learners
    ).table
    rows = pd.DataFrame(
        {
            "method": fitted["method"],
            "period": fitted["period"],
            "error": fitted["error"],
            "covers": fitted["covers"],
        }
    )
    reference = fit_econml_reference(
        data.Y, data.T, data.X, data.groups, model_y=ridge, model_t=ridge, random_state=0
    )
    error = np.asarray(reference.theta_t) - truth
    inside = np.abs(error) < 1.96 * np.asarray(reference.se_t)
    extra = {"method": "DynamicDML of EconML, ridge", "period": [1, 2, 3], "error": error}
    return pd.concat([rows, pd.DataFrame(extra | {"covers": inside})]).assign(note="")


def dynamics(pool: ProcessPoolExecutor) -> pd.DataFrame:
    return summarize(pd.concat(pool.map(one_dynamics, range(100))), ["method", "period"])


def one_insurance(job: tuple[str, int]) -> list[dict]:
    """The chapter's listing for one draw, and two regressions with the same controls."""
    realism, seed = job
    dgp = create_insurance_dgp(
        realism=realism, n_periods=120, n_products=20, true_tau=-0.8, seed=seed
    )
    rows, lagged_rates = dgp.treatment_history(3)
    month, product = dgp.time_index[rows], dgp.product_index[rows]
    Y, T = dgp.Y[rows], dgp.T[rows]
    products = np.eye(20)[product]
    modifiers = np.column_stack([products, month])
    controls = np.column_stack([dgp.X_macro[rows], lagged_rates, np.sin(2 * np.pi * month / 4)])
    train = month < 90
    folds = []
    for block in np.array_split(np.unique(month[train]), 3):
        score = np.isin(month[train], block)
        early, late = month[train] < block[0] - 3, month[train] > block[-1] + 3
        folds.append((np.flatnonzero(early | late), np.flatnonzero(score)))
    trees = RandomForestRegressor(n_estimators=100, random_state=42, n_jobs=1)
    forest = CausalForestDML(
        model_y=trees,
        model_t=trees,
        n_estimators=200,
        min_samples_leaf=10,
        cv=folds,
        random_state=42,
        n_jobs=1,
        inference=False,
    ).fit(Y[train], T[train], X=modifiers[train], W=controls[train])

    truth = np.full(int((~train).sum()), dgp.true_params.tau)
    if dgp.true_params.tau_by_product is not None:
        late = month[~train] >= dgp.true_params.regime_shift_period
        truth = dgp.true_params.tau_by_product[product[~train]]
        truth = truth * (1 + dgp.true_params.regime_shift * late)

    def slopes(doses: np.ndarray) -> np.ndarray:
        design = np.column_stack([doses, products, controls])[train]
        return np.linalg.lstsq(design, Y[train], rcond=None)[0][: doses.shape[1]]

    predictions = {
        "Causal forest": forest.effect(modifiers[~train]),
        "Regression, one slope": np.full(len(truth), slopes(T[:, None])[0]),
        "Regression, a slope per product": slopes(T[:, None] * products)[product[~train]],
    }
    return [
        {
            "realism": realism,
            "method": method,
            "seed": seed,
            "rmse": float(np.sqrt(np.mean((prediction - truth) ** 2))),
            "level_error": float(abs(prediction.mean() - truth.mean())),
            "spread": float(prediction.std()),
            "true_spread": float(truth.std()),
        }
        for method, prediction in predictions.items()
    ]


def insurance(pool: ProcessPoolExecutor) -> pd.DataFrame:
    """Seed 42 is the chapter's draw; the table averages it with 39 others."""
    jobs = [(realism, seed) for realism in ("moderate", "full") for seed in range(42, 82)]
    rows = pd.DataFrame([row for rows in pool.map(one_insurance, jobs) for row in rows])
    groups = rows.groupby(["realism", "method"], sort=False)
    table = groups[["rmse", "level_error", "spread", "true_spread"]].mean()
    first = rows[rows["seed"] == 42].set_index(["realism", "method"])["rmse"]
    return table.assign(rmse_seed_42=first, datasets=groups.size()).reset_index()


def one_retention(job: tuple[str, int]) -> pd.DataFrame:
    """The chapter's two studies for one seed (it uses 42), as printed and with a confounder."""
    design, seed = job
    rng = np.random.default_rng(seed)
    x = rng.uniform(-1, 1, (400, 2))
    common = 0.10 * x[:, 1] + (0.15 * x[:, 0] if design == "confounded" else 0.0)
    price = x[:, 0] + rng.uniform(-1, 1, len(x))
    retained = rng.binomial(1, 0.50 + 0.10 * price + common)
    offer = rng.binomial(1, 0.50 + 0.20 * x[:, 0])
    renewed = rng.binomial(1, 0.35 + 0.20 * offer + common)
    rows = []
    for treatment, dose, outcome, model, truth in (
        ("price", price, retained, LinearRegression(), 0.10),
        ("offer", offer, renewed, LogisticRegression(), 0.20),
    ):
        with TemporaryDirectory() as registry:
            config = PipelineConfig(
                n_folds=4,
                time_column="period",
                hac_bandwidth=4,
                model_registry_path=registry,
                propensity_model=model,
                outcome_model=LinearRegression(),
            )
            fit = InsuranceDMLPipeline(config).fit(x, dose, outcome)
        estimates = {
            "No controls": classical.ols_effect(outcome, dose, x[:, :0], hac=True, bandwidth=4),
            "Regression": classical.ols_effect(outcome, dose, x, hac=True, bandwidth=4),
            "Pipeline": classical.Estimate(fit.ate, fit.ate_se),
        }
        for method, estimate in estimates.items():
            error = estimate.value - truth
            rows.append(
                {
                    "design": design,
                    "treatment": treatment,
                    "method": method,
                    "error": error,
                    "covers": abs(error) < 1.96 * estimate.se,
                }
            )
    return pd.DataFrame(rows).assign(note="")


def retention(pool: ProcessPoolExecutor) -> pd.DataFrame:
    jobs = [(design, seed) for design in ("as printed", "confounded") for seed in range(1000)]
    rows = pd.concat(pool.map(one_retention, jobs, chunksize=20))
    return summarize(rows, ["design", "treatment", "method"])


# --------------------------------------------------------------------------- numbers in the text


def one_quoted(job: tuple[str, int]) -> list[dict[str, object]]:
    """One draw behind a sentence. The listing beside the sentence shows the design."""
    place, seed = job
    rows: list[dict[str, object]] = []

    def add(case: str, estimate: float, se: float, truth: float) -> None:
        error = estimate - truth
        covers = None if np.isnan(se) else abs(error) <= 1.959964 * se
        rows.append({"place": place, "case": case, "error": error, "se": se, "covers": covers})

    if place == "Chapter 5, HAC":
        noise, scores = np.random.default_rng([5, seed]).normal(size=500), np.zeros(500)
        for t in range(1, 500):
            scores[t] = 0.5 * scores[t - 1] + noise[t]
        for bandwidth in (0, 7, 20):
            se = newey_west_se(scores, bandwidth=bandwidth).se
            add(f"bandwidth {bandwidth}", scores.mean(), se, 0.0)
        add("prewhitened", scores.mean(), newey_west_se(scores, prewhiten=True).se, 0.0)
        return rows
    if place == "Chapter 5, double selection":
        data = TIME_SERIES["moving sums"](600, np.random.default_rng([5, 5, seed]))
        past = np.column_stack([v[:-1] for v in (data.X, data.T, data.Y)])
        history, Y, T = np.column_stack([data.X[1:], past]), data.Y[1:], data.T[1:]
        kept = np.logical_or(*(classical.plug_in_lasso_selection(v, history) for v in (Y, T)))
        others = np.r_[np.arange(4), 8, 9]  # the current controls, the last treatment and outcome
        for case, columns in (
            ("whole history", slice(None)),
            ("without the last controls", others),
            ("double selection", kept),
        ):
            fit = classical.ols_effect(Y, T, history[:, columns], hac=True)
            add(case, fit.value, fit.se, data.truth)
        add("share of draws in which it keeps the last outcome", kept[9], np.nan, 0.0)
        add("share of the last controls that it keeps", kept[4:8].mean(), np.nan, 0.0)
        return rows

    if place == "Chapter 5, persistent series":
        # The series of the frozen study.
        stream = [20261223, 1, list(TIME_SERIES).index("persistent"), 600, seed]
        data = TIME_SERIES["persistent"](600, np.random.default_rng(stream))
        source, usual = example("example_compare_interactions"), default_learners(seed)["boosting"]
        always = clone(usual.regressor).set_params(early_stopping=False, max_iter=1000)
        deep = RandomForestRegressor(min_samples_leaf=5, random_state=seed, n_jobs=1)
        learners = {
            "boosting": usual,
            "patient boosting": source.patient(usual),
            "patient boosting, best round": source.best_round(usual),
            "1,000 boosted trees": Learner(always),
            "deep forest": Learner(deep),
        }
        fits = compare_time_series(data.Y, data.T, data.X, learners=learners, random_state=seed)
        table = fits.table.set_index("method")
        for folds in ("shuffled", "two-sided", "forward"):
            for name in learners:
                row = table.loc[f"DML, {folds} folds, {name}"]
                add(f"{folds} folds, {name}", row["estimate"], row["se"], data.truth)
        return rows

    if place == "Chapter 1, without the cube":
        rng = np.random.default_rng([1, 1000, seed])  # the draws of the study "nonlinear"
        X = rng.normal(size=(1000, 2))
        T = X[:, 0] ** 2 + X[:, 1] + rng.normal(size=1000)
        Y = 2 * T + X[:, 0] ** 2 + rng.normal(size=1000)
        plain = classical.ols_effect(Y, T, X)
        add("regression", plain.value, plain.se, 2.0)
        for name in ("forest", "boosting"):
            learner = default_learners()[name].regressor
            fit = double_ml(Y, T, X, outcome_model=learner, treatment_model=learner)
            add(f"DML, {name}", fit.theta, fit.se, 2.0)
        return rows
    if place == "Chapter 2, regression on linear terms":
        Y, T, X, _, _ = chapter_2(seed)
        for case, outcome in (
            ("as in the listings", Y),
            ("without the exponential", Y - np.exp(X[:, 1] / 2)),
        ):
            fit = classical.ols_effect(outcome, T, X)
            add(case, fit.value, fit.se, 2.5)
        return rows
    if place == "Chapter 2, matching":
        for n in (1000, 4000):
            data = CROSS_SECTION["interaction"](n, np.random.default_rng([2, n, seed]))
            for controls in (10, 2):  # all of them, or the two that confound
                X = data.X[:, :controls]
                fit = classical.nearest_neighbour_matching(data.Y, data.T, X)
                add(f"{n:,} rows, {controls} controls", fit.value, fit.se, data.truth)
        return rows
    if place == "Chapter 3, weak overlap":
        position = list(CROSS_SECTION).index("weak overlap")
        stream = [20261223, 0, position, 1000, seed]  # the draws of the frozen study
        data = CROSS_SECTION["weak overlap"](1000, np.random.default_rng(stream))
        true = data.nuisances
        chance = true.treatment
        common = (chance > 0.05) & (chance < 0.95)
        whole = np.ones(1000, dtype=bool)
        for case, kept, propensity, target in (
            ("no bound", whole, chance, "ate"),
            ("between 0.01 and 0.99", whole, np.clip(chance, 0.01, 0.99), "ate"),
            ("effect on the treated", whole, np.minimum(chance, 0.99), "att"),
            ("rows between 0.05 and 0.95", common, chance, "ate"),
        ):
            arms = true.outcome_treated[kept], true.outcome_control[kept]
            theta, se, _ = interactive_estimate(
                data.Y[kept], data.T[kept], *arms, propensity[kept], target
            )
            add(f"true propensity, {case}", theta, se, data.truth)
        return rows

    if place == "PanelDML, small dictionary":
        rng = np.random.default_rng([8, seed])
        unit, date = np.indices((40, 10)).reshape(2, -1)
        X = rng.normal(size=(400, 5))  # with squares, cubes and products 55 columns
        T = X.sum(axis=1) + rng.normal(size=400)
        Y = 1.0 * T + 5 * rng.normal(size=400)
        learners = {
            "a penalty for each model": RidgeCV(alphas=np.logspace(-3, 3, 13)),
            "one penalty (100) for both": Ridge(alpha=100),
        }
        table = compare_panel(Y, T, X, unit, date, learners=learners).table.set_index("method")
        for case in ("Unit effects, cubic terms", *(f"PanelDML, {name}" for name in learners)):
            if table.loc[case, "note"]:
                raise RuntimeError(f"{case}: {table.loc[case, 'note']}")
            add(case, *table.loc[case, ["estimate", "se"]], 1.0)
        return rows

    first, last = ("1970-01-01", "2019-12-31") if "600" in place else ("2015-01-01", "2023-12-31")
    macro = create_synthetic_fred_data(first, last, "M", seed=seed).data
    rate, n = macro["FEDFUNDS"].to_numpy(), len(macro)
    rng = np.random.default_rng([7, seed])
    if "one model" in place:
        T = 0.6 * rate + rng.normal(size=n)
        Y = 2.0 * T + rate + rng.normal(size=n)
        every = LinearRegression()
        others = [k for k, name in enumerate(macro) if name != "FEDFUNDS"]
        without = make_pipeline(ColumnTransformer([("others", "passthrough", others)]), every)
        for case, model_y, model_t in (
            ("both have the rate", every, every),
            ("the outcome model lacks the rate", without, every),
            ("the treatment model lacks the rate", every, without),
            ("both lack the rate", without, without),
        ):
            model = TemporalPLRDML(n_lags=0, model_y=model_y, model_t=model_t)
            fit = model.fit(Y, T, macro.to_numpy())
            add(case, fit.theta, fit.se, 2.0)
        return rows
    if place.startswith("Chapter 7"):
        effect, lags = 2.0, 2
        T = 0.6 * rate + rng.normal(size=n)
        Y = effect * T + rate + rng.normal(size=n)
        firm = rng.normal(size=(n, 3))
        controls = {"firm": firm, "macro": np.column_stack([firm, macro])}
    else:
        effect, lags = 1.5, 1
        T = 0.5 * rate + rng.normal(size=n)
        Y = effect * T + rate + rng.normal(size=n)
        controls = {"none": np.ones((n, 1)), "macro": macro.to_numpy()}
    for name, X in controls.items():
        fit = TemporalPLRDML(n_lags=lags, model_y="ridge", model_t="ridge").fit(Y, T, X)
        add(f"DML, {name}", fit.theta, fit.se, effect)
    past = [T[lags - k : n - k] for k in range(1, lags + 1)]
    known = np.column_stack([controls["macro"][lags:], *past])
    regression = classical.ols_effect(Y[lags:], T[lags:], known, hac=True)
    add("regression, macro", regression.value, regression.se, effect)
    return rows


def quoted(pool: ProcessPoolExecutor) -> pd.DataFrame:
    places = {
        "Chapter 1, without the cube": 200,
        "Chapter 2, regression on linear terms": 200,
        "Chapter 2, matching": 200,
        "Chapter 3, weak overlap": 400,
        "Chapter 5, HAC": 1000,
        "Chapter 5, double selection": 400,
        "Chapter 5, persistent series": 100,
        "Chapter 7, firm and macro controls": 200,
        "Chapter 7, 600 months, one model without the rate": 200,
        "PanelDML, small dictionary": 200,
        "Exercise 7.3": 200,
        "Exercise 7.3, 600 months": 200,
    }
    jobs = [(place, seed) for place, draws in places.items() for seed in range(draws)]
    rows = pd.DataFrame(row for rows in pool.map(one_quoted, jobs, chunksize=10) for row in rows)
    groups = rows.astype({"covers": "boolean"}).groupby(["place", "case"], sort=False)
    columns = {
        "bias": groups["error"].mean(),
        "sd": groups["error"].std(),
        "rmse": groups["error"].agg(lambda error: np.sqrt(np.mean(error**2))),
        "mean_se": groups["se"].mean(),
        "covered": groups["covers"].sum(min_count=1),
        "draws": groups.size(),
    }
    return pd.DataFrame(columns).reset_index()


def one_weights(seed: int) -> list[dict[str, object]]:
    Y, T, X, _, models = chapter_2(seed)
    fits = [
        double_ml(Y, T, X, outcome_model=m.regressor, treatment_model=m.regressor)
        for m in models.values()
    ]
    rows = []
    for target, values, residuals in (
        ("outcome", Y, [f.Y_residual for f in fits]),
        ("treatment", T, [f.T_residual for f in fits]),
    ):
        weights = stacking_weights(values, values[:, None] - np.column_stack(residuals))
        for name, weight in zip(models, weights, strict=True):
            rows.append({"target": target, "learner": name, "weight": weight})
    return rows


def weights(pool: ProcessPoolExecutor) -> pd.DataFrame:
    rows = pd.DataFrame(row for rows in pool.map(one_weights, range(20)) for row in rows)
    groups = rows.groupby(["target", "learner"], sort=False)["weight"]
    return groups.agg(["mean", "min", "max", "size"]).reset_index()


EVERY = (
    *(
        nonlinear,
        learners,
        splitting,
        instrument,
        baselines,
        nuisance,
        cate,
        shapes,
        patience,
        runtime,
        learner_runtime,
    ),
    *(pension, pension_logit, participation),
    *(gasoline, retail, slow, slow_zero, horizons, rolling, dynamics, macro, pricing),
    *(effects, insurance, retention),
    *(quoted, weights),
)
STUDIES = {f.__name__: f for f in EVERY}
PACKAGES = ("numpy", "scipy", "scikit-learn", "statsmodels", "temporalcv", "econml", "xgboost")
CACHE = Path.home() / ".cache" / "dml_ts"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("studies", nargs="*", default=list(STUDIES), metavar="study")
    parser.add_argument("--jobs", type=int, default=4)
    args = parser.parse_args()
    unknown = set(args.studies) - set(STUDIES)
    if unknown:
        parser.error(f"unknown studies: {sorted(unknown)}")
    warnings.simplefilter("ignore")
    path = HERE / "chapter_studies.json"
    for name in args.studies:
        start = time.perf_counter()
        with ProcessPoolExecutor(args.jobs) as pool:
            table = STUDIES[name](pool)
        table.round(4).to_csv(HERE / f"{name}.csv", index=False)
        record = json.loads(path.read_text()) if path.exists() else {}
        record[name] = {
            "minutes": round((time.perf_counter() - start) / 60, 1),
            "python": platform.python_version(),
            **{p: version(p) for p in PACKAGES},
        }
        path.write_text(json.dumps(record, indent=1, sort_keys=True) + "\n")
        print(f"=== {name}\n{table.round(3).to_string(index=False)}", flush=True)


if __name__ == "__main__":
    main()
