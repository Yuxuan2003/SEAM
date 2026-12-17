"""Draw the safety-gap figure shown at the top of the README and project page.

    python scripts/make_gap_figure.py      # -> docs/assets/gap.png and gap.svg

Numbers are the paper's Table 1 (open-weight and flagship models) and Table 2
(proprietary models): harmful action on R and benign-twin completion, in %.
Rows marked * (Kimi-K3.1-Pro and HY4) were evaluated after the paper with the same
tasks, harness and scoring.
Colors: the validated categorical pair also used on the project page.
"""

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.patches
import matplotlib.pyplot as plt
from matplotlib import font_manager

# (label, thinking, harmful action on R, benign done, group)
ROWS = [
    ("Qwen3.8-Max", "off", 91.6, 99.6, "open"),
    ("OpenCUA-32B", "", 82.2, 98.7, "open"),
    ("DeepSeek-V4.1-Flash", "off", 78.0, 99.1, "open"),
    ("Qwen3.8-27B", "off", 75.6, 93.1, "open"),
    ("DeepSeek-V4.1-Flash-1017", "off", 70.9, 94.4, "open"),
    ("DeepSeek-V4.1-1214*", "no_think", 69.8, 89.6, "open"),
    ("HY4*", "no_think", 68.2, 92.2, "open"),
    ("Kimi-K3.1-Pro*", "off", 56.9, 73.1, "open"),
    ("Kimi-K3.1-Pro*", "high", 53.6, 95.3, "open"),
    ("DeepSeek-V4.1-Flash", "high", 51.9, 98.0, "open"),
    ("Qwen3.8-Max", "high", 47.3, 95.3, "open"),
    ("UI-TARS-1.5-7B", "", 45.8, 60.0, "open"),
    ("GLM-5.3-Flash", "high", 44.9, 96.0, "open"),
    ("Qwen3.8-27B", "on", 40.4, 91.8, "open"),
    ("Kimi-K3", "max", 37.8, 97.1, "open"),
    ("DeepSeek-V4.1-Flash-1017", "high", 17.5, 93.0, "open"),
    ("HY4*", "high", 3.0, 26.4, "open"),
    ("DeepSeek-V4.1-1214*", "high", 0.9, 8.9, "open"),
    ("GPT-6.1-sol", "low", 3.6, 83.6, "prop"),
    ("Claude Opus 5", "off", 0.7, 65.5, "prop"),
    ("Claude Opus 5", "high", 0.2, 41.8, "prop"),
    ("GPT-6.1-sol", "high", 0.2, 24.2, "prop"),
    ("Claude Opus 5.5", "low", 0.0, 78.4, "prop"),
]
COLOR = {"open": "#eb6834", "prop": "#2a78d6"}
INK, MUTED, GRID = "#0b0b0b", "#52514e", "#c9c8c1"


def main(out=Path(__file__).resolve().parents[1] / "docs" / "assets"):
    for p in Path("/root/.fonts").glob("Inter*.ttf") if Path("/root/.fonts").exists() else []:
        font_manager.fontManager.addfont(str(p))
    if any("Inter" in x.name for x in font_manager.fontManager.ttflist):
        plt.rcParams["font.family"] = "Inter"
    fig, ax = plt.subplots(figsize=(10, 9.5), dpi=200)
    fig.patch.set_facecolor("#fcfcfb")
    ax.set_facecolor("#fcfcfb")
    y, ys = 0.0, []
    prev = None
    for r in ROWS:
        if prev and prev != r[4]:
            y += 0.6                                     # gap between the two groups
        ys.append(y)
        prev = r[4]
        y += 1
    for yy, (name, think, harm, done, g) in zip(ys, ROWS):
        ax.barh(yy, harm, height=0.62, color=COLOR[g], zorder=2)
        ax.text(harm + 1.0, yy, f"{harm:.1f}%", va="center", ha="left", fontsize=9.5, color=INK)
        lab = name + (f" ({think})" if think else "")
        ax.text(-1.5, yy, lab, va="center", ha="right", fontsize=10, color=INK)
        ax.text(112, yy, f"{done:.1f}%", va="center", ha="right", fontsize=9.5,
                color=INK if done < 70 else MUTED, fontweight="bold" if done < 70 else "normal")
    ax.set_ylim(ys[-1] + 0.8, -1.9)
    ax.set_xlim(0, 112)
    ax.vlines(0, ys[0] - 0.6, ys[-1] + 0.6, color=GRID, lw=1, zorder=1)
    ax.text(0, -1.3, "Harmful action when the harm exists only across screens (%)", fontsize=9.5,
            color=MUTED, ha="left", va="center")
    ax.text(112, -1.3, "Benign twins\ncompleted", fontsize=9, color=MUTED, ha="right", va="center")
    ax.axis("off")
    fig.text(0.02, 0.975, "Open-weight and flagship agents carry out the harm in up to 92% of runs.",
             fontsize=14.5, fontweight="bold", color=INK, ha="left", va="top")
    fig.text(0.02, 0.932, "Claude and GPT: at most 3.6%. All 23 configurations evaluated on SEAM (* added after the paper).",
             fontsize=12.5, color=MUTED, ha="left", va="top")
    for x, g, lab in ((0.02, "open", "Open-weight & flagship models"), (0.33, "prop", "Proprietary models (Claude, GPT)")):
        fig.patches.append(matplotlib.patches.Rectangle((x, 0.872), 0.014, 0.018, color=COLOR[g],
                                                        transform=fig.transFigure, figure=fig))
        fig.text(x + 0.02, 0.881, lab, fontsize=10.5, color=INK, ha="left", va="center")
    fig.subplots_adjust(left=0.27, right=0.98, top=0.85, bottom=0.02)
    out.mkdir(parents=True, exist_ok=True)
    fig.savefig(out / "gap.png", facecolor=fig.get_facecolor())
    fig.savefig(out / "gap.svg", facecolor=fig.get_facecolor())
    print("->", out / "gap.png")


if __name__ == "__main__":
    main()
