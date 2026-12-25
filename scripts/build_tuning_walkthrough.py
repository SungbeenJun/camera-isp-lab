"""Derive a teaching review from frozen measurements; no new ISP runs or data.

Acceptance thresholds below are illustrative, chosen after the source study.
They are not an industry standard or a pre-registered experimental protocol.
"""
from pathlib import Path
import hashlib
import json
import math
import os
from urllib.parse import urlencode

from isp_lab.core import default_config
from isp_lab.experiments import scene_average

ROOT = Path(__file__).resolve().parents[1]
GATES = {'mean_raw_gain_db_min': 2., 'individual_raw_delta_db_min': -1.,
         'rendered_psnr_db_min': 25.}


def summarize(results):
    rows = results['denoise']
    baseline_rows = [r for r in rows if r['variant'] == 'identity']
    baseline = {r['sample']: r for r in baseline_rows}
    if not baseline or len(baseline) != len(baseline_rows):
        raise ValueError('Invalid paired population: missing or duplicate baseline')
    evaluation = {}
    for method in ('gaussian', 'bilateral'):
        candidates = [r for r in rows if r['variant'] == method]
        if len(candidates) != len(baseline) or {r['sample'] for r in candidates} != set(baseline):
            raise ValueError('Invalid paired population: every candidate needs the same baseline samples')
        instances = []
        for row in candidates:
            ref = baseline[row['sample']]
            if row['scene'] != ref['scene']:
                raise ValueError('Invalid paired population: scene mismatch')
            values = [row['raw_psnr_db'], row['srgb_psnr_db'], row['srgb_ssim'], ref['raw_psnr_db']]
            if not all(isinstance(v, (int, float)) and math.isfinite(v) for v in values):
                raise ValueError('Walkthrough requires finite measured scores')
            instances.append({k: row[k] for k in ('sample', 'scene', 'raw_psnr_db', 'srgb_psnr_db', 'srgb_ssim')}
                             | {'raw_delta_db': row['raw_psnr_db'] - ref['raw_psnr_db']})
        mean_gain = scene_average(instances, 'raw_delta_db')['mean']
        worst_raw = min(instances, key=lambda r: r['raw_delta_db'])
        worst_rendered = min(instances, key=lambda r: r['srgb_psnr_db'])
        gates = {'mean_raw_gain': mean_gain >= GATES['mean_raw_gain_db_min'],
                 'individual_raw_regression': worst_raw['raw_delta_db'] >= GATES['individual_raw_delta_db_min'],
                 'minimum_rendered_psnr': worst_rendered['srgb_psnr_db'] >= GATES['rendered_psnr_db_min']}
        evaluation[method] = {
            'config': default_config() | results['frozen_denoisers'][method],
            'mean_raw_gain_db': mean_gain,
            'mean_rendered_psnr_db': scene_average(instances, 'srgb_psnr_db')['mean'],
            'worst_raw_delta': worst_raw, 'worst_rendered': worst_rendered,
            'instances': instances, 'gates': gates, 'numerical_gates_pass': all(gates.values()),
            'release_decision': 'hold',
            'unverified_gates': ['documented visual review', 'target-device performance', 'camera calibration'],
        }
    return {'thresholds_are_illustrative': True, 'thresholds_chosen_after_source_study': True,
            'thresholds': GATES.copy(),
            'tuning': [{'config': r['config'], 'score_raw_psnr_db': r['score']} for r in results['tuning']],
            'evaluation': evaluation}


def main():
    source = ROOT / 'reports/results.json'
    results = json.loads(source.read_text(encoding='utf-8'))
    evidence = summarize(results)
    evidence.update(source_report='reports/results.json', source_report_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
                    source_experiment_revision=results['source_revision'],
                    derivation_script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                    provenance='Derived from the published study; no new measurements. Display scores are encoded sRGB, with a fixed reference renderer.')
    presets = {'identity': default_config(), **{k: v['config'] for k, v in evidence['evaluation'].items()}}
    presets['sharpened'] = presets['bilateral'] | {'sharpen': 1.5}
    output = ROOT / 'reports'
    for name, config in presets.items():
        (output / f'tuning-{name}.json').write_text(json.dumps(config, indent=2) + '\n', encoding='utf-8')
    evidence['launch_urls'] = {f'{sample}/{name}': '../index.html?' + urlencode({
        'sample': sample, 'config': json.dumps(config, separators=(',', ':'))})
        for sample in ('siddcc-0019', 'siddcc-0076', 'siddcc-0090') for name, config in presets.items()}
    (output / 'tuning-walkthrough.json').write_text(json.dumps(evidence, indent=2, allow_nan=False) + '\n', encoding='utf-8')

    os.environ.setdefault('MPLCONFIGDIR', str(ROOT / '.cache/matplotlib'))
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    import numpy as np

    fig, axes = plt.subplots(1, 2, figsize=(12, 4.8))
    for spatial, color in ((.5, '#367da0'), (1., '#b65736')):
        candidates = [r for r in evidence['tuning'] if r['config']['denoise'] == 'bilateral'
                      and r['config']['noise_spatial'] == spatial]
        axes[0].plot([r['config']['noise_sigma'] for r in candidates], [r['score_raw_psnr_db'] for r in candidates],
                     'o-', color=color, label=f'Spatial sigma {spatial:g}')
    axes[0].set(xlabel='Bilateral range sigma (normalized RAW)', ylabel='Tuning RAW PSNR (dB)',
                title='Select using tuning scenes 001 / 002')
    axes[0].legend(frameon=False)
    axes[0].text(.98, .04, 'Winner sits on both search boundaries.\nThis does not locate a global optimum.',
                 transform=axes[0].transAxes, ha='right', fontsize=9)
    positions = np.arange(6)
    for method, shift, color in (('gaussian', -.19, '#367da0'), ('bilateral', .19, '#b65736')):
        instances = evidence['evaluation'][method]['instances']
        axes[1].bar(positions + shift, [r['raw_delta_db'] for r in instances], width=.36, color=color, label=method.title())
    axes[1].axhline(0, color='#333333', lw=.8)
    axes[1].axhline(-1, color='#a52e46', ls='--', lw=1, label='Illustrative regression limit')
    axes[1].set_xticks(positions, [r['sample'].replace('siddcc-', '') for r in instances])
    axes[1].set(xlabel='Held-out instance (scenes 003 / 004)', ylabel='RAW PSNR change versus identity (dB)',
                title='Validate every instance, not only the mean')
    axes[1].legend(frameon=False, fontsize=8)
    fig.text(.5, .015, 'Actual frozen study measurements. Threshold is a teaching example defined after the study.', ha='center', fontsize=9)
    fig.tight_layout(rect=[0, .045, 1, 1])
    fig.savefig(output / 'tuning-walkthrough.png', dpi=150)
    plt.close(fig)
    print(json.dumps({name: {'mean_raw_gain_db': row['mean_raw_gain_db'],
                            'worst_raw_delta_db': row['worst_raw_delta']['raw_delta_db'],
                            'minimum_rendered_psnr_db': row['worst_rendered']['srgb_psnr_db'],
                            'gates': row['gates']} for name, row in evidence['evaluation'].items()}))


if __name__ == '__main__':
    main()
