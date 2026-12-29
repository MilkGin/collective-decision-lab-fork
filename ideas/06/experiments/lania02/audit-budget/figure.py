"""Regenerate the two-panel vector figure from the committed aggregate tables."""
import argparse
import csv
import math
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


def load(path):
    with path.open(encoding='utf8', newline='') as f:
        return [r for r in csv.DictReader(f) if r['history'] == 'equal_task']


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--tables', type=Path, default=Path(__file__).resolve().parent)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    rows = load(args.tables / 'audit_budget.csv')
    base, = load(args.tables / 'baselines.csv')
    ink, muted = '#182f46', '#39536a'
    plt.rcParams.update({
        'pdf.fonttype': 42, 'font.size': 8.2, 'text.color': ink,
        'axes.labelcolor': muted, 'axes.titleweight': 'bold', 'axes.titlesize': 9,
        'xtick.color': muted, 'ytick.color': muted, 'axes.spines.top': False,
        'axes.spines.right': False, 'axes.edgecolor': '#ccd5da',
        'axes.titlelocation': 'left', 'axes.titlepad': 9,
        'legend.frameon': True, 'legend.edgecolor': 'none', 'legend.framealpha': 1, 'axes.axisbelow': True,
    })
    fig, axes = plt.subplots(1, 2, figsize=(6.6, 2.88), sharey=True)
    fig.subplots_adjust(wspace=.11, left=.096, right=.986, top=.87, bottom=.2)
    panels = [('coin', 'A   No prior ranking', 'coin_pct', 'Fair coin'),
              ('keep_tie', 'B   Cross-task ranking', 'keep_pct', 'Keep incumbent')]
    styles = [('random', '#285eaa', 'Uniform', 's'),
              ('conflict', '#007567', 'Disagreements', 'o')]
    for i, (ax, (suffix, title, key, label)) in enumerate(zip(axes, panels)):
        ax.set_title(title)
        ax.grid(axis='y', color='#dee6ea', linewidth=.6)
        for prefix, color, legend, marker in styles:
            subset = [r for r in rows if r['policy'] == prefix + '_' + suffix]
            x = [int(r['labels']) for r in subset]
            y = [float(r['mean_accuracy_pct']) for r in subset]
            ax.plot(x, y, '-', marker=marker, lw=1.25, ms=3.7, color=color, label=legend)
        ax.axhline(float(base[key]), ls='--', color='#b74c24', lw=1.15, label=label)
        ax.set_xscale('log')
        ticks = [b for b in x if b <= max(x) / 1.6 or b == max(x)]
        ax.set_xticks(ticks, ticks)
        ax.minorticks_off()
        ax.set_xlabel('Labels per pair (log scale)')
        ax.legend(loc='lower right' if i else 'upper left', fontsize=7.5, labelspacing=.35)
    axes[0].set_ylabel('Held-out accuracy (%)')
    axes[0].margins(y=.095)
    lo, hi = axes[0].get_ylim()
    axes[0].set_yticks(range(math.ceil(lo), math.floor(hi)+1))
    args.out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(args.out, format='pdf', metadata={'CreationDate': None, 'ModDate': None})
    plt.close(fig)


if __name__ == '__main__':
    main()
