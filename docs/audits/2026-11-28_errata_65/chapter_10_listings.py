"""Item 5 of issue #65: what Chapter 10 prints and says, against the package.

The monitoring listings of Chapter 10 are short forms of rules, not programs. This script
compares the parameters and the default thresholds of each printed definition with the
package's, checks the chapter's sentences on triggers and on what two methods do beyond their
listings by calling the package, and runs the one listing that is a program (the two
simulated retention studies). It does not compare the bodies of the printed rules line by line.

Run:
    venv/bin/python docs/audits/2026-11-28_errata_65/chapter_10_listings.py
"""

import inspect
import re
import subprocess
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path

import numpy as np

from dml_ts.production import causal_monitor, retrain_pipeline
from dml_ts.production.causal_monitor import AlertLevel, MonitoringResult

CHAPTER = Path("chapters/chapter_10.tex")
# Printed function -> (parameters the package's method also takes,
#                      printed threshold -> the configuration field that holds it)
PRINTED = {
    "check_overlap_violations": (["propensity_scores"],
                                 {"clip_min": "propensity_clip_min", "clip_max": "propensity_clip_max"}),
    "check_treatment_shift": (["treatment_current", "treatment_baseline"], {}),
    "check_nuisance_degradation": (["r2_propensity", "r2_outcome"],
                                   {"warning_threshold": "nuisance_r2_warning",
                                    "critical_threshold": "nuisance_r2_critical"}),
    "check_effect_stability": (["current_effect", "baseline_effect", "current_se", "baseline_se"],
                               {"z_warning": "effect_z_warning", "z_critical": "effect_z_critical"}),
}  # fmt: skip


def default_triggers() -> int:
    """The chapter's sentences on triggers, against a scheduler with the default configuration.

    The mapping from a result to a trigger is read two days after a retrain: outside the
    cooldown of 24 hours and inside the schedule of 30 days, so that nothing else decides.
    The conditions around the mapping are then checked one by one.
    """
    mapped = {"overlap_violations": "overlap_violation", "treatment_shift": "treatment_shift",
              "nuisance_degradation": "nuisance_degradation", "effect_stability": None,
              "covariate_shift": None}  # fmt: skip
    wrong = 0

    def scheduler(days_since_retrain: float | None) -> retrain_pipeline.RetrainScheduler:
        made = retrain_pipeline.RetrainScheduler()
        if days_since_retrain is not None:
            made._last_retrain = datetime.now(UTC) - timedelta(days=days_since_retrain)
        return made

    def outcome(made, check: str, level: AlertLevel, n_samples: int = 1000) -> str | None:
        result = MonitoringResult(check_name=check, level=level, value=1.0, message="m")
        trigger = made.evaluate_monitoring_results([result], n_samples=n_samples)
        return None if trigger is None else trigger.trigger_type.value

    for check, expected in mapped.items():
        for level in (AlertLevel.CRITICAL, AlertLevel.WARNING):
            got = outcome(scheduler(2), check, level)
            want = expected if level == AlertLevel.CRITICAL else None
            wrong += got != want
            print(f"  two days after a retrain: {check:21s} {level.name:8s} -> {got}"
                  f"{'' if got == want else '   (NOT what the chapter says)'}")  # fmt: skip
    conditions = [
        ("critical overlap, a retrain one hour ago (cooldown)",
         outcome(scheduler(1 / 24), "overlap_violations", AlertLevel.CRITICAL), None),
        ("critical overlap, 50 rows (minimum sample 100)",
         outcome(scheduler(2), "overlap_violations", AlertLevel.CRITICAL, n_samples=50), None),
        ("a warning, 31 days after a retrain (schedule of 30 days)",
         outcome(scheduler(31), "overlap_violations", AlertLevel.WARNING), "scheduled"),
        ("a warning, no retrain recorded yet",
         outcome(scheduler(None), "overlap_violations", AlertLevel.WARNING), "scheduled"),
        ("critical effect instability, no retrain recorded yet",
         outcome(scheduler(None), "effect_stability", AlertLevel.CRITICAL), "scheduled"),
    ]  # fmt: skip
    for label, got, want in conditions:
        wrong += got != want
        print(f"  {label}: {got}{'' if got == want else '   (NOT what the chapter says)'}")
    defaults = retrain_pipeline.RetrainSchedulerConfig()
    print(f"  defaults: cooldown {defaults.cooldown_hours} h, minimum sample "
          f"{defaults.min_samples_for_trigger}, schedule {defaults.scheduled_interval_days} days")  # fmt: skip
    wrong += (defaults.cooldown_hours, defaults.min_samples_for_trigger,
              defaults.scheduled_interval_days) != (24, 100, 30)  # fmt: skip
    return wrong


def monitor_rules_beyond_the_listings() -> int:
    """The two things the chapter says the methods do beyond their printed listings."""
    monitor = causal_monitor.CausalMonitor()
    rng = np.random.default_rng(0)
    binary, continuous = rng.binomial(1, 0.4, 500).astype(float), rng.normal(size=500)
    mixed = monitor.check_treatment_shift(binary, continuous)
    both = monitor.check_treatment_shift(binary, rng.binomial(1, 0.4, 500).astype(float))
    fallen = monitor.check_nuisance_degradation(0.60, 0.70, r2_outcome_baseline=0.95)
    steady = monitor.check_nuisance_degradation(0.60, 0.70, r2_outcome_baseline=0.80)
    lines = [
        ("treatment shift, one sample binary and one continuous: metric",
         mixed.details.get("metric"), "ks_statistic"),
        ("treatment shift, both samples binary: metric", both.details.get("metric"),
         "proportion_diff"),
        ("nuisance R2 0.70 against a baseline of 0.95 (26% lower)", fallen.level.name, "WARNING"),
        ("nuisance R2 0.70 against a baseline of 0.80 (12.5% lower)", steady.level.name, "OK"),
    ]  # fmt: skip
    wrong = 0
    for label, got, want in lines:
        wrong += got != want
        print(f"  {label}: {got}{'' if got == want else '   (NOT what the chapter says)'}")
    return wrong


def main() -> int:
    text = CHAPTER.read_text(encoding="utf-8")
    print(f"load_insurance_data in the chapter: {text.count('load_insurance_data')} times")
    failures = 0
    config = causal_monitor.CausalMonitorConfig()
    for name, (printed, thresholds) in PRINTED.items():
        method = getattr(causal_monitor.CausalMonitor, name)
        actual = [p for p in inspect.signature(method).parameters if p != "self"]
        missing = [p for p in printed if p not in actual]
        block = re.search(rf"def {name}\((.*?)\) -> MonitoringResult", text, re.S)
        assert block is not None, name
        defaults = dict(re.findall(r"(\w+): float = ([0-9.]+)", block.group(1)))
        differing = [f"{k}={defaults.get(k)} but {field}={getattr(config, field)}"
                     for k, field in thresholds.items()
                     if k not in defaults or float(defaults[k]) != getattr(config, field)]  # fmt: skip
        failures += bool(missing) + bool(differing)
        print(f"CausalMonitor.{name}: data parameters "
              f"{'all exist' if not missing else 'MISSING ' + str(missing)}; printed thresholds "
              f"{'equal the configuration defaults' if not differing else 'DIFFER: ' + str(differing)}")  # fmt: skip
    scheduler = inspect.signature(retrain_pipeline.RetrainScheduler.evaluate_monitoring_results)
    wanted = ["results", "n_samples"]
    missing = [p for p in wanted if p not in scheduler.parameters]
    failures += bool(missing)
    print(f"RetrainScheduler.evaluate_monitoring_results: printed parameters "
          f"{'all exist' if not missing else 'MISSING ' + str(missing)}")  # fmt: skip
    failures += default_triggers()
    failures += monitor_rules_beyond_the_listings()
    block = re.search(r"class TriggerType\(Enum\):\n(.*?)\\end\{minted\}", text, re.S)
    assert block is not None
    printed_members = dict(re.findall(r'^\s+(\w+) = "(\w+)"', block.group(1), re.M))
    actual_members = {m.name: m.value for m in retrain_pipeline.TriggerType}
    same = printed_members == actual_members
    failures += not same
    print(f"TriggerType: printed members {'equal' if same else 'DIFFER from'} the package's "
          f"({len(printed_members)} printed, {len(actual_members)} in the package)")  # fmt: skip
    run = subprocess.run(
        [sys.executable, "-B", str(Path(__file__).with_name("run_listing.py")), str(CHAPTER),
         "from dml_ts.production import InsuranceDMLPipeline, PipelineConfig"],
        capture_output=True, text=True, check=False,
    )  # fmt: skip
    failures += run.returncode != 0
    print(f"The retention-study listing as printed: exit {run.returncode}"
          + (f"\n{run.stderr[-600:]}" if run.returncode else ""))  # fmt: skip
    return failures


if __name__ == "__main__":
    raise SystemExit(main())
