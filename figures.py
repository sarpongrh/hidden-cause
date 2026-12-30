"""Draw the four charts of the essay from results.json.

uv run hidden_cause.py
uv run figures.py
"""

import json
import logging
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from hidden_cause import ROWS, expected_effect, observe, regress

INK, GRAY, RULE = "#1a1a1a", "#6e6e6e", "#e6e6e6"
BLUE, PALE_BLUE = "#0155bf", "#8fb3e3"  # X affects Y, or seems to
GREEN = "#0e9972"  # X does nothing, or I set X myself
OUT = Path("figures")
# The essay uses IBM Plex Sans. Without it, Matplotlib falls back to DejaVu Sans.
logging.getLogger("matplotlib.font_manager").setLevel(logging.ERROR)
plt.rcParams.update(
    {
        "font.family": ["IBM Plex Sans", "DejaVu Sans"],
        "font.size": 12.5,
        "text.color": INK,
        "axes.edgecolor": "#c4c4c4",
        "axes.labelcolor": GRAY,
        "axes.axisbelow": True,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "grid.color": RULE,
        "xtick.color": GRAY,
        "ytick.color": GRAY,
        "xtick.major.size": 0,
        "ytick.major.size": 0,
    }
)


def save(figure, name):
    figure.savefig(
        OUT / f"{name}.png", dpi=190, bbox_inches="tight", pad_inches=0.05, facecolor="white"
    )
    plt.close(figure)


def minus(text):
    return text.replace("-", "−")


def same_points():
    x, y, z = observe(ROWS, np.random.default_rng(42))
    figure, (left, right) = plt.subplots(1, 2, figsize=(8.9, 4.5), gridspec_kw={"wspace": 0.1})
    titles = (
        ("All the points together", "X looks like it drives Y"),
        ("Only points with the same Z", "Now X makes no difference"),
    )
    for axis, (title, subtitle) in zip((left, right), titles, strict=True):
        axis.grid(axis="y")
        axis.set(
            xlim=(-3.9, 3.9),
            ylim=(-4.9, 4.9),
            xticks=[-2, 0, 2],
            yticks=[-4, -2, 0, 2, 4],
            xlabel="X",
        )
        axis.text(0, 1.13, title, transform=axis.transAxes, fontsize=15, fontweight=600)
        axis.text(0, 1.045, subtitle, transform=axis.transAxes, color=GRAY)
    left.set_ylabel("Y")
    right.set_yticklabels([])

    (start, slope), _ = regress(y, x)
    ends = np.array([-3.3, 3.3])
    left.scatter(x, y, s=11, color=INK, alpha=0.28, lw=0)
    left.plot(ends, start + slope * ends, color=BLUE, lw=2.8)

    (start, slope, z_slope), _ = regress(y, x, z)
    right.scatter(x, y, s=9, color="#bdbdbd", alpha=0.35, lw=0)
    for value, side, color in ((-1.5, 1, "#6fc3a8"), (0, 1, GREEN), (1.5, -1, "#07573f")):
        near = abs(z - value) < 0.12
        middle, height = 0.9 * value, start + z_slope * value
        ends = middle + np.array([-1.15, 1.15])
        right.scatter(x[near], y[near], s=20, color=color, alpha=0.85, lw=0)
        right.plot(ends, height + slope * ends, color=INK, lw=2.4)
        right.text(
            middle + side * 1.3,
            height,
            minus(f"Z near {value:g}"),
            va="center",
            ha="left" if side > 0 else "right",
            fontsize=11.5,
            fontweight=600,
        )
    save(figure, "1-same-points")


def measuring_z():
    figure, axis = plt.subplots(figsize=(8.9, 3.9))
    axis.grid(axis="y")
    quality = np.linspace(0.5, 1, 400)
    effects = [expected_effect(q) for q in quality]
    axis.fill_between(quality * 100, 0, effects, color=BLUE, alpha=0.11, lw=0)
    axis.plot(quality * 100, effects, color=BLUE, lw=2.8)
    axis.plot(100, 0, "o", ms=10, color=GREEN, mec="white", mew=1.4, clip_on=False, zorder=5)
    for q, drop in ((0.99, 0.005), (0.95, 0.02), (0.8, 0.05)):
        effect = expected_effect(q)
        axis.plot(q * 100, effect, "o", ms=9, color=BLUE, mec="white", mew=1.4)
        axis.text(
            q * 100 - 0.9,
            effect - drop,
            f"{q:.0%}: {effect:.2f}",
            ha="right",
            va="center",
            fontweight=600,
        )
    ticks = range(50, 101, 10)
    axis.set(
        xlim=(50, 100.6),
        ylim=(0, 1.12),
        yticks=[0, 0.25, 0.5, 0.75, 1],
        xlabel="How much of my measurement of Z is really Z",
    )
    axis.set_xticks(ticks, [f"{tick}%" for tick in ticks])
    axis.set_title(
        "Effect of X on Y that is still left. The truth is 0.",
        loc="left",
        fontsize=12.5,
        color=GRAY,
        pad=12,
    )
    save(figure, "2-measuring-z")


def more_data(sizes, rates):
    figure, axis = plt.subplots(figsize=(8.9, 4.1))
    axis.grid(axis="y")
    for name, color in (("95%", PALE_BLUE), ("100%", "#4b4b4b"), ("set X", GREEN), ("99%", BLUE)):
        axis.plot(
            sizes,
            [100 * rate for rate in rates[name]],
            color=color,
            lw=2.6,
            marker="o",
            ms=7,
            mec="white",
            clip_on=False,
        )
    axis.text(150, 80, "Z measured at 95%", va="center", fontweight=600)
    axis.text(1_180, 50, "Z measured at 99%", va="center", fontweight=600)
    for height, color, label in (
        (17.5, "#4b4b4b", "Z measured perfectly"),
        (11.2, GREEN, "Setting X myself"),
    ):
        axis.plot(1_540, height, "o", ms=7, color=color, mec="white")
        axis.text(1_690, height, label, va="center", fontsize=12, fontweight=600)
    axis.set_xscale("log")
    axis.minorticks_off()
    axis.set(xlim=(88, 10_500), ylim=(0, 104), xlabel="Number of rows")
    axis.set_xticks(sizes, [f"{size:,}" for size in sizes])
    axis.set_yticks(range(0, 101, 25), [f"{tick}%" for tick in range(0, 101, 25)])
    axis.set_title(
        "Runs that find an effect that is not there", loc="left", fontsize=12.5, color=GRAY, pad=12
    )
    save(figure, "3-more-data")


def five_answers(answers):
    figure, axis = plt.subplots(figsize=(8.9, 4.6))
    axis.grid(axis="x")
    axis.spines["left"].set_visible(False)
    axis.axvline(0, color=INK, lw=1.4)
    rows = list(reversed(answers.items()))
    for row, (name, (slope, error)) in enumerate(rows):
        low, high = slope - 1.96 * error, slope + 1.96 * error
        color = GREEN if low < 0 < high else BLUE
        axis.text(-1.38, row + 0.34, name, va="center")
        axis.plot([low, high], [row, row], color=color, lw=3.4, alpha=0.4, solid_capstyle="round")
        axis.plot(slope, row, "o", ms=11, color=color, mec="white", mew=1.4)
        axis.text(1.5, row, minus(f"{slope:.2f}"), ha="right", va="center", fontweight=600)
    axis.set(
        xlim=(-1.38, 1.5),
        ylim=(-0.45, 4.65),
        yticks=[],
        xlabel="Effect of X on Y, according to each analysis. The truth is 0.",
    )
    axis.set_xticks([-0.5, 0, 0.5, 1], ["−0.5", "0", "0.5", "1"])
    save(figure, "4-five-answers")


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    results = json.loads(Path("results.json").read_text(encoding="utf-8"))
    same_points()
    measuring_z()
    more_data(results["sizes"], results["false_findings"])
    five_answers(results["answers"])
