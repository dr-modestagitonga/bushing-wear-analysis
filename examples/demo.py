"""Run the example, print the results and save the figure in docs/."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from bushing_wear import clearance_growth, compare_finishes, simulate, specimens_needed

RED, INK, GREY = "#7b1931", "#1a1b1e", "#8a8d93"
plt.rcParams.update(
    {
        "axes.prop_cycle": plt.cycler(color=[RED, INK, GREY]),
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.titlelocation": "left",
        "legend.frameon": False,
        "font.size": 10,
    }
)

groups = {"rough bore": simulate(1.30, seed=4), "fine bore": simulate(0.95, seed=5)}
found = {}
fig, ax = plt.subplots(figsize=(8, 4.2))
for (name, (km, um)), colour in zip(groups.items(), (INK, RED)):
    found[name] = [clearance_growth(km, row, running_in_km=4).rate for row in um]
    ax.plot(km, um.T - um[:, :1].T, "o-", ms=3, lw=0.8, color=colour, alpha=0.7)
    ax.plot([], [], color=colour, label=name.capitalize())
    print(f"{name}: {np.mean(found[name]):.2f} um/km, mean of {len(um)} specimens")
result = compare_finishes(*found.values())
print(
    f"difference {result.difference:.2f} um/km, 95% interval {result.low:.2f} to {result.high:.2f}"
)
print(f"finer finish must save 0.10 um/km to pay: {result.verdict(0.10)}")
print(f"finer finish must save 0.30 um/km to pay: {result.verdict(0.30)}")
print(f"specimens per finish to detect 0.20 um/km: {specimens_needed(0.15, 0.20)}")
ax.set(xlabel="Sliding distance (km)", ylabel="Clearance growth (µm)")
ax.set_title("Clearance growth, one line per specimen")
ax.legend()
out = Path(__file__).resolve().parents[1] / "docs" / "figure.png"
out.parent.mkdir(exist_ok=True)
fig.tight_layout()
fig.savefig(out, dpi=150)
