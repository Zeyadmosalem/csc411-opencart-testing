import csv
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
RAMP_MS = 30000
PAGES = ["Home", "Category", "Product", "Search", "Cart", "Checkout"]
LEVELS = [1, 10, 30]
RUNS = [1, 2, 3]


def percentile(values, share):
    ordered = sorted(values)
    index = max(0, min(len(ordered) - 1, math.ceil(share / 100 * len(ordered)) - 1))
    return ordered[index]


def read_reference(path):
    reference = {}
    with open(path, newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            reference[(int(row["users"]), int(row["run"]), row["page"])] = row
    return reference


def steady_samples(path):
    with open(path, newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    start = min(int(row["timeStamp"]) for row in rows)
    return [row for row in rows if int(row["timeStamp"]) >= start + RAMP_MS]


def main(folder):
    folder = Path(folder)
    reference = read_reference(folder / "summary_per_run.csv")
    checked = 0
    problems = []
    for users in LEVELS:
        for run in RUNS:
            samples = steady_samples(folder / f"raw_users{users}_run{run}.jtl")
            expected_all = reference[(users, run, "ALL")]
            errors = sum(1 for row in samples if row["success"].strip().lower() != "true")
            if len(samples) != int(float(expected_all["samples"])):
                problems.append((users, run, "ALL", "samples", len(samples), expected_all["samples"]))
            if 100.0 * errors / len(samples) != float(expected_all["error_pct"]):
                problems.append((users, run, "ALL", "error_pct", errors, expected_all["error_pct"]))
            checked += 2
            for page in PAGES:
                elapsed = [int(row["elapsed"]) for row in samples if row["label"] == page]
                expected = reference[(users, run, page)]
                if len(elapsed) != int(float(expected["samples"])):
                    problems.append((users, run, page, "samples", len(elapsed), expected["samples"]))
                if percentile(elapsed, 95) != int(float(expected["p95_ms"])):
                    problems.append((users, run, page, "p95_ms", percentile(elapsed, 95), expected["p95_ms"]))
                checked += 2
    print(f"checked {checked} values against summary_per_run.csv")
    for problem in problems:
        print("MISMATCH", *problem)
    print("OK: every value matches the raw .jtl files" if not problems else f"{len(problems)} mismatch(es)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else HERE / "results"))
