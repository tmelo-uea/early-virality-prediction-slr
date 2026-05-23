#!/usr/bin/env python3
"""Generate all figures for article.tex."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch
import numpy as np

plt.rcParams.update({
    'font.family': 'serif',
    'font.size': 9,
    'pdf.fonttype': 42,
    'ps.fonttype': 42,
    'axes.linewidth': 0.8,
    'xtick.major.width': 0.7,
    'ytick.major.width': 0.7,
})

# ─── Helpers ─────────────────────────────────────────────────────────────────

def fbox(ax, cx, cy, w, h, text, fc, ec, fs=8):
    r = FancyBboxPatch((cx - w/2, cy - h/2), w, h,
                       boxstyle='round,pad=0.015',
                       facecolor=fc, edgecolor=ec, linewidth=0.8, zorder=2)
    ax.add_patch(r)
    ax.text(cx, cy, text, ha='center', va='center', fontsize=fs,
            multialignment='center', zorder=3, linespacing=1.4)

def arr_down(ax, cx, y1, y2):
    ax.annotate('', xy=(cx, y2 + 0.005), xytext=(cx, y1 - 0.005),
                arrowprops=dict(arrowstyle='->', color='#374151', lw=0.9), zorder=1)

def arr_right(ax, x1, y, x2):
    ax.annotate('', xy=(x2 - 0.005, y), xytext=(x1 + 0.005, y),
                arrowprops=dict(arrowstyle='->', color='#374151', lw=0.9), zorder=1)

# ─── Figure 1: PRISMA 2020 Flow Diagram ──────────────────────────────────────

fig1, ax1 = plt.subplots(figsize=(6.2, 8.2))
ax1.set_xlim(0, 1)
ax1.set_ylim(0, 1)
ax1.axis('off')

# geometry
XM = 0.38   # centre x main boxes
XE = 0.84   # centre x exclusion boxes
WM = 0.54   # width main
WE = 0.27   # width exclusion
BH = 0.092  # box height (regular)
BH_ID = 0.115  # identification box (3 lines)

# y-positions (top of main flow)
Y = [0.93, 0.775, 0.625, 0.475, 0.325, 0.135]
PHASES = ['Identification', 'De-duplication', 'Pre-screening',
          'Phase 1', 'Phase 2', 'Included']
PHASE_X = 0.045

# phase labels (rotated vertical to avoid clashing with the flow boxes)
for y, ph in zip(Y, PHASES):
    ax1.text(PHASE_X, y, ph, ha='center', va='center', fontsize=6.4,
             fontweight='bold', color='#1e3a5f', rotation=90,
             bbox=dict(boxstyle='round,pad=0.25', facecolor='#e2e8f0',
                       edgecolor='#94a3b8', linewidth=0.6))

# --- box 0: identification ---
fbox(ax1, XM, Y[0], WM, BH_ID,
     'Records identified from database search\n'
     'Scopus ($n=285$)  ·  WoS ($n=128$)  ·  IEEE Xplore ($n=25$)\n'
     'Total records identified: $n=438$',
     fc='#dbeafe', ec='#2563eb', fs=6.7)
arr_down(ax1, XM, Y[0] - BH_ID/2, Y[1] + BH/2)

# --- box 1: de-duplication ---
fbox(ax1, XM, Y[1], WM, BH,
     'Records after duplicate removal\n$n = 306$',
     fc='#dcfce7', ec='#16a34a', fs=7.5)
fbox(ax1, XE, Y[1], WE, BH,
     'Duplicate records\nremoved\n$n = 132$',
     fc='#fef2f2', ec='#dc2626', fs=7.0)
arr_right(ax1, XM + WM/2, Y[1], XE - WE/2)
arr_down(ax1, XM, Y[1] - BH/2, Y[2] + BH/2)

# --- box 2: pre-screening ---
fbox(ax1, XM, Y[2], WM, BH,
     'Records after pre-screening\n$n = 288$',
     fc='#dcfce7', ec='#16a34a', fs=7.5)
fbox(ax1, XE, Y[2], WE, BH,
     'Excluded $n = 18$\n(epidemiological context;\nout of period)',
     fc='#fef2f2', ec='#dc2626', fs=6.8)
arr_right(ax1, XM + WM/2, Y[2], XE - WE/2)
arr_down(ax1, XM, Y[2] - BH/2, Y[3] + BH/2)

# --- box 3: phase 1 screening ---
fbox(ax1, XM, Y[3], WM, BH,
     'Screened — Phase 1\n(title, abstract, keywords)\n'
     '$n = 288$ screened  →  $n = 197$ advance',
     fc='#dcfce7', ec='#16a34a', fs=7.2)
fbox(ax1, XE, Y[3], WE, BH,
     'Records excluded\n$n = 91$',
     fc='#fef2f2', ec='#dc2626', fs=7.3)
arr_right(ax1, XM + WM/2, Y[3], XE - WE/2)
arr_down(ax1, XM, Y[3] - BH/2, Y[4] + BH/2)

# --- box 4: phase 2 eligibility ---
fbox(ax1, XM, Y[4], WM, BH,
     'Evaluated — Phase 2\n(extended abstract, full criteria)\n'
     '$n = 197$ evaluated  →  $n = 159$ retained',
     fc='#dcfce7', ec='#16a34a', fs=7.2)
fbox(ax1, XE, Y[4], WE, BH,
     'Records excluded\n$n = 38$',
     fc='#fef2f2', ec='#dc2626', fs=7.3)
arr_right(ax1, XM + WM/2, Y[4], XE - WE/2)
arr_down(ax1, XM, Y[4] - BH/2, Y[5] + BH/2)

# --- box 5: included ---
fbox(ax1, XM, Y[5], WM, BH,
     'Studies included in synthesis\n$n = 159$',
     fc='#fef9c3', ec='#ca8a04', fs=9)

fig1.savefig('fig_prisma.pdf', bbox_inches='tight', dpi=300)
plt.close(fig1)
print('fig_prisma.pdf  OK')

# ─── Figure 2: Articles per year ─────────────────────────────────────────────

years  = list(range(2015, 2026))
counts = [12, 14, 16, 16, 9, 13, 13, 14, 22, 11, 19]

colors = ['#93c5fd' if y < 2023 else '#2563eb' for y in years]
# era shading
era_spans = [(2015, 2017, '#fef9c3', 'Era 1'),
             (2018, 2022, '#dcfce7', 'Era 2'),
             (2023, 2025, '#dbeafe', 'Era 3')]

fig2, ax2 = plt.subplots(figsize=(6.0, 3.4))

for x0, x1, clr, lbl in era_spans:
    ax2.axvspan(x0 - 0.5, x1 + 0.5, alpha=0.35, color=clr, zorder=0, label=lbl)

bars = ax2.bar(years, counts, color='#3b82f6', edgecolor='white',
               linewidth=0.5, width=0.7, zorder=2)

for bar, val in zip(bars, counts):
    ax2.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.3,
             str(val), ha='center', va='bottom', fontsize=7.5, color='#1e3a5f')

ax2.set_xlabel('Year', fontsize=9)
ax2.set_ylabel('Number of articles', fontsize=9)
ax2.set_xticks(years)
ax2.set_xticklabels([str(y) for y in years], fontsize=8)
ax2.set_ylim(0, 27)
ax2.spines['top'].set_visible(False)
ax2.spines['right'].set_visible(False)

legend_patches = [mpatches.Patch(facecolor=c, alpha=0.5, edgecolor='#9ca3af', label=l)
                  for _, _, c, l in era_spans]
ax2.legend(handles=legend_patches, fontsize=7.5, loc='upper left',
           framealpha=0.8, edgecolor='#d1d5db')

# era labels
ax2.text(2016, 24.5, 'Era 1\nFeature Eng.', ha='center', fontsize=7, color='#78350f')
ax2.text(2020, 24.5, 'Era 2\nDeep Learning', ha='center', fontsize=7, color='#166534')
ax2.text(2024, 24.5, 'Era 3\nGNN / LLM', ha='center', fontsize=7, color='#1e40af')

fig2.tight_layout()
fig2.savefig('fig_yearly.pdf', bbox_inches='tight', dpi=300)
plt.close(fig2)
print('fig_yearly.pdf  OK')

# ─── Figure 3: Stacked bar chart — approach evolution ────────────────────────

periods = ['2015–17\n($n=42$)', '2018–20\n($n=38$)', '2021–22\n($n=27$)', '2023–25\n($n=52$)']
approaches = ['Feature-based ML', 'Deep Learning', 'GNN', 'Hawkes/PP', 'LLM', 'Math./Stat.', 'Other']

data = np.array([
    [20,  9,  7, 13],   # Feature-based ML
    [ 4, 11,  7, 10],   # Deep Learning
    [ 0,  1,  7, 17],   # GNN
    [ 6,  8,  4,  3],   # Hawkes/PP
    [ 0,  0,  2,  8],   # LLM
    [ 8,  4,  0,  0],   # Math/Stat
    [ 4,  5,  0,  1],   # Other
])
totals = data.sum(axis=0)  # [42, 38, 27, 52]

# convert to percentages
pct = data / totals[np.newaxis, :] * 100

palette = ['#3b82f6', '#22c55e', '#ef4444', '#a855f7', '#f59e0b', '#06b6d4', '#9ca3af']
x = np.arange(len(periods))
width = 0.55

fig3, ax3 = plt.subplots(figsize=(6.0, 3.8))

bottoms = np.zeros(len(periods))
bars_list = []
for i, (approach, color) in enumerate(zip(approaches, palette)):
    b = ax3.bar(x, pct[i], width, bottom=bottoms, color=color,
                label=approach, edgecolor='white', linewidth=0.4)
    bars_list.append(b)
    # label if large enough
    for j, (rect, val) in enumerate(zip(b, pct[i])):
        if val >= 6:
            ax3.text(rect.get_x() + rect.get_width()/2,
                     bottoms[j] + val/2,
                     f'{val:.0f}%', ha='center', va='center',
                     fontsize=6.5, color='white', fontweight='bold')
    bottoms += pct[i]

ax3.set_xticks(x)
ax3.set_xticklabels(periods, fontsize=8.5)
ax3.set_ylabel('Proportion of articles (%)', fontsize=9)
ax3.set_ylim(0, 105)
ax3.spines['top'].set_visible(False)
ax3.spines['right'].set_visible(False)
ax3.legend(loc='upper left', fontsize=7, framealpha=0.9,
           edgecolor='#d1d5db', ncol=2, bbox_to_anchor=(0.01, 0.99))

# era line
for lx, label in [(0, 'Era 1'), (1, 'Era 2'), (2.5, 'Era 3')]:
    ax3.text(lx, 103, label, ha='center', fontsize=7.5, color='#374151', fontstyle='italic')

fig3.tight_layout()
fig3.savefig('fig_evolution.pdf', bbox_inches='tight', dpi=300)
plt.close(fig3)
print('fig_evolution.pdf  OK')
