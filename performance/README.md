# Performance tests (P15)

Apache JMeter, 4 pages, 1 / 10 / 30 concurrent users, 3 runs per level.

| Label | Request |
|---|---|
| Search | GET product/search |
| Product page | GET product/product |
| Add to cart | POST checkout/cart.add |
| Cart page | GET checkout/cart |

## Requirements

- Apache JMeter 5.6 or newer and Java 17 or newer
- Python 3.10 or newer (standard library only)
- OpenCart running and seeded

## Run

    python performance/run_performance.py --jmeter /path/to/apache-jmeter/bin/jmeter

On Windows pass `--jmeter C:\path\to\apache-jmeter\bin\jmeter.bat`. `JMETER_BIN` can be set instead.

Options: `--base-url`, `--users 1,10,30`, `--runs 3`, `--loops 20`, `--think 300`, `--language`, `--product-id`, `--product-name`, `--search-term`, `--cart-add-route`, `--out`, `--plan-only`.

`--plan-only` regenerates `opencart_performance.jmx` without running JMeter.

## Output (performance/results)

- `summary_per_run.csv`: one row per users level, run and page
- `summary.csv`: averages across runs, with the standard deviation of the run averages
- `summary.md`: the same table, ready for the report
- `raw_users<N>_run<M>.jtl`: raw JMeter output (ignored by git)

Run the three levels back to back on an idle machine and keep the Docker host load the same for every run.
