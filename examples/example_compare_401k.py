"""401(k) eligibility and net financial assets: every method on the same 9,915 households.

The question of Chernozhukov et al. (2018), section 6.2: by how much does eligibility for an
employer's 401(k) plan raise a household's net financial assets? Eligible households earn more,
and would save more without a plan. The argument for a causal reading is that eligibility is
decided by the employer, and is as good as random among households with the same income, age,
family and other savings plans. No table can test that. What the table shows is how much the
answer depends on the functional form, with the controls held fixed.

The paper reports $9,247 with a forest and $8,187 with a lasso for the partially linear model
(Table 2, Panel B, five folds, medians over 100 partitions). The rows here use one partition.

Usage:
    venv/bin/python examples/example_compare_401k.py
"""

from pathlib import Path

import pandas as pd

from dml_ts.validation.method_comparison import compare_cross_section

DATA = Path(__file__).resolve().parents[1] / "test" / "fixtures" / "401k_data.csv"
# The nine controls of the paper. The file also holds two measures of wealth, nifa and tw. They
# are consequences of saving, and controlling for them would remove part of the effect.
CONTROLS = "age inc educ fsize marr twoearn db pira hown".split()


def main() -> None:
    data = pd.read_csv(DATA)
    assets = data["net_tfa"] / 1000
    for target, who in (("ate", "all households"), ("att", "the eligible households")):
        print(f"\n=== Effect in thousands of dollars; averages are over {who} ===")
        print(compare_cross_section(assets, data["e401"], data[CONTROLS], target=target))


if __name__ == "__main__":
    main()
