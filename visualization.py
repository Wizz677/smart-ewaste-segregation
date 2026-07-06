"""
visualization.py
================
Builds the Matplotlib figures shown in the GUI:

    category_pie(inventory)      -> Metal / Plastic / Hazardous distribution
    priority_bar(inventory)      -> High / Medium / Low distribution
    performance_bar(timings)     -> execution time of each algorithm

Each function returns a matplotlib.figure.Figure so the GUI can embed it
with FigureCanvasTkAgg. Nothing here touches Tkinter directly, which keeps
the visualisation logic reusable and testable on its own.
"""

from __future__ import annotations
from typing import Dict

import matplotlib
matplotlib.use("Agg")  # safe default backend; the GUI re-targets to TkAgg
from matplotlib.figure import Figure

from models import Inventory

# A consistent colour story across every chart.
CATEGORY_COLORS = {
    "Hazardous": "#e74c3c",   # red  -> danger
    "Metal":     "#3498db",   # blue -> metallic
    "Plastic":   "#2ecc71",   # green-> recyclable
}
PRIORITY_COLORS = {
    "High":   "#e67e22",
    "Medium": "#f1c40f",
    "Low":    "#95a5a6",
}
ALGO_COLOR = "#6c5ce7"


def _empty_figure(message: str) -> Figure:
    """A placeholder figure shown when there is no data yet."""
    fig = Figure(figsize=(4.6, 3.4), dpi=100)
    ax = fig.add_subplot(111)
    ax.text(0.5, 0.5, message, ha="center", va="center", fontsize=11,
            color="#888888", transform=ax.transAxes)
    ax.axis("off")
    return fig


def category_pie(inventory: Inventory) -> Figure:
    """Pie chart of items per waste category."""
    counts = inventory.counts_by_category()
    labels = [c for c in counts if counts[c] > 0]
    if not labels:
        return _empty_figure("No data to display.\nAdd some items first.")

    sizes = [counts[c] for c in labels]
    colors = [CATEGORY_COLORS[c] for c in labels]

    fig = Figure(figsize=(4.6, 3.4), dpi=100)
    ax = fig.add_subplot(111)
    ax.pie(sizes, labels=labels, colors=colors, autopct="%1.0f%%",
           startangle=90, wedgeprops={"edgecolor": "white", "linewidth": 1.5})
    ax.set_title("Category Distribution", fontsize=12, fontweight="bold")
    ax.axis("equal")
    fig.tight_layout()
    return fig


def priority_bar(inventory: Inventory) -> Figure:
    """Bar chart of items per priority level (High / Medium / Low)."""
    counts = inventory.counts_by_priority()
    if sum(counts.values()) == 0:
        return _empty_figure("No data to display.\nAdd some items first.")

    labels = list(counts.keys())
    values = [counts[p] for p in labels]
    colors = [PRIORITY_COLORS[p] for p in labels]

    fig = Figure(figsize=(4.6, 3.4), dpi=100)
    ax = fig.add_subplot(111)
    bars = ax.bar(labels, values, color=colors, edgecolor="white")
    ax.set_title("Priority Distribution", fontsize=12, fontweight="bold")
    ax.set_ylabel("Number of items")
    ax.set_ylim(0, max(values) + 1)
    for bar, val in zip(bars, values):
        ax.text(bar.get_x() + bar.get_width() / 2, val + 0.05, str(val),
                ha="center", va="bottom", fontweight="bold")
    fig.tight_layout()
    return fig


def performance_bar(timings: Dict[str, float]) -> Figure:
    """Horizontal bar chart comparing algorithm execution times (ms)."""
    if not timings:
        return _empty_figure("Run the algorithms to\nsee a performance chart.")

    # Sort fastest -> slowest for an easy-to-read ranking.
    ordered = sorted(timings.items(), key=lambda kv: kv[1])
    names = [k for k, _ in ordered]
    values = [v for _, v in ordered]

    fig = Figure(figsize=(5.0, 3.6), dpi=100)
    ax = fig.add_subplot(111)
    bars = ax.barh(names, values, color=ALGO_COLOR, edgecolor="white")
    ax.set_title("Sorting Performance (lower = faster)",
                 fontsize=12, fontweight="bold")
    ax.set_xlabel("Execution time (milliseconds)")
    ax.invert_yaxis()  # fastest on top
    for bar, val in zip(bars, values):
        ax.text(val, bar.get_y() + bar.get_height() / 2, f" {val:.3f} ms",
                va="center", fontsize=9)
    fig.tight_layout()
    return fig
