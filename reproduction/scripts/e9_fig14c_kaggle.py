"""Fig. 14c from the sequential 100-point Kaggle run: comparison CSV, both machines next to the paper, and the authors' surface plot.
Usage: python e9_fig14c_kaggle.py <reproduction folder> <authors' results.csv>"""
import os, sys
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
D, PAPER = sys.argv[1:3]; RES = os.path.join(D, "results"); FIG = os.path.join(RES, "figures"); KEY = ["data_products", "policies"]
BLUE, ORANGE, AQUA, INK, GRID = "#2a78d6", "#eb6834", "#1baf7a", "#52514e", "#e1e0d9"
plt.rcParams.update({"font.size": 11, "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": INK, "axes.grid": True,
                     "grid.color": GRID, "grid.linewidth": .7, "axes.axisbelow": True, "lines.linewidth": 2, "savefig.dpi": 200, "savefig.bbox": "tight"})
pe = pd.read_csv(PAPER)
raw = pd.concat([pd.read_csv(os.path.join(D, f"kaggle/fdatavalidation-14c-tuantu-v3/results/runs/fig14c_{v}_seq.csv")) for v in ("nov2024", "head")])
k = raw.merge(pe, on=KEY, suffixes=("", "_paper")); k["operations_match"] = k.operations == k.operations_paper; k["time_ratio"] = k.execution_time / k.execution_time_paper
k.to_csv(os.path.join(RES, "fig14c_kaggle_sequential.csv"), index=False)
kg = k[k.planner == "nov2024"].sort_values("data_products"); c = pd.read_csv(os.path.join(RES, "fig14c.csv")); c = c[c.planner == "nov2024"].sort_values("data_products")

fig, ax = plt.subplots(figsize=(8.6, 5.2))
for x, y, col, st, name in [(kg.operations, kg.execution_time, AQUA, "-", "Kaggle, 1 run"), (pe.operations, pe.execution_time, ORANGE, "--", "Paper"), (c.operations, c.execution_time, BLUE, "-o", "Cloud container, median of 3")]:
    ax.plot(x, y, st, color=col, ms=5, label=name); ax.annotate(f"{y.iloc[-1]:.0f} s", (x.iloc[-1], y.iloc[-1]), xytext=(7, 0), textcoords="offset points", va="center", color=INK, fontsize=10)
ax.fill_between(c.operations, c.time_min, c.time_max, color=BLUE, alpha=.15, lw=0, label="Container, min to max")
ax.set_xlabel("Operations generated (2 × data products × policies)"); ax.set_ylabel("Planning time (s)"); ax.set_ylim(bottom=0); ax.legend(frameon=False, loc="upper left", fontsize=10)
fig.savefig(os.path.join(FIG, "fig14c_two_machines.png")); plt.close(fig)

# Same construction as the authors' plot4d.py: Z = operations on a (data products x time) grid, 0 where there is no measurement
def surface(ax, d, title):
    x, y = np.unique(d.data_products), np.unique(d.execution_time); X, Y = np.meshgrid(x, y); Z, C = np.zeros(X.shape), np.zeros(X.shape)
    for v in d.itertuples():
        i, j = np.searchsorted(y, v.execution_time), np.searchsorted(x, v.data_products); Z[i, j], C[i, j] = v.operations, v.policies
    ax.plot_surface(X, Y, Z, facecolors=plt.cm.Blues(norm(C)), rstride=1, cstride=1, antialiased=True, alpha=.95)
    ax.set_xlabel("Data products", labelpad=8); ax.set_ylabel("Time (s)", labelpad=8); ax.set_zlabel("Operations", labelpad=10); ax.view_init(25, -60); ax.set_title(title, fontsize=12)
norm = plt.Normalize(0, 10); fig = plt.figure(figsize=(14, 6.4)); axs = [fig.add_subplot(1, 2, i, projection="3d") for i in (1, 2)]
surface(axs[0], pe, "Paper (published results.csv)"); surface(axs[1], kg, "Ours, Kaggle, sequential")
fig.colorbar(plt.cm.ScalarMappable(cmap="Blues", norm=norm), ax=axs, label="Policies per product", shrink=.6, pad=.08)
fig.savefig(os.path.join(FIG, "fig14c_3d.png"), pad_inches=.3)
g = kg[kg.data_products >= 10]; print(len(kg), int(kg.operations_match.sum()), kg.execution_time.sum() / kg.execution_time_paper.sum(), g.time_ratio.describe(), kg.sort_values("time_ratio").tail(4)[["data_products", "execution_time", "execution_time_paper", "time_ratio"]], (g.time_ratio > 1.25).sum())
