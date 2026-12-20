"""Pembuat grafik Matplotlib (tanpa pyplot & tanpa Tkinter, sehingga aman dipakai ulang di PDF)."""
import io

from matplotlib.figure import Figure
from matplotlib.ticker import MaxNLocator

from config import COLORS, MARKER_COLORS


def category_colors(warna_names: list[str]) -> list[str]:
    return [MARKER_COLORS.get(w, COLORS["secondary"]) for w in warna_names]


def bar_chart(labels: list[str], values: list[int], colors=None, horizontal: bool = False,
              size=(5.0, 3.2)) -> Figure:
    fig = Figure(figsize=size, dpi=100, layout="constrained", facecolor="white")
    ax = fig.add_subplot(111)
    if not labels or sum(values) == 0:
        ax.text(0.5, 0.5, "Belum ada data", ha="center", va="center",
                color=COLORS["muted"], fontsize=11, transform=ax.transAxes)
        ax.axis("off")
        return fig

    if colors is None:
        colors = [COLORS["secondary"]] * len(labels)
    elif isinstance(colors, str):
        colors = [colors] * len(labels)

    if horizontal:
        ax.barh(labels[::-1], values[::-1], color=colors[::-1], height=0.62)
        ax.xaxis.set_major_locator(MaxNLocator(integer=True))
        ax.tick_params(axis="y", labelsize=8)
        ax.margins(x=0.12)
    else:
        ax.bar(labels, values, color=colors, width=0.62)
        ax.yaxis.set_major_locator(MaxNLocator(integer=True))
        ax.tick_params(axis="x", labelsize=8, labelrotation=25)
        for lbl in ax.get_xticklabels():
            lbl.set_horizontalalignment("right")
        ax.margins(y=0.15)
    ax.bar_label(ax.containers[0], padding=2, fontsize=8, color=COLORS["text"])
    ax.tick_params(colors=COLORS["text"])
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(COLORS["border"])
    ax.grid(axis="x" if horizontal else "y", color=COLORS["border"], linewidth=0.6)
    ax.set_axisbelow(True)
    return fig


def figure_to_png(fig: Figure, dpi: int = 150) -> bytes:
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=dpi)
    return buf.getvalue()
