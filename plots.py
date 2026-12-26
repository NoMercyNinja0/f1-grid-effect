"""The chart styles used in analysis.ipynb. Each function draws one chart and saves it in charts/."""
import textwrap

import matplotlib.pyplot as plt
from matplotlib import font_manager

RED, BLUE, ORANGE = "#c8102e", "#257de0", "#f47230"
INK, GREY, OTHER, GRID, TRACK = "#191919", "#666666", "#b9b9b9", "#e7e7e7", "#f1f1f1"

have = {font.name for font in font_manager.fontManager.ttflist}
plt.rcParams.update({
    "font.family": next(name for name in ["Inter", "Helvetica Neue", "Arial", "DejaVu Sans"] if name in have),
    "font.size": 11, "text.color": INK, "axes.labelcolor": GREY, "xtick.color": GREY, "ytick.color": INK,
    "axes.spines.top": False, "axes.spines.right": False, "axes.spines.left": False, "axes.edgecolor": GRID,
    "xtick.major.size": 0, "ytick.major.size": 0, "axes.axisbelow": True, "figure.facecolor": "white",
})


def start(title, subtitle, height, width=9.0):
    """A blank chart with the finding as its title."""
    fig, ax = plt.subplots(figsize=(width, height), dpi=100)
    top = 1 - 0.16 / height
    for line in textwrap.wrap(title, 76):
        fig.text(0.02, top, line, fontsize=15, fontweight="bold", va="top")
        top -= 0.27 / height
    fig.text(0.02, top - 0.04 / height, subtitle, fontsize=10.5, color=GREY, va="top")
    return fig, ax, top - 0.4 / height


def finish(fig, ax, top, file, left, bottom=0.34, right=0.96):
    height = fig.get_size_inches()[1]
    fig.subplots_adjust(left=left, right=right, top=top, bottom=bottom / height)
    fig.savefig(f"charts/{file}.png", dpi=200, facecolor="white")
    plt.show()


def percent_ticks(ax, low, high, step, axis="y"):
    ticks = list(range(low, high + 1, step))
    if axis == "y":
        ax.set_ylim(low, high)
        ax.set_yticks(ticks, [f"{tick}%" for tick in ticks])
        ax.tick_params(axis="y", colors=GREY)
        ax.grid(axis="y", color=GRID, linewidth=1)
    else:
        ax.set_xlim(low, high)
        ax.set_xticks(ticks, [f"{tick}%" for tick in ticks])
        ax.grid(axis="x", color=GRID, linewidth=1)


def lines(x, series, title, subtitle, file, xlabel, low=0, high=100, step=25, dots=False, xticks=None):
    """A few lines on one percent axis. `series` is a list of (name, values, colour). Each line is named at its right end."""
    fig, ax, top = start(title, subtitle, 4.9 + 0.27 * (len(title) > 76))
    x, ends = list(x), []
    for name, values, colour in series:
        values = list(values)
        ax.plot(x, values, color=colour, linewidth=2, zorder=3, marker="o" if dots else None, markersize=5.5, markeredgecolor="white", markeredgewidth=1)
        ends.append((values[-1], name, colour))
    # the names go to the right of the chart, moved apart where two lines end close together
    ends.sort()
    room = (high - low) * (0.125 if any("\n" in name for _, name, _ in ends) else 0.07)
    heights = []
    for value, _, _ in ends:
        heights.append(max(value, heights[-1] + room) if heights else value)
    shift = (sum(value for value, _, _ in ends) - sum(heights)) / len(ends)
    shift = min(max(shift, low + room / 2 - heights[0]), high - room / 2 - heights[-1])  # stay inside the chart
    for (value, name, colour), height in zip(ends, heights):
        ax.annotate(name, xy=(x[-1], value), xytext=(1.045, height + shift), textcoords=("axes fraction", "data"), va="center", fontsize=10.5,
                    arrowprops={"arrowstyle": "-", "color": colour, "linewidth": 1.5, "shrinkA": 2, "shrinkB": 4})
    percent_ticks(ax, low, high, step)
    ax.set_xlabel(xlabel, fontsize=10.5)
    ax.margins(x=0.01)
    if xticks:
        ax.set_xticks(xticks)
    finish(fig, ax, top, file, 0.075, bottom=0.68, right=0.79)


def ranges(labels, values, lows, highs, title, subtitle, file, left=0.27, low=0, high=100, step=25, line=None, form="{:.0f}%", colours=None):
    """One dot per row with the range where the true value probably lies. `line` adds a named reference line."""
    fig, ax, top = start(title, subtitle, 1.5 + 0.27 * (len(title) > 76) + 0.3 * bool(line) + 0.34 * len(labels))
    rows = range(len(labels))
    percent_ticks(ax, low, high, step, axis="x")
    if line:
        ax.axvline(line[0], color=INK, linewidth=1.5, linestyle=(0, (4, 3)), zorder=2)
        ax.annotate(line[1], (line[0], 1), xycoords=("data", "axes fraction"), xytext=(0, 4), textcoords="offset points", ha="center", va="bottom", fontsize=10)
        top -= 0.2 / fig.get_size_inches()[1]
    ax.hlines(rows, lows, [min(end, high) for end in highs], color="#c9c9c9", linewidth=2.5, zorder=2)
    ax.scatter(values, rows, s=75, color=colours or RED, edgecolor="white", linewidth=1.5, zorder=3)
    for row, value, end in zip(rows, values, highs):
        ax.text(min(end, high) + (high - low) * 0.012, row, form.format(value), va="center", fontsize=9.5, color=GREY, zorder=5,
                bbox={"facecolor": "white", "edgecolor": "none", "pad": 1.5})
    ax.set_yticks(list(rows), labels)
    ax.set_ylim(len(labels) - 0.5, -0.5)
    ax.set_xlim(low, high + (high - low) * 0.07)  # room for the last number
    finish(fig, ax, top, file, left)


def bars(labels, values, title, subtitle, file, left=0.27, colour=RED, form="{:.0f}%", limit=100, colours=None, line=None):
    """One bar per row, with its value at the end. `line` adds a named limit."""
    fig, ax, top = start(title, subtitle, 1.05 + 0.27 * (len(title) > 76) + 0.3 * bool(line) + 0.4 * len(labels))
    rows = range(len(labels))
    ax.barh(rows, [limit] * len(labels), height=0.52, color=TRACK)
    ax.barh(rows, values, height=0.52, color=colours or colour)
    for row, value in zip(rows, values):
        at = line[0] if line and value < line[0] < value + limit * 0.08 else value  # keep clear of the limit line
        ax.text(at + limit * 0.012, row, form.format(value), va="center", fontsize=11, fontweight="bold")
    if line:
        ax.axvline(line[0], color=INK, linewidth=1.5, linestyle=(0, (4, 3)))
        ax.annotate(line[1], (line[0], 1), xycoords=("data", "axes fraction"), xytext=(0, 4), textcoords="offset points", ha="center", va="bottom", fontsize=10)
        top -= 0.2 / fig.get_size_inches()[1]
    ax.set_yticks(list(rows), labels)
    ax.set_ylim(len(labels) - 0.45, -0.55)
    ax.set_xlim(0, limit)
    ax.set_xticks([])
    ax.spines["bottom"].set_visible(False)
    finish(fig, ax, top, file, left, bottom=0.12)


def season_against_others(labels, this, lows, highs, averages, title, subtitle, file, name, others, left=0.42):
    """For each row: a grey band from the lowest to the highest earlier season, a tick at their average, and a red dot for this season."""
    fig, ax, top = start(title, subtitle, 1.9 + 0.27 * (len(title) > 76) + 0.42 * len(labels))
    width, height = fig.get_size_inches()
    for x, draw, text in [(0.02, "dot", name), (0.02 + (0.5 + 0.083 * len(name)) / width, "band", others)]:
        if draw == "dot":
            fig.text(x, top, "●", color=RED, fontsize=12, va="center")
        else:
            fig.add_artist(plt.Rectangle((x - 0.02 / width, top - 0.055 / height), 0.2 / width, 0.11 / height, color="#d9d9d9", transform=fig.transFigure))
        fig.text(x + 0.26 / width, top, text, fontsize=10.5, va="center")
    top -= 0.24 / height
    rows = range(len(labels))
    percent_ticks(ax, 0, 100, 25, axis="x")
    ax.hlines(rows, lows, highs, color="#d9d9d9", linewidth=11, zorder=2)
    ax.scatter(averages, rows, marker="|", s=190, color=GREY, linewidth=1.5, zorder=3)
    ax.scatter(this, rows, s=85, color=RED, edgecolor="white", linewidth=1.5, zorder=4)
    for row, value, end in zip(rows, this, highs):
        ax.text(max(value, end) + 2.2, row, f"{value:.0f}%", va="center", fontsize=10.5, fontweight="bold")
    ax.set_yticks(list(rows), labels)
    ax.set_ylim(len(labels) - 0.5, -0.5)
    ax.set_xlim(0, 108)
    finish(fig, ax, top, file, left)
