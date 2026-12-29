"""Tổng hợp CSV thành summary.json và hình. Chạy lại được sau mỗi đợt đo."""
import glob
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np, pandas as pd
from matplotlib.ticker import FuncFormatter
from common import *

INK, INK2, GRID = "#191919", "#666666", "#e4e4e4"
plt.rcParams.update({"font.size": 13, "text.color": INK, "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2,
    "axes.edgecolor": "#c8c8c8", "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": GRID,
    "grid.linewidth": 1, "axes.axisbelow": True, "lines.linewidth": 2, "lines.markersize": 7, "axes.titlesize": 14,
    "axes.titlelocation": "left", "legend.frameon": False, "figure.facecolor": "white"})
C = {"original": "#257de0", "dsv_pandas": "#f47230", "dsv_duckdb": "#00b894", "pandas_manual": "#f2a600", "pandera": "#ee7fac",
     "great_expectations": "#008a17", "shacl_fair": "#6a4ce2", "shacl_paper": "#ec4647", "dsv_cudf": "#6a4ce2"}
N = {"original": "Mã gốc (4 UDF)", "dsv_pandas": "DSV+ pandas", "dsv_duckdb": "DSV+ DuckDB", "dsv_duckdb1": "DSV+ DuckDB, 1 luồng",
     "pandas_manual": "pandas viết tay", "pandera": "Pandera", "great_expectations": "Great Expectations",
     "shacl_fair": "SHACL sửa shape,\nkhông suy diễn", "shacl_fair_rdfs": "SHACL sửa shape, RDFS", "shacl_paper": "SHACL của bài báo (không kiểm tra dòng nào)",
     "dsv_cudf": "DSV+ cuDF (GPU)", "dsv_allcols": "DSV+ gộp, đọc mọi cột"}
S = {}
vn = lambda x, _=None: f"{x:,.0f}".replace(",", ".") if x >= 1 else f"{x:g}".replace(".", ",")
def cat(p):
    fs = sorted(glob.glob(str(RES / "runs" / p)))
    return pd.concat([pd.read_csv(f).assign(src=Path(f).stem) for f in fs]) if fs else None
def logfmt(ax, *w):
    for a in w: getattr(ax, a + "axis").set_major_formatter(FuncFormatter(vn))
def slope(x, y):
    return float(np.polyfit(np.log(x), np.log(y), 1)[0])


def tn1():
    d = cat("exp1_*.csv")
    if d is None: return
    ok = d[d.ok == True]
    m = ok.groupby(["tool", "rows"]).agg(run_s=("run_s", "median"), lo=("run_s", "min"), hi=("run_s", "max"), n=("run_s", "size"),
                                         rss_peak_MB=("rss_peak_MB", "median")).reset_index()
    m.to_csv(RES / "exp1_summary.csv", index=False)
    fail = d[d.ok != True].reindex(columns=["tool", "rows", "error"]); fail.to_csv(RES / "exp1_failures.csv", index=False)
    S["tn1"] = {t: {str(int(r.rows)): [round(r.run_s, 3), round(r.rss_peak_MB)] for r in g.itertuples()} for t, g in m.groupby("tool")}
    fig, ax = plt.subplots(1, 2, figsize=(14, 6.3), sharex=False)
    for a, ts, ti in ((ax[0], ["original", "shacl_paper", "shacl_fair", "dsv_duckdb"], "So với hướng RDF + SHACL"),
                      (ax[1], ["original", "great_expectations", "pandera", "pandas_manual", "dsv_pandas", "dsv_duckdb"], "So với công cụ kiểm tra dữ liệu bảng")):
        for t in ts:
            g = m[m.tool == t]
            g = g[g.rows >= (671 if a is ax[0] else 40000)]
            if not len(g): continue
            a.plot(g.rows, g.run_s, "-o", color=C[t], mec="white", mew=1.5, label=N[t].replace("\n", " "))
        a.set_xscale("log"); a.set_yscale("log"); logfmt(a, "x", "y"); a.set_title(ti); a.set_xlabel("Số dòng"); a.set_ylabel("Thời gian đọc CSV và kiểm tra 4 luật (s)")
        a.legend(fontsize=11, loc="upper center", bbox_to_anchor=(.5, -.15), ncol=2 if a is ax[0] else 3)
    fig.tight_layout(); fig.savefig(FIG / "tn1_time.png", dpi=170); plt.close(fig)
    big = m.rows.max(); g = m[(m.rows == big)].sort_values("rss_peak_MB")
    if len(g):
        fig, ax = plt.subplots(figsize=(9, .55 * len(g) + 1.6))
        ax.barh([N[t].replace("\n", " ") for t in g.tool], g.rss_peak_MB / 1024, height=.55, color="#257de0")
        for i, v in enumerate(g.rss_peak_MB / 1024): ax.text(v, i, f"  {v:.1f}".replace(".", ","), va="center", color=INK)
        ax.set_xlabel(f"Bộ nhớ đỉnh của tiến trình (GiB), {vn(big)} dòng"); ax.grid(axis="y", visible=False)
        fig.tight_layout(); fig.savefig(FIG / "tn1_memory.png", dpi=170); plt.close(fig)


def tn2():
    a = pd.read_csv(RES / "exp2a_operators.csv", keep_default_na=False)
    grades = ["đúng", "sai", "không kết luận", "lỗi"]; col = ["#0aac23", "#dc3c3d", "#fbb315", "#f18a59"]
    bars = [("Độ đầy đủ, mã gốc", a[a.pattern == "chất lượng"].original_grade), ("Độ đầy đủ, DSV+", a[a.pattern == "chất lượng"].dsv_grade),
            ("Điều cấm, mã gốc", a[a.pattern != "chất lượng"].original_grade), ("Điều cấm, DSV+", a[a.pattern != "chất lượng"].dsv_grade)]
    S["tn2a"] = {n: {k: int(v) for k, v in s.value_counts().items()} for n, s in bars}
    fig, ax = plt.subplots(figsize=(11, 4)); names = [b[0] for b in bars][::-1]; left = np.zeros(4)
    for g, c in zip(grades, col):
        v = np.array([(s == g).sum() for _, s in bars][::-1]); ax.barh(names, v, left=left, height=.5, color=c, edgecolor="white", linewidth=2, label=g)
        for i, x in enumerate(v):
            if x: ax.text(left[i] + x / 2, i, str(x), ha="center", va="center", color=INK if g in ("không kết luận", "lỗi") else "white", fontweight="bold")
        left += v
    ax.set_xlabel("Số ca kiểm thử (24 ca mỗi hàng: 6 toán tử x 2 cách viết x đạt/vi phạm)"); ax.grid(axis="y", visible=False)
    ax.legend(ncol=4, loc="lower center", bbox_to_anchor=(.45, 1.0)); fig.tight_layout(); fig.savefig(FIG / "tn2_operators.png", dpi=170); plt.close(fig)
    b = pd.read_csv(RES / "exp2b_faults.csv"); p = b.pivot_table(index="tool", columns="fault", values="correct", aggfunc=["sum", "size"])
    S["tn2b"] = {t: f"{int(g.correct.sum())}/{len(g)}" for t, g in b.groupby("tool")}
    S["tn2c"] = pd.read_csv(RES / "exp2c_monoid.csv").to_dict("records")
    e = pd.read_csv(RES / "exp2d_multi_denial.csv"); S["tn2d"] = {t: f"{int(g.correct.sum())}/{len(g)}" for t, g in e.groupby("planner")}


def tn3():
    d = cat("own_*.csv")
    if d is None: return
    m = d.groupby(["planner", "operations"]).agg(s=("seconds", "median"), lo=("seconds", "min"), hi=("seconds", "max"), n=("seconds", "size"), parse=("sparql_parse_s", "median")).reset_index()
    m["parse_share"] = m.parse / m.s; m.to_csv(RES / "exp3_scale_summary.csv", index=False)
    fig, ax = plt.subplots(1, 2, figsize=(14, 6), gridspec_kw=dict(width_ratios=[1.25, 1]))
    a = ax[0]                                              # không vẽ đường của bài báo: khác máy, chạy song song, dp1.json mới hơn
    for v, c, l in (("head", "#257de0", "Planner trong repo hiện nay"), ("nov2024", "#f2a600", "Planner tháng 11/2024"), ("DSV+", "#f47230", "DSV+")):
        g = m[m.planner == v]; a.plot(g.operations, g.s, "-o", color=c, mec="white", mew=1.5, label=l)
        a.annotate(f"{g.s.iloc[-1]:.0f} s" if g.s.iloc[-1] > 10 else f"{g.s.iloc[-1]:.1f} s".replace(".", ","), (g.operations.iloc[-1], g.s.iloc[-1]), xytext=(8, 0), textcoords="offset points", va="center", color=INK)
    a.set_xscale("log"); a.set_yscale("log"); logfmt(a, "x", "y"); a.set_xlabel("Số toán tử trong các policy checker"); a.set_ylabel("Thời gian lập kế hoạch (s)"); a.legend(fontsize=11, loc="upper center", bbox_to_anchor=(.5, -.15), ncol=2); a.set_title("Mở rộng quy mô data space (3 tiến trình song song)")
    S["tn3_scale"] = {v: {str(int(r.operations)): [round(r.s, 2), int(r.n), round(r.parse_share, 2)] for r in g.itertuples()} for v, g in m.groupby("planner")}
    S["tn3_slope_vs_checkers"] = {v: round(slope(g.operations, g.s), 2) for v, g in m[m.operations >= 100].groupby("planner") if len(g) > 1}
    q = cat("abl_*.csv")
    if q is not None:
        nd, npol = int(q.data_products.iloc[0]), int(q.policies.iloc[0])
        q = q.groupby(["scenario", "planner"]).seconds.agg(["median", "min", "max", "size"]).reset_index(); q.to_csv(RES / "exp3_ablation_summary.csv", index=False)
        g = q[q.scenario == "own"].set_index("planner")["median"].reindex(["DSV+", "-memo", "-dispatch", "-batch", "-inplace", "-prepared"])[::-1]
        L = {"DSV+": "DSV+ đầy đủ", "-inplace": "bỏ thêm tại chỗ", "-dispatch": "bỏ chọn luật theo kiểu", "-prepared": "bỏ phân tích cú pháp một lần", "-memo": "bỏ dùng lại kế hoạch", "-batch": "ghi đĩa sau mỗi data product"}
        b = ax[1]; b.barh([L[i] for i in g.index], g.values, height=.5, color=["#f47230" if i == "DSV+" else "#84b9f3" for i in g.index])
        for i, v in enumerate(g.values): b.text(v, i, f"  {v:.1f}".replace(".", ","), va="center", color=INK)
        b.set_xlabel(f"Thời gian (s), {nd} product x {npol} chính sách"); b.set_title("Bỏ từng tối ưu"); b.grid(axis="y", visible=False); b.margins(x=.15)
        S["tn3_ablation"] = {f"{r.scenario}|{r.planner}": round(r["median"], 2) for _, r in q.iterrows()}
    s = cat("shared_*.csv")
    if s is not None: S["tn3_shared"] = {f"{k[0]}|{int(k[1])}": round(v, 2) for k, v in s.groupby(["planner", "operations"]).seconds.median().items()}
    fig.tight_layout(); fig.savefig(FIG / "tn3_planner.png", dpi=170); plt.close(fig)
    S["tn3_equivalence"] = {k: f"{int(g['equal'].sum())}/{len(g)}" for k, g in pd.read_csv(RES / "exp3_equivalence.csv").groupby("case")}


def tn4():
    f = RES / "exp4a_policies.csv"
    if not f.exists(): return
    a = pd.read_csv(f); p = a.pivot_table(index="policies", columns="tool", values="seconds", aggfunc="median"); S["tn4a"] = {"rows": int(a.rows.iloc[0]), **{t: {str(k): round(v, 3) for k, v in p[t].items()} for t in p}}
    b = pd.read_csv(RES / "exp4b_incremental.csv"); q = b[b.batch > 0].pivot_table(index="rows", columns="tool", values="seconds", aggfunc="median")
    S["tn4b"] = {t: {str(int(k)): round(v, 4) for k, v in q[t].dropna().items()} for t in q}
    S["tn4c"] = pd.read_csv(RES / "exp4c_federated.csv").to_dict("records")
    fig, ax = plt.subplots(1, 2, figsize=(14, 5.8))
    for t in ("original", "dsv_pandas", "dsv_duckdb"):
        ax[0].plot(p.index, p[t], "-o", color=C[t], mec="white", mew=1.5, label=N[t].replace(" (4 UDF)", "")); ax[0].annotate(f"{p[t].iloc[-1]:.1f} s".replace(".", ","), (p.index[-1], p[t].iloc[-1]), xytext=(8, 0), textcoords="offset points", va="center", color=INK)
    ax[0].set_xscale("log", base=2); ax[0].set_yscale("log"); logfmt(ax[0], "x", "y"); ax[0].set_xlabel("Số chính sách trên một data product"); ax[0].set_ylabel("Thời gian kiểm tra (s)"); ax[0].legend(fontsize=11, loc="upper center", bbox_to_anchor=(.5, -.15), ncol=3); ax[0].set_title(f"Nhiều chính sách, {vn(a.rows.iloc[0])} dòng"); ax[0].margins(x=.12)
    for t, c, l in (("original_full", "#257de0", "Mã gốc, quét lại toàn bộ"), ("fused_full", "#f47230", "DSV+ quét lại toàn bộ"), ("incremental", "#6a4ce2", "DSV+ cộng dồn trạng thái")):
        g = q[t].dropna(); ax[1].plot(g.index / 1e6, g.values, "-o", color=c, mec="white", mew=1.5, label=l)
    ax[1].set_yscale("log"); logfmt(ax[1], "y"); ax[1].set_xlabel("Tổng số dòng sau mỗi lô thêm (triệu)"); ax[1].set_ylabel("Thời gian để có kết luận mới (s)"); ax[1].xaxis.set_major_formatter(FuncFormatter(lambda x, _: f"{x:.1f}".replace(".", ","))); ax[1].legend(fontsize=11, loc="upper center", bbox_to_anchor=(.5, -.15), ncol=3, columnspacing=1.2); ax[1].set_title("Dữ liệu thêm dần, 8 chính sách, mỗi lô 1%")
    fig.tight_layout(); fig.savefig(FIG / "tn4_fusion_incremental.png", dpi=170); plt.close(fig)


def tn5():
    """GPU: cùng bộ kiểm tra gộp trên cuDF; vẽ riêng phần đọc + kiểm tra và phần gồm cả khởi động một tiến trình."""
    d = cat("gpu_*.csv")
    if d is None: return
    d = d[d.ok == True].assign(total_s=lambda x: x.prep_s + x.run_s)
    fig, ax = plt.subplots(1, 2, figsize=(14, 6), sharey=True)
    for a, col, ti in ((ax[0], "run_s", "Đọc CSV và kiểm tra 4 luật"), (ax[1], "total_s", "Tính cả nạp thư viện và lập kế hoạch")):
        g = d.pivot_table(index="rows", columns="tool", values=col, aggfunc="median")
        for t in ("original", "dsv_pandas", "dsv_duckdb", "dsv_cudf"):
            a.plot(g.index, g[t], "-o", color=C[t], mec="white", mew=1.5, label=N[t]); y = g[t].iloc[-1]
            a.annotate((f"{y:.0f} s" if y > 100 else f"{y:.1f} s").replace(".", ","), (g.index[-1], y), xytext=(8, 0), textcoords="offset points", va="center", color=INK)
        a.set_xscale("log"); a.set_yscale("log"); logfmt(a, "x", "y"); a.set_title(ti); a.set_xlabel("Số dòng"); a.margins(x=.12)
    ax[0].set_ylabel("Thời gian (s)"); ax[1].tick_params(labelleft=True)
    h, l = ax[0].get_legend_handles_labels(); fig.legend(h, l, fontsize=11, loc="lower center", ncol=4)
    fig.tight_layout(rect=(0, .06, 1, 1)); fig.savefig(FIG / "tn5_gpu.png", dpi=170); plt.close(fig)
    S["gpu_startup_s"] = d.groupby("tool").prep_s.median().round(2).to_dict()


def lines(ax, piv, color, name, unit=" s", dx=8):
    for t in color:
        g = piv[t].dropna(); ax.plot(g.index, g.values, "-o", color=color[t], mec="white", mew=1.5, label=name[t]); y = g.iloc[-1]
        if dx: ax.annotate((f"{y:.0f}" if y >= 100 else f"{y:.1f}").replace(".", ",") + unit, (g.index[-1], y), xytext=(-4, 12) if t == "shacl_rudof" else (dx, 0), textcoords="offset points", va="center", color=INK, fontsize=11)      # nhãn rudof đặt phía trên để không đè đường Jena


def tn6():
    """Các bộ máy SHACL trên cùng shape đã sửa; hai công cụ bảng."""
    d, base = cat("exp6_*.csv"), RES / "exp1_summary.csv"
    if d is None: return
    d = d[~((d.tool == "deequ") & (d.rows == 21987328) & (d.src == "exp6_tabular"))]        # lượt 22 triệu dòng của Deequ đo lại riêng, vì lượt đầu có tiến trình khác chạy cùng
    fail = d[d.ok != True][["tool", "rows"]]; ok = d[d.ok == True]
    m = ok.groupby(["tool", "rows"]).agg(run_s=("run_s", "median"), lo=("run_s", "min"), hi=("run_s", "max"), n=("run_s", "size"), prep_s=("prep_s", "median"), peak_MB=("peak_MB", "median")).reset_index()
    m.to_csv(RES / "exp6_summary.csv", index=False); S["tn6"] = {t: {str(int(r.rows)): [round(r.run_s, 2), round(r.peak_MB)] for r in g.itertuples()} for t, g in m.groupby("tool")}; S["tn6_fail"] = fail.to_dict("records")
    p = pd.concat([m, pd.read_csv(base)]).pivot_table(index="rows", columns="tool", values="run_s"); p = p[(p.index >= 5000) & (p.index <= 5.6e6)]
    fig, ax = plt.subplots(figsize=(10, 6.4))
    c = {"shacl_fair": C["shacl_fair"], "shacl_rudof": "#ee7fac", "shacl_jena": "#ec4647", "shacl_topbraid": "#f2a600", "original": C["original"], "dsv_duckdb1": C["dsv_duckdb"]}
    lines(ax, p, c, {"shacl_fair": "SHACL: pySHACL (bộ máy của bài báo)", "shacl_rudof": "SHACL: rudof", "shacl_jena": "SHACL: Apache Jena", "shacl_topbraid": "SHACL: TopBraid", "original": N["original"], "dsv_duckdb1": N["dsv_duckdb1"]})
    ax.set_xscale("log"); ax.set_yscale("log"); logfmt(ax, "x", "y"); ax.margins(x=.1); ax.set_xlabel("Số dòng"); ax.set_ylabel("Từ CSV đến kết luận của 4 luật (s)"); ax.legend(fontsize=11, loc="upper center", bbox_to_anchor=(.5, -.13), ncol=2)
    fig.tight_layout(); fig.savefig(FIG / "tn6_shacl_engines.png", dpi=170); plt.close(fig)


def tn8():
    f = RES / "exp8b_verdict_flip.csv"
    if not f.exists(): return
    b = pd.read_csv(f).pivot_table(index="report_eps", columns="mechanism", values="wrong_pct"); d = pd.read_csv(RES / "exp8d_parties.csv").set_index("parties")
    fig, ax = plt.subplots(1, 2, figsize=(14, 6)); m = {"nhiễu tại chỗ (Tomášik)": C["original"], "gộp an toàn + 1 nhiễu, chia ô": "#6a4ce2", "DSV+: gộp an toàn + 1 nhiễu": C["dsv_pandas"]}
    lines(ax[0], b, m, {"nhiễu tại chỗ (Tomášik)": "Nhiễu ở từng bệnh viện (cơ chế của Tomášik et al.)", "gộp an toàn + 1 nhiễu, chia ô": "Gộp an toàn, một nhiễu, vẫn chia ngân sách theo ô", "DSV+: gộp an toàn + 1 nhiễu": "DSV+: gộp an toàn, một nhiễu, các ô hợp song song"}, "%")
    ax[0].set_xscale("log"); ax[0].set_xticks(list(b.index)); logfmt(ax[0], "x"); ax[0].minorticks_off(); ax[0].set_ylim(0); ax[0].margins(x=.1); ax[0].set_title("Kết luận sai, trung bình 10 chính sách, 4 bệnh viện"); ax[0].set_xlabel("Ngân sách riêng tư ε của một báo cáo"); ax[0].set_ylabel("Tỉ lệ kết luận sai (%)")
    lines(ax[1], d.rename(columns={"local_rmse": "l", "dsv_rmse": "d"}), {"l": C["original"], "d": C["dsv_pandas"]}, {"l": "", "d": ""}, " dòng")
    ax[1].set_xscale("log", base=2); logfmt(ax[1], "x"); ax[1].set_ylim(0); ax[1].margins(x=.14); ax[1].set_title("Sai số của một số đếm, ε = 0,2"); ax[1].set_xlabel("Số bên tham gia"); ax[1].set_ylabel("Căn bậc hai sai số bình phương trung bình (dòng)")
    h, l = ax[0].get_legend_handles_labels(); fig.legend(h, l, fontsize=11, loc="lower center", ncol=3); fig.tight_layout(rect=(0, .07, 1, 1)); fig.savefig(FIG / "tn8_federated.png", dpi=170); plt.close(fig)
    S["tn8"] = {k: {str(i): round(x, 1) for i, x in v.items()} for k, v in b.items()}


def tn12():
    if not (RES / "exp12d_gap.csv").exists(): return
    d = pd.read_csv(RES / "exp12d_gap.csv").set_index("parties"); a = pd.read_csv(RES / "exp12a_flip.csv"); a = a[(a.group == "có khoảng cách")]
    fig, ax = plt.subplots(1, 2, figsize=(14, 6)); z = d.rename(columns={"local_gap": "l", "dsv_gap": "d"})
    lines(ax[0], z, {"l": C["original"], "d": C["dsv_pandas"]}, {"l": "Nhiễu ở từng nơi (cách của bài B)", "d": "DSV+: một nhiễu cho cả tổng"}, " dòng")
    ax[0].plot(d.index, d.any_dp_lower_bound, ls="--", lw=1.5, color="#6b6b6b", label="Cận dưới của mọi cơ chế DP (M5)"); ax[0].set_xscale("log", base=2); logfmt(ax[0], "x"); ax[0].set_ylim(0); ax[0].margins(x=.14); ax[0].set_title("Khoảng cách tới ngưỡng cần có để sai ≤ 5%, ε = 0,2"); ax[0].set_xlabel("Số bên tham gia"); ax[0].set_ylabel("Số dòng"); ax[0].legend(fontsize=11, loc="upper left")
    import numpy as np
    K = [("UCI", 1, "UCI, 920 người\nε = 1"), ("UCI", 2, "UCI, 920 người\nε = 2"), ("Mexico", 1, "Mexico, 8,8 triệu\nε = 1"), ("Mexico", 2, "Mexico, 8,8 triệu\nε = 2")]; M = {"B4": ("Bài B, giữ ô nhỏ", "#9cc3f5"), "D1": ("DSV+, giữ ô nhỏ", "#f9b993"), "B5": ("Bài B, bỏ ô nhỏ hơn mức nhiễu", C["original"]), "D3": ("DSV+, bỏ ô nhỏ hơn mức nhiễu", C["dsv_pandas"])}
    for j, (k, (n, c)) in enumerate(M.items()):
        v = [a[(a.data == x) & (a.report_eps == e) & a.mechanism.str.startswith(k)].wrong_pct.mean() for x, e, _ in K]; b = ax[1].bar(np.arange(4) + (-.33, -.12, .12, .33)[j], v, .2, color=c, label=n); ax[1].bar_label(b, [f"{i:.1f}".replace(".", ",") for i in v], fontsize=9, padding=2)
    ax[1].set_xticks(range(4), [i[2] for i in K], fontsize=10); ax[1].set_title("Kết luận sai, 5 chính sách có khoảng cách tới ngưỡng"); ax[1].set_ylabel("Tỉ lệ kết luận sai (%)"); ax[1].set_ylim(0, 16.5); ax[1].legend(fontsize=10.5, ncol=2, loc="upper center"); fig.tight_layout(); fig.savefig(FIG / "tn12_robust.png", dpi=170); plt.close(fig)


for fn in (tn1, tn2, tn3, tn4, tn5, tn6, tn8, tn12): fn()
gpu = cat("gpu_*.csv")
if gpu is not None:
    g = gpu[gpu.ok == True].pivot_table(index="rows", columns="tool", values="run_s", aggfunc="median"); g.to_csv(RES / "exp5_gpu_summary.csv"); S["gpu"] = g.round(3).to_dict()
json.dump(S, open(RES / "summary.json", "w"), indent=1, ensure_ascii=False)
