"""The two measurements added after the planned one (reasons and dates at the end of TIEU-CHI.md).
usage: python e33_added_runs.py <folder with 14b-linux-*, 14b-thp-*> <folder with xn-* (fresh AMD EPYC 7763 machines)> <clone of the authors' repository> <results folder>"""
import csv, glob, json, os, re, statistics as st, sys
R, X, A, O = sys.argv[1:5]; D = os.path.join(A, "Connector/ValidationFramework/experiments"); rd = lambda f: list(csv.DictReader(open(f))); E = lambda r: float(r["execution_time"]); N, M = 343552, 21987328
P = {k: {int(r["size"]): r for r in rd(f"{D}/framework_comparision/{k}_benchmark_results.csv")} for k in ("framework", "shacl")}; G = {int(r["data_products"]): E(r) for r in rd(f"{D}/Ecosystem/results.csv")}; rows = []
def load(pat, group):
    for f in sorted(glob.glob(pat, recursive=True)):
        d = os.path.dirname(f); i = re.search(r"framework_(\d+)_", f).group(1); a = {int(r["size"]): E(r) for r in rd(f)}; s = {int(r["size"]): E(r) for r in rd(f"{d}/shacl_{i}_shacl_benchmark_results.csv")}
        rows.append(dict(group=group, job=os.path.basename(d), cpu=json.load(open(d + "/machine.json"))["cpu"], run=i, sizes=f"{len(a)}/{len(s)}", rdfvalidator_343552_s=s[N], framework_343552_s=a[N], framework_21987328_s=a[M], times_faster=s[N] / a[N]))
load(f"{R}/14b-linux-*/framework_*_results.csv", "planned"); load(f"{R}/14b-thp-[0-9]*/framework_*_results.csv", "THP as in Debian"); load(f"{X}/**/xn-*/framework_*_results.csv", "fresh EPYC 7763")
w = csv.DictWriter(open(f"{O}/fig14b_added_runs.csv", "w", newline=""), rows[0]); w.writeheader(); w.writerows(rows)
def line(name, q):
    v = lambda k: [r[k] for r in q]; s = lambda k, d: f"{st.median(v(k)):,.{d}f} ({min(v(k)):,.{d}f} to {max(v(k)):,.{d}f})"; print(f"| {name} | {len({r['job'] for r in q})} / {len(q)} | {s('times_faster', 0)} | {s('rdfvalidator_343552_s', 1)} | {s('framework_343552_s', 3)} | {s('framework_21987328_s', 1)} |")
print("| group | machines / runs | times faster, 343,552 rows | RDFValidator (s) | framework (s) | framework, 21,987,328 rows (s) |"); print("|---" * 6 + "|"); p = P; print(f"| paper | 1 / 1 | {E(p['shacl'][N]) / E(p['framework'][N]):,.0f} | {E(p['shacl'][N]):.1f} | {E(p['framework'][N]):.3f} | {E(p['framework'][M]):.1f} |")
for g in dict.fromkeys(r["group"] for r in rows):
    q = [r for r in rows if r["group"] == g]; line(g, q)
    for c in sorted({r["cpu"] for r in q}): line("  " + re.sub(r"\(R\)|\(TM\)| CPU.*| \d+-Core.*", "", c), [r for r in q if r["cpu"] == c])
print(); cpus = {}
for f in glob.glob(f"{X}/**/xn-*/cpu.txt", recursive=True): c = open(f).read().split(":")[1].strip(); cpus[c] = cpus.get(c, 0) + 1
print("machines drawn for the confirmation:", cpus)
for f in sorted(glob.glob(f"{X}/**/xn-*/fig14a_original.csv", recursive=True)):
    t = {}; [t.setdefault(r["policy"], []).append(float(r["planner_ms"])) for r in rd(f)]; print(f.split(os.sep)[-2], "Fig. 14a planner ms (paper 526 to 616):", {k: round(st.median(v)) for k, v in t.items() if k != "p1"})
for f in sorted(glob.glob(f"{X}/**/xn-*/runs/fig14c*.csv", recursive=True)): g = {int(r["data_products"]): E(r) for r in rd(f)}; print(f.split(os.sep)[-3], "Fig. 14c, ours / paper:", {n: round(g[n] / G[n], 2) for n in sorted(g)})
g7 = [{int(r["data_products"]): r for r in rd(f)} for f in sorted(glob.glob(f"{X}/**/xn-*/runs/fig14c*.csv", recursive=True))]; gl = [{int(r["data_products"]): r for r in rd(f)} for f in sorted(glob.glob(f"{R}/14c-linux-*/runs/fig14c*.csv"))]
out = [dict(group=n, machine=i + 1, data_products=k, execution_time=E(g[k]), operations=g[k]["operations"], paper_time=G[k], ours_vs_paper=round(E(g[k]) / G[k], 3)) for n, s in (("planned, GitHub Linux", gl), ("fresh EPYC 7763", g7)) for i, g in enumerate(s) for k in sorted(g) if k % 10 == 0]
w = csv.DictWriter(open(f"{O}/fig14c_added_runs.csv", "w", newline=""), out[0]); w.writeheader(); w.writerows(out)
PO = {int(r["data_products"]): r["operations"] for r in rd(f"{D}/Ecosystem/results.csv")}
for n, s in (("planned", gl), ("fresh EPYC 7763", g7)):
    print(n, "Fig. 14c, median (range) at 30, 60, 90 data products:", "; ".join(f"{st.median(E(g[k]) for g in s):.1f} ({min(E(g[k]) for g in s):.1f} to {max(E(g[k]) for g in s):.1f}), paper {G[k]:.1f}" for k in (30, 60, 90)), "| operations equal:", sum(int(float(g[k]["operations"])) == int(float(PO[k])) for g in s for k in g), "of", sum(len(g) for g in s))
r7 = [r["ours_vs_paper"] for r in out if r["group"] == "fresh EPYC 7763"]; print("fresh EPYC 7763, all 30 points ours / paper:", min(r7), st.median(r7), max(r7))
if len(sys.argv) > 5:
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt; F = sys.argv[5]; INK, SUB = "#191919", "#666666"
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11, "axes.edgecolor": "#bbbbbb", "axes.labelcolor": SUB, "xtick.color": SUB, "ytick.color": SUB, "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": "#e4e4e4", "axes.axisbelow": True, "legend.frameon": False})
    fig, a = plt.subplots(figsize=(9, 5), layout="constrained"); x = list(range(10, 101, 10))
    for s, c, m, n in ((gl, "#257de0", "o", "3 máy GitHub của lần đo chính thức"), (g7, "#f47230", "s", "3 máy AMD EPYC 7763 của lần đo xác nhận")):
        a.fill_between(x, [min(E(g[k]) for g in s) for k in x], [max(E(g[k]) for g in s) for k in x], color=c, alpha=.18, lw=0); a.plot(x, [st.median(E(g[k]) for g in s) for k in x], color=c, lw=2, marker=m, ms=6, mec="white", label=f"{n}: trung vị và khoảng")
    a.plot(x, [G[k] for k in x], color=INK, ls="--", lw=1.6, marker="D", ms=4.5, zorder=5, label="Bài báo (CSV của tác giả)"); a.set(xlabel="Số data product (số policy = số data product / 10)", ylabel="Thời gian lập kế hoạch (giây)", ylim=(0, None)); a.set_xticks(x); fig.legend(loc="outside lower center", labelcolor=INK); fig.savefig(f"{F}/so_sanh_14c_epyc7763.png", dpi=200, facecolor="white"); plt.close(fig)
    fig, a = plt.subplots(figsize=(10, 4.4), layout="constrained"); L = [("planned", "Lần đo chính thức\n9 máy, 27 lần", "#257de0", "o"), ("fresh EPYC 7763", "Xác nhận trên EPYC 7763\n3 máy mới, 9 lần", "#f47230", "s"), ("THP as in Debian", "Bộ nhớ đặt như Debian 12\n9 máy, 27 lần", "#00b894", "^")]
    for i, (g, n, c, m) in enumerate(L):
        v = sorted(r["times_faster"] for r in rows if r["group"] == g); a.scatter(v, [i + ((k % 5) - 2) * .07 for k in range(len(v))], color=c, marker=m, s=48, edgecolor="white", lw=.8, zorder=3); q = st.median(v); a.vlines(q, i - .3, i + .3, color=INK, lw=2, zorder=4); a.annotate(f"trung vị {q:,.0f}".replace(",", "."), (q, i - .32), xytext=(4, 1), textcoords="offset points", ha="right", va="bottom", color=INK, fontsize=10)
    pv = E(P["shacl"][N]) / E(P["framework"][N]); a.axvline(pv, color=INK, ls="--", lw=1.5); a.annotate("bài báo 1.782", (pv, 2.62), xytext=(6, 0), textcoords="offset points", color=INK, fontsize=10); a.set_yticks(range(3), [n for _, n, _, _ in L]); a.set_ylim(2.75, -.65); a.grid(axis="y", visible=False); a.set_xlim(0, None); a.xaxis.set_major_formatter(lambda x, _: f"{x:,.0f}".replace(",", ".")); a.set_xlabel("Framework nhanh hơn RDFValidator bao nhiêu lần ở 343.552 dòng, mỗi dấu là một lần chạy"); fig.savefig(f"{F}/so_sanh_14b_ba_dot.png", dpi=200, facecolor="white")
