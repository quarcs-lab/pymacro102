"""The line of least squares with an interval that fits the sample. No other package is needed.

Countries: robust standard errors (HC3), because some countries lie much farther from the line than others.
Years of one country: the standard errors of Newey and West, because the misses of neighboring years are alike.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np


def _below(t: float, df: int) -> float:
    """The chance that a number from the t distribution lies between −t and t. An exact sum, because df is a whole number."""
    angle = math.atan(t / math.sqrt(df))
    c, s = math.cos(angle), math.sin(angle)
    if df % 2:
        term, total = c, 0.0
        for k in range(1, (df - 1) // 2 + 1):
            total += term
            term *= c * c * 2 * k / (2 * k + 1)
        return 2 / math.pi * (angle + s * total)
    term, total = 1.0, 0.0
    for k in range(1, df // 2 + 1):
        total += term
        term *= c * c * (2 * k - 1) / (2 * k)
    return s * total


def critical(df: int, share: float = 0.95) -> float:
    """How many standard errors an interval needs on each side: 2.05 for 28 degrees of freedom, and 1.96 for very many."""
    low, high = 0.0, 1e4
    for _ in range(200):
        middle = (low + high) / 2
        low, high = (middle, high) if _below(middle, df) < share else (low, middle)
    return (low + high) / 2


@dataclass
class Fit:
    """y = constant + slope × x, and what the sample says about the slope."""

    slope: float
    constant: float
    error: float  # the standard error of the slope that fits the sample
    plain: float  # the one of a textbook, when every point has the same spread and no point knows the others
    r2: float
    count: int
    miss: np.ndarray  # y minus the line
    far: np.ndarray  # the same, in standard errors of a new point: from −2 to 2 for most points
    without: np.ndarray  # the slope when this point is left out
    covariance: np.ndarray
    lags: int  # for years, how many years before are alike
    follows: np.ndarray  # for years, True when the point of the year before is in the data too
    alone: int | None = None  # the point that decides the slope alone: without it, x is the same everywhere

    @property
    def wide(self) -> float:
        return critical(self.count - 2)

    @property
    def low(self) -> float:
        return self.slope - self.wide * self.error

    @property
    def high(self) -> float:
        return self.slope + self.wide * self.error

    def line(self, x: object) -> np.ndarray:
        return self.constant + self.slope * np.asarray(x, dtype=float)

    def band(self, x: object) -> np.ndarray:
        """The distance from the line to the ends of its 95 percent interval, at each x."""
        points = np.column_stack([np.ones(len(x)), np.asarray(x, dtype=float)])
        return self.wide * np.sqrt(np.maximum(0, np.einsum("ij,jk,ik->i", points, self.covariance, points)))

    @property
    def memory(self) -> float:
        """How much the miss of one year is like the one of the year before: the first-order autocorrelation."""
        return float((self.miss[1:] * self.miss[:-1])[self.follows[1:]].sum() / (self.miss**2).sum()) if (self.miss**2).sum() else 0.0


def least_squares(x: object, y: object, years: object = None) -> Fit:
    """years: for the years of one country. Two years without a third one between them can be alike, and a gap in the data counts."""
    x, y = np.asarray(x, dtype=float), np.asarray(y, dtype=float)
    n = len(x)
    middle, spread = x.mean(), float(((x - x.mean()) ** 2).sum())
    slope = float(((x - middle) * (y - y.mean())).sum() / spread)
    constant = float(y.mean() - slope * middle)
    miss = y - constant - slope * x
    squares, whole = float((miss**2).sum()), float(((y - y.mean()) ** 2).sum())
    pull = 1 / n + (x - middle) ** 2 / spread  # the weight of a point in its own line: the leverage
    points = np.column_stack([np.ones(n), x - middle])
    bread = np.diag([1 / n, 1 / spread])
    lags, follows = 0, np.zeros(n, dtype=bool)
    if years is None:
        scores = points * (miss / np.maximum(1e-12, 1 - pull))[:, None]  # HC3
        meat = scores.T @ scores
    else:
        years = np.asarray(years)
        lags = max(1, round(0.75 * n ** (1 / 3)))
        scores = points * miss[:, None]
        follows[1:] = np.diff(years) == 1
        apart = np.abs(years[:, None] - years[None, :])
        weights = np.where(apart <= lags, 1 - apart / (lags + 1), 0)
        meat = scores.T @ weights @ scores * n / (n - 2)
    v = bread @ meat @ bread  # around the middle of x
    back = np.array([[1, -middle], [0, 1]])
    covariance = back @ v @ back.T
    deleted = np.maximum(0, (squares - miss**2 / np.maximum(1e-12, 1 - pull)) / max(1, n - 3))  # the variance without this point
    with np.errstate(divide="ignore", invalid="ignore"):
        far = np.nan_to_num(miss / np.sqrt(deleted * (1 - pull)))
        without = slope - (x - middle) / spread * miss / (1 - pull)
    error, plain, alone = math.sqrt(v[1, 1]), math.sqrt(squares / (n - 2) / spread), None
    if pull.max() > 1 - 1e-9:  # no slope without this point, and its miss is always zero, so no interval either
        alone = int(np.argmax(pull))
        without[alone], far[alone], error, covariance = np.nan, 0.0, math.nan, np.full((2, 2), np.nan)
    return Fit(slope, constant, error, plain, 1 - squares / whole if whole else 0.0, n, miss, far, without, covariance, lags, follows, alone)


def follows_time(values: object, years: object) -> float:
    """The share of the variation that a straight line over the years describes (R²)."""
    a, b = np.asarray(values, dtype=float), np.asarray(years, dtype=float)
    return float(np.corrcoef(a, b)[0, 1] ** 2) if a.std() > 0 and b.std() > 0 else 0.0


__all__ = ["Fit", "critical", "follows_time", "least_squares"]
