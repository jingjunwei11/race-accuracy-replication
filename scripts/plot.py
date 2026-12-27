"""Reproduce the three print figures from the measured CSV files."""
import os
from decimal import Decimal, ROUND_HALF_UP
from statistics import median
from metrics import L, R, ROOT, index, read

os.environ.setdefault('MPLCONFIGDIR', str(ROOT / '.cache' / 'matplotlib'))
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from chart_font import song_family

OUT = R / 'figures'
OUT.mkdir(exist_ok=True, parents=True)
INK = '#161616'
GRAY = '#666666'
DASH = (0, (3.5, 2.2))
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


def cav():
    rows = read(L / 'faial' / 'cav14.csv')
    fig, axes = plt.subplots(1, 2, figsize=(6.3, 2.18), sharey=True)
    fig.subplots_adjust(left=.098, bottom=.245, right=.99, top=.96, wspace=.094)
    panels = [('time_s', 1, 8, 2, '(a)  分析时间 (s)', 's'),
              ('rss_kib', 1024, 400, 100, '(b)  峰值常驻内存 (MiB)', 'MiB')]
    for ax, (key, scale, xmax, gap, label, unit) in zip(axes, panels):
        data = sorted(Decimal(row[key]) / scale for row in rows)
        mid = median(data)
        cutoff = float(mid)
        upper = max(xmax, int(float(data[-1]) / gap + 1) * gap)
        x = [0, *map(float, data), upper]
        y = [0, *np.arange(1, len(data) + 1) * 100 / len(data), 100]
        ax.step(x, y, where='post', color=INK, lw=1.03, clip_on=False, zorder=3)
        ax.plot([0, cutoff, cutoff], [50, 50, 0], ls=DASH, lw=.63, color=GRAY)
        ax.plot(cutoff, 50, 'o', color=INK, ms=3.2, zorder=4)
        value = mid.quantize(Decimal('.01'), rounding=ROUND_HALF_UP)
        ax.annotate(f'中位数 {value} {unit}', (cutoff, 50), xytext=(7, -6),
                    textcoords='offset points', va='top', fontsize=9)
        ax.set_yticks([0, 25, 50, 75, 100])
        ax.set_xticks(np.arange(0, upper + .01, gap))
        ax.set(xlim=(0, upper), ylim=(0, 103), xlabel=label)
        ax.tick_params(top=True, right=True)
    axes[0].set_ylabel('累计内核比例 (%)')
    save(fig, 'faial-cost')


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


def core():
    table = read(R / 'goblint' / 'table2.csv')
    programs = [r['program'] for r in table if r['mode'] == 'base']
    panels = [('once', '(a)  一次性初始化'), ('barriers', '(b)  屏障'), ('locked', '(c)  持锁创建')]
    fig, axes = plt.subplots(1, 3, figsize=(6.3, 2.5), sharey=True)
    fig.subplots_adjust(top=.89, bottom=.23, left=.082, right=.986, wspace=.117)
    y = np.arange(len(programs))[::-1]
    # Stagger two observations within the row to retain both at equal x.
    dy = .18
    for ax, (mode, label) in zip(axes, panels):
        rows = index([r for r in table if r['mode'] == mode], 'program')
        x1 = np.array([float(rows[k]['paper_overhead']) for k in programs])
        x2 = np.array([float(rows[k]['observed_overhead']) for k in programs])
        if not np.isfinite([x1, x2]).all():
            raise ValueError('Incomplete timing data')
        ax.axvline(0, color=GRAY, linestyle=DASH, lw=.55)
        ax.plot([x1, x2], [y + dy, y - dy], color=GRAY, lw=.55, zorder=2)
        ax.plot(x1, y + dy, 'o', mfc='white', mec=INK, mew=.7, ms=3.65, label='原文', zorder=3)
        ax.plot(x2, y - dy, 'o', mfc=INK, mec=INK, mew=.4, ms=3.15, label='本次复现', zorder=4)
        ax.set_yticks(y, programs)
        ax.set_ylim(-.63, len(y) - .37)
        ax.set_xticks([0, 10, 20, 30])
        ax.set_xlim(min(-5, min(x1.min(), x2.min()) - 1), max(34, max(x1.max(), x2.max()) + 1))
        ax.tick_params(axis='y', length=0)
        ax.tick_params(axis='x', top=True)
        ax.set_xlabel(label)
    fig.legend(*axes[0].get_legend_handles_labels(), loc='upper center', ncol=2, bbox_to_anchor=(.53, .996))
    fig.text(.534, .01, '相对基础配置的耗时变化 (%)', ha='center', va='bottom')
    save(fig, 'coreutils')


if __name__ == '__main__':
    cav()
    decisions()
    core()
