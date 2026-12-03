"""Draw the two successive frontier states used in the paper's worked example."""

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, PathPatch, Rectangle
from matplotlib.path import Path as MplPath

PERMUTATION = (1, 3, 2, 4, 7, 5, 6, 9, 8)
K = 3
EDGES = {tuple(sorted(edge)) for edge in zip(PERMUTATION, PERMUTATION[1:])}
EDGE_HEIGHT = {(1, 3): 0.43, (2, 4): -0.37, (4, 7): 0.55, (5, 7): 0.35}
INK = "#283343"
ADDED = "#1B5E9B"
FUTURE = "#697381"
BAND = "#E7EEF6"


def draw_state(ax, t):
    # The band shows the k labels that can meet an unseen vertex at this cut.
    left = t - K + 0.55
    ax.add_patch(Rectangle((left, -0.56), K - 0.10, 1.55, facecolor=BAND,
                           edgecolor="none", zorder=0))
    ax.text(left + (K - 0.10) / 2, 0.83, "frontier", ha="center",
            va="center", color=INK, fontsize=9)
    ax.axvline(t + 0.50, ymin=0.08, ymax=0.93, color=FUTURE,
               linestyle=(0, (2, 2)), linewidth=0.85, zorder=1)
    ax.text(-0.22, 0.0, f"t = {t}", ha="left", va="center", fontsize=12,
            fontweight="bold", color=INK)
    for u, v in sorted(EDGES):
        if v > t:
            continue
        h = EDGE_HEIGHT.get((u, v), 0.0)
        # The quadratic Bezier has its midpoint at y=h.
        path = MplPath([(u, 0), ((u + v) / 2, 2 * h), (v, 0)],
                       [MplPath.MOVETO, MplPath.CURVE3, MplPath.CURVE3])
        is_added = t == 7 and v == 7
        ax.add_patch(PathPatch(path, fill=False, color=ADDED if is_added else INK,
                               lw=2.1 if is_added else 1.45, zorder=2))
    for x in range(1, len(PERMUTATION) + 1):
        color = ADDED if x == 7 and t == 7 else INK
        edgecolor = color if x <= t else FUTURE
        circle = Circle((x, 0), 0.181, facecolor="white", edgecolor=edgecolor,
                        lw=1.45 if x <= t else 0.7,
                        linestyle="solid" if x <= t else (0, (1.2, 1.2)), zorder=3)
        ax.add_patch(circle)
        ax.text(x, 0, str(x), ha="center", va="center", fontsize=10,
                color=edgecolor, zorder=4)
    ax.set(xlim=(-0.38, 9.42), ylim=(-0.64, 1.08), aspect="equal")
    ax.axis("off")


def main():
    assert sorted(PERMUTATION) == list(range(1, 10))
    assert max(v - u for u, v in EDGES) == K
    plt.rcParams.update({"font.family": "DejaVu Sans", "pdf.fonttype": 42,
                         "savefig.facecolor": "white"})
    fig, axs = plt.subplots(2, 1, figsize=(7.12, 2.59))
    fig.subplots_adjust(left=0.015, right=0.99, bottom=0.015, top=0.99, hspace=0.09)
    for t, ax in zip((6, 7), axs):
        draw_state(ax, t)
    target = Path(__file__).resolve().parent
    fig.savefig(target / "step-example.pdf", metadata={"CreationDate": None,
                                                       "ModDate": None})
    fig.savefig(target / "step-example.png", dpi=210)
    plt.close(fig)


if __name__ == "__main__":
    main()
