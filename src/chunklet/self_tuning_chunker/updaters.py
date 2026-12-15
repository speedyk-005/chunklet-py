from collections.abc import Callable
from itertools import pairwise
from statistics import median
from typing import Literal

MetricUpdater = Callable[[list[float], float, float], float]

# Constant for KAMA
ER_PERIOD = 10
FAST_SC = 2 / 3
SLOW_SC = 2 / 31


def kama_updater(history: list[float], prev: float, curr: float) -> float:
    """Smooth a metric using Kaufman's adaptive moving average."""
    history.append(curr)
    if len(history) <= ER_PERIOD:
        sc = SLOW_SC
    else:
        net_movement = abs(history[-1] - history[-1 - ER_PERIOD])
        recent_values = history[-(ER_PERIOD + 1) :]
        total_movement = sum(abs(c - p) for p, c in pairwise(recent_values))
        er = (net_movement / total_movement) if total_movement else 0.0
        sc = (er * (FAST_SC - SLOW_SC) + SLOW_SC) ** 2
    return prev + sc * (curr - prev)


def ema_updater(alpha: float = 0.2) -> MetricUpdater:
    """Return an exponential moving average with a fixed smoothing factor."""
    if not 0 < alpha <= 1:
        raise ValueError("alpha must be in (0, 1]")

    def _update(history: list[float], prev: float, curr: float) -> float:
        history.append(curr)
        return prev + alpha * (curr - prev)

    return _update


def welford_updater(history: list[float], prev: float, curr: float) -> float:
    """Compute the mean of observations since initialization."""
    history.append(curr)
    return prev + (curr - prev) / len(history)


def sliding_median_updater(window: int = 10) -> MetricUpdater:
    """Return a median filter over the most recent observations."""
    if window < 1:
        raise ValueError("window must be positive")

    def _update(history: list[float], prev: float, curr: float) -> float:
        history.append(curr)
        return float(median(history[-window:]))

    return _update


UPDATER_PRESETS: dict[str, MetricUpdater] = {
    "kama": kama_updater,
    "ema": ema_updater(alpha=0.2),
    "welford": welford_updater,
    "median": sliding_median_updater(window=10),
}

UpdaterType = Literal["kama", "ema", "welford", "median"] | MetricUpdater
