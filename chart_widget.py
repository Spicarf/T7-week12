# Nama  : [Nama Mahasiswa]
# NIM   : [NIM Mahasiswa]
# Kelas : [Kelas]

from __future__ import annotations

import matplotlib
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import pandas as pd
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
from PySide6.QtWidgets import QSizePolicy

matplotlib.use("QtAgg")

# ── Palette warna ─────────────────────────────────────────────────────────── #

PALETTE = [
    "#4e79a7", "#f28e2b", "#59a14f", "#b07aa1", "#e15759",
    "#76b7b2", "#edc948", "#ff9da7", "#9c755f", "#bab0ac",
]

CLR_POS   = "#59a14f"
CLR_NEG   = "#e15759"
CLR_GRID  = "#f0f0f0"
CLR_SPINE = "#dde1e9"
CLR_TITLE = "#1c2434"
CLR_LABEL = "#74788d"
CLR_ZERO  = "#c0c8d8"

plt.rcParams.update({
    "font.family":        "sans-serif",
    "font.sans-serif":    ["Segoe UI", "Arial", "DejaVu Sans"],
    "font.size":          9,
    "axes.titlesize":     11,
    "axes.titleweight":   "semibold",
    "axes.titlecolor":    CLR_TITLE,
    "axes.titlepad":      12,
    "axes.labelsize":     8.5,
    "axes.labelcolor":    CLR_LABEL,
    "axes.labelpad":      6,
    "xtick.labelsize":    8,
    "ytick.labelsize":    8,
    "xtick.color":        CLR_LABEL,
    "ytick.color":        CLR_LABEL,
    "axes.spines.top":    False,
    "axes.spines.right":  False,
    "axes.edgecolor":     CLR_SPINE,
    "axes.linewidth":     0.8,
    "axes.grid":          True,
    "axes.axisbelow":     True,
    "grid.color":         CLR_GRID,
    "grid.linestyle":     "-",
    "grid.linewidth":     0.6,
    "figure.facecolor":   "white",
    "axes.facecolor":     "white",
    "legend.fontsize":    8,
    "legend.frameon":     False,
    "figure.dpi":         110,
})


# ── Helpers ───────────────────────────────────────────────────────────────── #

def _fmt_usd(x: float, _) -> str:
    sign, ax = ("-" if x < 0 else ""), abs(x)
    if ax >= 1_000_000:
        return f"{sign}${ax / 1_000_000:.1f}M"
    if ax >= 1_000:
        return f"{sign}${ax / 1_000:.0f}K"
    return f"{sign}${ax:.0f}"


def _safe_data(df: pd.DataFrame, group_col: str, value_col: str) -> pd.Series | None:
    if group_col not in df.columns or value_col not in df.columns:
        return None
    data = df.groupby(group_col, sort=False)[value_col].sum()
    return data if not data.empty else None


# ── ChartCanvas ───────────────────────────────────────────────────────────── #

class ChartCanvas(FigureCanvas):

    def __init__(self, parent=None):
        self.fig = Figure(figsize=(6, 4))
        self.fig.patch.set_facecolor("white")
        super().__init__(self.fig)
        self.setParent(parent)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.setMinimumHeight(380)
        self.setMinimumWidth(300)
        self._last_draw_fn = None

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if self._last_draw_fn and not getattr(self, "_is_resizing", False):
            self._is_resizing = True
            try:
                self._last_draw_fn()
            finally:
                self._is_resizing = False

    # ── Internal helpers ──────────────────────────────────────────────────── #

    def _new_ax(self, grid_axis: str = "y"):
        self.fig.clear()
        ax = self.fig.add_subplot(111)
        ax.set_facecolor("white")
        ax.grid(axis=grid_axis, color=CLR_GRID, linewidth=0.6, zorder=0)
        for spine in ("top", "right"):
            ax.spines[spine].set_visible(False)
        ax.spines["left"].set_color(CLR_SPINE)
        ax.spines["bottom"].set_color(CLR_SPINE)
        return ax

    def _empty_msg(self, ax):
        ax.set_axis_off()
        ax.text(0.5, 0.5, "Tidak ada data untuk ditampilkan",
                ha="center", va="center", transform=ax.transAxes,
                color="#c0c0c0", fontsize=10)
        self.draw()

    def _finalize(self, ax):
        ax.tick_params(length=0)
        try:
            self.fig.tight_layout(pad=1.6)
        except Exception:
            pass
        self.draw()

    # ── Plot methods ──────────────────────────────────────────────────────── #

    def plot_bar(self, df: pd.DataFrame, group_col: str, value_col: str, title: str):
        self._last_draw_fn = lambda: self.plot_bar(df, group_col, value_col, title)
        ax   = self._new_ax("y")
        data = _safe_data(df, group_col, value_col)
        if data is None:
            return self._empty_msg(ax)

        data   = data.sort_values(ascending=False)
        n      = len(data)
        xs     = range(n)
        colors = [PALETTE[i % len(PALETTE)] for i in range(n)]

        ax.bar(xs, data.values, color=colors, width=0.52,
               edgecolor="white", linewidth=0.6, zorder=3)
        ax.set_xticks(xs)
        ax.set_xticklabels(data.index, rotation=20 if n <= 5 else 32, ha="right")
        ax.set_title(title)
        ax.yaxis.set_major_formatter(mticker.FuncFormatter(_fmt_usd))

        if n <= 8:
            y_max = max(abs(v) for v in data.values) or 1
            for x_pos, v in zip(xs, data.values):
                ax.text(x_pos, v + y_max * 0.015, _fmt_usd(v, None),
                        ha="center", va="bottom", fontsize=7, color=CLR_LABEL)

        self._finalize(ax)

    def plot_horizontal_bar(self, df: pd.DataFrame, group_col: str, value_col: str, title: str):
        self._last_draw_fn = lambda: self.plot_horizontal_bar(df, group_col, value_col, title)
        self.fig.clear()
        data = _safe_data(df, group_col, value_col)
        if data is None:
            return self._empty_msg(self.fig.add_subplot(111))

        data   = data.sort_values()
        n      = len(data)
        ax     = self.fig.add_subplot(111)
        colors = ([CLR_POS if v >= 0 else CLR_NEG for v in data.values]
                  if value_col == "Profit"
                  else [PALETTE[i % len(PALETTE)] for i in range(n)])

        ax.set_facecolor("white")
        ax.grid(axis="x", color=CLR_GRID, linewidth=0.6, zorder=0)
        for spine in ("top", "right"):
            ax.spines[spine].set_visible(False)
        ax.spines["bottom"].set_color(CLR_SPINE)
        ax.spines["left"].set_color(CLR_SPINE)

        ax.barh(range(n), data.values, color=colors,
                height=0.56, edgecolor="white", linewidth=0.4, zorder=3)
        ax.set_yticks(range(n))
        ax.set_yticklabels(data.index, fontsize=7.8)
        ax.set_title(title)
        ax.xaxis.set_major_formatter(mticker.FuncFormatter(_fmt_usd))
        ax.axvline(0, color=CLR_ZERO, linewidth=0.9, zorder=2)
        self._finalize(ax)

    def plot_line(self, df: pd.DataFrame, x_col: str, value_col: str, title: str):
        self._last_draw_fn = lambda: self.plot_line(df, x_col, value_col, title)
        ax   = self._new_ax("y")
        data = _safe_data(df, x_col, value_col)
        if data is None:
            return self._empty_msg(ax)

        data  = data.sort_index()
        color = PALETTE[0] if value_col == "Sales" else PALETTE[2]
        xs    = range(len(data))

        ax.fill_between(xs, data.values, alpha=0.08, color=color)
        ax.plot(xs, data.values, color=color, linewidth=2.0,
                marker="o", markersize=3.5, zorder=4,
                solid_capstyle="round", solid_joinstyle="round")

        step = max(1, len(data) // 12)
        ax.set_xticks(list(xs)[::step])
        ax.set_xticklabels(list(data.index)[::step], rotation=38, ha="right")
        ax.set_title(title)
        ax.yaxis.set_major_formatter(mticker.FuncFormatter(_fmt_usd))

        if data.min() < 0:
            ax.axhline(0, color=CLR_ZERO, linewidth=0.8, zorder=2)

        self._finalize(ax)

    def plot_pie(self, df: pd.DataFrame, group_col: str, value_col: str, title: str):
        self._last_draw_fn = lambda: self.plot_pie(df, group_col, value_col, title)
        self.fig.clear()
        ax   = self.fig.add_subplot(111)
        data = _safe_data(df, group_col, value_col)
        if data is None or data.sum() == 0:
            return self._empty_msg(ax)

        data = data.sort_values(ascending=False)
        wedges, _, pcts = ax.pie(
            data.values, labels=None,
            autopct="%1.1f%%", colors=PALETTE[: len(data)],
            startangle=90, pctdistance=0.70,
            wedgeprops={"edgecolor": "white", "linewidth": 2.2},
        )
        for pt in pcts:
            pt.set_fontsize(8.5)
            pt.set_color("white")
            pt.set_fontweight("bold")

        ax.legend(wedges, data.index, loc="lower center",
                  bbox_to_anchor=(0.5, -0.06), ncol=min(len(data), 3),
                  fontsize=8, frameon=False)
        ax.set_title(title)
        try:
            self.fig.tight_layout(pad=1.6)
        except Exception:
            pass
        self.draw()

    def plot_scatter(self, df: pd.DataFrame, x_col: str, y_col: str,
                     color_col: str, title: str):
        self._last_draw_fn = lambda: self.plot_scatter(df, x_col, y_col, color_col, title)
        ax = self._new_ax("both")
        if x_col not in df.columns or y_col not in df.columns:
            return self._empty_msg(ax)

        for i, cat in enumerate(sorted(df[color_col].dropna().unique()) if color_col in df.columns else []):
            mask = df[color_col] == cat
            ax.scatter(df.loc[mask, x_col], df.loc[mask, y_col],
                       label=str(cat), color=PALETTE[i % len(PALETTE)],
                       alpha=0.45, s=16, linewidths=0, zorder=3)

        if df[y_col].min() < 0:
            ax.axhline(0, color=CLR_ZERO, linewidth=0.9, zorder=2)

        ax.set_xlabel(x_col)
        ax.set_ylabel(y_col)
        ax.set_title(title)
        ax.legend(loc="upper left", markerscale=1.4)

        for axis_obj, col in [(ax.xaxis, x_col), (ax.yaxis, y_col)]:
            if any(k in col for k in ("Sales", "Profit")):
                axis_obj.set_major_formatter(mticker.FuncFormatter(_fmt_usd))
            elif "Discount" in col:
                axis_obj.set_major_formatter(
                    mticker.FuncFormatter(lambda x, _: f"{x * 100:.0f}%"))

        self._finalize(ax)