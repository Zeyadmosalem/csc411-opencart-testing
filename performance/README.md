# Performance tests (P15)

Apache JMeter 5.6.3, six page loads, 1 / 10 / 30 concurrent users, 3 runs per level.
Parameters and pass criteria come from `docs/planning/test-plan.md` section 3.1
(v1.3, fixed before any run): think time 1 s, ramp-up 30 s, steady period 5 min.

| Label | Request | Measured as page |
|---|---|---|
| Home | GET common/home | yes |
| Category | GET product/category (path 20, Desktops) | yes |
| Product | GET product/product (id 40, iPhone) | yes |
| Search | GET product/search (iphone) | yes |
| Add to cart (set-up) | POST checkout/cart.add, once per user | no (counts in error rate and throughput) |
| Cart | GET checkout/cart (after add to cart) | yes |
| Checkout | GET checkout/checkout (page load only, no order placed) | yes |

Each user loops over home, category, product, search, cart, checkout; the set-up request
adds the product to the cart on the first loop only, so the cart does not grow past the
stock limit. Only the HTML of each page is requested (no images, CSS or JS), so the
figures are server response times, not browser render times.

## Requirements

- Apache JMeter 5.6.3 (or newer) and Java 17 or newer
- Python 3.10 or newer (standard library; matplotlib for the chart)
- OpenCart running and seeded (`docker compose up -d --wait`)

## Run

    python performance/run_performance.py --jmeter /path/to/apache-jmeter/bin/jmeter \
        --base-url http://localhost:8080 --reset-command "bash scripts/reset-db.sh"
    python performance/evaluate_results.py

On Windows pass `--jmeter C:\path\to\apache-jmeter\bin\jmeter.bat`
(`--reset-command "powershell -NoProfile -File scripts/reset-db.ps1"`). `JMETER_BIN` can be set instead.

Options: `--base-url`, `--users 1,10,30`, `--runs 3`, `--ramp 30`, `--steady 300`, `--think 1000`,
`--reset-command`, `--product-id`, `--product-name`, `--search-term`, `--category-path`,
`--category-name`, `--out`, `--plan-only`. A full run takes about 9 x 6 minutes.

`--plan-only` regenerates `opencart_performance.jmx` without running JMeter.

## Output (performance/results)

- `raw_users<N>_run<M>.jtl`: raw JMeter output (all samples, including ramp-up)
- `summary_per_run.csv`: one row per users level, run and page (p95, avg, median, p90, max, error %, throughput), plus an `ALL` row per run
  (error rate and throughput over all requests); steady period only, samples started during ramp-up are excluded
- `summary_per_level.csv`, `evaluation.md`, `p95_chart.png`: pass/fail against section 3.1 (`evaluate_results.py`)
- `interpretation.md`: written assessment of the results
- `verify_results.py` (in `performance/`, not in `results/`): recomputes the request count, p95 and error rate of every page and run from the raw `.jtl` files and compares them with `summary_per_run.csv`; run `python performance/verify_results.py` (prints `OK` when all values match)
- `run_info.txt`, `jmeter_users<N>_run<M>.log`: run metadata and JMeter console output
