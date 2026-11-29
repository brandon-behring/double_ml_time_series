"""Item 5 of issue #65: what Chapter 10 prints and says, against the package.

The monitoring listings of Chapter 10 print rules in a short form, and the scheduler listing
is an excerpt of a class. This script reads the printed definitions out of the chapter
(names, parameters, defaults, and every number of the printed rules) and compares them with
the package. It runs the printed rules that can run beside the package's methods, and the
printed scheduler method with the parts the chapter says it leaves out taken from the
package. It checks the chapter's sentences on the monitoring rules and on triggers by calling
the package, with inputs chosen to break them: unusual codings, boundary values, arguments
left out, and the opt-in settings. It runs the retention-study listing as printed and
compares its results with the table of the chapter. It compares the listings, the table and
the corrected passages of the two editions. Each difference is printed and counted; the exit
status is 1 when there is any.

Run from the repository root:
    venv/bin/python docs/audits/2026-11-28_errata_65/chapter_10_listings.py
"""

import ast
import importlib
import inspect
import itertools
import math
import re
import textwrap
import traceback
import warnings
from dataclasses import MISSING, fields
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Optional  # noqa: UP035 - the printed listings annotate with Optional

import numpy as np
from scipy import stats

from dml_ts.production import retrain_pipeline
from dml_ts.production.causal_monitor import (
    AlertLevel,
    CausalMonitor,
    CausalMonitorConfig,
    MonitoringResult,
)
from dml_ts.production.retrain_pipeline import (
    RetrainScheduler,
    RetrainSchedulerConfig,
    RetrainTrigger,
    TriggerType,
)

CHAPTER = Path("chapters/chapter_10.tex")
EDITION = Path("web/src/content/chapters/chapter10-research-pipeline.mdx")

# Every number printed in each monitoring rule, in the order of the listing: the field of
# CausalMonitorConfig whose default it must equal (an alert threshold), or, for a number that
# is part of the formula and no setting, the number itself.
NUMBERS = {
    "check_overlap_violations": ["propensity_clip_min", "propensity_clip_max",
                                 "overlap_violation_rate_critical",
                                 "overlap_violation_rate_warning"],
    "check_treatment_shift": ["treatment_shift_critical"],
    "check_nuisance_degradation": ["nuisance_r2_warning", "nuisance_r2_critical"],
    "check_effect_stability": ["effect_z_warning", "effect_z_critical", 2, 2, 1e-10, 1e-10,
                               0.0, "effect_change_warning", "effect_change_critical"],
}  # fmt: skip
# Printed parameters that stand for a configuration field (the package reads the field).
ARGUMENTS = {"clip_min": "propensity_clip_min", "clip_max": "propensity_clip_max",
             "warning_threshold": "nuisance_r2_warning",
             "critical_threshold": "nuisance_r2_critical",
             "z_warning": "effect_z_warning", "z_critical": "effect_z_critical"}  # fmt: skip
# What the chapter says each check's critical result triggers (the printed TriggerType names).
CHAPTER_TYPE = {"overlap_violations": "overlap_violation", "treatment_shift": "treatment_shift",
                "nuisance_degradation": "nuisance_degradation",
                "effect_stability": "effect_instability", "covariate_shift": "covariate_shift"}  # fmt: skip
# "effect instability and covariate shift give none until they are added to enabled_triggers"
CHAPTER_DEFAULT_ENABLED = {"scheduled", "overlap_violation", "treatment_shift",
                           "nuisance_degradation"}  # fmt: skip
SCHEDULER = "class RetrainScheduler:"
RETENTION = "from dml_ts.production import InsuranceDMLPipeline, PipelineConfig"
PASSAGES = [("The listings of this section print", "where the printed rules do not check for one."),
            ("The listing below is an excerpt", "import the class from the package."),
            ("By default the mapping from a monitoring result", "recorded a retrain.")]  # fmt: skip


class Tally:
    """Print one line per check and count the lines that differ from the chapter."""

    def __init__(self) -> None:
        self.failures = 0

    def __call__(self, ok: bool, line: str) -> None:
        self.failures += not ok
        print(f"  {line}{'' if ok else '   <-- DIFFERS FROM THE CHAPTER'}")


def tex_listings(text: str) -> list[str]:
    return re.findall(
        r"\\begin\{minted\}(?:\[[^\]]*\])?\{python\}\n(.*?)\\end\{minted\}", text, re.S
    )


def mdx_listings(text: str) -> list[str]:
    return re.findall(r"```python\n(.*?)```", text, re.S)


def one(listings: list[str], marker: str) -> str | None:
    hits = [code for code in listings if marker in code]
    return hits[0] if len(hits) == 1 else None


def flat(text: str) -> str:
    """Prose of either edition with the markup that differs between them removed."""
    text = re.sub(r"\\texttt\{([^}]*)\}", r"\1", text)
    text = text.replace("\\_", "_").replace("\\%", "%").replace("`", "")
    return " ".join(text.split())


def quietly(fn, *args):
    """Call fn; return its value, or the exception it raised."""
    with warnings.catch_warnings(), np.errstate(all="ignore"):
        warnings.simplefilter("ignore")
        try:
            return fn(*args)
        except Exception as exc:  # noqa: BLE001 - the exception is the result looked at
            return exc


def numbers_of(node: ast.AST) -> list[float]:
    found = [n for n in ast.walk(node) if isinstance(n, ast.Constant)
             and isinstance(n.value, int | float) and not isinstance(n.value, bool)]  # fmt: skip
    return [n.value for n in sorted(found, key=lambda n: (n.lineno, n.col_offset))]


def printed_parameters(func: ast.FunctionDef) -> list[tuple[str, object]]:
    args = func.args.args
    defaults = [inspect.Parameter.empty] * (len(args) - len(func.args.defaults))
    defaults += [ast.literal_eval(d) for d in func.args.defaults]
    return [(a.arg, d) for a, d in zip(args, defaults) if a.arg != "self"]


def package_parameters(method) -> list[tuple[str, object]]:
    return [(n, p.default) for n, p in inspect.signature(method).parameters.items() if n != "self"]


def shown(parameters: list[tuple[str, object]]) -> str:
    return ", ".join(n if d is inspect.Parameter.empty else f"{n}={d!r}" for n, d in parameters)


def printed_rules(text: str, tally: Tally) -> dict[str, tuple[str, ast.FunctionDef]]:
    """Printed functions that return a MonitoringResult, by name, read from the chapter."""
    rules, unparsed = {}, []
    for code in tex_listings(text):
        try:
            tree = ast.parse(code)
        except SyntaxError:
            unparsed.append(code.splitlines()[0])
            continue
        for node in ast.walk(tree):
            if (isinstance(node, ast.FunctionDef) and node.returns is not None
                    and ast.unparse(node.returns) == "MonitoringResult"):  # fmt: skip
                rules[node.name] = (code, node)
    print(f"Python listings of the chapter that are not valid Python (not read): {unparsed}")
    tally(sorted(rules) == sorted(NUMBERS),
          f"printed monitoring rules: {sorted(rules)}")  # fmt: skip
    return rules


def rule_definitions(rules, tally: Tally) -> None:
    """Names, parameters and numbers of the printed rules against CausalMonitor."""
    config = CausalMonitorConfig()
    for name, (_code, node) in rules.items():
        method = getattr(CausalMonitor, name, None)
        if method is None:
            tally(False, f"{name}: no method of that name on CausalMonitor")
            continue
        printed = printed_parameters(node)
        data = [(p, d) for p, d in printed if p not in ARGUMENTS]
        package = package_parameters(method)
        same = data == package[: len(data)]
        thresholds = [(p, d, ARGUMENTS[p]) for p, d in printed if p in ARGUMENTS]
        same_defaults = all(d == getattr(config, f) for _, d, f in thresholds)
        tally(same and same_defaults,
              f"CausalMonitor.{name}: data parameters {[p for p, _ in data]} "
              f"{'are' if same else 'are NOT'} the method's first ones, in order, with its defaults "
              f"(the method also takes {[p for p, _ in package[len(data):]]}); threshold "
              f"parameters {[p for p, _, _ in thresholds]} default to the configuration")  # fmt: skip
        found = numbers_of(node)
        roles = NUMBERS.get(name, [])
        compared = [(v, r, getattr(config, r) if isinstance(r, str) else r)
                    for v, r in zip(found, roles)]  # fmt: skip
        wrong = [f"printed {v} for {r} = {want}" for v, r, want in compared if float(v) != want]
        if len(found) != len(roles):
            wrong.append(f"{len(found)} printed numbers where {len(roles)} are expected: {found}")
        alert = [(v, r) for v, r, _ in compared if isinstance(r, str)]
        tally(not wrong,
              f"CausalMonitor.{name}: {len(alert)} printed alert thresholds read from the "
              f"listing, {sum(float(v) == getattr(config, r) for v, r in alert)} equal to "
              f"their CausalMonitorConfig default ({', '.join(f'{v} = {r}' for v, r in alert)})"
              + (f"; {wrong}" if wrong else ""))  # fmt: skip


def run_printed_rules(rules, text: str, tally: Tally) -> None:
    """Run the printed rules that can run beside the package's methods."""
    monitor = CausalMonitor()
    base = {"np": np, "Optional": Optional, "MonitoringResult": MonitoringResult,
            "AlertLevel": AlertLevel}  # fmt: skip
    # The overlap listing is complete.
    ns = dict(base)
    exec(rules["check_overlap_violations"][0], ns)
    printed = ns["check_overlap_violations"]
    rng = np.random.default_rng(0)
    agree = n = 0
    for k in list(range(0, 41)) * 3:
        extreme = rng.choice([0.0, 0.001, 0.0099, 0.01, 0.99, 0.9901, 0.999, 1.0])
        scores = np.concatenate([np.full(k, extreme), rng.uniform(0.02, 0.98, 200 - k)])
        mine, theirs = printed(scores), monitor.check_overlap_violations(scores)
        agree += (mine.level, mine.value) == (theirs.level, theirs.value)
        n += 1
    tally(agree == n, f"printed check_overlap_violations run beside the method on {n} samples of "
          f"200 scores with 0 to 40 at or beyond the clip (rates through 0.05 and 0.10): "
          f"{agree} give the same level and rate")  # fmt: skip

    # The nuisance listing ends in 'return MonitoringResult(...)': return its level instead.
    code = rules["check_nuisance_degradation"][0]
    ns = dict(base)
    complete = code.count("    return MonitoringResult(...)") == 1
    exec(code.replace("    return MonitoringResult(...)", "    return level"), ns)
    nuisance = ns["check_nuisance_degradation"]
    grid = np.round(np.arange(-1.0, 1.0001, 0.05), 2)
    pairs = [(float(p), float(o)) for p in grid for o in grid]
    agree = sum(nuisance(p, o) == monitor.check_nuisance_degradation(p, o).level for p, o in pairs)
    tally(complete and agree == len(pairs),
          f"printed check_nuisance_degradation run beside the method, no baselines, R2 values "
          f"-1 to 1 in steps of 0.05: {agree} of {len(pairs)} levels agree")  # fmt: skip

    # The effect-stability listing ends in '# ...': return its level.
    code = rules["check_effect_stability"][0]
    ns = dict(base)
    complete = code.rstrip().endswith("# ...")
    exec(code + "    return level\n", ns)
    effect = ns["check_effect_stability"]
    below, above = math.nextafter(1e-10, 0.0), math.nextafter(1e-10, 1.0)
    cases = [(c, 0.0) for c in (0.0, below, 1e-10, -1e-10, above, 1e-9)]
    cases += [(1.0, b) for b in (below, 1e-10, above)]
    for _ in range(2000):
        current, baseline = rng.normal(0, 1, 2)
        ses = (abs(rng.normal(0, 0.3)) + 1e-6, abs(rng.normal(0, 0.3)) + 1e-6)
        cases.append((current, baseline, *ses) if rng.random() < 0.5 else (current, baseline))
    differ = [c for c in cases
              if quietly(effect, *c) != monitor.check_effect_stability(*c).level]  # fmt: skip
    tally(complete and not differ,
          f"printed check_effect_stability run beside the method on {len(cases)} cases (a zero "
          f"baseline with the current effect at and around 1e-10, a baseline around 1e-10, "
          f"random effects with and without standard errors): {len(cases) - len(differ)} "
          f"levels agree" + (f"; differ at {differ[:4]}" if differ else ""))  # fmt: skip

    # "A and B raise a ValueError for an input that is NaN or infinite, where the printed
    # rules do not check for one." The printed rules, completed, return a level.
    said = re.search(r"(\w+) and (\w+) raise a ValueError for an input that is NaN or "
                     r"infinite, where the printed rules do not check for one\.", flat(text))  # fmt: skip
    tally(said is not None, f"the methods that the chapter says refuse a NaN or an infinity: "
          f"{list(said.groups()) if said else 'NOT FOUND'}")  # fmt: skip
    runnable = {"check_nuisance_degradation": (nuisance, (0.7, 0.7)),
                "check_effect_stability": (effect, (1.0, 0.9, 0.1, 0.1))}  # fmt: skip
    for name in said.groups() if said else ():
        if name not in runnable:
            tally(False, f"{name}: no printed rule that runs, to compare")
            continue
        fn, normal = runnable[name]
        method = getattr(monitor, name)
        refused = levels = n = 0
        for slot, bad in itertools.product(range(len(normal)), (math.nan, math.inf, -math.inf)):
            args = list(normal)
            args[slot] = bad
            refused += isinstance(quietly(method, *args), ValueError)
            levels += isinstance(quietly(fn, *args), AlertLevel)
            n += 1
        tally(refused == n and levels == n,
              f"{name} with one input NaN, inf or -inf ({n} cases): the method raises ValueError "
              f"in {refused}, the printed rule returns a level in {levels}")  # fmt: skip


def treatment_shift_sentences(text: str, tally: Tally) -> None:
    """The sentences on what check_treatment_shift computes, read from the chapter."""
    monitor = CausalMonitor()
    said = re.search(
        r"check_treatment_shift compares the two sample means when both samples take at most "
        r"(\w+) values, and uses the KS statistic otherwise\. For a treatment coded (\S+) and "
        r"(\S+) the difference of the means is the difference of proportions\. For a treatment "
        r"coded (\S+) and (\S+) it is (\w+) the difference of proportions\.",
        flat(text),
    )
    tally(said is not None, f"the sentences on check_treatment_shift, read from the chapter: "
          f"{said.groups() if said else 'NOT FOUND'}")  # fmt: skip
    if said is None:
        return
    words = {"one": 1, "two": 2, "three": 3, "twice": 2, "thrice": 3}
    most = words.get(said.group(1), 0)
    codings = [(float(said.group(2)), float(said.group(3)), 1),
               (float(said.group(4)), float(said.group(5)), words.get(said.group(6), 0))]  # fmt: skip

    def sample(low: float, high: float, share: float, n: int = 1000) -> np.ndarray:
        k = round(share * n)
        return np.array([high] * k + [low] * (n - k), dtype=float)

    for low, high, factor in codings:
        current, baseline = sample(low, high, 0.53), sample(low, high, 0.47)
        shares = abs(np.mean(current == high) - np.mean(baseline == high))
        r = monitor.check_treatment_shift(current, baseline)
        ok = r.details["metric"] == "proportion_diff" and math.isclose(
            r.value, factor * shares, rel_tol=0, abs_tol=1e-12
        )
        tally(ok, f"treatment coded {low:g} and {high:g}, shares 53% and 47%: "
              f"{r.details['metric']} = {r.value:.4f}, {factor} x the difference of "
              f"proportions ({shares:.4f}), level {r.level.name}")  # fmt: skip
    rng = np.random.default_rng(1)
    at_most = rng.choice(np.arange(float(most)), 1000)
    one_more = rng.choice(np.arange(float(most + 1)), 1000)
    constant = np.zeros(1000)
    continuous = rng.normal(size=1000)
    for label, current, baseline, metric in (
        (f"{most} values in each sample", at_most, rng.choice(np.arange(float(most)), 1000),
         "proportion_diff"),
        (f"one sample constant, the other with {most} values", constant, at_most,
         "proportion_diff"),
        (f"{most} values now, {most + 1} at baseline", at_most, one_more, "ks_statistic"),
        (f"{most + 1} values now, {most} at baseline", one_more, at_most, "ks_statistic"),
        (f"{most} values now, continuous at baseline", at_most, continuous, "ks_statistic"),
    ):  # fmt: skip
        r = monitor.check_treatment_shift(current, baseline)
        want = (np.mean(current) - np.mean(baseline) if metric == "proportion_diff"
                else stats.ks_2samp(current, baseline).statistic)  # fmt: skip
        ok = r.details["metric"] == metric and math.isclose(r.value, abs(want), abs_tol=1e-12)
        tally(ok, f"treatment shift, {label}: {r.details['metric']} = {r.value:.4f}")


def nuisance_baseline_sentences(text: str, tally: Tally) -> None:
    """The sentences on the baselines of check_nuisance_degradation, read from the chapter."""
    found = re.search(
        r"check_nuisance_degradation also accepts baseline \$R\^2\$ values\. When an \$R\^2\$ has "
        r"fallen by more than (\d+)% of the magnitude of its baseline, a result that would be OK "
        r"is raised to a warning\. The rule is skipped for a baseline of zero\.",
        flat(text),
    )
    tally(found is not None, f"the sentences on the baselines, read from the chapter: share "
          f"{found.group(1) + '%' if found else 'NOT FOUND'}")  # fmt: skip
    if found is None:
        return
    share = int(found.group(1)) / 100

    def said(monitor, r2_p, r2_o, base_p, base_o) -> AlertLevel:
        """The level the chapter's sentences give: the level without baselines, raised from
        OK to WARNING when an R2 has fallen by more than the share of its baseline's
        magnitude, a baseline of zero skipped."""
        level = monitor.check_nuisance_degradation(r2_p, r2_o).level
        fallen = any(b is not None and b != 0 and b - c > share * abs(b)
                     for c, b in ((r2_p, base_p), (r2_o, base_o)))  # fmt: skip
        return AlertLevel.WARNING if fallen and level == AlertLevel.OK else level

    values = [round(v, 2) for v in np.arange(-1.0, 1.0001, 0.25)]
    for label, config in (
        ("default thresholds", CausalMonitorConfig()),
        (
            "thresholds -2 and -3, so that only the baselines can warn",
            CausalMonitorConfig(nuisance_r2_warning=-2.0, nuisance_r2_critical=-3.0),
        ),
    ):
        monitor = CausalMonitor(config)
        n = agree = 0
        for r2_p, r2_o, base_p, base_o in itertools.product(
            values, values, [None, *values], [None, *values]
        ):
            got = monitor.check_nuisance_degradation(r2_p, r2_o, base_p, base_o).level
            agree += got == said(monitor, r2_p, r2_o, base_p, base_o)
            n += 1
        tally(agree == n, f"nuisance baselines, {label}, R2 and baselines -1 to 1 in steps of "
              f"0.25 (no fall of exactly {share:.0%}): {agree} of {n} levels as the chapter says")  # fmt: skip
    low = CausalMonitor(CausalMonitorConfig(nuisance_r2_warning=-2.0, nuisance_r2_critical=-3.0))
    # Falls of 1% to 40% of the baseline's magnitude, the share itself left out (there rounding
    # decides): the outcome or the propensity model, a positive and a negative baseline.
    n = agree = 0
    for monitor, baseline, steady in ((CausalMonitor(), 0.95, 0.9), (CausalMonitor(), 0.80, 0.9),
                                      (low, -0.5, 0.9)):  # fmt: skip
        for percent in range(1, 41):
            if percent == round(share * 100):
                continue
            current = baseline - percent / 100 * abs(baseline)
            for args in ((steady, current, None, baseline), (current, steady, baseline, None)):
                got = monitor.check_nuisance_degradation(*args).level
                agree += got == said(monitor, *args)
                n += 1
    tally(agree == n, f"nuisance baselines 0.95, 0.80 and -0.50 (thresholds -2 and -3), each R2 "
          f"falling by 1% to 40% of the baseline's magnitude: {agree} of {n} levels as the "
          f"chapter says")  # fmt: skip
    for label, monitor, args, want in (
        ("outcome 0.70 against 0.95 (26% lower)", CausalMonitor(), (0.6, 0.7, None, 0.95), "WARNING"),
        ("propensity 0.60 against 0.95", CausalMonitor(), (0.6, 0.7, 0.95, None), "WARNING"),
        ("outcome 0.20 against 0.95, critical already", CausalMonitor(), (0.6, 0.2, None, 0.95),
         "CRITICAL"),
        ("lowered thresholds, outcome -0.50 against a baseline of 0", low, (0.6, -0.5, None, 0.0),
         "OK"),
        ("lowered thresholds, outcome -0.70 against -0.50 (40% of its magnitude)", low,
         (0.6, -0.7, None, -0.5), "WARNING"),
    ):  # fmt: skip
        got = monitor.check_nuisance_degradation(*args).level.name
        tally(got == want, f"nuisance baseline, {label}: {got}")


def scheduler_listing(text: str, tally: Tally) -> None:
    """The excerpt sentence and the printed scheduler, against the package."""
    code = one(tex_listings(text), SCHEDULER)
    if code is None:
        tally(False, f"no single listing contains {SCHEDULER!r}")
        return
    tree = ast.parse(code)
    cls = next(n for n in tree.body if isinstance(n, ast.ClassDef))
    printed_methods = {n.name: n for n in cls.body if isinstance(n, ast.FunctionDef)}
    sentence = flat(text)
    where = re.search(r"excerpt of the class (\w+) in ([\w.]+)\.", sentence)
    named_cls, named_module = where.groups() if where else (None, None)
    try:
        package_cls = getattr(importlib.import_module(named_module), named_cls, None)
    except (ImportError, TypeError, ValueError):
        package_cls = None
    tally(package_cls is RetrainScheduler and named_cls == cls.name,
          f"the excerpt sentence names {named_cls} in {named_module}; the listing prints class "
          f"{cls.name}")  # fmt: skip
    for name, node in printed_methods.items():
        method = getattr(RetrainScheduler, name, None)
        same = method is not None and printed_parameters(node) == package_parameters(method)
        tally(same, f"RetrainScheduler.{name}({shown(printed_parameters(node))}) as printed; "
              f"the package: "
              f"{name + '(' + shown(package_parameters(method)) + ')' if method else 'no such method'}")  # fmt: skip
    config = RetrainSchedulerConfig()
    named = sorted(set(re.findall(r"self\.config\.(\w+)", code)))
    tally(all(hasattr(config, f) for f in named),
          f"configuration fields the printed body reads: {named}")  # fmt: skip

    # "Among the parts it leaves out are the imports, the helper methods A and B, the
    # dictionary C, and the argument D of E, which has no default."
    helpers = re.search(r"the helper methods (\w+) and (\w+),", sentence)
    for helper in helpers.groups() if helpers else ():
        ok = (f"self.{helper}(" in code and helper not in printed_methods
              and callable(getattr(RetrainScheduler, helper, None)))  # fmt: skip
        tally(ok, f"left out: the helper {helper}, called by the printed body and defined on "
              f"the package class only")  # fmt: skip
    tally(helpers is not None, "the excerpt sentence names the helper methods")
    dictionary = re.search(r"the dictionary (\w+),", sentence)
    name = dictionary.group(1) if dictionary else "?"
    loads = {
        n.id for n in ast.walk(tree) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load)
    }
    stores = {
        n.id for n in ast.walk(tree) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store)
    }
    source = ast.parse(
        textwrap.dedent(inspect.getsource(RetrainScheduler.evaluate_monitoring_results))
    )
    local = [n.value for n in ast.walk(source) if isinstance(n, ast.Assign)
             and getattr(n.targets[0], "id", "") == name]  # fmt: skip
    mapping = (eval(compile(ast.Expression(local[0]), "<package>", "eval"),
                    {"TriggerType": TriggerType}) if local else {})  # fmt: skip
    tally(name in loads and name not in stores and isinstance(mapping, dict) and bool(mapping),
          f"left out: the dictionary {name}, used by the printed body and defined in the "
          f"package's method ({len(mapping)} entries)")  # fmt: skip
    argument = re.search(r"the argument (\w+) of (\w+), which has no default", sentence)
    arg, of = argument.groups() if argument else ("?", "?")
    target = getattr(retrain_pipeline, of, None)
    field = {f.name: f for f in fields(target)}.get(arg) if target is RetrainTrigger else None
    calls = [n for n in ast.walk(tree) if isinstance(n, ast.Call)
             and getattr(n.func, "id", "") == of]  # fmt: skip
    passed = {k.arg for c in calls for k in c.keywords}
    tally(field is not None and field.default is MISSING and field.default_factory is MISSING
          and bool(calls) and arg not in passed,
          f"left out: the argument {arg} of {of}, a field without a default that the printed "
          f"call does not pass (it passes {sorted(passed)})")  # fmt: skip
    alone = quietly(exec, compile(code, "<listing>", "exec"), {})
    tally(isinstance(alone, Exception),
          f"the listing run alone: {type(alone).__name__}: {alone}")  # fmt: skip

    # The printed body, completed with the parts the sentence names (taken from the package),
    # against the package's method over 2,304 cases.
    class Trigger(RetrainTrigger):
        def __init__(self, **kwargs):
            kwargs.setdefault(arg, datetime.now(UTC).isoformat())
            super().__init__(**kwargs)

    ns = {"RetrainSchedulerConfig": RetrainSchedulerConfig, "RetrainTrigger": Trigger,
          "CausalMonitor": CausalMonitor, "MonitoringResult": MonitoringResult,
          "AlertLevel": AlertLevel, name: mapping}  # fmt: skip
    exec(code, ns)
    body = getattr(ns[cls.name], "evaluate_monitoring_results", None)
    wanted = package_parameters(RetrainScheduler.evaluate_monitoring_results)
    if body is None or package_parameters(body) != wanted:
        tally(False, "the printed class has no method evaluate_monitoring_results with the "
              "package's parameters; the printed body is not compared")  # fmt: skip
        return

    class Completed(RetrainScheduler):
        evaluate_monitoring_results = body

    checks = [*CHAPTER_TYPE, "not_a_check"]
    enabled_sets = [RetrainSchedulerConfig().enabled_triggers, list(TriggerType)]
    n = same = 0
    for check, level, on_warning, on_critical, enabled, days, n_samples in itertools.product(
        checks, list(AlertLevel), (False, True), (True, False), enabled_sets,
        (None, 1 / 24, 2, 31), (None, 50, 100, 1000),
    ):  # fmt: skip
        outcomes = []
        for made in (RetrainScheduler, Completed):
            scheduler = made(RetrainSchedulerConfig(trigger_on_warning=on_warning,
                                                    trigger_on_critical=on_critical,
                                                    enabled_triggers=list(enabled)))  # fmt: skip
            if days is not None:
                scheduler._last_retrain = datetime.now(UTC) - timedelta(days=days)
            result = MonitoringResult(check_name=check, level=level, message="m", value=1.0)
            try:
                trigger = scheduler.evaluate_monitoring_results([result], n_samples=n_samples)
            except Exception as exc:  # noqa: BLE001 - the completed body must run
                tally(False, f"the printed body, completed with the parts the sentence names, "
                      f"fails: {type(exc).__name__}: {exc}")  # fmt: skip
                return
            outcomes.append(None if trigger is None else (trigger.trigger_type, trigger.severity))
        same += outcomes[0] == outcomes[1]
        n += 1
    tally(same == n, f"the printed body, completed with the parts the sentence names, beside "
          f"the package's method (check, level, trigger_on_warning, trigger_on_critical, "
          f"enabled triggers, time since a retrain, n_samples): {same} of {n} cases decide alike")  # fmt: skip


def trigger_sentences(text: str, tally: Tally) -> None:
    """The paragraph after the scheduler listing, with results that CausalMonitor produces."""
    monitor = CausalMonitor()
    rng = np.random.default_rng(0)
    grid = (np.arange(1000) + 0.5) / 1000
    made = {
        ("overlap_violations", "CRITICAL"): monitor.check_overlap_violations(
            np.concatenate([np.full(50, 0.001), rng.uniform(0.2, 0.8, 150)])),
        ("overlap_violations", "WARNING"): monitor.check_overlap_violations(
            np.concatenate([np.full(14, 0.001), rng.uniform(0.2, 0.8, 186)])),
        ("treatment_shift", "CRITICAL"): monitor.check_treatment_shift(
            np.repeat([0.0, 1.0], [300, 700]), np.repeat([0.0, 1.0], [500, 500])),
        ("treatment_shift", "WARNING"): monitor.check_treatment_shift(
            np.repeat([0.0, 1.0], [430, 570]), np.repeat([0.0, 1.0], [500, 500])),
        ("nuisance_degradation", "CRITICAL"): monitor.check_nuisance_degradation(0.70, 0.10),
        ("nuisance_degradation", "WARNING"): monitor.check_nuisance_degradation(0.70, 0.40),
        ("effect_stability", "CRITICAL"): monitor.check_effect_stability(2.0, 1.0),
        ("effect_stability", "WARNING"): monitor.check_effect_stability(1.3, 1.0),
        ("covariate_shift", "CRITICAL"): monitor.check_covariate_shift(grid + 0.5, grid),
        ("covariate_shift", "WARNING"): monitor.check_covariate_shift(grid + 0.07, grid),
    }  # fmt: skip
    wrong = [k for k, r in made.items() if (r.check_name, r.level.name) != k]
    tally(not wrong, f"results made by CausalMonitor's checks, a critical and a warning one for "
          f"each of the five checks: {len(made) - len(wrong)} of {len(made)} have the intended "
          f"check name and level")  # fmt: skip

    def scheduler(config=None, days=None, hours=None) -> RetrainScheduler:
        made_ = RetrainScheduler(config)
        if days is not None or hours is not None:
            made_._last_retrain = datetime.now(UTC) - timedelta(days=days or 0, hours=hours or 0)
        return made_

    def outcome(s: RetrainScheduler, results, **kwargs) -> str | None:
        trigger = s.evaluate_monitoring_results(results, **kwargs)
        return None if trigger is None else trigger.trigger_type.value

    default = RetrainSchedulerConfig()
    tally({t.value for t in default.enabled_triggers} == CHAPTER_DEFAULT_ENABLED
          and default.trigger_on_critical and not default.trigger_on_warning,
          f"default configuration: enabled {[t.value for t in default.enabled_triggers]}, "
          f"trigger_on_critical {default.trigger_on_critical}, trigger_on_warning "
          f"{default.trigger_on_warning}")  # fmt: skip
    base = list(default.enabled_triggers)
    print(
        "  two days after a retrain, 1000 rows; for each check the trigger of its "
        "(critical result, warning result):"
    )
    for label, settings, added in (
        ("default", {}, set()),
        ("trigger_on_warning=True", {"trigger_on_warning": True}, set()),
        ("trigger_on_critical=False", {"trigger_on_critical": False}, set()),
        ("EFFECT_INSTABILITY added", {"enabled_triggers": [*base, TriggerType.EFFECT_INSTABILITY]},
         {"effect_instability"}),
        ("COVARIATE_SHIFT added", {"enabled_triggers": [*base, TriggerType.COVARIATE_SHIFT]},
         {"covariate_shift"}),
        ("all added, trigger_on_warning=True",
         {"enabled_triggers": list(TriggerType), "trigger_on_warning": True},
         {"effect_instability", "covariate_shift"}),
    ):  # fmt: skip
        config = RetrainSchedulerConfig(**settings)
        enabled = CHAPTER_DEFAULT_ENABLED | added
        cells, ok = [], True
        for check, kind in CHAPTER_TYPE.items():
            pair = []
            for level, flag in (("CRITICAL", config.trigger_on_critical),
                                ("WARNING", config.trigger_on_warning)):  # fmt: skip
                want = kind if kind in enabled and flag else None
                got = outcome(scheduler(config, days=2), [made[(check, level)]], n_samples=1000)
                ok &= got == want
                pair.append(got)
            cells.append(f"{check} ({pair[0]}, {pair[1]})")
        tally(ok, f"  {label}: {'; '.join(cells)}")

    paragraph = flat(text)
    cooldown = re.search(r"within the cooldown \((\d+) hours after a retrain\)", paragraph)
    minimum = re.search(r"below the minimum sample \((\d+) rows\)", paragraph)
    every = re.search(r"it is due every (\d+) days", paragraph)
    read = [int(m.group(1)) if m else None for m in (cooldown, minimum, every)]
    tally(read == [default.cooldown_hours, default.min_samples_for_trigger,
                   default.scheduled_interval_days],
          f"read from the chapter: cooldown {read[0]} h, minimum sample {read[1]} rows, schedule "
          f"{read[2]} days; defaults {default.cooldown_hours} h, "
          f"{default.min_samples_for_trigger} rows, {default.scheduled_interval_days} days")  # fmt: skip
    hours, rows, days = (r if r is not None else 0 for r in read)
    conditional = re.search(r"below the minimum sample \(\d+ rows\) when the number of rows is "
                            r"passed as n_samples\. Without n_samples the minimum is not "
                            r"applied\.", paragraph)  # fmt: skip
    print(f"  the chapter says the minimum applies only when n_samples is passed: "
          f"{conditional is not None}")  # fmt: skip
    omitted = "overlap_violation" if conditional else None
    critical = [made[("overlap_violations", "CRITICAL")]]
    warning = [made[("overlap_violations", "WARNING")]]
    small = monitor.check_overlap_violations(np.concatenate([np.full(20, 0.001), np.full(30, 0.5)]))
    effect = [made[("effect_stability", "CRITICAL")]]
    for label, got, want in (
        (f"critical overlap, {hours - 0.01} h after a retrain", outcome(
            scheduler(hours=hours - 0.01), critical, n_samples=1000), None),
        (f"critical overlap, {hours + 0.01} h after a retrain", outcome(
            scheduler(hours=hours + 0.01), critical, n_samples=1000), "overlap_violation"),
        ("critical overlap, n_samples=0", outcome(scheduler(days=2), critical, n_samples=0), None),
        (f"critical overlap, n_samples={rows - 1}", outcome(
            scheduler(days=2), critical, n_samples=rows - 1), None),
        (f"critical overlap, n_samples={rows}", outcome(
            scheduler(days=2), critical, n_samples=rows), "overlap_violation"),
        (f"a critical result from {small.details['n_samples']} rows, n_samples=50",
         outcome(scheduler(days=2), [small], n_samples=50), None),
        ("the same result, n_samples left out", outcome(scheduler(days=2), [small]), omitted),
        ("no results, never retrained, n_samples=50", outcome(scheduler(), [], n_samples=50), None),
        ("no results, never retrained, n_samples left out", outcome(scheduler(), []), "scheduled"),
        (f"a warning, {days - 0.1} days after a retrain", outcome(
            scheduler(days=days - 0.1), warning, n_samples=1000), None),
        (f"a warning, {days + 0.01} days after a retrain", outcome(
            scheduler(days=days + 0.01), warning, n_samples=1000), "scheduled"),
        ("a warning, never retrained", outcome(scheduler(), warning, n_samples=1000), "scheduled"),
        ("critical effect instability (not enabled), never retrained",
         outcome(scheduler(), effect, n_samples=1000), "scheduled"),
    ):  # fmt: skip
        tally(got == want, f"{label}: {got}")

    # "evaluate_and_monitor passes it: the number of propensity scores, or else of current
    # treatment values, or else of current control rows."
    passes = re.search(r"evaluate_and_monitor passes it: the number of propensity scores, or "
                       r"else of current treatment values, or else of current control rows\.",
                       paragraph)  # fmt: skip
    tally(passes is not None, f"the chapter says evaluate_and_monitor passes n_samples: "
          f"{passes is not None}")  # fmt: skip
    extreme = np.concatenate([np.full(20, 0.001), np.full(30, 0.5)])
    for label, scores, want in (
        ("evaluate_and_monitor, 50 propensity scores, critical overlap", extreme, None),
        ("evaluate_and_monitor, 150 propensity scores, critical overlap", np.tile(extreme, 3),
         "overlap_violation"),
    ):  # fmt: skip
        _, trigger = scheduler(days=2).evaluate_and_monitor(propensity_scores=scores)
        got = None if trigger is None else trigger.trigger_type.value
        tally(got == want, f"{label}: {got}")


def retention_table(text: str, tally: Tally) -> None:
    """The retention-study listing run as printed, against tab:ch10_retention."""
    code = one(tex_listings(text), RETENTION)
    if code is None:
        tally(False, f"no single listing contains {RETENTION!r}")
        return
    ns: dict = {"__name__": "__listing__"}
    try:
        exec(compile(code, "<retention listing>", "exec"), ns)
    except Exception:  # noqa: BLE001 - a listing that fails is a finding
        tally(False, f"the retention listing as printed fails:\n{traceback.format_exc()[-600:]}")
        return
    names = [n.targets[0].id for n in ast.walk(ast.parse(code)) if isinstance(n, ast.Assign)
             and isinstance(n.value, ast.Call) and getattr(n.value.func, "id", "") == "fit"]  # fmt: skip
    table = re.search(r"\\label\{tab:ch10_retention\}(.*?)\\end\{tabular\}", text, re.S)
    rows = re.findall(r"^(.+?) & ([0-9.]+) & ([0-9.]+) & ([0-9.]+) & \[([0-9.]+), ([0-9.]+)\] \\\\",
                      table.group(1) if table else "", re.M)  # fmt: skip
    scored = re.search(r"estimates at (\d+) scored dates", text)
    tally(len(rows) == len(names) == 4, f"the listing fits {names}; the table has {len(rows)} rows")
    for (label, _truth, *printed), name in zip(rows, names):
        r = ns[name]
        got = [f"{v:.4f}" for v in (r.ate, r.ate_se, r.ate_ci_lower, r.ate_ci_upper)]
        n_used = r.metadata.get("n_used")
        tally(got == printed and scored is not None and n_used == int(scored.group(1)),
              f"{label} ({name}): table {printed[0]}, {printed[1]}, [{printed[2]}, {printed[3]}]; "
              f"listing {got[0]}, {got[1]}, [{got[2]}, {got[3]}]; scored dates {n_used}")  # fmt: skip


def editions(text: str, mdx: str, tally: Tally) -> None:
    """The listings, the table and the corrected passages of the .tex and the .mdx."""
    tex_codes, mdx_codes = tex_listings(text), mdx_listings(mdx)
    markers = [f"def {name}(" for name in NUMBERS] + [SCHEDULER, "class TriggerType(Enum):",
                                                      RETENTION]  # fmt: skip
    differing = [m for m in markers
                 if one(tex_codes, m) is None or one(tex_codes, m) != one(mdx_codes, m)]  # fmt: skip
    tally(not differing, f"listings read here, identical in the two editions: "
          f"{len(markers) - len(differing)} of {len(markers)}"
          + (f"; differ: {differing}" if differing else ""))  # fmt: skip
    table = re.search(r"\\label\{tab:ch10_retention\}(.*?)\\end\{tabular\}", text, re.S)
    tex_rows = re.findall(r"^(.+?) & (.+?) & (.+?) & (.+?) & (.+?) \\\\$",
                          table.group(1) if table else "", re.M)[1:]  # fmt: skip
    mdx_rows = re.findall(r"^\| (.+?) \| (.+?) \| (.+?) \| (.+?) \| (\[.+?\]) \|$", mdx, re.M)
    tally(bool(tex_rows) and tex_rows == mdx_rows,
          f"retention table rows identical in the two editions: {tex_rows == mdx_rows}")  # fmt: skip
    plain_tex, plain_mdx = flat(text), flat(mdx)
    for start, end in PASSAGES:
        try:
            i, j = plain_tex.index(start), plain_mdx.index(start)
            t = plain_tex[i : plain_tex.index(end, i) + len(end)]
            m = plain_mdx[j : plain_mdx.index(end, j) + len(end)]
        except ValueError:
            t, m = None, "missing"
        tally(t == m, f"passage '{start}...': the same words in the two editions: {t == m}")


def main() -> int:
    text = CHAPTER.read_text(encoding="utf-8")
    mdx = EDITION.read_text(encoding="utf-8")
    tally = Tally()
    count = text.count("load_insurance_data") + mdx.count("load_insurance_data")
    tally(count == 0, f"load_insurance_data in the two editions: {count} times")
    print("Printed monitoring rules against CausalMonitor")
    rules = printed_rules(text, tally)
    rule_definitions(rules, tally)
    if sorted(rules) == sorted(NUMBERS):
        run_printed_rules(rules, text, tally)
    print("What the chapter says the methods do beyond their listings")
    treatment_shift_sentences(text, tally)
    nuisance_baseline_sentences(text, tally)
    print("The scheduler listing and the sentence before it")
    scheduler_listing(text, tally)
    print("The sentences after the scheduler listing")
    trigger_sentences(text, tally)
    print("Trigger types")
    block = one(tex_listings(text), "class TriggerType(Enum):")
    printed_members = dict(re.findall(r'^\s+(\w+) = "(\w+)"', block or "", re.M))
    actual_members = {m.name: m.value for m in TriggerType}
    tally(printed_members == actual_members,
          f"TriggerType: printed members {len(printed_members)}, in the package "
          f"{len(actual_members)}, equal: {printed_members == actual_members}")  # fmt: skip
    print("The retention-study listing against tab:ch10_retention")
    retention_table(text, tally)
    print("The two editions")
    editions(text, mdx, tally)
    print(f"Differences from the chapter: {tally.failures}")
    return tally.failures


if __name__ == "__main__":
    raise SystemExit(1 if main() else 0)
