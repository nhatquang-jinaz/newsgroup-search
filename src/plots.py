"""Các hàm vẽ biểu đồ matplotlib dùng chung."""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from src import config

BLUE, ORANGE = "#2a78d6", "#eb6834"


def _new_axes(title, size=(7, 4)):
    figure, axes = plt.subplots(figsize=size)
    axes.set_title(title, loc="left", fontsize=12)
    axes.spines[["top", "right"]].set_visible(False)
    return figure, axes


def _save(figure, name):
    config.FIGURE_DIR.mkdir(parents=True, exist_ok=True)
    figure.tight_layout()
    figure.savefig(config.FIGURE_DIR / name, dpi=140)
    plt.close(figure)


def bar_chart(labels, values, title, value_label, name, horizontal=False):
    figure, axes = _new_axes(title)
    if horizontal:
        bars = axes.barh(list(labels), values, color=BLUE, height=0.6)
        axes.invert_yaxis()
        axes.set_xlabel(value_label)
    else:
        bars = axes.bar(list(labels), values, color=BLUE, width=0.6)
        axes.set_ylabel(value_label)
    axes.bar_label(bars, fmt="%g", padding=2, fontsize=8)
    _save(figure, name)


def grouped_bars(groups, series, title, name):
    """series = {tên phương pháp: [giá trị theo từng nhóm]} (tối đa 2 phương pháp)."""
    figure, axes = _new_axes(title)
    x = np.arange(len(groups))
    for i, ((label, values), color) in enumerate(zip(series.items(), [BLUE, ORANGE])):
        bars = axes.bar(x + (i - 0.5) * 0.38, values, 0.36, label=label, color=color)
        axes.bar_label(bars, fmt="%.3f", padding=2, fontsize=8)
    axes.set_xticks(x, groups)
    axes.set_ylim(0, 1.18)
    axes.legend(frameon=False, ncols=2, loc="upper right")
    _save(figure, name)


def grouped_barh(groups, series, title, value_label, name):
    """Như grouped_bars nhưng nằm ngang, dùng khi tên nhóm dài."""
    figure, axes = _new_axes(title, size=(8, 6))
    y = np.arange(len(groups))
    for i, ((label, values), color) in enumerate(zip(series.items(), [BLUE, ORANGE])):
        bars = axes.barh(y + (i - 0.5) * 0.4, values, 0.37, label=label, color=color)
        axes.bar_label(bars, fmt="%.2f", padding=2, fontsize=8)
    axes.set_yticks(y, list(groups))
    axes.invert_yaxis()
    axes.set_xlim(0, 1.08)
    axes.set_xlabel(value_label)
    axes.legend(frameon=False, ncols=2, loc="lower center", bbox_to_anchor=(0.4, -0.2))
    _save(figure, name)


def line_chart(labels, values, title, x_label, name):
    figure, axes = _new_axes(title)
    positions = range(len(labels))
    axes.plot(positions, values, marker="o", markersize=8, linewidth=2, color=BLUE)
    for x, y in zip(positions, values):
        axes.annotate(f"{y:.3f}", (x, y), textcoords="offset points", xytext=(0, 8),
                      ha="center", fontsize=8)
    axes.set_xticks(list(positions), [str(v) for v in labels])
    axes.set_xlabel(x_label)
    # Cùng một trục cho cả ba biểu đồ TN3 để không phóng đại chênh lệch nhỏ
    axes.set_ylabel("Precision@10 (validation, trục bắt đầu từ 0,70)")
    axes.set_ylim(0.70, 0.95)
    _save(figure, name)


def histogram(values, title, x_label, name):
    figure, axes = _new_axes(title)
    axes.hist(values, bins=30, color=BLUE, edgecolor="white")
    axes.set_xlabel(x_label)
    axes.set_ylabel("Số bài")
    _save(figure, name)


def heatmap(matrix, labels, title, name):
    """Hàng: chủ đề của truy vấn. Cột: chủ đề của các bài trong Top-10."""
    figure, axes = _new_axes(title, size=(8, 6.5))
    axes.imshow(matrix, cmap="Blues", vmin=0, vmax=1)
    axes.set_xticks(range(len(labels)), labels, rotation=40, ha="right", fontsize=8)
    axes.set_yticks(range(len(labels)), labels, fontsize=8)
    for i, row in enumerate(matrix):
        for j, value in enumerate(row):
            axes.text(j, i, f"{value:.2f}", ha="center", va="center", fontsize=8,
                      color="white" if value > 0.55 else "black")
    _save(figure, name)
