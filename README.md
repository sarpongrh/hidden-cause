# Hidden Cause

If a hidden variable causes both X and Y, how easily can an analysis tell you that X drives Y?

I built a small world where X does nothing to Y and analyzed it in five ways. Three of them found an effect that is not there. The full story is in my essay, [The Causal Effect That Wasn't There](https://richardsarpong.com/writing/can-llms-make-scientific-discoveries/).

![Five analyses of the same world. Three of them report an effect of X on Y, although the truth is zero.](figures/4-five-answers.png)

## Results

The true effect is zero. Estimates are per unit increase in X.

| Analysis | Effect of X on Y | 95% interval |
|---|---|---|
| Ignore Z | 1.114 | 1.072 to 1.155 |
| Include Z, measured at 80% | 0.659 | 0.598 to 0.721 |
| Include Z, measured perfectly | −0.026 | −0.088 to 0.037 |
| Include Z and one variable too many | −0.561 | −0.614 to −0.507 |
| Set X myself | −0.008 | −0.036 to 0.020 |

In 2,000 runs at each sample size, how often did the 95% interval miss zero?

| Rows | 100 | 300 | 1,000 | 3,000 | 10,000 |
|---|---|---|---|---|---|
| Z measured at 99% | 9.6% | 20.7% | 52.8% | 92.8% | 100.0% |
| Z measured perfectly | 4.5% | 4.8% | 5.5% | 5.1% | 4.8% |
| X set by hand | 5.5% | 5.8% | 4.2% | 4.5% | 5.8% |

## Reproduce the results

Use [uv](https://docs.astral.sh/uv/) to run the experiment with the versions in `uv.lock`. The random seeds are fixed.

```bash
git clone https://github.com/sarpongrh/hidden-cause.git
cd hidden-cause

uv run --frozen hidden_cause.py
uv run --frozen figures.py
uv run --frozen pytest -q
```

## How it works

Z causes both X and Y. X does nothing to Y.

```text
X = 0.9 Z + noise
Y = 1.2 Z + noise
```

The noise is normal with a standard deviation of 0.4. The first four analyses are regressions on the same 1,000 rows.

- **Ignore Z.** Regress Y on X alone.
- **Include Z, measured at 80%.** Add noise to Z first, so that only 80% of the variation in the measurement is really Z.
- **Include Z, measured perfectly.** Use the exact value of Z.
- **Include Z and one variable too many.** Also include W = X + Y + noise, which both X and Y cause.

For the experiment, I set X to −2 and then to 2, with 1,000 new rows at each setting. I divided the difference in average Y by 4, the change in X.

If Z accounts for a fraction q of the variance in its measurement, the slope for X approaches this value as the sample grows.

```text
false effect = 1.08 s / (0.16 + 0.97 s)     where s = 1/q − 1
```

A test checks this formula against a million rows.

## Files

| File | What it does |
|---|---|
| `hidden_cause.py` | The world, the five analyses and the repeated runs |
| `figures.py` | The four charts in the essay |
| `test_hidden_cause.py` | Checks for the numbers in the essay and the formula |
| `results.json` | The saved results that the charts use |
| `figures/` | The charts |

## Limits

I chose the equations and noise levels. The percentages depend on those choices. They cannot tell us how often this happens in real studies.

## Citation

```bibtex
@article{sarpong2026causal,
  title   = "The Causal Effect That Wasn't There",
  author  = "Sarpong, Richard",
  journal = "richardsarpong.com",
  year    = "2026",
  month   = "Jul",
  note    = "Updated Dec 2026",
  url     = "https://richardsarpong.com/writing/can-llms-make-scientific-discoveries/"
}
```

## License

[MIT](LICENSE)
