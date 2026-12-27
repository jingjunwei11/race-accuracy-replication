"""Reproduce the verdict distribution from the measured CSV files."""
import os
from metrics import R, ROOT, index, read

os.environ.setdefault('MPLCONFIGDIR', str(ROOT / '.cache' / 'matplotlib'))
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from chart_font import song_family

OUT = R / 'figures'
OUT.mkdir(exist_ok=True, parents=True)
INK = '#161616'
mpl.rcParams.update({
    'font.family': ['STIXGeneral', song_family(__file__)],
    'mathtext.fontset': 'stix',
    'font.size': 10, 'axes.labelsize': 10, 'xtick.labelsize': 9, 'ytick.labelsize': 9,
    'axes.labelcolor': INK, 'axes.edgecolor': INK, 'text.color': INK,
    'axes.linewidth': .58, 'axes.grid': False, 'axes.axisbelow': True,
    'xtick.direction': 'in', 'ytick.direction': 'in', 'xtick.major.size': 2.7,
    'ytick.major.size': 2.7, 'xtick.major.width': .55, 'ytick.major.width': .55,
    'xtick.major.pad': 3.5, 'ytick.major.pad': 3.5, 'legend.fontsize': 9.5,
    'legend.frameon': False, 'legend.borderaxespad': 0, 'legend.borderpad': .1,
    'legend.handletextpad': .55, 'legend.handlelength': 1.45,
    'legend.columnspacing': 2.1, 'axes.labelpad': 4.5, 'hatch.linewidth': .5,
    'pdf.fonttype': 42, 'ps.fonttype': 42, 'savefig.facecolor': 'white',
})


def save(fig, name):
    kw = dict(bbox_inches='tight', pad_inches=.035)
    fig.savefig(OUT / (name + '.pdf'), metadata={'CreationDate': None, 'ModDate': None,
                'Creator': 'Matplotlib'}, **kw)
    fig.savefig(OUT / (name + '.png'), dpi=300, **kw)
    plt.close(fig)


def decisions():
    scores = index(read(R / 'summary.csv'), 'method')
    names = ['RacerF-under', 'RacerF-over', 'RacerF']
    styles = [('下近似', 'white', ''), ('上近似', 'white', '//////'), ('组合', '.30', '')]
    panels = [('a', '有竞争', ('tp', 'fn', 'unresolved_positive')),
              ('b', '无竞争', ('tn', 'fp', 'unresolved_negative'))]
    fig, axes = plt.subplots(1, 2, figsize=(6.3, 2.21), sharey=True)
    fig.subplots_adjust(left=.097, right=.99, top=.837, bottom=.241, wspace=.094)
    for ax, (tag, title, keys) in zip(axes, panels):
        counts = np.array([[int(scores[m][key]) for key in keys] for m in names])
        totals = counts.sum(axis=1)
        assert len(set(totals)) == 1
        n = totals[0]
        for i, (label, fill, hatch) in enumerate(styles):
            x = np.arange(3) + (i - 1) * .25
            y = counts[i] / n * 100
            bars = ax.bar(x, y, .218, facecolor=fill, edgecolor=INK, lw=.6,
                          hatch=hatch, label=label)
            ax.bar_label(bars, labels=[str(k) for k in counts[i]], padding=2.0, fontsize=8.6)
        ax.set(ylim=(0, 100), xlim=(-.48, 2.48), yticks=[0, 25, 50, 75, 100])
        ax.set_xticks([0, 1, 2], ['正确', '错误', '未决'])
        ax.tick_params(axis='x', length=0)
        ax.set_xlabel(f'({tag})  {title}  (n = {n})')
        ax.spines[['top', 'right']].set_visible(False)
    axes[0].set_ylabel('组内占比 (%)')
    fig.legend(*axes[0].get_legend_handles_labels(), loc='upper center', bbox_to_anchor=(.54, 1.015), ncol=3)
    save(fig, 'decisions')


if __name__ == '__main__':
    decisions()
