"""Strategies for smoothing each learned metric independently."""

from abc import ABC, abstractmethod
from itertools import pairwise
from statistics import median


class MetricUpdater(ABC):
    """Estimate a metric using the history provided by the chunker."""

    @abstractmethod
    def update(self, history: list[float], previous: float) -> float:
        """Return the new estimate without modifying the history.

        Args:
            history: Observations for this metric, including the newest one last.
            previous: Estimate before the latest observation.
        """


def _positive_period(value: int, name: str) -> None:
    if isinstance(value, bool) or not isinstance(value, int) or value < 1:
        raise ValueError(f"{name} must be a positive integer")


class KAMAUpdater(MetricUpdater):
    """Kaufman adaptive moving average with a slow warm-up."""

    def __init__(
        self, er_period: int = 10, fast_period: int = 2, slow_period: int = 30
    ):
        """Configure the efficiency ratio and smoothing periods.

        Args:
            er_period: Number of changes used to measure efficiency.
            fast_period: Smoothing period for directional movement.
            slow_period: Smoothing period for noise and warm-up.
        """
        _positive_period(er_period, "er_period")
        _positive_period(fast_period, "fast_period")
        _positive_period(slow_period, "slow_period")
        if fast_period > slow_period:
            raise ValueError("fast_period must not exceed slow_period")
        self.er_period = er_period
        self.fast = 2 / (fast_period + 1)
        self.slow = 2 / (slow_period + 1)

    def update(self, history: list[float], previous: float) -> float:
        """Adapt smoothing to the ratio of net movement to total movement."""
        smoothing = self.slow
        if len(history) > self.er_period:
            recent = history[-(self.er_period + 1) :]
            movement = sum(abs(b - a) for a, b in pairwise(recent))
            efficiency = abs(recent[-1] - recent[0]) / movement if movement else 0.0
            smoothing = (efficiency * (self.fast - self.slow) + self.slow) ** 2
        return previous + smoothing * (history[-1] - previous)


class EMAUpdater(MetricUpdater):
    """Exponential moving average with a fixed weight."""

    def __init__(self, alpha: float = 0.2):
        """Set the weight of the latest observation in (0, 1]."""
        if not 0 < alpha <= 1:
            raise ValueError("alpha must be in (0, 1]")
        self.alpha = alpha

    def update(self, history: list[float], previous: float) -> float:
        """Move a fixed fraction of the gap toward the newest value."""
        return previous + self.alpha * (history[-1] - previous)


class WelfordUpdater(MetricUpdater):
    """Online mean giving each observation equal weight."""

    def update(self, history: list[float], previous: float) -> float:
        """Start a new mean with the first observation."""
        return previous + (history[-1] - previous) / len(history)


class SlidingMedianUpdater(MetricUpdater):
    """Median of a moving window of observations."""

    def __init__(self, window: int = 10):
        """Set the maximum number of recent observations to include."""
        _positive_period(window, "window")
        self.window = window

    def update(self, history: list[float], previous: float) -> float:
        """Use all available observations until the window fills."""
        return float(median(history[-self.window :]))
