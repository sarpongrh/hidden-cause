import json
from pathlib import Path

import numpy as np
import pytest

from hidden_cause import (
    expected_effect,
    false_findings,
    five_answers,
    intervention,
    measured,
    observe,
    x_effect,
)


def test_the_numbers_in_the_essay():
    x, y, _ = observe(1_000, np.random.default_rng(42))
    assert round(np.corrcoef(x, y)[0, 1], 3) == 0.858
    slopes = [round(slope, 3) for slope, _ in five_answers().values()]
    assert slopes == [1.114, 0.659, -0.026, -0.561, -0.008]
    change, error = intervention()
    assert round(change, 3) == -0.032
    assert round(change - 1.96 * error, 3) == -0.143
    assert round(change + 1.96 * error, 3) == 0.079


def test_saved_results_match_the_code():
    saved = json.loads(Path("results.json").read_text(encoding="utf-8"))
    for name, answer in five_answers().items():
        assert saved["answers"][name] == pytest.approx(answer)


@pytest.mark.parametrize("quality", [0.99, 0.95, 0.8, 0.5])
def test_the_formula_matches_a_very_large_sample(quality):
    x, y, z = observe(1_000_000, np.random.default_rng(1))
    reading = measured(z, quality, np.random.default_rng(2))
    assert np.corrcoef(reading, z)[0, 1] ** 2 == pytest.approx(quality, abs=0.002)
    assert x_effect(y, x, reading)[0] == pytest.approx(expected_effect(quality), abs=0.006)


def test_no_false_effect_with_a_perfect_measurement():
    assert expected_effect(1) == 0


def test_more_rows_make_false_findings_more_common():
    rates = false_findings(runs=100)
    assert rates["99%"][0] < 0.3
    assert rates["99%"][-1] > 0.95
    assert max(rates["100%"] + rates["set X"]) < 0.2
