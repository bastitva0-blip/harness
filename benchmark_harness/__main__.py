from __future__ import annotations

import argparse
import importlib
import sys
from pathlib import Path
from typing import Callable, List, Optional

from .core import run_benchmarks
from .report import format_results


def _positive_integer(value: str) -> int:
    try:
        parsed = int(value)
    except ValueError as error:
        raise argparse.ArgumentTypeError("must be an integer") from error
    if parsed < 1:
        raise argparse.ArgumentTypeError("must be a positive integer")
    return parsed


def _non_negative_integer(value: str) -> int:
    try:
        parsed = int(value)
    except ValueError as error:
        raise argparse.ArgumentTypeError("must be an integer") from error
    if parsed < 0:
        raise argparse.ArgumentTypeError("must be a non-negative integer")
    return parsed


def _load_benchmark(specification: str) -> tuple[str, Callable[[], object]]:
    try:
        name, target = specification.split("=", 1)
        module_name, attribute_path = target.split(":", 1)
    except ValueError as error:
        raise ValueError(
            "benchmark must use NAME=MODULE:CALLABLE syntax"
        ) from error

    name = name.strip()
    if not name or not module_name or not attribute_path:
        raise ValueError("benchmark name, module, and callable must not be empty")

    value: object = importlib.import_module(module_name)
    for attribute in attribute_path.split("."):
        value = getattr(value, attribute)
    if not callable(value):
        raise ValueError(f"{target!r} does not resolve to a callable")
    return name, value


def main(argv: Optional[List[str]] = None) -> None:
    parser = argparse.ArgumentParser(
        description="Benchmark zero-argument Python callables."
    )
    parser.add_argument(
        "--benchmark",
        action="append",
        metavar="NAME=MODULE:CALLABLE",
        help="benchmark a zero-argument callable; can be repeated",
    )
    parser.add_argument(
        "--iterations",
        type=_positive_integer,
        default=1_000,
        help="calls per measured sample (default: 1000)",
    )
    parser.add_argument(
        "--repeats",
        type=_positive_integer,
        default=5,
        help="number of measured samples (default: 5)",
    )
    parser.add_argument(
        "--warmup",
        type=_non_negative_integer,
        default=0,
        help="unmeasured calls before sampling (default: 0)",
    )
    parser.add_argument(
        "--format",
        choices=("table", "json", "csv"),
        default="table",
        help="report format (default: table)",
    )
    parser.add_argument(
        "--output",
        type=Path,
        help="write the report to a file instead of standard output",
    )
    args = parser.parse_args(argv)

    if args.benchmark:
        operations: dict[str, Callable[[], object]] = {}
        for specification in args.benchmark:
            try:
                name, operation = _load_benchmark(specification)
            except (ValueError, ImportError, AttributeError) as error:
                parser.error(str(error))
            if name in operations:
                parser.error(f"duplicate benchmark name: {name}")
            operations[name] = operation
    else:
        from .examples import list_comprehension, sum_range

        operations = {
            "sum range": sum_range,
            "list comprehension": list_comprehension,
        }

    results = run_benchmarks(
        operations,
        iterations=args.iterations,
        repeats=args.repeats,
        warmup=args.warmup,
    )
    report = format_results(results, args.format)
    if args.output:
        args.output.write_text(report, encoding="utf-8")
    else:
        sys.stdout.write(report)


if __name__ == "__main__":
    main()
