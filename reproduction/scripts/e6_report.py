"""Merge the partial CSVs, draw Fig. 14a-c next to the published numbers, write summary.json."""
import os, glob, json
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import common
R = common.OUT; REPO = common.base_repo()
EXP = os.path.join(REPO, "Connector/ValidationFramework/experiments")
FIG = os.path.join(R, "figures"); os.makedirs(FIG, exist_ok=True)
BLUE, ORANGE, AQUA, INK, GRID = "#2a78d6", "#eb6834", "#1baf7a", "#52514e", "#e1e0d9"
plt.rcParams.update({"font.size": 11, "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": INK, "axes.grid": True,
                     "grid.color": GRID, "grid.linewidth": .7, "axes.axisbelow": True, "lines.linewidth": 2, "lines.markersize": 6, "savefig.dpi": 200, "savefig.bbox": "tight"})
S = {}
def parts(pat):
    fs = sorted(glob.glob(os.path.join(R, pat)))
    return pd.concat([pd.read_csv(f) for f in fs], ignore_index=True) if fs else None

t = parts("runs/tp3_*.csv")
if t is not None:
    t.to_csv(os.path.join(R, "tp3_policy_execution_all_runs.csv"), index=False)
    S["tp3_success"] = {f"{c}|{d}|{p}": f"{int(x.ok.sum())}/{len(x)}" for (c, d, p), x in t.groupby(["code", "dp", "policy"])}

ORDER = ["Privacy", "Statistical Properties", "Schema Validation", "Fairness", "Data Consistency"]
if os.path.exists(os.path.join(R, "fig14a_original.csv")):
    o = pd.read_csv(os.path.join(R, "fig14a_original.csv")).groupby("pattern").median(numeric_only=True).loc[ORDER]
    c = pd.read_csv(os.path.join(R, "fig14a_corrected.csv")).groupby("pattern").median(numeric_only=True).loc[ORDER]
    fig, ax = plt.subplots(1, 2, figsize=(12, 4.6), sharey=True); x = np.arange(5)
    for a, d, cols, title in [(ax[0], o, [("planner_ms", "Planner", ORANGE), ("translator_ms", "Translator (as published)", AQUA)], "Authors' script, unmodified"),
                              (ax[1], c, [("planner_ms", "Planner", ORANGE), ("translator_ms", "Translator (id bug fixed)", AQUA), ("udf_ms", "UDF run, 671 rows", BLUE)], "Corrected measurement")]:
        w = .8 / len(cols)
        for i, (k, l, col) in enumerate(cols):
            b = a.bar(x + (i - (len(cols) - 1) / 2) * w, d[k], w * .92, color=col, label=l)
            a.bar_label(b, [f"{v:.2g}" if v < 1 else f"{v:.0f}" for v in d[k]], fontsize=8, color=INK)
        a.set_yscale("log"); a.set_ylim(1e-2, 3e4); a.set_xticks(x, [s.replace(" ", "\n") for s in ORDER]); a.set_title(title, loc="left"); a.legend(frameon=False, loc="upper left", fontsize=9); a.grid(axis="x", visible=False)
    ax[0].set_ylabel("Time (ms, log)"); fig.savefig(os.path.join(FIG, "fig14a.png")); plt.close(fig)
    S["fig14a_original_median_ms"] = o[["planner_ms", "translator_ms"]].round(4).to_dict("index")
    S["fig14a_corrected_median_ms"] = c[["planner_ms", "translator_ms", "udf_ms"]].round(2).to_dict("index")

f, s = parts("runs/fig14b_framework_p2.csv"), parts("runs/fig14b_shacl_*.csv")
af, as_ = parts("runs/fig14b_authors_framework_*.csv"), parts("runs/fig14b_authors_shacl_*.csv")   # the authors' own scripts, run alone (container only)
pf = pd.read_csv(os.path.join(EXP, "framework_comparision/framework_benchmark_results.csv")); ps = pd.read_csv(os.path.join(EXP, "framework_comparision/shacl_benchmark_results.csv"))
if f is not None and s is not None:
    s = s.sort_values("size"); s.to_csv(os.path.join(R, "fig14b_rdfvalidator.csv"), index=False)
    allf = parts("runs/fig14b_framework_*.csv"); allf.to_csv(os.path.join(R, "fig14b_framework.csv"), index=False)
    if "total_time" not in f: f["total_time"] = f.planner_s + f.translator_s + f.execution_time   # notebook v1 output
    ft = f.groupby("size").total_time.median(); fm = f.groupby("size").execution_time.median(); ok = s[s.success == True].groupby("size", as_index=False).median(numeric_only=True)
    fig, ax = plt.subplots(figsize=(8.6, 5.4))
    ax.plot(ps["size"], ps.execution_time, "--o", color=ORANGE, alpha=.45, mfc="white", label="RDFValidator, paper")
    if as_ is not None:
        am = as_.groupby("size", as_index=False).median(numeric_only=True); ax.plot(am["size"], am.execution_time, "-o", color=ORANGE, label="RDFValidator, ours: authors' script, median of 3")
    else: am = ok; ax.plot(ok["size"], ok.execution_time, "-o", color=ORANGE, label="RDFValidator, ours")
    ax.plot(pf["size"], pf.execution_time, "--o", color=BLUE, alpha=.45, mfc="white", label="Framework, paper")
    ax.plot(ft.index, ft.values, "-o", color=BLUE, label="Framework, ours: plan + translate + UDF (paper text)")
    drawn = af.groupby("size").execution_time.median() if af is not None else fm   # for the figure only: summary.json keeps the two experiments apart
    ax.plot(drawn.index, drawn.values, ":o", color=BLUE, ms=4, label="Framework, ours: UDF only (published script)")
    ax.plot(ok["size"], ok.rdf_conversion_time + ok.fixed_shape_no_inference_time, "-s", color=AQUA, label="RDF + SHACL, fixed shape, no inference (extra)")
    for d, y, col in [(am.iloc[-1]["size"], am.iloc[-1].execution_time, ORANGE), (ft.index[-1], ft.iloc[-1], BLUE)]:
        ax.annotate(f"{y:,.1f} s\n{int(d):,} rows", (d, y), xytext=(8, -4), textcoords="offset points", fontsize=9, color=INK)
    ax.set_xscale("log"); ax.set_yscale("log"); ax.set_xlabel("Rows"); ax.set_ylabel("Time (s)"); ax.set_xlim(right=1.5e8); ax.legend(frameon=False, fontsize=9, loc="upper center", bbox_to_anchor=(.5, -.13), ncol=2)
    fig.savefig(os.path.join(FIG, "fig14b.png")); plt.close(fig)
    b = ok.iloc[-1]; big = ok[ok["size"] >= 5000] if ok["size"].max() >= 20000 else ok
    if as_ is not None:
        q = lambda d, n: sorted(d[d["size"] == n].execution_time.round(3))
        S["fig14b_authors_scripts"] = dict(rdfvalidator_343552_s=q(as_, 343552), framework_343552_s=q(af, 343552), framework_21987328_s=q(af, 21987328))
    S["fig14b"] = dict(rdfvalidator_rows=int(b["size"]), rdfvalidator_s=b.execution_time, shacl_share=b.shacl_validation_time / b.execution_time, framework_total_s_same_rows=ft.get(b["size"]), framework_udf_s_same_rows=fm.get(b["size"]), framework_total_s_671=ft.iloc[0], framework_udf_s_671=fm.iloc[0], framework_max_total_s=ft.iloc[-1],
                       framework_max_rows=int(fm.index[-1]), framework_max_udf_s=fm.iloc[-1],
                       loglog_slope_rdfvalidator_ours=float(np.polyfit(np.log(big["size"]), np.log(big.execution_time), 1)[0]),
                       loglog_slope_rdfvalidator_paper=float(np.polyfit(np.log(ps["size"][3:]), np.log(ps.execution_time[3:]), 1)[0]),
                       focus_nodes_published_shape=int(ok.focus_nodes_published_shape.max()), fixed_no_inference_s=b.rdf_conversion_time + b.fixed_shape_no_inference_time,
                       failures=s[s.success != True][["size", "error"]].to_dict("records"))

e = parts("runs/fig14c_*.csv"); pe = pd.read_csv(os.path.join(EXP, "Ecosystem/results.csv"))
if e is not None:
    if "dp1" in e:   # keep only runs whose dp1.json is of the planner's commit; the others only measure the effect of the third mapping
        x = e[(e.planner == "nov2024") & e.dp1.notna()].groupby(["data_products", "dp1"]).execution_time.median().unstack()
        if "head" in x: S["fig14c_mapping_effect_s"] = {int(k): v for k, v in x.dropna().round(1).to_dict("index").items()}
        e = e[e.dp1.isna() | (e.dp1 == e.planner)]
    k = ["planner", "data_products", "policies"]; sp = e.groupby(k, as_index=False).execution_time.agg(runs="size", time_min="min", time_max="max")
    m = e.groupby(["planner", "data_products", "policies"], as_index=False).median(numeric_only=True).merge(sp, on=k).merge(pe, on=["data_products", "policies"], suffixes=("", "_paper"))
    m["operations_match"] = m.operations == m.operations_paper; m["time_ratio"] = m.execution_time / m.execution_time_paper
    m = m.sort_values(["planner", "data_products"]); m.to_csv(os.path.join(R, "fig14c.csv"), index=False)
    old, new = m[m.planner == "nov2024"], m[m.planner == "head"]
    fig, ax = plt.subplots(figsize=(8.6, 5.2))
    ax.plot(pe.operations, pe.execution_time, "--", color=ORANGE, label="Paper (published results.csv)")
    if len(old): ax.plot(old.operations, old.execution_time, "-o", color=BLUE, ms=4, label="Ours, planner committed with that results.csv (Nov 2024)")
    if len(new): ax.plot(new.operations, new.execution_time, "-s", color=AQUA, ms=5, label="Ours, planner now in the repository")
    ax.set_xlabel("Operations generated (2 × data products × policies)"); ax.set_ylabel("Planning time (s)"); ax.set_ylim(bottom=0); ax.legend(frameon=False, loc="upper left", fontsize=9)
    fig.savefig(os.path.join(FIG, "fig14c.png")); plt.close(fig)
    if len(old) >= 50:   # the authors' surface plot needs the full grid
        from mpl_toolkits.mplot3d import Axes3D  # noqa
        d = old
        # Same construction as the authors' plot4d.py: Z = operations on a (data products x time) grid, 0 where there is no measurement
        x, y = np.unique(d.data_products), np.unique(d.execution_time); X, Y = np.meshgrid(x, y); Z, C = np.zeros(X.shape), np.zeros(X.shape)
        for v in d.itertuples():
            i, j = np.searchsorted(y, v.execution_time), np.searchsorted(x, v.data_products); Z[i, j], C[i, j] = v.operations, v.policies
        norm = plt.Normalize(0, 10); fig = plt.figure(figsize=(8.5, 7)); ax = fig.add_subplot(111, projection="3d")
        ax.plot_surface(X, Y, Z, facecolors=plt.cm.Blues(norm(C)), rstride=1, cstride=1, antialiased=True, alpha=.95)
        ax.set_xlabel("Data products", labelpad=8); ax.set_ylabel("Time (s)", labelpad=8); ax.set_zlabel("Operations", labelpad=10); ax.view_init(25, -60)
        fig.colorbar(plt.cm.ScalarMappable(cmap="Blues", norm=norm), ax=ax, label="Policies per product", shrink=.6, pad=.12)
        fig.savefig(os.path.join(FIG, "fig14c_3d.png"), pad_inches=.3); plt.close(fig)
    S["fig14c"] = {}
    for name, d in (("planner_nov2024", old), ("planner_head", new)):
        if not len(d): continue
        p = d[d.policies > 0]
        S["fig14c"][name] = dict(points=len(d), operations_all_match=bool(d.operations_match.all()), time_ratio_median=p.time_ratio.median(), time_ratio_min=p.time_ratio.min(), time_ratio_max=p.time_ratio.max(),
            table_in_fig14c=[dict(data_products=int(x.data_products), policies=int(x.policies), operations=int(x.operations), ours_s=round(x.execution_time, 1), paper_s=round(x.execution_time_paper, 1)) for x in d.itertuples() if x.data_products in (30, 60, 90)])

gp = parts("runs/gpu_*.csv")
if gp is not None:
    gp.to_csv(os.path.join(R, "gpu_comparison.csv"), index=False)
    x = gp[(gp.policy == "p2") & gp.error.isna()].groupby(["engine", "size"]).execution_time.median().unstack(0)
    fig, ax = plt.subplots(figsize=(8, 5))
    for c, col in (("cpu_pandas", BLUE), ("gpu_cudf", AQUA)):
        if c in x: ax.plot(x.index, x[c], "-o", color=col, label=c)
    ax.set_xscale("log"); ax.set_yscale("log"); ax.set_xlabel("Rows"); ax.set_ylabel("UDF time (s)"); ax.legend(frameon=False); fig.savefig(os.path.join(FIG, "gpu_extra.png")); plt.close(fig)
    S["gpu"] = x.reset_index().to_dict("records")
json.dump(S, open(os.path.join(R, "summary.json"), "w"), indent=2, default=float)
print(json.dumps(S, indent=2, default=float))
