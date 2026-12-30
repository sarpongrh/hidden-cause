"""A world where X does nothing to Y, and five analyses of it.

A hidden variable Z causes both X and Y:

    X = 0.9 Z + noise
    Y = 1.2 Z + noise

The true effect of X on Y is exactly zero. Run `uv run hidden_cause.py` to print the
results and save them to results.json.
"""

import json
from pathlib import Path

import numpy as np

NOISE = 0.4  # standard deviation
ROWS = 1_000
RUNS = 2_000
SIZES = (100, 300, 1_000, 3_000, 10_000)
QUALITIES = {"80%": 0.8, "95%": 0.95, "99%": 0.99, "100%": 1.0}


def observe(n, rng):
    """Watch the world without touching anything."""
    z = rng.normal(size=n)
    x = 0.9 * z + rng.normal(scale=NOISE, size=n)
    y = 1.2 * z + rng.normal(scale=NOISE, size=n)
    return x, y, z


def experiment(n, rng):
    """Return Y when I set X myself. The value I choose for X never enters the equation."""
    return 1.2 * rng.normal(size=n) + rng.normal(scale=NOISE, size=n)


def measured(z, quality, rng):
    """Read Z with an imperfect instrument. `quality` is the share of the reading that is Z."""
    return z + rng.normal(scale=np.sqrt(1 / quality - 1), size=len(z))


def regress(y, *columns):
    """Least squares. Return the intercept and slopes, and their standard errors."""
    design = np.column_stack([np.ones(len(y)), *columns])
    inverse = np.linalg.inv(design.T @ design)
    slopes = inverse @ design.T @ y
    residuals = y - design @ slopes
    variance = residuals @ residuals / (len(y) - design.shape[1])
    return slopes, np.sqrt(variance * np.diag(inverse))


def x_effect(y, x, *others):
    """Slope of Y on X with the other variables held fixed, and its standard error."""
    slopes, errors = regress(y, x, *others)
    return float(slopes[1]), float(errors[1])


def expected_effect(quality):
    """The false effect that is left with unlimited data, worked out from the equations."""
    s = 1 / quality - 1
    return 1.08 * s / (0.16 + 0.97 * s)


def intervention():
    """Hold X at -2, then at 2. Return the change in average Y and its standard error."""
    low = experiment(ROWS, np.random.default_rng(123))
    high = experiment(ROWS, np.random.default_rng(456))
    error = np.sqrt(low.var(ddof=1) / ROWS + high.var(ddof=1) / ROWS)
    return float(high.mean() - low.mean()), float(error)


def five_answers():
    """Four analyses of the same 1,000 rows, and one experiment."""
    x, y, z = observe(ROWS, np.random.default_rng(42))
    rng = np.random.default_rng(7)
    w = x + y + rng.normal(scale=NOISE, size=ROWS)  # both X and Y cause W
    change, error = intervention()
    return {
        "Ignore Z": x_effect(y, x),
        "Include Z, measured at 80%": x_effect(y, x, measured(z, 0.8, rng)),
        "Include Z, measured perfectly": x_effect(y, x, z),
        "Include Z and one variable too many": x_effect(y, x, z, w),
        "Set X myself": (change / 4, error / 4),  # X moved by 4
    }


def false_findings(runs=RUNS):
    """How often the 95% interval misses zero, although the true effect is zero."""
    rng = np.random.default_rng(2026)
    rates = {name: [] for name in (*QUALITIES, "set X")}
    for size in SIZES:
        found = dict.fromkeys(rates, 0)
        for _ in range(runs):
            x, y, z = observe(size, rng)
            for name, quality in QUALITIES.items():
                slope, error = x_effect(y, x, measured(z, quality, rng))
                found[name] += abs(slope) > 1.96 * error
            chosen = np.repeat((-2.0, 2.0), size // 2)
            slope, error = x_effect(experiment(size, rng), chosen)
            found["set X"] += abs(slope) > 1.96 * error
        for name, count in found.items():
            rates[name].append(float(count / runs))
    return rates


def interval(estimate, error):
    return f"[{estimate - 1.96 * error:6.3f}, {estimate + 1.96 * error:6.3f}]"


def main():
    x, y, _ = observe(ROWS, np.random.default_rng(42))
    change, error = intervention()
    print(f"Correlation between X and Y: {np.corrcoef(x, y)[0, 1]:.3f}")
    print(f"Change in Y when I move X from -2 to 2: {change:.3f}  {interval(change, error)}")

    answers = five_answers()
    print("\nEffect of X on Y. The truth is 0.")
    for name, (slope, error) in answers.items():
        print(f"  {name:36}{slope:7.3f}  {interval(slope, error)}")

    print("\nFalse effect that is left with unlimited data")
    for quality in (1, 0.99, 0.95, 0.9, 0.8, 0.5):
        print(f"  Z measured at {quality:4.0%}{expected_effect(quality):8.3f}")

    rates = false_findings()
    print(f"\nShare of {RUNS:,} runs that find an effect that is not there")
    print(f"  {'rows':18}" + "".join(f"{size:>9,}" for size in SIZES))
    for name, row in rates.items():
        label = "X set by hand" if name == "set X" else f"Z measured at {name}"
        print(f"  {label:18}" + "".join(f"{rate:9.1%}" for rate in row))

    results = {"answers": answers, "sizes": SIZES, "false_findings": rates}
    Path("results.json").write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
