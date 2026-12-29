"""Side-by-side figures: the paper's published numbers against every public run.
usage: python e30_figures.py <folder with the job outputs> <clone of the authors' repository> <results folder of e29> <figure folder>"""
import csv, glob, os, re, statistics as st, sys
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
R, A, O, F = sys.argv[1:5]; os.makedirs(F, exist_ok=True); D = os.path.join(A, "Connector/ValidationFramework/experiments"); rd = lambda f: list(csv.DictReader(open(f)))
INK, SUB, GRID = "#191919", "#666666", "#e4e4e4"; COL = {"GitHub Linux": "#257de0", "Intel thế hệ 8": "#f47230", "Intel thế hệ 8, Linux": "#00b894"}; MK = {"GitHub Linux": "o", "Intel thế hệ 8": "s", "Intel thế hệ 8, Linux": "^"}
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11, "axes.edgecolor": "#bbbbbb", "axes.labelcolor": SUB, "xtick.color": SUB, "ytick.color": SUB, "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": GRID, "grid.linewidth": .8, "axes.axisbelow": True, "legend.frameon": False})
vi = lambda x, d=0: f"{x:,.{d}f}".replace(",", "_").replace(".", ",").replace("_", ".")
def save(fig, n): fig.savefig(f"{F}/{n}.png", dpi=200, bbox_inches="tight", facecolor="white"); plt.close(fig); print(f"{F}/{n}.png")
def band(ax, pts, c):      # pts {x: [values]}; line = median, band = lowest to highest run
    x = sorted(pts); ax.fill_between(x, [min(pts[i]) for i in x], [max(pts[i]) for i in x], color=COL[c], alpha=.18, lw=0); ax.plot(x, [st.median(pts[i]) for i in x], color=COL[c], lw=2, marker=MK[c], ms=5, mec="white", mew=.8, label=f"{c}: trung vị và khoảng mọi lần chạy")
b = rd(f"{O}/fig14b_all_runs.csv") if os.path.exists(f"{O}/fig14b_all_runs.csv") else []; P = {k: {int(r["size"]): float(r["execution_time"]) for r in rd(f"{D}/framework_comparision/{k}_benchmark_results.csv")} for k in ("shacl", "framework")}
cl = [c for c in COL if any(r["machine_class"] == c for r in b)]
if b:
    fig, ax = plt.subplots(1, 2, figsize=(12.5, 5), layout="constrained")
    for a, k, col, t in ((ax[0], "shacl", "rdfvalidator_s", "RDFValidator (SHACL)"), (ax[1], "framework", "framework_s", "Framework (UDF)")):
        for c in cl:
            pts = {}
            for r in b:
                if r["machine_class"] == c and r[col]: pts.setdefault(int(r["size"]), []).append(float(r[col]))
            if pts: band(a, pts, c)
        x = sorted(P[k]); a.plot(x, [P[k][i] for i in x], color=INK, lw=1.6, ls="--", marker="D", ms=4.5, label="Bài báo (CSV của tác giả)", zorder=5)
        a.set(xscale="log", yscale="log", xlabel="Số dòng", ylabel="Thời gian (giây)"); a.set_title(t, loc="left", color=INK, fontsize=12, fontweight="bold")
    h, l = ax[1].get_legend_handles_labels(); fig.legend(h, l, loc="outside lower center", ncols=2, labelcolor=INK); save(fig, "so_sanh_14b")
    fig, a = plt.subplots(figsize=(9, 5), layout="constrained")
    for c in cl:
        pts = {}
        for r in b:
            if r["machine_class"] == c and r["times_faster"]: pts.setdefault(int(r["size"]), []).append(float(r["times_faster"]))
        if pts: band(a, pts, c)
    x = sorted(P["shacl"]); y = [P["shacl"][i] / P["framework"][i] for i in x]; a.plot(x, y, color=INK, lw=1.6, ls="--", marker="D", ms=4.5, label="Bài báo (tính từ CSV của tác giả)", zorder=5); a.annotate(f"{vi(y[-1])} lần", (x[-1], y[-1]), xytext=(-8, 10), textcoords="offset points", ha="right", color=INK)
    a.set(xscale="log", yscale="log", xlabel="Số dòng", ylabel="Framework nhanh hơn RDFValidator (lần)"); fig.legend(loc="outside lower center", ncols=2, labelcolor=INK); save(fig, "so_sanh_14b_ti_so_theo_co")
    n = 343552; s = [r for r in b if int(r["size"]) == n and r["times_faster"]]
    if s:
        name = lambda j: re.sub(r"\(R\)|\(TM\)|\(r\)| CPU.*| \d+-Core.*", "", next(r["cpu"] for r in s if r["job"] == j)).replace("INTEL", "Intel").replace("XEON", "Xeon").strip(); jobs = sorted({r["job"] for r in s}, key=lambda j: (list(COL).index(next(r["machine_class"] for r in s if r["job"] == j)), name(j), j)); fig, a = plt.subplots(figsize=(10, .42 * len(jobs) + 1.8), layout="constrained"); paper = P["shacl"][n] / P["framework"][n]
        for i, j in enumerate(jobs):
            r = [q for q in s if q["job"] == j]; c = r[0]["machine_class"]; a.scatter([float(q["times_faster"]) for q in r], [i] * len(r), color=COL[c], marker=MK[c], s=60, edgecolor="white", lw=1, zorder=3, label=c if j == next(k for k in jobs if next(q["machine_class"] for q in s if q["job"] == k) == c) else None)
        a.axvline(paper, color=INK, ls="--", lw=1.6, label=f"Bài báo: {vi(paper)} lần"); a.set_yticks(range(len(jobs)), [f"{name(j)}, máy {sum(name(k) == name(j) for k in jobs[:i + 1])}" for i, j in enumerate(jobs)]); a.xaxis.set_major_formatter(lambda x, _: vi(x)); a.invert_yaxis(); a.grid(axis="y", visible=False)
        a.set_xlim(left=0); a.set_xlabel("Framework nhanh hơn RDFValidator bao nhiêu lần ở 343.552 dòng, mỗi dấu là một lần chạy"); fig.legend(loc="outside lower center", ncols=4, labelcolor=INK); save(fig, "so_sanh_14b_so_lan")
g = rd(f"{O}/fig14c_all_runs.csv") if os.path.exists(f"{O}/fig14c_all_runs.csv") else []
if g:
    fig, a = plt.subplots(figsize=(9, 5), layout="constrained")
    for c in COL:
        pts = {}
        for r in g:
            if r["machine_class"] == c and int(r["data_products"]) % 10 == 0: pts.setdefault(int(r["data_products"]), []).append(float(r["execution_time"]))
        if pts: band(a, pts, c)
    p = {int(r["data_products"]): float(r["execution_time"]) for r in rd(f"{D}/Ecosystem/results.csv")}; x = [i for i in sorted(p) if i % 10 == 0 and i <= max(int(r["data_products"]) for r in g)]; a.plot(x, [p[i] for i in x], color=INK, lw=1.6, ls="--", marker="D", ms=4.5, label="Bài báo (CSV của tác giả)", zorder=5)
    a.set(xlabel="Số data product (số policy = số data product / 10)", ylabel="Thời gian lập kế hoạch (giây)", ylim=(0, None)); fig.legend(loc="outside lower center", ncols=2, labelcolor=INK); save(fig, "so_sanh_14c")
fa = sorted(f for f in glob.glob(f"{R}/*/fig14a_original.csv") if os.path.basename(os.path.dirname(f)).startswith(("ket-luan-", "14b-intel8-")))
if fa:
    p = {r["policy"]: float(r["ms"]) for r in rd(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../results/fig14a_digitized.csv")) if r["part"] == "planner"}; pol = list(p); fig, a = plt.subplots(figsize=(9, 5), layout="constrained")
    for k, c in enumerate(COL):
        v = {q: [float(r["planner_ms"]) for f in fa for r in rd(f) if r["policy"] == q and ("intel8" in f) == (c != "GitHub Linux")] for q in pol} if c != "Intel thế hệ 8, Linux" else {}
        if not any(v.values()): continue
        X = [i + (-.16 if k == 0 else .16) for i in range(len(pol))]; a.vlines(X, [min(v[q]) for q in pol], [max(v[q]) for q in pol], color=COL[c], lw=5, alpha=.3); a.scatter(X, [st.median(v[q]) for q in pol], color=COL[c], marker=MK[c], s=70, edgecolor="white", zorder=3, label=f"{c}: trung vị và khoảng mọi lần chạy")
    a.hlines([p[q] for q in pol], [i - .36 for i in range(len(pol))], [i + .36 for i in range(len(pol))], color=INK, ls="--", lw=1.8, label="Bài báo (đọc từ Hình 14a)"); a.set_xticks(range(len(pol)), pol); a.grid(axis="x", visible=False); a.set(ylabel="Thời gian planner (ms)", ylim=(0, None)); fig.legend(loc="outside lower center", ncols=2, labelcolor=INK); save(fig, "so_sanh_14a")
