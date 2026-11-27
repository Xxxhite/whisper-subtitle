"""Optional per-run timings, with no subtitle text in the output."""
from collections import defaultdict
from contextlib import contextmanager
from contextvars import ContextVar
from functools import wraps
from time import perf_counter


_metrics = ContextVar("profile_metrics", default=None)


@contextmanager
def profile_run(enabled):
    metrics = defaultdict(lambda: [0, 0.0]) if enabled else None
    token = _metrics.set(metrics)
    try:
        yield
    finally:
        _metrics.reset(token)
        if metrics:
            print("Timing (inclusive wall time; count, seconds):", flush=True)
            for name, (count, seconds) in metrics.items():
                print(f"  {name}: {count}, {seconds:.3f}s", flush=True)


@contextmanager
def measure(name):
    metrics = _metrics.get()
    if metrics is None:
        yield
        return
    started = perf_counter()
    try:
        yield
    finally:
        entry = metrics[name]
        entry[0] += 1
        entry[1] += perf_counter() - started


def timed(name):
    def decorate(function):
        @wraps(function)
        def measured(*args, **kwargs):
            with measure(name):
                return function(*args, **kwargs)
        return measured
    return decorate
