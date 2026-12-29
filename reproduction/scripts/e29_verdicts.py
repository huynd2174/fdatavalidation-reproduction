"""Compare the public runs with the paper and give each number the level fixed beforehand in TIEU-CHI.md.
usage: python e29_verdicts.py <folder with the job outputs> <clone of the authors' repository> <results folder>
Classes of machines: "GitHub Linux" (14b-linux-*, 14c-linux-*, ket-luan-*), "Intel thế hệ 8" (*-intel8-1..3, 14c-intel8), "Intel thế hệ 8, Linux" (14b-intel8-linux)."""
import csv, glob, json, math, os, re, statistics as st, sys
R, A, O = sys.argv[1:4]; D = os.path.join(A, "Connector/ValidationFramework/experiments"); rd = lambda f: list(csv.DictReader(open(f))); os.makedirs(O, exist_ok=True)
CL = ["GitHub Linux", "Intel thế hệ 8", "Intel thế hệ 8, Linux"]
cls = lambda d: CL[2] if d == "14b-intel8-linux" else CL[1] if "intel8" in d else CL[0]
E = lambda r: float(r["execution_time"]); P = {k: {int(r["size"]): r for r in rd(f"{D}/framework_comparision/{k}_benchmark_results.csv")} for k in ("framework", "shacl")}
runs, cpu = [], {}
for f in sorted(glob.glob(f"{R}/14b-*/framework_*_results.csv")):
    d, rep = os.path.basename(os.path.dirname(f)), int(re.search(r"framework_(\d+)_", f).group(1)); s = f.replace(f"framework_{rep}_framework", f"shacl_{rep}_shacl"); cpu[d] = json.load(open(os.path.dirname(f) + "/machine.json"))["cpu"]
    runs.append(dict(job=d, rep=rep, cl=cls(d), framework={int(r["size"]): r for r in rd(f)}, shacl={int(r["size"]): r for r in rd(s)} if os.path.exists(s) else {}))
def slope(x, y): x, y = [math.log(v) for v in x], [math.log(v) for v in y]; mx, my = st.mean(x), st.mean(y); return sum((a - mx) * (b - my) for a, b in zip(x, y)) / sum((a - mx) ** 2 for a in x)
N, M = 343552, 21987328; q = []
def item(name, paper, get, fmt, mode="value"):
    v = {}
    for r in runs:
        try: v.setdefault(r["cl"], []).append(get(r))
        except KeyError: pass
    q.append((name, paper, v, fmt, mode))
vi = lambda x, d: f"{x:,.{d}f}".replace(",", "_").replace(".", ",").replace("_", "."); F = lambda d, u="": (lambda x: vi(x, d) + u)
item("Hình 14b, RDFValidator, 343.552 dòng", E(P["shacl"][N]), lambda r: E(r["shacl"][N]), F(1, " s"))
item("Hình 14b, framework, 343.552 dòng", E(P["framework"][N]), lambda r: E(r["framework"][N]), F(3, " s"))
item("Hình 14b, nhanh hơn bao nhiêu lần, 343.552 dòng", E(P["shacl"][N]) / E(P["framework"][N]), lambda r: E(r["shacl"][N]) / E(r["framework"][N]), F(0, " lần"))
share = lambda r: float(r["shacl_validation_time"]) / E(r) * 100
item("Hình 14b, tỉ lệ thời gian SHACL, 343.552 dòng", share(P["shacl"][N]), lambda r: share(r["shacl"][N]), F(1, "%"))
item("Hình 14b, framework, 21.987.328 dòng", E(P["framework"][M]), lambda r: E(r["framework"][M]), F(1, " s"))
for k, t in (("shacl", "RDFValidator"), ("framework", "framework")):
    lo = 0 if k == "shacl" else 85888; big = lambda x: [n for n in sorted(P[k]) if n >= lo and n in x and n in P[k]]
    item(f"Hình 14b, hệ số góc của {t}" + (", từ 85.888 dòng" if lo else ""), slope(big(P[k]), [E(P[k][n]) for n in big(P[k])]), lambda r, k=k, big=big: slope(big(r[k]), [E(r[k][n]) for n in big(r[k])]) if len(big(r[k])) == len(big(P[k])) else {}["x"], F(3), "slope")
G = {int(r["data_products"]): r for r in rd(f"{D}/Ecosystem/results.csv")}; grid = []
for f in sorted(glob.glob(f"{R}/14c-*/runs/*.csv")): d = f.split(os.sep)[-3]; grid.append((d, cls(d), os.path.basename(f), {int(r["data_products"]): r for r in rd(f)}))
for n in (30, 60, 90):
    v = {}
    for d, c, _, g in grid:
        if n in g: v.setdefault(c, []).append(E(g[n]))
    q.append((f"Hình 14c, {n} data product, {n // 10} policy", E(G[n]), v, F(1, " s"), "value"))
v = {}
for f in sorted(glob.glob(f"{R}/*/fig14a_original.csv")):
    t = {}
    for r in rd(f): t.setdefault(r["policy"], []).append(float(r["planner_ms"]))
    v.setdefault(cls(f.split(os.sep)[-2]), []).append(st.median(st.median(t[p]) for p in t if p != "p1"))     # the figure shows five policies; p1 is not one of them
q.append(("Hình 14a, planner mỗi policy (trung vị)", 596.9, v, F(0, " ms"), "value"))
out = []
for name, paper, v, fmt, mode in q:
    best = None
    for c in CL:
        x = v.get(c, [])
        if not x: continue
        m = st.median(x); inside = min(x) <= paper <= max(x); lv = (0 if abs(m - paper) <= .05 else 3) if mode == "slope" else 0 if inside else 1 if abs(m / paper - 1) <= .25 else 3
        if best is None or (lv, abs(m / paper - 1)) < best[:2]: best = (lv, abs(m / paper - 1), c)
    if best is None: continue
    row = dict(muc=name, bai_bao=fmt(paper))
    for c in CL: x = v.get(c, []); row[c] = f"{fmt(st.median(x))} ({fmt(min(x))} đến {fmt(max(x))}, {len(x)} lần)" if x else "không đo"
    row["muc_khop"] = ["Tương đương", "Gần", "", "Chưa khớp"][best[0]]; row["loai_may"] = best[2]; row["trung_vi_lech"] = f"{(st.median(v[best[2]]) / paper - 1) * 100:+.0f}%".replace("-", "−"); out.append(row)
w = csv.DictWriter(open(f"{O}/verdicts.csv", "w", newline=""), out[0]); w.writeheader(); w.writerows(out)
print("| Con số | Bài báo | " + " | ".join(CL) + " | Mức | Loại máy khớp nhất, trung vị lệch |"); print("|---" * 7 + "|")
for r in out: print("| " + " | ".join([r["muc"], r["bai_bao"], *[r[c] for c in CL], f"**{r['muc_khop']}**", f"{r['loai_may']}, {r['trung_vi_lech']}"]) + " |")
print(); same = [(d, f, sum(int(g[n]["operations"]) == int(float(G[n]["operations"])) for n in g if n in G), len(g)) for d, _, f, g in grid]; print("Số phép toán Hình 14c khớp:", "; ".join(f"{d} {f}: {a}/{b}" for d, f, a, b in same))
for f in sorted(glob.glob(f"{R}/ket-luan-*/fig13a_as_printed.csv")):
    c = {}
    for r in rd(f): c[(r["condition"], r["rows"], r["fig13a_query"].lower())] = c.get((r["condition"], r["rows"], r["fig13a_query"].lower()), 0) + 1
    print(f.split(os.sep)[-2], "Hình 13a:", {" ".join(k): n for k, n in c.items()})
for f in sorted(glob.glob(f"{R}/ket-luan-*/tp4_reports_fig13a_patched.csv")): print(f.split(os.sep)[-2], "báo cáo:", {f"{r['dp'][:8]} {r['policy']}": r["report"].lower() for r in rd(f)})
for f in sorted(glob.glob(f"{R}/ket-luan-*/tp5_fig13b_query_text.csv")): print(f.split(os.sep)[-2], "Hình 13b:", [(r["rows"], r["codes"]) for r in rd(f)])
flat = [dict(job=r["job"], cpu=cpu[r["job"]], machine_class=r["cl"], run=r["rep"], size=n, framework_s=E(r["framework"][n]), rdfvalidator_s=E(r["shacl"][n]) if n in r["shacl"] else "", shacl_s=r["shacl"][n]["shacl_validation_time"] if n in r["shacl"] else "", times_faster=round(E(r["shacl"][n]) / E(r["framework"][n]), 1) if n in r["shacl"] else "") for r in runs for n in sorted(r["framework"])]
w = csv.DictWriter(open(f"{O}/fig14b_all_runs.csv", "w", newline=""), flat[0]); w.writeheader(); w.writerows(flat)
flat = [dict(job=d, machine_class=c, file=f, data_products=n, policies=g[n]["policies"], execution_time=E(g[n]), operations=g[n]["operations"], paper_time=E(G[n]), paper_operations=G[n]["operations"]) for d, c, f, g in grid for n in sorted(g) if n in G]
if not flat: sys.exit("no Fig. 14c run yet")
w = csv.DictWriter(open(f"{O}/fig14c_all_runs.csv", "w", newline=""), flat[0]); w.writeheader(); w.writerows(flat)
