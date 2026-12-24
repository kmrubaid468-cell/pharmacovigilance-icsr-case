import os
import math
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

BASE_DATA = "/working_dir/c_7bc774c5df775fc1/user_uploaded_files/ttl=63d/user_uploaded"
INTER_DIR = "/working_dir/c_7bc774c5df775fc1/artifacts/file_generation/ttl=63d/intermediate"
CHART_DIR = os.path.join(INTER_DIR, "charts")
os.makedirs(CHART_DIR, exist_ok=True)

# Palette: Clinical Pharmacovigilance (Deep Plum + Teal + Amber + Slate)
PLUM = "#4C1D95"
PLUM_LIGHT = "#7C3AED"
TEAL = "#0F766E"
TEAL_LIGHT = "#14B8A6"
AMBER = "#B45309"
AMBER_LIGHT = "#F59E0B"
SLATE = "#475569"
SLATE_LIGHT = "#CBD5E1"
BG = "#FFFFFF"
RED = "#B91C1C"

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["DejaVu Sans", "Liberation Sans", "Calibri"],
    "font.size": 10.5,
    "axes.titlesize": 12.5,
    "axes.titleweight": "bold",
    "axes.labelsize": 10.5,
    "xtick.labelsize": 9.5,
    "ytick.labelsize": 9.5,
    "axes.edgecolor": "#CBD5E1",
    "axes.linewidth": 0.9,
})

df = pd.read_csv(f"{BASE_DATA}/kymzora_case_listing.csv")
exp = pd.read_csv(f"{BASE_DATA}/exposure_by_quarter.csv")
pan = df[df["event"] == "Pancreatitis"].copy()

# Quarterly aggregation
q_all = df.groupby("quarter_received").size().reset_index(name="all_reports")
q_pan = pan.groupby("quarter_received").size().reset_index(name="pancreatitis_total")
q_pan_05 = pan[pan["dose"] == "0.5 mg"].groupby("quarter_received").size().reset_index(name="pancreatitis_0_5mg")
q_pan_1 = pan[pan["dose"] == "1 mg"].groupby("quarter_received").size().reset_index(name="pancreatitis_1mg")

m = exp.merge(q_all, left_on="quarter", right_on="quarter_received", how="left").drop(columns="quarter_received")
for sub, col in [(q_pan, "pancreatitis_total"), (q_pan_05, "pancreatitis_0_5mg"), (q_pan_1, "pancreatitis_1mg")]:
    m = m.merge(sub, left_on="quarter", right_on="quarter_received", how="left").drop(columns="quarter_received")
    m[col] = m[col].fillna(0).astype(int)

m["pan_rate_per_10k_py"] = (m["pancreatitis_total"] / m["estimated_patient_years"] * 10000).round(2)
m["all_rate_per_10k_py"] = (m["all_reports"] / m["estimated_patient_years"] * 10000).round(2)
m["pan_pct_of_all"] = (m["pancreatitis_total"] / m["all_reports"] * 100).round(2)
m.to_csv(os.path.join(INTER_DIR, "summary_tables.csv"), index=False)

quarters = m["quarter"].tolist()
x = np.arange(len(quarters))

# --- CHART 1: Pancreatitis Reporting Rate per 10,000 Patient-Years ---
fig, ax = plt.subplots(figsize=(7.2, 4.0), dpi=200)
fig.patch.set_facecolor(BG)
ax.set_facecolor(BG)

ax.plot(x, m["pan_rate_per_10k_py"], marker="o", markersize=8, linewidth=2.6, color=PLUM, zorder=4, label="Pancreatitis rate")
ax.fill_between(x, m["pan_rate_per_10k_py"], color=PLUM_LIGHT, alpha=0.10, zorder=2)

# Pre-2026 baseline dashed line
pre_rate = m.loc[m["quarter"] < "2026-Q1", "pancreatitis_total"].sum() / m.loc[m["quarter"] < "2026-Q1", "estimated_patient_years"].sum() * 10000
ax.axhline(pre_rate, color=TEAL, linestyle="--", linewidth=1.4, zorder=3, label=f"Pre-2026 baseline ({pre_rate:.2f}/10k PY)")

# Markers for 1 mg launch and news story
ax.axvline(5, color=AMBER, linestyle=":", linewidth=1.6, zorder=2)
ax.text(5.05, 14.3, "1 mg dose\nlaunched", fontsize=8.5, color=AMBER, fontweight="bold", va="top")

ax.axvline(6, color=RED, linestyle=":", linewidth=1.6, zorder=2)
ax.text(6.05, 14.3, "News story\n(Q2 2026)", fontsize=8.5, color=RED, fontweight="bold", va="top")

for i, val in enumerate(m["pan_rate_per_10k_py"]):
    offset = 0.65 if i not in (5, 6) else 0.70
    ax.text(i, val + offset, f"{val:.2f}", ha="center", va="bottom", fontsize=9, fontweight="bold", color="#1E293B")

ax.set_xticks(x)
ax.set_xticklabels(quarters, rotation=0)
ax.set_ylim(0, 15.6)
ax.set_ylabel("Reports per 10,000 Patient-Years")
ax.set_title("Kymzora Pancreatitis Reporting Rate by Quarter", pad=12, color="#1E293B")
ax.grid(axis="y", color="#E2E8F0", linewidth=0.7, zorder=0)
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)
ax.legend(loc="upper left", frameon=True, facecolor="white", edgecolor="#E2E8F0", fontsize=9)
plt.tight_layout()
plt.savefig(os.path.join(CHART_DIR, "pancreatitis_rate_by_quarter.png"), dpi=200, bbox_inches="tight", facecolor=BG)
plt.close()

# --- CHART 2: Pancreatitis Case Counts by Quarter & Dose (Stacked Bar) ---
fig, ax = plt.subplots(figsize=(7.0, 3.9), dpi=200)
fig.patch.set_facecolor(BG)
ax.set_facecolor(BG)

b1 = ax.bar(x, m["pancreatitis_0_5mg"], width=0.58, color=TEAL, label="0.5 mg dose (n=12)", zorder=3)
b2 = ax.bar(x, m["pancreatitis_1mg"], width=0.58, bottom=m["pancreatitis_0_5mg"], color=PLUM, label="1 mg dose (n=22)", zorder=3)

for i, tot in enumerate(m["pancreatitis_total"]):
    if tot > 0:
        ax.text(i, tot + 0.35, f"{tot}", ha="center", va="bottom", fontsize=9.5, fontweight="bold", color="#1E293B")

ax.axvline(4.5, color=AMBER, linestyle=":", linewidth=1.4, zorder=2)
ax.text(4.55, 14.5, "1 mg introduced", fontsize=8.5, color=AMBER, fontweight="bold", va="top")

ax.set_xticks(x)
ax.set_xticklabels(quarters)
ax.set_ylim(0, 15.8)
ax.set_ylabel("Number of Pancreatitis Reports")
ax.set_title("Pancreatitis Case Counts by Quarter and Dose (n = 34)", pad=12, color="#1E293B")
ax.grid(axis="y", color="#E2E8F0", linewidth=0.7, zorder=0)
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)
ax.legend(loc="upper left", frameon=True, facecolor="white", edgecolor="#E2E8F0", fontsize=9)
plt.tight_layout()
plt.savefig(os.path.join(CHART_DIR, "pancreatitis_by_dose_and_quarter.png"), dpi=200, bbox_inches="tight", facecolor=BG)
plt.close()

# --- CHART 3: Time to Onset by Dose (Box + Strip Plot) ---
fig, ax = plt.subplots(figsize=(6.5, 3.6), dpi=200)
fig.patch.set_facecolor(BG)
ax.set_facecolor(BG)

tto_05 = pan.loc[pan["dose"] == "0.5 mg", "time_to_onset_days"].dropna().values
tto_1 = pan.loc[pan["dose"] == "1 mg", "time_to_onset_days"].dropna().values

bp = ax.boxplot(
    [tto_05, tto_1],
    vert=False,
    widths=0.45,
    patch_artist=True,
    medianprops=dict(color="white", linewidth=2.2),
    whiskerprops=dict(color=SLATE, linewidth=1.2),
    capprops=dict(color=SLATE, linewidth=1.2),
    flierprops=dict(marker="", markersize=0),
)
colors_bp = [TEAL, PLUM]
for patch, c in zip(bp["boxes"], colors_bp):
    patch.set_facecolor(c)
    patch.set_alpha(0.85)
    patch.set_edgecolor(c)

np.random.seed(42)
for idx, (vals, c) in enumerate([(tto_05, "#0D9488"), (tto_1, "#6D28D9")], start=1):
    jitter = np.random.uniform(-0.14, 0.14, size=len(vals))
    ax.scatter(vals, np.full_like(vals, idx) + jitter, color="#1E293B", s=26, alpha=0.75, zorder=5, edgecolors="white", linewidths=0.4)

ax.text(170, 1.33, "Median: 170.0 d\n(n=10 known)", ha="center", va="bottom", fontsize=8.8, color=TEAL, fontweight="bold")
ax.text(54.5, 2.33, "Median: 54.5 d\n(n=16 known)", ha="center", va="bottom", fontsize=8.8, color=PLUM, fontweight="bold")

ax.set_yticks([1, 2])
ax.set_yticklabels(["0.5 mg", "1 mg"], fontweight="bold")
ax.set_xlim(0, 215)
ax.set_ylim(0.5, 2.65)
ax.set_xlabel("Time to Onset (Days)")
ax.set_title("Time to Onset of Pancreatitis by Dose (26 of 34 Cases Reported)", pad=12, color="#1E293B")
ax.grid(axis="x", color="#E2E8F0", linewidth=0.7, zorder=0)
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)
plt.tight_layout()
plt.savefig(os.path.join(CHART_DIR, "time_to_onset_by_dose.png"), dpi=200, bbox_inches="tight", facecolor=BG)
plt.close()

# --- CHART 4: Outcomes & Risk Factors (2-panel clean overview) ---
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.6, 3.6), dpi=200)
fig.patch.set_facecolor(BG)

# Outcomes
out_labels = ["Recovered", "Recovering", "Not recovered", "Unknown", "Fatal"]
out_counts = [int((pan["outcome"] == lbl).sum()) for lbl in out_labels]
out_colors = [TEAL, "#3B82F6", AMBER_LIGHT, SLATE_LIGHT, RED]
y_pos = np.arange(len(out_labels))[::-1]
ax1.barh(y_pos, out_counts, color=out_colors, height=0.58, zorder=3)
for y, cnt in zip(y_pos, out_counts):
    ax1.text(cnt + 0.35, y, f"{cnt} ({cnt/34*100:.0f}%)", va="center", ha="left", fontsize=9, fontweight="bold", color="#1E293B")
ax1.set_yticks(y_pos)
ax1.set_yticklabels(out_labels)
ax1.set_xlim(0, 19.5)
ax1.set_xlabel("Cases (n = 34)")
ax1.set_title("Case Outcomes", fontsize=11.5, fontweight="bold", color="#1E293B")
ax1.grid(axis="x", color="#E2E8F0", linewidth=0.7, zorder=0)
ax1.spines["top"].set_visible(False)
ax1.spines["right"].set_visible(False)

# Risk factors
rf_cats = ["Gallstones", "Alcohol use", "Sulfonylurea"]
yes_v = [11, 11, 11]
no_v = [11, 18, 23]
unk_v = [12, 5, 0]
r_pos = np.arange(len(rf_cats))[::-1]
ax2.barh(r_pos, yes_v, color=PLUM, height=0.52, label="Yes", zorder=3)
ax2.barh(r_pos, no_v, left=yes_v, color=TEAL_LIGHT, height=0.52, label="No", zorder=3)
ax2.barh(r_pos, unk_v, left=[a+b for a,b in zip(yes_v, no_v)], color=SLATE_LIGHT, height=0.52, label="Unknown", zorder=3)
for y, yv, nv, uv in zip(r_pos, yes_v, no_v, unk_v):
    ax2.text(yv/2, y, str(yv), va="center", ha="center", color="white", fontsize=8.8, fontweight="bold")
    ax2.text(yv + nv/2, y, str(nv), va="center", ha="center", color="#0F172A", fontsize=8.8, fontweight="bold")
    if uv > 0:
        ax2.text(yv + nv + uv/2, y, str(uv), va="center", ha="center", color="#1E293B", fontsize=8.8, fontweight="bold")

ax2.set_yticks(r_pos)
ax2.set_yticklabels(rf_cats)
ax2.set_xlim(0, 35)
ax2.set_xlabel("Cases (n = 34)")
ax2.set_title("Confounders & Risk Factors", fontsize=11.5, fontweight="bold", color="#1E293B")
ax2.spines["top"].set_visible(False)
ax2.spines["right"].set_visible(False)
ax2.legend(loc="lower center", bbox_to_anchor=(0.5, -0.32), ncol=3, frameon=False, fontsize=8.8)

plt.tight_layout()
plt.savefig(os.path.join(CHART_DIR, "risk_factors_and_outcomes.png"), dpi=200, bbox_inches="tight", facecolor=BG)
plt.close()

print("Charts generated successfully:")
for f in sorted(os.listdir(CHART_DIR)):
    print(" ", os.path.join(CHART_DIR, f))
