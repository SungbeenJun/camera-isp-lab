import copy
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


def test_actual_candidates_cannot_ship_on_the_illustrative_gates():
    from scripts.build_tuning_walkthrough import summarize

    evidence = summarize(json.loads((ROOT / 'reports/results.json').read_text()))
    bilateral = evidence['evaluation']['bilateral']
    gaussian = evidence['evaluation']['gaussian']
    assert bilateral['gates'] == {
        'mean_raw_gain': True, 'individual_raw_regression': True,
        'minimum_rendered_psnr': False,
    }
    assert gaussian['gates']['mean_raw_gain'] is True
    assert gaussian['gates']['individual_raw_regression'] is False
    assert gaussian['worst_raw_delta']['sample'] == 'siddcc-0090'
    for method in (bilateral, gaussian):
        assert method['worst_rendered']['sample'] == 'siddcc-0076'
        assert method['numerical_gates_pass'] is False
        assert method['release_decision'] == 'hold'
        assert len(method['instances']) == 6
    assert bilateral['mean_raw_gain_db'] == pytest.approx(3.838, abs=.001)
    assert len(evidence['tuning']) == 8
    assert evidence['evaluation']['bilateral']['config']['noise_sigma'] == .05


def test_missing_baseline_does_not_silently_change_the_acceptance_population():
    from scripts.build_tuning_walkthrough import summarize

    results = copy.deepcopy(json.loads((ROOT / 'reports/results.json').read_text()))
    results['denoise'] = [r for r in results['denoise']
                          if not (r['variant'] == 'identity' and r['sample'] == 'siddcc-0076')]
    with pytest.raises(ValueError, match='paired population'):
        summarize(results)
