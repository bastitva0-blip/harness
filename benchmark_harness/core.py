from __future__ import annotations

from dataclasses import dataclass
from math import ceil
from statistics import median, stdev
from time import perf_counter
from typing import Callable, Mapping


@dataclass(frozen=True)
class BenchmarkResult:
    name: str
    iterations: int
    repeats: int
    elapsed_seconds: float
    mean_seconds: float
    median_seconds: float
    stdev_seconds: float
    p95_seconds: float
    min_seconds: float
    max_seconds: float
    operations_per_second: float
    sample_seconds: tuple[float, ...]


def _validate_count(name: str, value: int, *, allow_zero: bool = False) -> None:
    minimum = 0 if allow_zero else 1
    if isinstance(value, bool) or not isinstance(value, int) or value < minimum:
        comparison = "non-negative" if allow_zero else "positive"
        raise ValueError(f"{name} must be a {comparison} integer")


def benchmark(
    name: str,
    operation: Callable[[], object],
    *,
    iterations: int = 1_000,
    repeats: int = 5,
    warmup: int = 0,
) -> BenchmarkResult:
    """Measure an operation and return per-call timing statistics."""
    if not isinstance(name, str) or not name.strip():
        raise ValueError("name must be a non-empty string")
    if not callable(operation):
        raise TypeError("operation must be callable")

    _validate_count("iterations", iterations)
    _validate_count("repeats", repeats)
    _validate_count("warmup", warmup, allow_zero=True)

    for _ in range(warmup):
        operation()

    samples = []
    for _ in range(repeats):
        start = perf_counter()
        for _ in range(iterations):
            operation()
        samples.append((perf_counter() - start) / iterations)

    elapsed_seconds = sum(samples) * iterations
    mean_seconds = sum(samples) / len(samples)
    ordered_samples = sorted(samples)
    p95_seconds = ordered_samples[ceil(0.95 * len(samples)) - 1]
    return BenchmarkResult(
        name=name,
        iterations=iterations,
        repeats=repeats,
        elapsed_seconds=elapsed_seconds,
        mean_seconds=mean_seconds,
        median_seconds=median(samples),
        stdev_seconds=stdev(samples) if len(samples) > 1 else 0.0,
        p95_seconds=p95_seconds,
        min_seconds=min(samples),
        max_seconds=max(samples),
        operations_per_second=(iterations * repeats) / elapsed_seconds
        if elapsed_seconds > 0
        else float("inf"),
        sample_seconds=tuple(samples),
    )


def run_benchmarks(
    operations: Mapping[str, Callable[[], object]],
    *,
    iterations: int = 1_000,
    repeats: int = 5,
    warmup: int = 0,
) -> list[BenchmarkResult]:
    """Run named operations in mapping order using the same measurement settings."""
    if not operations:
        raise ValueError("operations must contain at least one benchmark")

    return [
        benchmark(
            name,
            operation,
            iterations=iterations,
            repeats=repeats,
            warmup=warmup,
        )
        for name, operation in operations.items()
    ]
