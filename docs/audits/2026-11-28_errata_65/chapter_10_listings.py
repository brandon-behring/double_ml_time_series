"""Item 5 of issue #65 on today's main: do Chapter 10's listings match the package?

The monitoring listings of Chapter 10 are excerpts of function definitions, not programs.
This script compares each printed signature with the package's and runs the one listing
that is a program (the two simulated retention studies).

Run:
    venv/bin/python docs/audits/2026-11-28_errata_65/chapter_10_listings.py
"""

import inspect
import re
import subprocess
import sys
from pathlib import Path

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
    """Which critical results trigger a retrain under the default set of triggers.

    The scheduled retrain is switched off and the cooldown set to zero, so that only the
    mapping from a monitoring result to a trigger is seen.
    """
    expected = {"overlap_violations": True, "treatment_shift": True, "nuisance_degradation": True,
                "effect_stability": False, "covariate_shift": False}  # fmt: skip
    wrong = 0
    for check, should in expected.items():
        for level in (AlertLevel.CRITICAL, AlertLevel.WARNING):
            config = retrain_pipeline.RetrainSchedulerConfig(scheduled_interval_days=0,
                                                             cooldown_hours=0)  # fmt: skip
            scheduler = retrain_pipeline.RetrainScheduler(config)
            result = MonitoringResult(check_name=check, level=level, value=1.0, message="m")
            trigger = scheduler.evaluate_monitoring_results([result], n_samples=1000)
            fired = trigger is not None
            want = should and level == AlertLevel.CRITICAL
            wrong += fired != want
            print(f"  default triggers: {check:21s} {level.name:8s} -> "
                  f"{'trigger ' + trigger.trigger_type.value if fired else 'no trigger'}"
                  f"{'' if fired == want else '   (NOT what the chapter says)'}")  # fmt: skip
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
