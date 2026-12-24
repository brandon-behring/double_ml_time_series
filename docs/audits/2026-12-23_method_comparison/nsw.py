"""LaLonde's test: recover an experiment's answer after replacing its control group by a survey.

    python nsw.py --data DIR [--jobs 3]     writes nsw.csv and nsw.json beside this script

The National Supported Work programme offered work experience to a random part of its applicants.
The experiment gives the effect on their 1978 earnings. The comparison replaces the randomized
controls by men from the PSID or the CPS, as LaLonde (1986) and Dehejia and Wahba (1999) did, and
asks each method for the effect on the trained.

The four files are not in the repository. The script reads them from DIR, and downloads them there
first if they are missing, from https://users.nber.org/~rdehejia/nswdata2.html. They are distributed
for attributable non-commercial use, with a request to cite the two papers above and Dehejia and
Wahba (2002, Review of Economics and Statistics 84(1), 151-161).
"""

import argparse
import hashlib
import json
import urllib.request
import warnings
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

from dml_ts.validation.method_comparison import compare_cross_section

HERE = Path(__file__).parent
SOURCE = "https://users.nber.org/~rdehejia/data/"
SHA256 = {
    "nswre74_treated.txt": "e7b742fe0ff07a0f45e129b4ff108bb9611cd83d53604732c48a8a0a3e20eda3",
    "nswre74_control.txt": "a1364cea459d953dc691a667d99194b4ad335d6d550354fe23a5d2dc58d729b5",
    "psid_controls.txt": "73ffcdd8feb7f965f8e1de9bfdb80a095542c7a95ce7f56b2e2b2a9716e858cc",
    "cps_controls.txt": "dce640066f8bcdf447864b158b2cb0390bd3f8d6cbe3a27576a06926477d51f8",
}
COLUMNS = "treated age education black hispanic married nodegree re74 re75 re78".split()
GROUPS = {
    "experiment": "nswre74_control.txt",
    "PSID": "psid_controls.txt",
    "CPS": "cps_controls.txt",
}
SPLITS = 11


def load(folder: Path, name: str) -> pd.DataFrame:
    path = folder / name
    if not path.exists():
        folder.mkdir(parents=True, exist_ok=True)
        with urllib.request.urlopen(SOURCE + name, timeout=60) as response:
            path.write_bytes(response.read())
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    if digest != SHA256[name]:
        raise SystemExit(f"{path} has SHA-256 {digest}, expected {SHA256[name]}")
    return pd.read_csv(path, sep=r"\s+", names=COLUMNS)


def one_split(folder: Path, group: str, seed: int) -> tuple[pd.DataFrame, Counter[str]]:
    """Every method on the trained men and one comparison group, for one seed of the folds.

    Returns the table and the first words of every warning, with their number.
    """
    data = pd.concat([load(folder, "nswre74_treated.txt"), load(folder, GROUPS[group])])
    controls = data[COLUMNS[1:9]].assign(no74=data["re74"] == 0, no75=data["re75"] == 0)
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        result = compare_cross_section(
            data["re78"].to_numpy(),
            data["treated"].to_numpy(),
            controls.to_numpy(dtype=float),
            target="att",
            random_state=seed,
        )
    said = Counter(
        f"{w.category.__name__}: {str(w.message).lstrip('0123456789 ')[:60]}" for w in caught
    )
    return result.table.assign(group=group, split=seed), said


def over_splits(table: pd.DataFrame) -> pd.Series:
    """Median estimate, and a standard error that adds the spread between splits.

    The rule of Chernozhukov et al. (2018, equation 3.14). A method without folds gives the same
    numbers for every split, and keeps its own standard error.
    """
    estimate = table["estimate"].median()
    variance = table["se"] ** 2 + (table["estimate"] - estimate) ** 2
    return pd.Series(
        {
            "estimate": estimate,
            "se": np.sqrt(variance.median()) if table["se"].notna().all() else np.nan,
            "lowest_split": table["estimate"].min(),
            "highest_split": table["estimate"].max(),
            "failed": int((table["note"] != "").sum()),
        }
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--data", type=Path, required=True, help="folder of the four files")
    parser.add_argument("--jobs", type=int, default=3)
    parser.add_argument("--groups", nargs="+", choices=list(GROUPS), default=list(GROUPS))
    parser.add_argument("--splits", type=int, default=SPLITS)
    parser.add_argument("--out", type=Path, default=HERE)
    args = parser.parse_args()
    sizes = {name: len(load(args.data, name)) for name in SHA256}

    with ProcessPoolExecutor(args.jobs) as pool:
        jobs = [
            pool.submit(one_split, args.data, group, seed)
            for group in args.groups
            for seed in range(args.splits)
        ]
        results = [job.result() for job in jobs]
    tables = pd.concat(table for table, _ in results)
    warned = sum((said for _, said in results), Counter())
    keys = ["group", "method", "estimand"]
    summary = tables.groupby(keys, sort=False)[["estimate", "se", "note"]].apply(over_splits)
    summary.round(2).to_csv(args.out / "nsw.csv")
    record = {
        "source": SOURCE,
        "sha256": SHA256,
        "rows": sizes,
        "splits": args.splits,
        "warnings": warned,
    }
    (args.out / "nsw.json").write_text(json.dumps(record, indent=1) + "\n")
    print(summary.round(0).to_string())


if __name__ == "__main__":
    main()
