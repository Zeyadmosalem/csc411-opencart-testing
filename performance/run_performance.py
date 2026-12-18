"""Run the OpenCart JMeter plan headless at 1, 10 and 30 users, 3 runs each.

Parameters follow docs/planning/test-plan.md section 3.1 (six page loads,
1 s think time, 30 s ramp-up, 5 min steady period). Statistics are computed
over the steady period only: samples that start before ramp-up has finished
are left out (they stay in the raw .jtl files).
"""
import argparse
import csv
import math
import os
import shutil
import statistics
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from urllib.parse import urlparse

from jmeter_plan import LABELS, PAGES, write_plan

HERE = Path(__file__).resolve().parent


def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument("--base-url", default=os.environ.get("OC_BASE_URL", "http://localhost:8080"))
    parser.add_argument("--jmeter", default=os.environ.get("JMETER_BIN", "jmeter"))
    parser.add_argument("--users", default="1,10,30")
    parser.add_argument("--runs", type=int, default=3)
    parser.add_argument("--ramp", type=int, default=30, help="ramp-up seconds")
    parser.add_argument("--steady", type=int, default=300, help="steady period seconds")
    parser.add_argument("--think", type=int, default=1000, help="think time ms")
    parser.add_argument("--language", default=os.environ.get("OC_LANGUAGE", "en-gb"))
    parser.add_argument("--product-id", default=os.environ.get("OC_PRODUCT_ID", "40"))
    parser.add_argument("--product-name", default=os.environ.get("OC_PRODUCT_NAME", "iPhone"))
    parser.add_argument("--search-term", default=os.environ.get("OC_SEARCH_TERM", "iphone"))
    parser.add_argument("--category-path", default="20")
    parser.add_argument("--category-name", default="Desktops")
    parser.add_argument("--cart-add-route", default="checkout/cart.add")
    parser.add_argument("--reset-command", default=os.environ.get("OC_RESET_COMMAND", ""),
                        help="shell command that restores the seeded database; run before every run")
    parser.add_argument("--out", default=str(HERE / "results"))
    parser.add_argument("--plan-only", action="store_true")
    return parser.parse_args()


def percentile(values, share):
    ordered = sorted(values)
    index = max(0, min(len(ordered) - 1, math.ceil(share / 100 * len(ordered)) - 1))
    return ordered[index]


def read_samples(path, ramp_s):
    """Return {label: [(start_ms, elapsed_ms, ok)]} for the steady period."""
    rows = []
    with open(path, newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            if row.get("label") in LABELS:
                rows.append((row["label"], int(row["timeStamp"]), int(row["elapsed"]),
                             row["success"].strip().lower() == "true"))
    if not rows:
        return {label: [] for label in LABELS}, 0.0
    t0 = min(item[1] for item in rows)
    steady_start = t0 + ramp_s * 1000
    samples = {label: [] for label in LABELS}
    for label, start, elapsed, ok in rows:
        if start >= steady_start:
            samples[label].append((start, elapsed, ok))
    return samples, steady_start


def describe(rows, steady_start):
    elapsed = [item[1] for item in rows]
    end = max(item[0] + item[1] for item in rows)
    seconds = max((end - steady_start) / 1000.0, 0.001)
    failures = sum(1 for item in rows if not item[2])
    return {
        "samples": len(rows),
        "avg_ms": statistics.fmean(elapsed),
        "median_ms": statistics.median(elapsed),
        "p90_ms": percentile(elapsed, 90),
        "p95_ms": percentile(elapsed, 95),
        "max_ms": max(elapsed),
        "error_pct": 100.0 * failures / len(rows),
        "throughput_rps": len(rows) / seconds,
    }


def run_jmeter(args, plan, users, run_number, target, out_dir):
    result = out_dir / f"raw_users{users}_run{run_number}.jtl"
    if result.exists():
        result.unlink()
    port = target.port or (443 if target.scheme == "https" else 80)
    command = [
        args.jmeter, "-n", "-t", str(plan), "-l", str(result),
        f"-Jhost={target.hostname}", f"-Jport={port}", f"-Jprotocol={target.scheme}",
        f"-Jusers={users}", f"-Jramp={args.ramp}", f"-Jduration={args.ramp + args.steady}",
        f"-Jthink={args.think}", f"-Jlanguage={args.language}",
        f"-Jproduct_id={args.product_id}", f"-Jproduct_name={args.product_name}",
        f"-Jsearch_term={args.search_term}", f"-Jcategory_path={args.category_path}",
        f"-Jcategory_name={args.category_name}", f"-Jcart_add_route={args.cart_add_route}",
        "-Jjmeter.save.saveservice.output_format=csv",
        "-Jjmeter.save.saveservice.print_field_names=true",
    ]
    completed = subprocess.run(command, capture_output=True, text=True)
    (out_dir / f"jmeter_users{users}_run{run_number}.log").write_text(
        completed.stdout + completed.stderr, encoding="utf-8")
    if completed.returncode != 0 or not result.exists():
        sys.stderr.write(completed.stdout + completed.stderr)
        raise SystemExit(f"JMeter failed for users={users} run={run_number}")
    return result


def write_csv(path, rows):
    fields = list(rows[0].keys())
    with open(path, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        for row in rows:
            writer.writerow({key: round(value, 2) if isinstance(value, float) else value
                             for key, value in row.items()})


def analyse(path, users, run_number, ramp_s):
    samples, steady_start = read_samples(path, ramp_s)
    entries = []
    for page in PAGES + ["ALL"]:
        if page == "ALL":
            rows = [item for label in LABELS for item in samples[label]]
        else:
            rows = samples[page]
        if not rows:
            raise SystemExit(f"no steady-period samples for '{page}' (users={users}, run={run_number})")
        entry = describe(rows, steady_start)
        entry.update({"users": users, "run": run_number, "page": page})
        entries.append(entry)
    return entries


FIELDS = ("users", "run", "page", "samples", "avg_ms", "median_ms", "p90_ms", "p95_ms",
          "max_ms", "error_pct", "throughput_rps")


def main():
    args = parse_args()
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    plan = write_plan(HERE / "opencart_performance.jmx")
    if args.plan_only:
        print(plan)
        return
    if shutil.which(args.jmeter) is None and not Path(args.jmeter).exists():
        raise SystemExit(f"JMeter not found: {args.jmeter}. Use --jmeter or set JMETER_BIN.")
    target = urlparse(args.base_url)
    levels = [int(value) for value in args.users.split(",") if value.strip()]
    per_run = []
    started = datetime.now()
    for users in levels:
        for run_number in range(1, args.runs + 1):
            if args.reset_command:
                subprocess.run(args.reset_command, shell=True, check=True,
                               capture_output=True, text=True)
            print(f"{datetime.now():%H:%M:%S} users={users} run={run_number}/{args.runs}", flush=True)
            result = run_jmeter(args, plan, users, run_number, target, out_dir)
            per_run.extend(analyse(result, users, run_number, args.ramp))
            # write after every run so a crash keeps the finished runs
            write_csv(out_dir / "summary_per_run.csv",
                      [{key: entry[key] for key in FIELDS} for entry in per_run])
    (out_dir / "run_info.txt").write_text(
        f"started {started:%Y-%m-%d %H:%M:%S}\nfinished {datetime.now():%Y-%m-%d %H:%M:%S}\n"
        f"target {args.base_url}\nusers {args.users}; runs {args.runs}; ramp {args.ramp}s; "
        f"steady {args.steady}s; think {args.think}ms\nreset command: {args.reset_command or 'none'}\n",
        encoding="utf-8")
    print(f"results written to {out_dir}")


if __name__ == "__main__":
    main()
