"""Compare the public runs with the paper and give each number the level fixed beforehand in TIEU-CHI.md.
usage: python e29_verdicts.py <folder with the job outputs> <clone of the authors' repository> <results folder> [added]
Without "added": the measurement planned in TIEU-CHI.md. With "added": only the measurements added later, each with its own reason and date there, into *_added.csv.
Classes of machines: "GitHub Linux" (14b-linux-*, 14c-linux-*, ket-luan-*), "Intel thế hệ 8" (*-intel8-1..3, 14c-intel8), "Intel thế hệ 8, Linux" (14b-intel8-linux)."""
import csv, glob, json, math, os, re, statistics as st, sys
R, A, O = sys.argv[1:4]; D = os.path.join(A, "Connector/ValidationFramework/experiments"); rd = lambda f: list(csv.DictReader(open(f))); os.makedirs(O, exist_ok=True)
ADD = sys.argv[4:5] == ["added"]; X = "_added" if ADD else ""
CL = ["GitHub Linux, THP như Debian", "Intel thế hệ 8, Linux, THP như Debian", "Intel thế hệ 8, Linux"] if ADD else ["GitHub Linux", "Intel thế hệ 8", "Intel thế hệ 8, Linux"]
def cls(d):
    if ADD: return CL[1] if d == "14b-thp-intel8-linux" else CL[0] if d.startswith("14b-thp-") else CL[2] if d.startswith("14ac-intel8-linux") else None
    return None if d.startswith(("14b-thp-", "14ac-", "xn-", "thp-")) else CL[2] if d == "14b-intel8-linux" else CL[1] if "intel8" in d else CL[0]
E = lambda r: float(r["execution_time"]); P = {k: {int(r["size"]): r for r in rd(f"{D}/framework_comparision/{k}_benchmark_results.csv")} for k in ("framework", "shacl")}
runs, cpu = [], {}
for f in sorted(glob.glob(f"{R}/14b-*/framework_*_results.csv")):
    d, rep = os.path.basename(os.path.dirname(f)), int(re.search(r"framework_(\d+)_", f).group(1))
    if cls(d) is None: continue
    s = f.replace(f"framework_{rep}_framework", f"shacl_{rep}_shacl"); cpu[d] = json.load(open(os.path.dirname(f) + "/machine.json"))["cpu"]
    runs.append(dict(job=d, rep=rep, cl=cls(d), framework={int(r["size"]): r for r in rd(f)}, shacl={int(r["size"]): r for r in rd(s)} if os.path.exists(s) else {}))
PLAN = {**{f"14b-thp-{i}": 3 for i in range(1, 10)}, "14b-thp-intel8-linux": 3} if ADD else {**{f"14b-linux-{i}": 3 for i in range(1, 10)}, **{f"14b-intel8-{i}": 3 for i in (1, 2, 3)}, "14b-intel8-linux": 3}; note = []
SZ = {k: [671 * 2 ** i for i in range(n)] for k, n in (("framework", 16), ("shacl", 10))}
for d, n in PLAN.items():
    got = [r for r in runs if r["job"] == d]
    if len(got) != n: note.append(f"{d}: {len(got)} of {n} planned runs found")
    for r in got: note += [f"{d} run {r['rep']}: {k} has {len(r[k])} of {len(SZ[k])} sizes" for k in SZ if sorted(r[k]) != SZ[k]]
found = {c: (sum(r["cl"] == c for r in runs), sum(n for d, n in PLAN.items() if cls(d) == c)) for c in CL}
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
for k, name in (("shacl", "RDFValidator"), ("framework", "framework")):      # the criterion names no lower limit, so every size counts
    item(f"Hình 14b, hệ số góc của {name}, mọi cỡ", slope(SZ[k], [E(P[k][n]) for n in SZ[k]]), lambda r, k=k: slope(SZ[k], [E(r[k][n]) for n in SZ[k]]), F(3), "slope")
big = [n for n in SZ["framework"] if n >= 85888]; extra = [("framework, chỉ từ 85.888 dòng", slope(big, [E(P["framework"][n]) for n in big]), {c: [slope(big, [E(r["framework"][n]) for n in big]) for r in runs if r["cl"] == c and all(n in r["framework"] for n in big)] for c in CL})]
G = {int(r["data_products"]): r for r in rd(f"{D}/Ecosystem/results.csv")}; grid = []
for f in sorted(glob.glob(f"{R}/14*c-*/runs/fig14c*.csv")):
    d = f.split(os.sep)[-3]
    if cls(d): grid.append((d, cls(d), os.path.basename(f), {int(r["data_products"]): r for r in rd(f)}))
for n in (30, 60, 90):
    v = {}
    for d, c, _, g in grid:
        if n in g: v.setdefault(c, []).append(E(g[n]))
    q.append((f"Hình 14c, {n} data product, {n // 10} policy", E(G[n]), v, F(1, " s"), "value"))
v = {}
for f in sorted(glob.glob(f"{R}/*/fig14a_original.csv") + glob.glob(f"{R}/14ac-*/sau/fig14a_original.csv")):
    t, c = {}, cls(os.path.relpath(f, R).split(os.sep)[0])
    if c is None: continue
    for r in rd(f): t.setdefault(r["policy"], []).append(float(r["planner_ms"]))
    v.setdefault(c, []).append(st.median(st.median(t[p]) for p in t if p != "p1"))     # the figure shows five policies; p1 is not one of them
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
def exact(name, paper, res):      # res: one (seen, ok) per run
    if res: seen = {}; [seen.__setitem__(s, seen.get(s, 0) + 1) for s, _ in res]; ok = sum(o for _, o in res); out.append({"muc": name, "bai_bao": paper, CL[0]: "; ".join(f"{s}: {n} lần" for s, n in seen.items()), CL[1]: "không đo", CL[2]: "không đo", "muc_khop": "Trùng" if ok == len(res) else "Chưa khớp" if not ok else "Trùng một phần", "loai_may": CL[0], "trung_vi_lech": f"{ok}/{len(res)} lần giống"})
K = [] if ADD else sorted(glob.glob(f"{R}/ket-luan-*")); tp4 = [rd(f"{k}/tp4_reports_fig13a_patched.csv") for k in K]
exact("Bảng 2, số mẫu policy chạy được (mã đã sửa ba lỗi)", "5", [(n, n == "5") for n in (str(len({r["policy"].replace("v2", "") for r in t if r["report"]})) for t in tp4)])
exact("Hình 12, DP2 với P1", "false", [(r["report"].lower(), r["report"].lower() == "false") for t in tp4 for r in t if r["dp"].startswith("0002DCM")])
f13 = [r for k in K for r in rd(f"{k}/fig13a_as_printed.csv")]
for c, n in (("A", "mã 21/11/2024, dữ liệu gốc"), ("B", "mã 21/11/2024, dữ liệu nhân bản 16 lần"), ("C", "mã 24/11/2024, dữ liệu nhân bản 16 lần")): exact(f"Hình 13a, DP1 với P2: {n}", "false", [(v.replace("no report stored", "không ghi báo cáo"), v == "false") for v in (r["fig13a_query"].lower() for r in f13 if r["condition"] == c)])
code = "(data[attr].count()/len(data))*100"; exact("Hình 13b, hàm in trên hình", "count()/len()*100", [("có trong kết quả" if o else "không có", o) for o in (any(code in r["codes"] for r in rd(f"{k}/tp5_fig13b_query_text.csv")) for k in K)])
for k, n in (("shacl", 687104), ("framework", 43974656)):
    g = [] if ADD else glob.glob(f"{R}/gioi-han/{k}_1_*benchmark.log")
    if g: s = re.findall(r"failed at size (\d+)", open(g[0]).read()); s = s[-1] if s else "không hỏng"; exact(f"Cỡ bị hỏng, {'RDFValidator' if k == 'shacl' else k} (dòng)", vi(n, 0), [(vi(int(s), 0) if s.isdigit() else s, s == str(n))])
w = csv.DictWriter(open(f"{O}/verdicts{X}.csv", "w", newline=""), out[0]); w.writeheader(); w.writerows(out)
print("| Con số | Bài báo | " + " | ".join(CL) + " | Mức | Loại máy khớp nhất, trung vị lệch |"); print("|---" * 7 + "|")
for r in out: print("| " + " | ".join([r["muc"], r["bai_bao"], *[r[c] for c in CL], f"**{r['muc_khop']}**", f"{r['loai_may']}, {r['trung_vi_lech']}"]) + " |")
print("\nSố lần chạy Hình 14b, tìm thấy / dự kiến:", "; ".join(f"{c} {a}/{b}" for c, (a, b) in found.items())); print("Lần chạy thiếu:", "; ".join(note) or "không có")
for name, paper, v in extra: print(f"Tham khảo, không xếp mức: hệ số góc của {name}, bài báo {vi(paper, 3)};", "; ".join(f"{c} {vi(st.median(x), 3)} ({vi(min(x), 3)} đến {vi(max(x), 3)})" for c, x in v.items() if x))
print(); same = [(d, f, sum(int(g[n]["operations"]) == int(float(G[n]["operations"])) for n in g if n in G), len(g)) for d, _, f, g in grid]; print("Số phép toán Hình 14c khớp:", "; ".join(f"{d} {f}: {a}/{b}" for d, f, a, b in same))
if ADD: R = os.devnull
for f in sorted(glob.glob(f"{R}/ket-luan-*/fig13a_as_printed.csv")):
    c = {}
    for r in rd(f): c[(r["condition"], r["rows"], r["fig13a_query"].lower())] = c.get((r["condition"], r["rows"], r["fig13a_query"].lower()), 0) + 1
    print(f.split(os.sep)[-2], "Hình 13a:", {" ".join(k): n for k, n in c.items()})
for f in sorted(glob.glob(f"{R}/ket-luan-*/tp4_reports_fig13a_patched.csv")): print(f.split(os.sep)[-2], "báo cáo:", {f"{r['dp'][:8]} {r['policy']}": r["report"].lower() for r in rd(f)})
for f in sorted(glob.glob(f"{R}/ket-luan-*/tp5_fig13b_query_text.csv")): print(f.split(os.sep)[-2], "Hình 13b:", [(r["rows"], r["codes"]) for r in rd(f)])
if ADD: R = sys.argv[1]
flat = [dict(job=r["job"], cpu=cpu[r["job"]], machine_class=r["cl"], run=r["rep"], size=n, framework_s=E(r["framework"][n]), rdfvalidator_s=E(r["shacl"][n]) if n in r["shacl"] else "", shacl_s=r["shacl"][n]["shacl_validation_time"] if n in r["shacl"] else "", times_faster=round(E(r["shacl"][n]) / E(r["framework"][n]), 4) if n in r["shacl"] else "") for r in runs for n in sorted(r["framework"])]
if flat: w = csv.DictWriter(open(f"{O}/fig14b_all_runs{X}.csv", "w", newline=""), flat[0]); w.writeheader(); w.writerows(flat)
flat = [dict(job=d, machine_class=c, file=f, data_products=n, policies=g[n]["policies"], execution_time=E(g[n]), operations=g[n]["operations"], paper_time=E(G[n]), paper_operations=G[n]["operations"]) for d, c, f, g in grid for n in sorted(g) if n in G]
if not flat: print("no Fig. 14c run in this set"); sys.exit(0)
w = csv.DictWriter(open(f"{O}/fig14c_all_runs{X}.csv", "w", newline=""), flat[0]); w.writeheader(); w.writerows(flat)
