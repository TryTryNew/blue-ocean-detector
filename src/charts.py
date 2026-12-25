"""用 data/clean 的彙整表畫兩張圖，放在 README。先跑 analyze.py。"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # 只存圖檔，不開視窗
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "images"
# 依序找電腦上有的中文字型：Mac、Windows、Linux
plt.rcParams["font.sans-serif"] = [
    "PingFang TC", "Heiti TC", "Microsoft JhengHei", "WenQuanYi Zen Hei",
]
plt.rcParams["axes.unicode_minus"] = False

table = pd.read_csv(ROOT / "data" / "clean" / "category_summary.csv").dropna(subset=["藍海分數"])
OUT.mkdir(exist_ok=True)

# 圖一：藍海分數排行
ranked = table.sort_values("藍海分數")
fig, ax = plt.subplots(figsize=(9, 8))
bars = ax.barh(ranked["大類"], ranked["藍海分數"], color="#2a78d6")
ax.bar_label(bars, fmt="%.0f", padding=3)
ax.set_title("雙北各職類藍海分數（徵才人數＋月薪中位數，0～100）")
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig(OUT / "score_ranking.png", dpi=150)

# 圖二：藍海矩陣
fig, ax = plt.subplots(figsize=(11, 8))
ax.scatter(table["徵才人數"], table["月薪中位數"], s=60, color="#2a78d6")
ax.set_xscale("log")  # 人數差很多，用對數刻度才不會擠在一起
ax.axvline(table["徵才人數"].median(), color="gray", linestyle="--", linewidth=1)
ax.axhline(table["月薪中位數"].median(), color="gray", linestyle="--", linewidth=1)
# 有些點太靠近，文字改放別的方向才不會疊在一起（偏移量，單位是點）
OFFSETS = {
    "行銷／企劃／專案": (-90, 6),
    "資訊／軟體／系統": (-20, -16),
    "經營／行政／總務": (-95, 6),
}
for row in table.itertuples():
    ax.annotate(row.大類, (row.徵才人數, row.月薪中位數),
                xytext=OFFSETS.get(row.大類, (5, 4)), textcoords="offset points", fontsize=9)
ax.set_title("藍海矩陣：右上角是缺很多人、薪水也高（虛線是中位數）")
ax.set_xlabel("徵才人數（對數刻度）")
ax.set_ylabel("月薪中位數（元）")
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig(OUT / "blue_ocean_matrix.png", dpi=150)
