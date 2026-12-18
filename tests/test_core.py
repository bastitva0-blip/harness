import unittest
import json
from contextlib import redirect_stdout
from io import StringIO

from benchmark_harness import benchmark, run_benchmarks
from benchmark_harness.__main__ import main
from benchmark_harness.report import format_results


class BenchmarkTests(unittest.TestCase):
    def test_runs_requested_call_count_and_returns_statistics(self):
        calls = 0

        def operation():
            nonlocal calls
            calls += 1

        result = benchmark(
            "counter", operation, iterations=4, repeats=3, warmup=2
        )

        self.assertEqual(calls, 14)
        self.assertEqual(result.name, "counter")
        self.assertEqual(result.iterations, 4)
        self.assertEqual(result.repeats, 3)
        self.assertGreaterEqual(result.elapsed_seconds, 0)
        self.assertGreaterEqual(result.mean_seconds, 0)
        self.assertGreaterEqual(result.operations_per_second, 0)

    def test_run_benchmarks_preserves_mapping_order(self):
        results = run_benchmarks(
            {"first": lambda: None, "second": lambda: None},
            iterations=1,
            repeats=1,
        )

        self.assertEqual([result.name for result in results], ["first", "second"])

    def test_rejects_invalid_counts(self):
        for parameter in ("iterations", "repeats", "warmup"):
            with self.subTest(parameter=parameter):
                with self.assertRaises(ValueError):
                    benchmark("invalid", lambda: None, **{parameter: -1})

    def test_rejects_empty_benchmark_names_and_empty_suites(self):
        with self.assertRaises(ValueError):
            benchmark(" ", lambda: None)
        with self.assertRaises(ValueError):
            run_benchmarks({})

    def test_result_contains_repeat_samples_and_additional_statistics(self):
        result = benchmark("sampled", lambda: None, iterations=1, repeats=3)

        self.assertEqual(len(result.sample_seconds), 3)
        self.assertGreaterEqual(result.stdev_seconds, 0)
        self.assertGreaterEqual(result.p95_seconds, 0)

    def test_json_report_contains_samples_and_statistics(self):
        result = benchmark("sampled", lambda: None, iterations=1, repeats=1)

        report = json.loads(format_results([result], "json"))

        self.assertEqual(report[0]["name"], "sampled")
        self.assertEqual(len(report[0]["sample_seconds"]), 1)
        self.assertIn("p95_seconds", report[0])

    def test_cli_loads_custom_benchmarks_and_emits_csv(self):
        stdout = StringIO()
        with redirect_stdout(stdout):
            main(
                [
                    "--benchmark",
                    "sum=benchmark_harness.examples:sum_range",
                    "--iterations",
                    "1",
                    "--repeats",
                    "1",
                    "--format",
                    "csv",
                ]
            )

        self.assertIn("name,iterations,repeats", stdout.getvalue())
        self.assertIn("sum,1,1", stdout.getvalue())


if __name__ == "__main__":
    unittest.main()
