"""Draw the README charts from sources.csv (standard library + matplotlib, nothing downloaded).

    python scripts/make_figures.py

Writes:
  docs/sources_by_group.png   one dot per source: its count, by group, coloured by the commercial-use flag
  docs/licence_picture.png    how many sources say yes / no / unclear to commercial use and to showing pictures

EXCLUDED DIMENSION: units. A source's count is in its own unit (drawing pages, files, plans, crops, tiles), so
dots in different groups are not like for like, and no group total is drawn. The flags are one reading of the
stated terms, as the README says; the charts inherit every limit of that reading. The 7 sources and the
"account, form or request" list that have no row in the CSV are not in either chart.
"""
import csv
import sys
from collections import Counter
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

BASE = Path(__file__).resolve().parents[1]
OUT = BASE / "docs"
INK, SOFT, GRID = "#191919", "#666666", "#e7e7e7"
FLAG = {"yes": "#257de0", "no": "#f47230", "unclear": "#b3b3b3"}
FLAG_TEXT = {"yes": "white", "no": "white", "unclear": INK}
GROUPS = {  # CSV group -> label, in the README's order
    "labelled-floor-plans": "Labelled: floor plans",
    "labelled-pid": "Labelled: P&IDs",
    "labelled-circuits": "Labelled: circuit diagrams",
    "standard-designs": "Government standard designs",
    "civil-utility-standards": "Civil, road, water, utility standards",
    "project-sets-australia": "Project sets: Australia",
    "project-sets-other": "Project sets: US, Canada, Ireland",
    "cad-symbol-libraries": "CAD: symbol libraries",
    "cad-drawings-models": "CAD: drawings and models",
}


def rows() -> list[dict]:
    r = list(csv.DictReader(open(BASE / "sources.csv", encoding="utf-8")))
    unknown = {x["group"] for x in r} - set(GROUPS)
    if not r or unknown:
        sys.exit(f"sources.csv: {len(r)} rows, unknown groups {sorted(unknown)}")
    for x in r:
        x["n"] = int(x["sheets_or_files"].replace(",", ""))
    return r


def sources_by_group(r: list[dict]) -> None:
    fig, ax = plt.subplots(figsize=(8, 5.4), dpi=200)
    order = list(GROUPS)
    for gi, g in enumerate(order):
        xs = sorted((x for x in r if x["group"] == g), key=lambda x: x["n"])
        for j, x in enumerate(xs):
            jitter = ((j % 5) - 2) * 0.09
            ax.scatter(x["n"], gi + jitter, s=34, color=FLAG[x["commercial_use"]], edgecolor="white", linewidth=1,
                       zorder=3 if x["commercial_use"] != "unclear" else 2)
    counts = Counter(x["group"] for x in r)
    ax.set_yticks(range(len(order)))
    ax.set_yticklabels([f"{GROUPS[g]} ({counts[g]})" for g in order], fontsize=9, color=INK)
    ax.invert_yaxis()
    ax.set_xscale("log")
    ax.set_xlim(0.7, 30000)
    ax.set_xticks([1, 10, 100, 1000, 10000])
    ax.set_xticklabels(["1", "10", "100", "1,000", "10,000"])
    ax.xaxis.set_minor_locator(matplotlib.ticker.NullLocator())
    ax.set_xlabel("Count downloaded, in the source's own unit (pages, files, plans, crops; log scale)", fontsize=9,
                  color=SOFT)
    ax.xaxis.grid(True, color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    ax.tick_params(colors=SOFT, length=0)
    ax.tick_params(axis="y", labelcolor=INK)
    for s in ax.spines.values():
        s.set_visible(False)
    proj = [x for x in r if x["group"].startswith("project-sets")]
    clear = sum(x["commercial_use"] == "yes" for x in proj)
    title = (f"{'None' if clear == 0 else clear} of the {len(proj)} real project sets "
             f"{'states' if clear == 0 else 'state'} terms that clearly allow commercial use")
    fig.suptitle(f"{title}\n{len(r)} sources, one dot each, coloured by the commercial-use flag", x=0.01, ha="left",
                 fontsize=10.5, color=INK)
    handles = [Line2D([], [], marker="o", linestyle="", markersize=7, markerfacecolor=FLAG[k], markeredgecolor="white",
                      label=f"commercial use: {k}") for k in FLAG]
    ax.legend(handles=handles, loc="lower left", bbox_to_anchor=(0, 1.0), ncol=3, frameon=False, fontsize=8.5,
              handletextpad=0.2, borderaxespad=0.2)
    fig.tight_layout(rect=(0, 0, 1, 0.97))
    fig.savefig(OUT / "sources_by_group.png", facecolor="white")
    plt.close(fig)
    print(f"wrote docs/sources_by_group.png: {len(r)} dots in {len(order)} groups; title: {title}")


def licence_picture(r: list[dict]) -> None:
    fields = [("commercial_use", "May it be used in commercial work?"),
              ("reproduce_pictures", "May a sheet be shown (paper, repository)?")]
    both = sum(x["commercial_use"] == "yes" and x["reproduce_pictures"] == "yes" for x in r)
    fig, ax = plt.subplots(figsize=(8, 3.1), dpi=200)
    for yi, (f, label) in enumerate(fields):
        c = Counter(x[f] for x in r)
        left = 0
        for k in ("yes", "no", "unclear"):
            v = c.get(k, 0)
            if not v:
                continue
            ax.barh(yi, v - 0.4, left=left, height=0.5, color=FLAG[k])
            if v >= 9:      # wide enough for its label inside
                ax.text(left + 1.2, yi, f"{k} {v}", va="center", ha="left", fontsize=9, color=FLAG_TEXT[k])
            else:           # too narrow: the label goes above the segment
                ax.text(left + v / 2, yi - 0.3, f"{k} {v}", va="bottom", ha="center", fontsize=9, color=INK)
            left += v
        if left != len(r):
            sys.exit(f"{f}: flags cover {left} of {len(r)} rows")
    ax.set_yticks(range(len(fields)))
    ax.set_yticklabels([lab for _, lab in fields], fontsize=9, color=INK)
    ax.invert_yaxis()
    ax.set_xlim(0, len(r))
    ax.set_xticks([0, 25, 50, 75, 100, len(r)])
    ax.set_xlabel("Sources", fontsize=9, color=SOFT)
    ax.tick_params(colors=SOFT, length=0)
    ax.tick_params(axis="y", labelcolor=INK)
    for s in ax.spines.values():
        s.set_visible(False)
    title = f"Only {both} of {len(r)} sources clearly allow both commercial use and showing a sheet"
    fig.suptitle(title + "\nAs read from each source's stated terms; unclear means nothing settles it, so ask first",
                 x=0.01, ha="left", fontsize=10.5, color=INK)
    fig.tight_layout(rect=(0, 0, 1, 0.97))
    fig.savefig(OUT / "licence_picture.png", facecolor="white")
    plt.close(fig)
    print(f"wrote docs/licence_picture.png: {len(r)} sources; {both} yes on both")


def main() -> int:
    r = rows()
    print(f"sources.csv: {len(r)} rows")
    OUT.mkdir(exist_ok=True)
    sources_by_group(r)
    licence_picture(r)
    return 0


if __name__ == "__main__":
    sys.exit(main())
