"""Plot the development-only, post hoc pairing audit."""

import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.ticker import PercentFormatter


def draw(data, output):
    fig, ax = plt.subplots(figsize=(8, 3.9))
    fig.subplots_adjust(left=.30, right=.95, top=.73, bottom=.22)
    labels = []
    for y, (study, n) in enumerate([("CYP2C9", 3), ("CYP2C9", 6), ("PTEN", 3), ("PTEN", 6)]):
        group = data[study]["groups"][f"check_{n}"]
        total = group["positions"]
        labels.append(f"{study} · {n} variantes  (n={total})")
        for rule, color, marker, offset in [("fixed", "#14665f", "o", -1), ("free", "#903b58", "s", 1)]:
            count = total-group[rule+"_passes"]
            x = 100*count/total
            ax.scatter(x, y, marker=marker, s=60, color=color, zorder=3)
            ax.annotate(str(count), (x, y), xytext=(offset*10, 0), textcoords="offset points",
                        ha="right" if offset < 0 else "left", va="center", color=color, weight="bold")
        ax.hlines(y, 100*(1-group["fixed_passes"]/total), 100*(1-group["free_passes"]/total),
                  linewidth=2.2, color="#a6adb4", zorder=2)
    ax.set_yticks(range(4), labels, fontsize=9.5)
    ax.set_ylim(3.55, -.55)
    ax.set_xlim(-2, 15)
    ax.set_xticks(range(0, 15, 2))
    ax.xaxis.set_major_formatter(PercentFormatter(100, decimals=0))
    ax.set_xlabel("Porcentaje de paneles rechazados", labelpad=9)
    ax.grid(axis="x", color="#e2e5e8")
    ax.tick_params(length=0, pad=5)
    for spine in ax.spines.values():
        spine.set_visible(False)
    fig.text(.04, .94, "El emparejamiento modifica la decisión del panel", weight="bold", fontsize=16)
    handles = [Line2D([], [], marker=m, color=c, linestyle="none", markersize=7, label=t)
               for m, c, t in [("o", "#14665f", "Misma variante"), ("s", "#903b58", "Permutación libre")]]
    fig.legend(handles=handles, loc="upper left", bbox_to_anchor=(.027, .905), ncol=2, frameon=False)
    fig.text(.04, .035, "Comprobación de desarrollo · Análisis posterior · Las cifras junto a los puntos son recuentos.",
             color="#48515a", fontsize=9)
    fig.savefig(output, dpi=180, facecolor="white", metadata={"Software": "PRISM-FOLD"})
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    draw(json.loads(args.input.read_text()), args.output)
