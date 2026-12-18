# Benchmark Harness

A small, dependency-free Python package for timing named callables.

## Run the example

From the project directory:

```powershell
python -m benchmark_harness
```

The command-line runner accepts importable zero-argument callables, repeated
options for multiple benchmarks, and table, JSON, or CSV reports:

```powershell
python -m benchmark_harness `
  --benchmark "built-in sum=benchmark_harness.examples:sum_range" `
  --benchmark "list=benchmark_harness.examples:list_comprehension" `
  --iterations 2000 --repeats 7 --warmup 100 --format json `
  --output results.json
```

Each benchmark target uses `NAME=MODULE:CALLABLE` syntax. The module must be
importable from the current Python environment, and the callable must accept no
arguments. The default run benchmarks two included examples. JSON and CSV
reports include individual sample timings, and summaries include mean, median,
standard deviation, 95th-percentile, minimum, and maximum time per call.

## Use it in Python

```python
from benchmark_harness import run_benchmarks

results = run_benchmarks(
    {
        "built-in sum": lambda: sum(range(1_000)),
        "manual sum": lambda: sum(value for value in range(1_000)),
    },
    iterations=1_000,
    repeats=5,
    warmup=100,
)

for result in results:
    print(result.name, result.mean_seconds, result.operations_per_second)
```

`iterations` is the number of calls in each measured sample; `repeats` is the
number of samples, and `warmup` is the number of unmeasured calls before timing.
Each result includes per-sample timings, mean, median, standard deviation,
95th-percentile, minimum, and maximum seconds per call, total elapsed time, and
throughput. Exceptions raised by a benchmark operation are allowed to propagate.

Run the tests with:

```powershell
python -m unittest discover -s tests
```
# harness
