"""Create the two panels in paper/geometry.pdf from the generated CSVs."""

import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from geometry import vertices


INK = "#152b3f"
MUTED = "#495e71"
GREEN = "#006c63"
ORANGE = "#b3451d"


def read(name):
    with open(name, encoding="ascii", newline="") as f:
        return list(csv.DictReader(f))


def pole(ax):
    fixtures = read("geometry_fixture_256.csv")
    for steps, color, style in [(1, ORANGE, "s"), (4, GREEN, "o")]:
        row = next(r for r in fixtures if r["ring_id"] == "0" and
                   int(r["segments_per_edge"]) == steps)
        lon, lat = np.deg2rad(vertices(row["wkt_lon_lat_deg"])).T
        rad = 2 * np.sin((np.pi / 2 - lat) / 2) * int(row["nside"]) * np.sqrt(1.5)
        x, y = rad * np.cos(lon), rad * np.sin(lon)
        ax.fill(x, y, color=color, alpha=.08)
        label = "1 segment per edge" if steps == 1 else "4 segments per edge"
        ax.plot(x, y, lw=1.6, c=color, marker=style, ms=3.8, label=label)
    ax.set_title("A   A cell at the north pole")
    ax.annotate("Pole", (.01, .02), xytext=(6, 6), textcoords="offset points", color=MUTED)
    ax.legend(loc="upper left", fontsize=9.2, bbox_to_anchor=(-.03, 1.055))
    ax.set_aspect("equal")
    ax.set_xlim(-.07, 1.53)
    ax.set_ylim(-.04, 1.74)
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_xlabel("Lambert equal-area view")
    for spine in ax.spines.values():
        spine.set_visible(False)


def errors(ax):
    rows = [row for row in read("geometry_results.csv") if row["nside"] == "256"]
    x = [int(row["segments_per_edge"]) for row in rows]
    y = [float(row["max_abs_pct"]) for row in rows]
    ax.set_title("B   Maximum over 786,432 cells")
    ax.set_yscale("log")
    ax.set_ylim(.101, 17)
    ax.minorticks_off()
    ax.set_yticks([.2, .5, 1, 2, 5, 10], ["0.2", "0.5", "1", "2", "5", "10"])
    ax.grid(axis="y", color="#d9e4ea")
    ax.axhline(1, color=INK, lw=1.2, ls="--")
    ax.text(8.25, 1.14, "1% tolerance", ha="right", fontsize=9)
    ax.set_xticks(x)
    ax.set_xlim(.4, 8.7)
    ax.plot(x, y, color=MUTED, lw=1.2)
    for count, value in zip(x, y):
        color = ORANGE if value > 1 else GREEN
        ax.scatter([count], [value], c=color, s=27, marker="s" if value > 1 else "o",
                   zorder=3)
        offset = (6, 2) if value > 1 else (0, -15)
        ax.annotate(f"{value:.2f}%", (count, value), xytext=offset,
                    textcoords="offset points", ha="left" if value > 1 else "center",
                    color=color, fontsize=9.5)
    ax.set_ylabel("Absolute relative error (%, log scale)")
    ax.set_xlabel(r"Segments per edge at $N_{\mathrm{side}}=256$")


def main():
    plt.rcParams.update({
        "pdf.fonttype": 42, "font.size": 10, "text.color": INK, "axes.labelcolor": MUTED,
        "axes.titleweight": "bold", "xtick.color": MUTED, "ytick.color": MUTED,
        "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#ccd5da",
        "axes.titlelocation": "left", "axes.titlepad": 11, "axes.titlesize": 11,
        "legend.frameon": False, "axes.axisbelow": True,
    })
    fig, (a, b) = plt.subplots(1, 2, figsize=(8.35, 3.55), gridspec_kw={"width_ratios": [.84, 1]})
    fig.subplots_adjust(wspace=.32)
    pole(a)
    errors(b)
    Path("paper").mkdir(exist_ok=True)
    fig.savefig("paper/geometry.pdf", bbox_inches="tight", pad_inches=.10,
                metadata={"CreationDate": None, "ModDate": None})
    plt.close(fig)


if __name__ == "__main__":
    main()
