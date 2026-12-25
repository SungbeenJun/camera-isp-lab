"""Reproduce the worked black-offset lesson using actual bundled Bayer data.

No image or noise is synthesized. The offset is an intentional processing
perturbation relative to metadata, not an estimate of the sensor's true black.
"""
from pathlib import Path
import hashlib
import json
import os
import platform
import subprocess

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('MPLCONFIGDIR', str(ROOT / '.cache/matplotlib'))
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from isp_lab.core import process
from isp_lab.data import read_bundle
from isp_lab.experiments import roi


def main():
    offset = .002
    baseline_config = {'exposure_ev': 2}
    rows = []
    for sample in ['pixls-880', 'pixls-1035', 'pixls-2249']:
        raw, metadata = read_bundle(ROOT / 'data/samples' / sample)
        baseline = process(raw, metadata, baseline_config)
        changed = process(raw, metadata, {**baseline_config, 'black_offset': offset})
        gain = process(raw, metadata, {'exposure_ev': 2 + float(np.log2(1.2))})
        region = roi(metadata, raw.shape)
        signal = baseline['stages']['normalized'][region]
        shifted = changed['stages']['normalized'][region]
        green = np.zeros(signal.shape, dtype=bool)
        for i, color in enumerate(metadata['pattern']):
            if color == 'G':
                green[i // 2::2, i % 2::2] = True
        values, shifted_values = signal[green], shifted[green]
        order = np.argsort(values, kind='stable')
        n = values.size
        groups = [order[:n // 5], order[2 * n // 5:3 * n // 5], order[4 * n // 5:]]
        bands = []
        for name, indices in zip(['lowest fifth', 'middle fifth', 'highest fifth'], groups):
            before, after = float(values[indices].mean()), float(shifted_values[indices].mean())
            bands.append({'band': name, 'samples': int(indices.size), 'before_mean': before,
                          'after_mean': after, 'absolute_change': after - before,
                          'relative_change_pct': 100 * (after - before) / before})
        rgb_delta = changed['stages']['exposed'][region] - baseline['stages']['exposed'][region]
        prediction = -offset * 4 * (np.asarray(metadata['camera_to_srgb']) @ metadata['white_balance'])
        offset_error = float(np.max(np.abs(rgb_delta - prediction)))
        gain_error = float(np.max(np.abs(gain['stages']['exposed'][region]
                                        - 1.2 * baseline['stages']['exposed'][region])))
        # Actual arrays must obey the stated model, not just the saved averages.
        np.testing.assert_allclose(shifted - signal, -offset, rtol=0, atol=1e-14)
        assert offset_error < 1e-12, 'The configured pipeline no longer satisfies the linear offset model'
        assert gain_error < 1e-12, 'The configured pipeline no longer satisfies the digital-gain model'
        rows.append({'sample': sample, 'camera': metadata['camera'], 'payload_sha256': metadata['payload_sha256'],
                     'source_url': metadata['source_url'], 'bands': bands,
                     'linear_rgb_delta_mean': rgb_delta.mean(axis=(0, 1)).tolist(),
                     'linear_rgb_delta_prediction': prediction.tolist(),
                     'max_offset_model_error': offset_error, 'max_gain_model_error': gain_error})
    sources = [Path(__file__), ROOT / 'src/isp_lab/core.py', ROOT / 'src/isp_lab/data.py',
               ROOT / 'src/isp_lab/experiments.py']
    evidence = {
        'source_revision': subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(),
        'source_dirty': bool(subprocess.check_output(['git', 'status', '--porcelain'], cwd=ROOT, text=True).strip()),
        'implementation_sha256': {p.relative_to(ROOT).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest() for p in sources},
        'python': platform.python_version(), 'numpy': np.__version__,
        'baseline_config': baseline['config'], 'changed_config': changed['config'],
        'gain_config': gain['config'], 'offset_normalized_white_range': offset,
        'protocol': '512x512 interior; measured green sites sorted once by baseline normalized value. Rank bands [0,.2), [.4,.6), [.8,1], integer boundaries; groups fixed for the changed run.',
        'limits': 'Signal bands contain scene structure; they are not noise estimates. Baseline metadata is not calibrated truth. Model checks apply before clipping, with filters/tone/sharpen off. No sensor parameters are estimated.',
        'samples': rows,
    }
    output = ROOT / 'reports'
    (output / 'black-level-case.json').write_text(json.dumps(evidence, indent=2, allow_nan=False) + '\n', encoding='utf-8')
    plt.rcParams.update({'font.size': 11, 'figure.facecolor': '#f5f7f5', 'axes.facecolor': '#f5f7f5',
                         'axes.spines.top': False, 'axes.spines.right': False})
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.8), gridspec_kw={'width_ratios': [1.25, 1]})
    positions = np.arange(3)
    for index, (row, label, color) in enumerate(zip(rows, ['Panasonic GF1', 'Canon 550D', 'Nikon D700'], ['#247359', '#3e67a1', '#aa6329'])):
        values = [-band['relative_change_pct'] for band in row['bands']]
        bars = axes[0].bar(positions + (index - 1) * .25, values, .23, label=label, color=color)
        axes[0].bar_label(bars, fmt='%.1f', fontsize=9, padding=3)
    axes[0].set(xticks=positions, xticklabels=['Lowest fifth', 'Middle fifth', 'Highest fifth'],
                ylabel='Reduction in mean green RAW signal (%)', ylim=(0, 62), title='Same subtraction, different relative damage')
    axes[0].legend(frameon=False, fontsize=9)
    axes[1].bar(['R', 'G', 'B'], rows[0]['linear_rgb_delta_mean'], color=['#bb5656', '#247359', '#3e67a1'], label='Measured')
    axes[1].scatter([0, 1, 2], rows[0]['linear_rgb_delta_prediction'], marker='x', s=65, color='#111111', zorder=3, label='Linear model')
    axes[1].axhline(0, color='#555555', lw=.8)
    axes[1].set(ylabel='Change in linear sRGB value', title='The common RAW error becomes unequal RGB')
    axes[1].legend(frameon=False, fontsize=9, loc='lower right')
    fig.suptitle('Extra black subtraction: 0.002 of the normalized white range', fontsize=15)
    fig.text(.5, .015, 'Real captures; fixed green-sample groups. Right: Panasonic GF1, +2 EV, before display clipping.', ha='center', fontsize=9)
    fig.tight_layout(rect=[0, .05, 1, .96])
    fig.savefig(output / 'black-level-case.png', dpi=150)
    plt.close(fig)
    print(json.dumps({'samples': len(rows), 'max_offset_model_error': max(r['max_offset_model_error'] for r in rows),
                      'max_gain_model_error': max(r['max_gain_model_error'] for r in rows),
                      'panasonic_relative_changes_pct': [b['relative_change_pct'] for b in rows[0]['bands']]}))


if __name__ == '__main__':
    main()
