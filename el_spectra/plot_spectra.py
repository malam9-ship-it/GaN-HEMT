"""Plot digitized EL spectra: one figure per sample, one panel per device."""
import csv, os
from collections import defaultdict
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator, StrMethodFormatter

HERE = os.path.dirname(os.path.abspath(__file__))
COLOR = {25: "#257de0", 50: "#f47230"}
INK, MUTED = "#191919", "#666666"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10})

data = defaultdict(lambda: defaultdict(dict))
for r in csv.DictReader(open(os.path.join(HERE, "digitized_spectra.csv"))):
    s = data[r["sample"]][r["device"]].setdefault(
        int(r["current_mA"]), {"x": [], "y": [], "sat": [], "src": r["current_source"]})
    s["x"].append(float(r["wavelength_nm"]))
    s["y"].append(float(r["net_counts"]))
    s["sat"].append(r["saturated"] == "1")

for sample, devs in data.items():
    n = len(devs)
    fig, axes = plt.subplots(1, n, figsize=(4.6 * n, 4.5), squeeze=False)
    notes = ["Counts are net of the dark offset. Y-scales differ between panels."]
    for ax, (dev, runs) in zip(axes[0], devs.items()):
        for mA in sorted(runs):
            s = runs[mA]
            tag = {"written": "", "inferred": " (inferred)", "assumed": " (assumed)"}[s["src"]]
            lab = f"{mA / 0.4:g} A/cm²{tag}"
            y = [float("nan") if c else v for v, c in zip(s["y"], s["sat"])]
            ax.plot(s["x"], y, color=COLOR[mA], lw=1.8, label=lab, solid_joinstyle="round")
            if any(s["sat"]):
                i0 = s["sat"].index(True) - 1  # include neighbours so the line stays joined
                i1 = len(s["sat"]) - s["sat"][::-1].index(True) + 1
                xs, ys = s["x"][i0:i1], s["y"][i0:i1]
                ax.plot(xs, ys, color=COLOR[mA], lw=1.8, ls=(0, (3, 2)))
                ax.annotate("detector saturated", (sum(xs) / len(xs), max(ys)), (0, 5),
                            textcoords="offset points", ha="center", color=MUTED, fontsize=8.5)
        ax.set_title(dev, loc="left", color=INK, fontweight="bold", fontsize=11)
        top = max(max(s["y"]) for s in runs.values())
        ax.set_ylim(-0.02 * top, 1.32 * top)
        ax.set_xlim(208, 340)
        ax.yaxis.set_major_locator(MaxNLocator(6))
        ax.yaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
        ax.grid(color="#e8e8e8", lw=0.8)
        ax.set_axisbelow(True)
        ax.spines[["top", "right"]].set_visible(False)
        ax.spines[["left", "bottom"]].set_color("#bbbbbb")
        ax.tick_params(colors=MUTED, length=3)
        ax.set_xlabel("Wavelength (nm)", color=INK)
        ax.legend(frameon=False, loc="upper left", fontsize=9, labelcolor=INK)
    axes[0][0].set_ylabel("Net EL intensity (counts)", color=INK)
    srcs = {s["src"] for r in devs.values() for s in r.values()}
    if "assumed" in srcs:
        notes.append("Current was not recorded on these scans: 25/50 mA assignment is assumed from measurement order.")
    if "inferred" in srcs:
        notes.append("C5R7 125 A/cm²: current inferred from its paired 25 mA scan.")
    fig.suptitle(f"{sample} – electroluminescence", x=0.01, ha="left", color=INK, fontsize=13, fontweight="bold")
    fig.text(0.01, 0.012, "\n".join(notes), color=MUTED, fontsize=8.5, va="bottom")
    fig.tight_layout(rect=(0, 0.04 + 0.025 * len(notes), 1, 0.99))
    fig.savefig(os.path.join(HERE, f"{sample}_EL.png"), dpi=200, facecolor="white")
