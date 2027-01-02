"""Make the data-profiling charts used in report.pdf (dark green report theme).

Run from the repo root:

    python reports/make_profiling_figures.py

Reads data/flattened-data.csv (the same file 03-data-profiling.ipynb profiles)
and saves PNGs to reports/figures/profiling-*.png.
"""
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT))  # utilities.py is in the repo root
from utilities import load_data, without_uk_parts  # noqa: E402

FIG_DIR = ROOT / 'reports' / 'figures'
FIG_DIR.mkdir(parents=True, exist_ok=True)

# dark green theme, shared with build_report.py
GREEN_900 = '#0b3d2e'
GREEN_700 = '#1b5e3f'
GREEN_500 = '#2e8b57'
GREEN_300 = '#7fbf95'
GREEN_100 = '#d7ecdf'
TEXT = '#1f2a24'

plt.rcParams.update({
    'figure.dpi': 110, 'savefig.dpi': 200, 'font.size': 10,
    'axes.edgecolor': '#b5c7bc', 'axes.labelcolor': TEXT, 'axes.titleweight': 'bold',
    'axes.titlesize': 12, 'axes.titlecolor': GREEN_900, 'axes.spines.top': False,
    'axes.spines.right': False, 'axes.grid': True, 'axes.axisbelow': True, 'grid.color': '#e4ece7',
    'xtick.color': TEXT, 'ytick.color': TEXT, 'legend.frameon': False,
})

df = load_data(ROOT / 'data' / 'flattened-data.csv')


def save(fig, name):
    fig.savefig(FIG_DIR / f'{name}.png', bbox_inches='tight')
    plt.close(fig)


# 1. missing values per column
missing = (df.isna().mean() * 100)
missing = missing[missing > 0].sort_values()
fig, ax = plt.subplots(figsize=(9, 9))
bar_colors = [GREEN_900 if v >= 30 else GREEN_500 if v >= 5 else GREEN_300 for v in missing]
ax.barh(missing.index, missing.values, color=bar_colors, height=0.75)
for y, v in enumerate(missing.values):
    ax.text(v + 0.8, y, f'{v:.1f}%  ({round(v * len(df) / 100)})', va='center', fontsize=7.5, color=TEXT)
ax.set_xlim(0, 95)
ax.set_xlabel('% of the 258 rows that are missing (count in brackets)')
ax.set_title(f'Missing values: {len(missing)} of {df.shape[1]} columns have gaps')
ax.tick_params(axis='y', labelsize=8)
ax.grid(axis='y', visible=False)
save(fig, 'profiling-missing-values')

# the UK already includes its 4 constituent countries, so the other charts leave them out
df = without_uk_parts(df)

# 2. log histograms of population and area
fig, axes = plt.subplots(1, 2, figsize=(11, 4))
pop = df.loc[df['population'] > 0, 'population']
axes[0].hist(np.log10(pop), bins=22, color=GREEN_500, edgecolor='white')
axes[0].axvline(np.log10(df['population'].median()), color=GREEN_900, linestyle='--', linewidth=1.5,
                label=f'median {df["population"].median() / 1e6:.1f} M')
axes[0].axvline(np.log10(df['population'].mean()), color=GREEN_300, linestyle=':', linewidth=2,
                label=f'mean {df["population"].mean() / 1e6:.1f} M')
axes[0].set(title='Population (log10, population > 0)', xlabel='log10(population)', ylabel='Entities')
axes[0].legend()
axes[1].hist(np.log10(df['area_km']), bins=22, color=GREEN_700, edgecolor='white')
axes[1].axvline(np.log10(df['area_km'].median()), color=GREEN_900, linestyle='--', linewidth=1.5,
                label=f'median {df["area_km"].median():,.0f} km²')
axes[1].axvline(np.log10(df['area_km'].mean()), color=GREEN_300, linestyle=':', linewidth=2,
                label=f'mean {df["area_km"].mean():,.0f} km²')
axes[1].set(title='Area (log10)', xlabel='log10(area in km²)')
axes[1].legend()
plt.tight_layout()
save(fig, 'profiling-distributions')

# 3. regions: entities (sovereign vs not) and share of population
rs = df.groupby('region').agg(entities=('common_name', 'count'), sovereign=('sovereign', 'sum'),
                              population=('population', 'sum')).sort_values('entities', ascending=False)
rs['non_sovereign'] = rs['entities'] - rs['sovereign']
rs['pop_share'] = rs['population'] / rs['population'].sum() * 100
fig, axes = plt.subplots(1, 2, figsize=(11, 4))
axes[0].bar(rs.index, rs['sovereign'], color=GREEN_700, label='Sovereign')
axes[0].bar(rs.index, rs['non_sovereign'], bottom=rs['sovereign'], color=GREEN_300, label='Non-sovereign')
for x, total in enumerate(rs['entities']):
    axes[0].text(x, total + 1, str(total), ha='center', fontsize=9, color=TEXT)
axes[0].set(title='Entities per region', ylabel='Entities')
axes[0].legend()
bars = axes[1].bar(rs.index, rs['pop_share'], color=GREEN_500)
axes[1].bar_label(bars, fmt='%.1f%%', fontsize=9, color=TEXT)
axes[1].set(title='Share of total population', ylabel='%')
for ax in axes:
    ax.tick_params(axis='x', rotation=20)
    ax.grid(axis='x', visible=False)
plt.tight_layout()
save(fig, 'profiling-regions')

# 4. categorical attributes
cols = ['driving_side', 'measurement_system', 'temperature_scale', 'start_of_week']
fig, axes = plt.subplots(1, 4, figsize=(13, 3.4))
for ax, col in zip(axes, cols):
    counts = df[col].value_counts()
    bars = ax.bar(counts.index.str.capitalize(), counts.values,
                  color=[GREEN_700, GREEN_300, GREEN_100][:len(counts)], edgecolor=GREEN_700, linewidth=0.6)
    ax.bar_label(bars, fontsize=9, color=TEXT)
    ax.set_title(col.replace('_', ' ').capitalize(), fontsize=11)
    ax.set_ylim(0, 275)
    ax.grid(axis='x', visible=False)
axes[0].set_ylabel('Entities')
plt.tight_layout()
save(fig, 'profiling-categoricals')

# 5. memberships in international organisations
bloc_cols = ['un_member', 'commonwealth', 'african_union', 'oecd', 'schengen', 'eu', 'nato', 'eurozone',
             'arab_league', 'g20', 'opec', 'asean', 'brics', 'g7']
blocs = df[bloc_cols].sum().sort_values()
fig, ax = plt.subplots(figsize=(9, 4.2))
bars = ax.barh([c.replace('_', ' ').upper() if len(c) <= 5 else c.replace('_', ' ').title() for c in blocs.index],
               blocs.values, color=GREEN_500)
ax.bar_label(bars, padding=3, fontsize=9, color=TEXT)
ax.set(title='Members of international organisations', xlabel='Entities')
ax.grid(axis='y', visible=False)
save(fig, 'profiling-memberships')

print('Saved profiling figures to', FIG_DIR)
