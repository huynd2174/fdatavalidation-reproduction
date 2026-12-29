"""Every published point of Figs. 14a, 14b and 14c against the public runs, per class of machine. Descriptive, written after the criteria: it gives no level.
usage: python e31_every_point.py <folder with the job outputs> <clone of the authors' repository> <results folder of e29>"""
import csv, glob, os, statistics as st, sys
R, A, O = sys.argv[1:4]; D = os.path.join(A, "Connector/ValidationFramework/experiments"); rd = lambda f: list(csv.DictReader(open(f))); CL = ["GitHub Linux", "Intel thế hệ 8", "Intel thế hệ 8, Linux"]; pts = []
b = rd(f"{O}/fig14b_all_runs.csv"); P = {k: {r["size"]: float(r["execution_time"]) for r in rd(f"{D}/framework_comparision/{k}_benchmark_results.csv")} for k in ("shacl", "framework")}
def add(fig, x, paper, get):
    for c in CL:
        v = get(c)
        if v: m = st.median(v); pts.append(dict(figure=fig, point=x, machine_class=c, runs=len(v), paper=round(paper, 5), lowest=round(min(v), 5), median=round(m, 5), highest=round(max(v), 5), median_vs_paper=round(m / paper, 3), paper_within_runs=min(v) <= paper <= max(v)))
for n, p in P["shacl"].items():
    add("14b RDFValidator (s)", n, p, lambda c: [float(r["rdfvalidator_s"]) for r in b if r["machine_class"] == c and r["size"] == n and r["rdfvalidator_s"]])
    add("14b times faster", n, p / P["framework"][n], lambda c: [float(r["times_faster"]) for r in b if r["machine_class"] == c and r["size"] == n and r["times_faster"]])
for n, p in P["framework"].items(): add("14b framework (s)", n, p, lambda c: [float(r["framework_s"]) for r in b if r["machine_class"] == c and r["size"] == n])
g = rd(f"{O}/fig14c_all_runs.csv")
for n in dict.fromkeys((r["data_products"], r["policies"], r["paper_time"]) for r in g): add("14c (s)", f"{n[0]} DP, {n[1]} policy", float(n[2]), lambda c: [float(r["execution_time"]) for r in g if r["machine_class"] == c and r["data_products"] == n[0]])
a = [(("Intel thế hệ 8" if "intel8" in f else "GitHub Linux"), r["policy"], float(r["planner_ms"])) for f in glob.glob(f"{R}/*/fig14a_original.csv") if os.path.basename(os.path.dirname(f)).startswith(("ket-luan-", "14b-intel8-")) for r in rd(f)]
for r in rd(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../results/fig14a_digitized.csv")):
    if r["part"] == "planner": add("14a planner (ms)", r["policy"], float(r["ms"]), lambda c: [m for k, q, m in a if k == c and q == r["policy"]])
w = csv.DictWriter(open(f"{O}/every_point.csv", "w", newline=""), pts[0]); w.writeheader(); w.writerows(pts)
print("| Hình | Loại máy | Số điểm | Giá trị bài báo nằm trong khoảng các lần chạy | Trung vị / bài báo: thấp nhất, giữa, cao nhất | Trung vị lệch không quá 25% |"); print("|---" * 6 + "|")
for f in dict.fromkeys(p["figure"] for p in pts):
    for c in CL:
        q = [p for p in pts if p["figure"] == f and p["machine_class"] == c]
        if q: x = [p["median_vs_paper"] for p in q]; print(f"| {f} | {c} | {len(q)} | {sum(p['paper_within_runs'] for p in q)} | " + " / ".join(f"{v:.2f}".replace(".", ",") for v in (min(x), st.median(x), max(x))) + f" | {sum(abs(v - 1) <= .25 for v in x)} |")
