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

from jmeter_plan import LABELS, write_plan

HERE = Path(__file__).resolve().parent


def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument("--base-url", default=os.environ.get("OC_BASE_URL", "http://localhost:8080"))
    parser.add_argument("--jmeter", default=os.environ.get("JMETER_BIN", "jmeter"))
    parser.add_argument("--users", default="1,10,30")
    parser.add_argument("--runs", type=int, default=3)
    parser.add_argument("--loops", type=int, default=20)
    parser.add_argument("--think", type=int, default=300)
    parser.add_argument("--language", default=os.environ.get("OC_LANGUAGE", "en-gb"))
    parser.add_argument("--product-id", default=os.environ.get("OC_PRODUCT_ID", "40"))
    parser.add_argument("--product-name", default=os.environ.get("OC_PRODUCT_NAME", "iPhone"))
    parser.add_argument("--search-term", default=os.environ.get("OC_SEARCH_TERM", "iphone"))
    parser.add_argument("--cart-add-route", default="checkout/cart.add")
    parser.add_argument("--out", default=str(HERE / "results"))
    parser.add_argument("--plan-only", action="store_true")
    return parser.parse_args()


def percentile(values, share):
    ordered = sorted(values)
    index = max(0, min(len(ordered) - 1, math.ceil(share / 100 * len(ordered)) - 1))
    return ordered[index]


def read_samples(path):
    samples = {label: [] for label in LABELS}
    with open(path, newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            label = row.get("label")
            if label in samples:
                samples[label].append(
                    (
                        int(row["timeStamp"]),
                        int(row["elapsed"]),
                        row["success"].strip().lower() == "true",
                    )
                )
    return samples


def describe(rows):
    elapsed = [item[1] for item in rows]
    start = min(item[0] for item in rows)
    end = max(item[0] + item[1] for item in rows)
    seconds = max((end - start) / 1000.0, 0.001)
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
        args.jmeter,
        "-n",
        "-t", str(plan),
        "-l", str(result),
        f"-Jhost={target.hostname}",
        f"-Jport={port}",
        f"-Jprotocol={target.scheme}",
        f"-Jusers={users}",
        f"-Jramp={users}",
        f"-Jloops={args.loops}",
        f"-Jthink={args.think}",
        f"-Jlanguage={args.language}",
        f"-Jproduct_id={args.product_id}",
        f"-Jproduct_name={args.product_name}",
        f"-Jsearch_term={args.search_term}",
        f"-Jcart_add_route={args.cart_add_route}",
        "-Jjmeter.save.saveservice.output_format=csv",
        "-Jjmeter.save.saveservice.print_field_names=true",
    ]
    completed = subprocess.run(command, capture_output=True, text=True)
    if completed.returncode != 0 or not result.exists():
        sys.stderr.write(completed.stdout + completed.stderr)
        raise SystemExit(f"JMeter failed for users={users} run={run_number}")
    return result


def aggregate(per_run):
    grouped = {}
    for entry in per_run:
        grouped.setdefault((entry["users"], entry["page"]), []).append(entry)
    rows = []
    for (users, page), items in grouped.items():
        averages = [item["avg_ms"] for item in items]
        rows.append(
            {
                "users": users,
                "page": page,
                "runs": len(items),
                "samples": sum(item["samples"] for item in items),
                "avg_ms": statistics.fmean(averages),
                "avg_stdev_ms": statistics.pstdev(averages),
                "median_ms": statistics.fmean(item["median_ms"] for item in items),
                "p90_ms": statistics.fmean(item["p90_ms"] for item in items),
                "p95_ms": statistics.fmean(item["p95_ms"] for item in items),
                "max_ms": max(item["max_ms"] for item in items),
                "error_pct": statistics.fmean(item["error_pct"] for item in items),
                "throughput_rps": statistics.fmean(item["throughput_rps"] for item in items),
            }
        )
    order = {label: index for index, label in enumerate(LABELS)}
    rows.sort(key=lambda row: (row["users"], order[row["page"]]))
    return rows


def write_csv(path, rows):
    fields = list(rows[0].keys())
    with open(path, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        for row in rows:
            writer.writerow({key: round(value, 2) if isinstance(value, float) else value for key, value in row.items()})


def write_markdown(path, rows, args):
    lines = [
        "# OpenCart performance results",
        "",
        f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M')}",
        f"Target: {args.base_url}",
        f"Runs per level: {args.runs}; loops per user: {args.loops}; think time: {args.think} ms",
        "",
        "| Users | Page | Runs | Samples | Avg (ms) | Std dev avg (ms) | Median (ms) | P90 (ms) | P95 (ms) | Max (ms) | Error % | Throughput (req/s) |",
        "|---|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for row in rows:
        lines.append(
            f"| {row['users']} | {row['page']} | {row['runs']} | {row['samples']} "
            f"| {row['avg_ms']:.1f} | {row['avg_stdev_ms']:.1f} | {row['median_ms']:.1f} "
            f"| {row['p90_ms']:.1f} | {row['p95_ms']:.1f} | {row['max_ms']} "
            f"| {row['error_pct']:.2f} | {row['throughput_rps']:.2f} |"
        )
    Path(path).write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    args = parse_args()
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    plan = write_plan(HERE / "opencart_performance.jmx")
    if args.plan_only:
        print(plan)
        return
    if shutil.which(args.jmeter) is None:
        raise SystemExit(f"JMeter not found: {args.jmeter}. Use --jmeter or set JMETER_BIN.")
    target = urlparse(args.base_url)
    levels = [int(value) for value in args.users.split(",") if value.strip()]
    per_run = []
    for users in levels:
        for run_number in range(1, args.runs + 1):
            print(f"users={users} run={run_number}/{args.runs}", flush=True)
            result = run_jmeter(args, plan, users, run_number, target, out_dir)
            for page, rows in read_samples(result).items():
                if not rows:
                    raise SystemExit(f"no samples recorded for '{page}' (users={users}, run={run_number})")
                entry = describe(rows)
                entry.update({"users": users, "run": run_number, "page": page})
                per_run.append(entry)
    ordered = [
        {key: entry[key] for key in ("users", "run", "page", "samples", "avg_ms", "median_ms", "p90_ms", "p95_ms", "max_ms", "error_pct", "throughput_rps")}
        for entry in per_run
    ]
    write_csv(out_dir / "summary_per_run.csv", ordered)
    summary = aggregate(per_run)
    write_csv(out_dir / "summary.csv", summary)
    write_markdown(out_dir / "summary.md", summary, args)
    print(f"results written to {out_dir}")


if __name__ == "__main__":
    main()
