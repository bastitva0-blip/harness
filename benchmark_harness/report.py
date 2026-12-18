from __future__ import annotations

import csv
import io
import json
from dataclasses import asdict
from typing import Sequence

from .core import BenchmarkResult


def format_results(results: Sequence[BenchmarkResult], output_format: str) -> str:
    """Format benchmark results as a table, JSON document, or CSV document."""
    if output_format == "json":
        return json.dumps([asdict(result) for result in results], indent=2) + "\n"

    if output_format == "csv":
        output = io.StringIO(newline="")
        rows = [asdict(result) for result in results]
        for row in rows:
            row["sample_seconds"] = json.dumps(row["sample_seconds"])
        writer = csv.DictWriter(output, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
        return output.getvalue()

    if output_format == "table":
        headings = ("Benchmark", "Mean (us)", "Median (us)", "P95 (us)", "Ops/sec")
        rows = [
            (
                result.name,
                f"{result.mean_seconds * 1_000_000:.2f}",
                f"{result.median_seconds * 1_000_000:.2f}",
                f"{result.p95_seconds * 1_000_000:.2f}",
                f"{result.operations_per_second:.0f}",
            )
            for result in results
        ]
        widths = [
            max(len(headings[index]), *(len(row[index]) for row in rows))
            for index in range(len(headings))
        ]
        lines = [
            "  ".join(value.ljust(widths[index]) for index, value in enumerate(headings)),
            "  ".join("-" * width for width in widths),
        ]
        lines.extend(
            "  ".join(value.ljust(widths[index]) for index, value in enumerate(row))
            for row in rows
        )
        return "\n".join(lines) + "\n"

    raise ValueError(f"unsupported output format: {output_format}")
