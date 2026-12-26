"""TN9. Chính sách nhiều cột trên một trạng thái khả hợp (biểu đồ tần suất chung).
check : độ đúng so với thư viện độc lập (fairlearn, pycanon, cây quyết định của scikit-learn, pandas), tính khả hợp, và hướng của p4
time  : một lần quét cho mọi chính sách, so với mỗi chính sách một lần quét và với pandas
remedy: khung nhìn tuân thủ sinh từ chính sách, kiểm tra lại sau khi sửa
trace : lưu mã, giá trị đo và dòng vi phạm vào đồ thị tri thức, truy vấn lại bằng SPARQL
dùng: exp9_joint.py check|time|remedy|trace"""
import sys, time, warnings
import numpy as np, pandas as pd, duckdb
import dsvx as x
from collections import Counter
from common import *
warnings.filterwarnings("ignore")
S = lambda i, m, xs, y=None, op="gteq", v=0: dict(id=i, kind="hist", metric=m, x=sorted(xs), y=y, cons=[(op, v)])


def check():
    from fairlearn.metrics import demographic_parity_difference
    from pycanon import anonymity
    from sklearn.preprocessing import OneHotEncoder
    from sklearn.tree import DecisionTreeClassifier
    rng = np.random.default_rng(10); con = duckdb.connect(); rows = []
    for i in range(300):
        n, m = int(rng.integers(5, 400)), int(rng.integers(1, 4)); xs = [f"q{j}" for j in range(m)]
        d = pd.DataFrame({c: [f"v{v}" for v in rng.integers(0, rng.integers(2, 7), n)] for c in xs}); w = rng.random(6)
        d["s"] = [f"s{v}" for v in rng.integers(0, 3, n)]; d["p"] = [str(int(rng.random() < w[int(s[1])])) for s in d.s]
        sp = [S("k", "KAnonymity", xs), S("dp", "DemographicParity", ["s"], "p"), S("acc", "AttributeInferenceAccuracy", xs, "p"), S("adv", "AttributeInferenceAdvantage", xs, "p"), S("fd", "FDError", xs, "p"), S("u", "Uniqueness", xs)]
        P = x.JointPlan(sp); con.register("t", d); st = P.run("t", con); got = P.values(st)
        T = OneHotEncoder().fit_transform(d[xs]); acc = 100 * DecisionTreeClassifier().fit(T, d.p).score(T, d.p)
        ref = dict(k=anonymity.k_anonymity(d, xs), dp=demographic_parity_difference(d.p.astype(int), d.p.astype(int), sensitive_features=d.s), acc=acc, adv=acc - 100 * d.p.value_counts().max() / n, fd=100 - acc, u=100 * len(d[xs].drop_duplicates()) / n)
        cut = np.sort(rng.integers(0, n + 1, int(rng.integers(1, 5)))); parts = np.split(d, cut); ms = []
        for q in parts:
            con.register("t", q); ms.append(P.run("t", con) if len(q) else Counter())
        same = {k: v for k, v in x.FusedPlan.merge(ms).items() if v} == {k: v for k, v in st.items() if v}
        rows += [dict(table=i, n=n, metric=next(s["metric"] for s in sp if s["id"] == k), dsv=got[k], reference=float(ref[k]), equal=abs(got[k] - ref[k]) < 1e-9, merge_equal=same) for k in got]
    r = pd.DataFrame(rows); r.to_csv(RES / "exp9_check.csv", index=False)
    print(r.groupby("metric")[["equal", "merge_equal"]].agg(["sum", "count"]).to_string())
    y = pd.Series([0, 1] * 50); v = demographic_parity_difference(y, y, sensitive_features=pd.Series(["M"] * 50 + ["F"] * 50))
    print("p4: mô hình công bằng tuyệt đối có chênh lệch", v, "-> điều kiện của bài báo (>= 0,1):", v >= 0.1)


G4 = [dict(id="p1", kind="allnull", attr="ID"), dict(id="p2", kind="nonnull_pct", attr="Age_at_scan_years", cons=[("gteq", 99)]), dict(id="p3", kind="is_string", attr="ID"),
      dict(id="p5", kind="rows", cons=[("Age_at_scan_years", "gteq", 10.0), ("Age_at_scan_years", "gteq", 25.0)])]
J5 = [S("k-ẩn danh 1", "KAnonymity", ["Gender", "IDH1", "MGMT"], v=5), S("k-ẩn danh 2", "KAnonymity", ["Gender", "Age_at_scan_years"], v=5), S("suy luận tuổi", "AttributeInferenceAdvantage", ["Gender", "IDH1", "MGMT"], "Age_at_scan_years", "lteq", 10),
      S("ID -> Gender", "FDError", ["ID"], "Gender", "lteq", 0), S("công bằng", "DemographicParity", ["Gender"], "GTR_over90percent", "lteq", 0.1)]
BINS = {"Age_at_scan_years": 10}


def pandas_all(f):
    """Cách thường làm: đọc bảng một lần, mỗi chính sách một phép tính riêng."""
    d = pd.read_csv(f, usecols=["ID", "Gender", "IDH1", "MGMT", "Age_at_scan_years", "GTR_over90percent"], dtype={c: str for c in ("ID", "Gender", "IDH1", "MGMT", "GTR_over90percent")}); a = d.Age_at_scan_years; b = a // 10; g3 = [d.Gender, d.IDH1, d.MGMT]
    o = [d.ID.isna().all(), a.notna().mean() >= .99, pd.to_numeric(d.ID, errors="coerce").isna().all(), not ((a >= 10) & (a >= 25)).any(), d.groupby(["Gender", "IDH1", "MGMT"], dropna=False).size().min() >= 5,
         d.groupby(["Gender", b], dropna=False).size().min() >= 5]
    c = d.assign(b=b).groupby(["Gender", "IDH1", "MGMT", "b"], dropna=False).size(); o.append(100 * (c.groupby(level=[0, 1, 2], dropna=False).max().sum() - b.value_counts(dropna=False).max()) / len(d) <= 10)
    c = d.groupby(["ID", "Gender"], dropna=False).size(); o.append(c.groupby(level=0, dropna=False).max().sum() == len(d)); q = d.GTR_over90percent.eq("Y").groupby(d.Gender).mean(); o.append(q.max() - q.min() <= .1)
    return o


def timing():
    rows = []
    def src(f): return "(SELECT * REPLACE (CASE GTR_over90percent WHEN 'Y' THEN '1' ELSE '0' END AS GTR_over90percent) FROM %s)" % x.JointPlan.csv(f)
    one = lambda sp: lambda f: x.JointPlan(sp, bins=BINS).run(src(f), threads=4)
    def each(sp): return lambda f: [x.JointPlan([s], bins=BINS).run(src(f), threads=4) for s in sp]
    W = {"4 luật của bài báo, một lần quét": one(G4), "9 chính sách, một lần quét": one(G4 + J5), "9 chính sách, 9 lần quét": each(G4 + J5), "9 chính sách, pandas": pandas_all}
    for k in (9, 13, 15):
        f = data(k)
        with open(f, "rb") as h:
            while h.read(1 << 24): pass
        P = x.JointPlan(G4 + J5, bins=BINS); v = P.verdicts(P.run(src(f), threads=4)); w = pandas_all(f); print(k, v, [bool(i) for i in w], "khớp pandas:", list(v[s["id"]] for s in G4 + J5) == [bool(i) for i in w], P.values(P.run(src(f), threads=4)))
        for rep in range(3):
            for name, fn in W.items():
                t = time.perf_counter(); fn(f); rows.append(dict(rows=671 * 2 ** k, how=name, rep=rep, seconds=time.perf_counter() - t)); print(rows[-1], flush=True); pd.DataFrame(rows).to_csv(RES / "exp9_time.csv", index=False)
    r = pd.DataFrame(rows); print(r.groupby(["how", "rows"]).seconds.median().unstack().round(2).to_string())


def remedy():
    """Trên dữ liệu tim mạch 4 bệnh viện: chính sách nào sửa được bằng khung nhìn thì sửa, lặp đến khi ổn định."""
    h = pd.read_csv(WORK / "heart_disease_uci.csv", dtype=str); con = duckdb.connect(); con.register("h", h); cols = list(h); H = {"age": 10}
    sp = [dict(id="che ID", kind="allnull", attr="id"), dict(id="đủ thalch", kind="nonnull_pct", attr="thalch", cons=[("gteq", 99)]), dict(id="cấm chol <= 0", kind="rows", cons=[("chol", "lteq", 0.0)]), dict(id="cấm trestbps <= 0", kind="rows", cons=[("trestbps", "lteq", 0.0)]),
          S("k-ẩn danh (tuổi, giới, cp) >= 5", "KAnonymity", ["age", "sex", "cp"], v=5), S("lợi thế đoán num từ cp <= 10", "AttributeInferenceAdvantage", ["cp"], "num", "lteq", 10)]
    P = x.JointPlan(sp, bins=H); src, rows = "h", []
    for step in range(5):
        st = P.run(src, con); v = P.verdicts(st); rows.append(dict(step=step, rows=st["n"], **v)); q, left = x.remedy(sp, src, cols, v, H)
        if all(v[s["id"]] for s in sp if s["id"] not in left): break
        con.execute(f"CREATE VIEW v{step} AS {q}"); src = f"v{step}"
    r = pd.DataFrame(rows); r.to_csv(RES / "exp9_remedy.csv", index=False); print(r.T.to_string(), "\ncòn phải sửa ở nguồn:", left)


def tracing():
    """Từ chính sách ODRL đến câu trả lời trong đồ thị tri thức: 5 chính sách mới đi qua planner của bài báo (thêm MỘT luật), rồi truy vấn ngược bằng SPARQL."""
    from dsvplus import AB, FastPlanner
    _, _, sdm = load_original(); R = x.rules_dir(repo() / "Connector/ValidationFramework/planner/rules", WORK / "rules_all"); dp = "UPENN-GBM_clinical_info_v21csv"
    x.attach(sdm, dp, [x.policy("k5", "hist", None, [("gteq", 5)], "KAnonymity", ["Gender", "IDH1", "MGMT"]), x.policy("ai", "hist", "Age", [("lteq", 10)], "AttributeInferenceAdvantage", ["Gender", "IDH1", "MGMT"]),
        x.policy("uq", "hist", None, [("gteq", 100)], "Uniqueness", ["Subject"]), x.policy("fd", "hist", "Survival_Status", [("lteq", 0)], "FDError", ["Survival_Censor"]), x.policy("c60", "nonnull_pct", "Survival", [("gteq", 60)])])
    P = FastPlanner(sdm, R); pcs = P.plan([AB[dp]]); sp = [s for s in (x.to_spec(u, g) for u, g in pcs) if s["id"] != "p1v2"]; pl = x.JointPlan(sp, bins=BINS); rows = []
    for k in (0, 9):
        f = source_csv() if k == 0 else data(k); src = pl.csv(f); pl.run(src); g = P.g; n0 = len(g)
        for rep in range(3):
            t = time.perf_counter(); st = pl.run(src); v = pl.verdicts(st); a = time.perf_counter() - t; h = type(g)(); h += g; t = time.perf_counter(); x.trace(h, pl, pcs, src, st, v); rows.append(dict(rows=st["n"], rep=rep, validate_s=a, trace_s=time.perf_counter() - t, new_triples=len(h) - n0))
        if k == 0:
            q = h.query("""PREFIX tb: <http://www.semanticweb.org/acraf/ontologies/2024/healthmesh/tbox#> PREFIX prov: <http://www.w3.org/ns/prov#>
SELECT ?policy ?result ?measured (GROUP_CONCAT(STR(?r); separator=" ") AS ?violating_rows) WHERE { ?pc tb:accordingTo ?policy ; tb:nextStep+ ?rep . ?rep a tb:Report ; tb:result ?result ; prov:wasGeneratedBy ?run .
OPTIONAL { ?rep tb:measured ?measured } OPTIONAL { ?rep tb:violatingRow ?r } } GROUP BY ?policy ?result ?measured ORDER BY ?policy""")
            r = pd.DataFrame([[None if c is None else str(c).split("#")[-1] for c in z] for z in q], columns=[str(c) for c in q.vars]); r.to_csv(RES / "exp9_trace.csv", index=False); print(len(pcs), "kế hoạch\n", r.to_string())
    r = pd.DataFrame(rows); r.to_csv(RES / "exp9_trace_time.csv", index=False); print(r.groupby("rows").median().to_string())


if __name__ == "__main__": {"check": check, "time": timing, "remedy": remedy, "trace": tracing}[sys.argv[1]]()
