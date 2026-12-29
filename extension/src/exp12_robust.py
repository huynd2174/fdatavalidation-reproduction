"""TN12. Kết quả TN8 có đứng vững khi đổi bộ dữ liệu, số bên, cỡ dữ liệu, mức riêng tư, và khi bài B được cấu hình có lợi nhất?
12a mười chính sách cùng cơ cấu trên UCI (920 người, 4 nơi) và COVID-19 Mexico 2021 (8.830.345 người, 32 bang), theo eps và theo cơ chế
12b cùng chính sách, đổi cỡ dữ liệu: một ngày, một tuần, một tháng, cả năm
12c đúng loại phép kiểm của bài B: tỉ lệ dòng lỗi so với 10 % và 30 %
12d khoảng cách tới ngưỡng cần có để sai không quá 5 %: đo so với công thức, theo số bên
12e thiệt hại do chặn dưới 0 ở từng nơi: k-ẩn danh trên ô trống
12f bỏ từng bang / nhóm bang: kết luận ba giá trị có bao giờ sai không
dùng: exp12_robust.py [số lần thử]"""
import itertools, sys, time, urllib.request, hashlib
from collections import Counter
from statistics import NormalDist
import duckdb, numpy as np, pandas as pd
import dsvx as x, fedsafe as f
from common import *
T = int(sys.argv[1]) if len(sys.argv) > 1 else 500
rng = np.random.default_rng(12); S = lambda i, kind, **k: dict(id=i, kind=kind, **k); con = duckdb.connect()
HIST = lambda i, m, xs, y, op, v: S(i, "hist", metric=m, x=sorted(xs), y=y, cons=[(op, v)])

# ---- dữ liệu Mexico: Secretaría de Salud, bản đăng lại trên Hugging Face, commit 7bf3702
URL = "https://huggingface.co/datasets/dashelruiz/covid-19-mexico/resolve/7bf3702f7fbcdd7b285ac7044873645666f94309/COVID19MEXICO2021.csv"
SHA = "88f1708adeb5134f56717306070e5adf6246566418cf6074245a99ea32736376"
PQ = WORK / "covid2021.parquet"
if not PQ.exists():
    c = WORK / "covid2021.csv"
    if not c.exists(): urllib.request.urlretrieve(URL, c)
    with open(c, "rb") as h: assert hashlib.file_digest(h, "sha256").hexdigest() == SHA
    con.execute(f"COPY (SELECT * FROM read_csv('{c}', header=true, all_varchar=true)) TO '{PQ}' (FORMAT parquet)")
# 97/98/99 = không áp dụng / không rõ / không khai (từ điển của Bộ Y tế). 98 và 99 là thiếu.
con.execute(f"""CREATE TABLE mx AS SELECT ENTIDAD_UM AS site, FECHA_INGRESO AS day, nullif(INDIGENA,'99') AS INDIGENA, nullif(NEUMONIA,'99') AS NEUMONIA, nullif(DIABETES,'98') AS DIABETES, EDAD, least(EDAD::INT, 120)::VARCHAR AS TUOI, SEXO, SECTOR,
 (date_diff('day', TRY_CAST(FECHA_INGRESO AS DATE), TRY_CAST(FECHA_DEF AS DATE)))::VARCHAR AS dias_a_muerte, (SEXO='2' AND EMBARAZO='1')::INT::VARCHAR AS varon_embarazado,
 (TIPO_PACIENTE='2')::INT::VARCHAR AS ingresado, (FECHA_DEF<>'9999-99-99')::INT::VARCHAR AS muerto FROM '{PQ}'""").fetchall()
MX = [S("đủ INDIGENA >= 90%", "nonnull_pct", attr="INDIGENA", cons=[("gteq", 90)]), S("đủ NEUMONIA >= 90%", "nonnull_pct", attr="NEUMONIA", cons=[("gteq", 90)]), S("đủ DIABETES >= 90%", "nonnull_pct", attr="DIABETES", cons=[("gteq", 90)]),
      S("cấm EDAD > 120", "rows", cons=[("EDAD", "gt", 120.0)]), S("cấm chết trước khi nhập viện", "rows", cons=[("dias_a_muerte", "lt", 0.0)]), S("cấm nam mang thai", "rows", cons=[("varon_embarazado", "gt", 0.0)]),
      HIST("k-ẩn danh (tuổi, giới) >= 5", "KAnonymity", ["TUOI", "SEXO"], None, "gteq", 5), HIST("k-ẩn danh (tuổi, giới, cơ sở) >= 5", "KAnonymity", ["TUOI", "SEXO", "SECTOR"], None, "gteq", 5),
      HIST("chênh tỉ lệ nhập viện theo giới <= 0,1", "DemographicParity", ["SEXO"], "ingresado", "lteq", 0.1), HIST("lợi thế đoán tử vong từ nhập viện <= 10 điểm", "AttributeInferenceAdvantage", ["ingresado"], "muerto", "lteq", 10)]
top = int(con.execute("SELECT max(EDAD::INT) FROM mx").fetchall()[0][0]); print("tuổi lớn nhất trong dữ liệu", top)
DOM_MX = {"TUOI": [f"{i}.0" for i in range(13)], "SEXO": ["1", "2"], "SECTOR": [str(i) for i in range(1, 16)] + ["99"], "ingresado": ["0", "1"], "muerto": ["0", "1"]}      # tuổi trên 120 gộp vào nhóm 120, nên miền là công khai
# ---- UCI, giống TN8
h = pd.read_csv(WORK / "heart_disease_uci.csv", dtype=str); h.loc[h.id == "304", "dataset"] = "Hungary"; h["disease"] = (h.num.astype(int) > 0).astype(int).astype(str); h = h.rename(columns={"dataset": "site"}); con.register("uci", h)
UC = [S("đủ chol >= 90%", "nonnull_pct", attr="chol", cons=[("gteq", 90)]), S("đủ trestbps >= 90%", "nonnull_pct", attr="trestbps", cons=[("gteq", 90)]), S("đủ thalch >= 90%", "nonnull_pct", attr="thalch", cons=[("gteq", 90)]),
      S("cấm chol <= 0", "rows", cons=[("chol", "lteq", 0.0)]), S("cấm trestbps <= 0", "rows", cons=[("trestbps", "lteq", 0.0)]), S("cấm age < 18", "rows", cons=[("age", "lt", 18.0)]),
      HIST("k-ẩn danh (tuổi, giới) >= 5", "KAnonymity", ["age", "sex"], None, "gteq", 5), HIST("k-ẩn danh (tuổi, giới, cp) >= 5", "KAnonymity", ["age", "sex", "cp"], None, "gteq", 5),
      HIST("chênh tỉ lệ bệnh theo giới <= 0,1", "DemographicParity", ["sex"], "disease", "lteq", 0.1), HIST("lợi thế đoán bệnh từ cp <= 10 điểm", "AttributeInferenceAdvantage", ["cp"], "disease", "lteq", 10)]
DOM_UC = {"age": [f"{i}.0" for i in range(2, 9)], "sex": ["Male", "Female"], "cp": ["asymptomatic", "atypical angina", "non-anginal", "typical angina"], "disease": ["0", "1"]}


class Net:
    """Trạng thái của từng nơi thành ma trận V[nơi, khoá], cùng các nhóm phát hành để chia ngân sách."""
    def __init__(self, specs, bins, dom, table, where="true", unit="site"):
        self.plan = x.JointPlan(specs, bins=bins); self.specs = specs; self.names = [r[0] for r in con.execute(f"SELECT DISTINCT {unit} FROM {table} WHERE {where} ORDER BY 1").fetchall()]
        self.st = {k: self.plan.run(f"(SELECT * FROM {table} WHERE {where} AND {unit} = '{k}')", con) for k in self.names}; self.keys = [k for k in x.public_keys(self.plan, dom)]
        lost = {k for s in self.st.values() for k, c in s.items() if c} - set(self.keys); assert not lost, sorted(lost)[:3]
        self.V = np.array([[s.get(k, 0) for k in self.keys] for s in self.st.values()], dtype=np.int64); g = lambda k: k if not k.startswith("h|") else "h|" + json.dumps(json.loads(k[2:])[0])
        used = {"n"} | {"nn|" + p["attr"] for p in specs if p["kind"] == "nonnull_pct"} | {"all|" + json.dumps(p["cons"]) for p in specs if p["kind"] == "rows"} | {g(k) for k in self.keys if k.startswith("h|")}
        self.grp = np.array([g(k) for k in self.keys]); i = np.isin(self.grp, list(used)); self.V, self.grp, self.keys = self.V[:, i], self.grp[i], [k for k, j in zip(self.keys, i) if j]; self.cells = Counter(self.grp); self.G = len(used) - 1
        self.true = self.verdict(self.V.sum(0))
    def verdict(self, v): return self.plan.verdicts(Counter(dict(zip(self.keys, v.tolist()))))
    def eps(self, E, cut): return np.array([.1 * E if g == "n" else .8 * E / self.G / (self.cells[g] if cut else 1) for g in self.grp])


def local(net, V, E, cut, clip=True, sup=0):
    y = V + rng.laplace(0, 1 / net.eps(E, cut), V.shape)
    if clip: y = np.maximum(y, 0)
    if sup: y[y < sup] = 0
    return np.maximum(np.rint(y.sum(0)), 0)
def one(net, V, E, h=None, cut=False):
    """h: số phần nhiễu đủ cho eps; mọi bên có mặt thì tổng nhiễu là NB(P/h)."""
    e = net.eps(E, cut); p = 1 - np.exp(-e); r = len(V) / (h or len(V)); return np.maximum(V.sum(0) + rng.negative_binomial(r, p) - rng.negative_binomial(r, p), 0)
MECH = {"B1. nhiễu tại chỗ như mã của bài B": lambda n, V, E: local(n, V, E, True), "B2. B1 + xoá số < 50 (mặc định)": lambda n, V, E: local(n, V, E, True, sup=50), "B3. nhiễu tại chỗ, không chia theo ô": lambda n, V, E: local(n, V, E, False),
        "B4. B3 và không chặn dưới 0 (có lợi nhất)": lambda n, V, E: local(n, V, E, False, clip=False), "D1. DSV+ bản cũ, h = P": lambda n, V, E: one(n, V, E), "D2. DSV+ chịu được 1/4 số bên vắng hoặc thông đồng": lambda n, V, E: one(n, V, E, len(V) - max(1, len(V) // 4)), }
def cut(net, y, E, local_noise):
    """Hậu xử lý (không tốn thêm riêng tư): ô có số công bố dưới tau coi như trống. tau: nhiễu ở các ô trống vượt tau với xác suất <= 5 % cho cả biểu đồ."""
    e, P, y = net.eps(E, False), len(net.V), y.copy()
    for g in net.cells:
        if g.startswith("h|"):
            i = net.grp == g; b = .05 / net.cells[g]; ee = e[i][0]; tau = (np.sqrt(2 * P) * NormalDist().inv_cdf(1 - b) if local_noise else np.log(1 / (2 * b))) / ee; y[i & (y < tau)] = 0
    return y
MECH["B5. B4 + bỏ ô nhỏ hơn mức nhiễu"] = lambda n, V, E: cut(n, local(n, V, E, False, clip=False), E, True); MECH["D3. D1 + bỏ ô nhỏ hơn mức nhiễu"] = lambda n, V, E: cut(n, one(n, V, E), E, False)
CLASS = lambda s: "lật bởi 1 người" if f.release(s) == "chính xác" else "có khoảng cách"
def flips(net, E, V=None, mech=MECH, T=T):
    V = net.V if V is None else V; o = []
    for m, fn in mech.items():
        bad = Counter()
        for _ in range(T): v = net.verdict(fn(net, V, E)); bad.update(i for i in net.true if v[i] != net.true[i])
        o += [dict(mechanism=m, policy=i, kind=next(s.get("metric", s["kind"]) for s in net.specs if s["id"] == i), group=next(CLASS(s) for s in net.specs if s["id"] == i), wrong_pct=100 * bad[i] / T) for i in net.true]
    return o


t0 = time.time(); U = Net(UC, {"age": 10}, DOM_UC, "uci"); M = Net(MX, {"TUOI": 10}, DOM_MX, "mx"); print("trạng thái 4 + 32 nơi:", round(time.time() - t0, 1), "s")
def value(net, V): st = Counter(dict(zip(net.keys, V.tolist()))); return {s["id"]: (round(100 * st["nn|" + s["attr"]] / st["n"], 2) if s["kind"] == "nonnull_pct" else st["all|" + json.dumps(s["cons"])] if s["kind"] == "rows" else round(net.plan.values(st)[s["id"]], 4)) for s in net.specs}
loc = [M.verdict(v) for v in M.V]; val = value(M, M.V.sum(0)); q = pd.DataFrame([dict(policy=i, union_value=val[i], union=M.true[i], sites_pass=sum(l[i] for l in loc), sites=len(loc), and_of_sites=all(l[i] for l in loc)) for i in M.true]); q["differs"] = q.union != q.and_of_sites; q.to_csv(RES / "exp12_mexico_policies.csv", index=False); print(q.to_string())

if "a" in (sys.argv[2] if len(sys.argv) > 2 else "abcdef"):
    a = pd.DataFrame([dict(data=d, parties=len(n.V), rows=int(n.V[:, n.keys.index("n")].sum()), report_eps=E, **r) for d, n in (("UCI", U), ("Mexico", M)) for E in (.5, 1, 2, 3, 10) for r in flips(n, E)]); a.to_csv(RES / "exp12a_flip.csv", index=False)
    print(a.groupby(["data", "mechanism", "report_eps"]).wrong_pct.mean().unstack().round(1).to_string()); print(a.groupby(["group", "data", "mechanism", "report_eps"]).wrong_pct.mean().unstack().round(1).to_string()); print(a[a.report_eps == 2].pivot_table(index=["data", "policy"], columns="mechanism", values="wrong_pct").round(1).to_string())
if "b" in (sys.argv[2] if len(sys.argv) > 2 else "abcdef"):
    o = []
    for name, w in (("1 ngày", "day = '2021-01-04'"), ("1 tuần", "day BETWEEN '2021-01-04' AND '2021-01-10'"), ("1 tháng", "day BETWEEN '2021-01-01' AND '2021-01-31'"), ("cả năm", "true")):
        n = Net(MX, {"TUOI": 10}, DOM_MX, "mx", w); o += [dict(period=name, parties=len(n.V), rows=int(n.V[:, n.keys.index("n")].sum()), **r) for r in flips(n, 2)]
    b = pd.DataFrame(o); b.to_csv(RES / "exp12b_size.csv", index=False); print(b.groupby(["mechanism", "rows"]).wrong_pct.mean().unstack().round(1).to_string()); print(b.groupby(["group", "mechanism", "rows"]).wrong_pct.mean().unstack().round(1).to_string())
if "c" in (sys.argv[2] if len(sys.argv) > 2 else "abcdef"):
    # loại phép kiểm gốc của bài B: số dòng lỗi / tổng số dòng, ngưỡng 10 % và 30 %; 6 phép kiểm nên mỗi phép 0,8 E / 6
    o = []
    for d, n in (("UCI", U), ("Mexico", M)):
        k = n.keys; N = n.V[:, k.index("n")]; bad = np.array([N - n.V[:, k.index("nn|" + s["attr"])] if s["kind"] == "nonnull_pct" else n.V[:, k.index("all|" + json.dumps(s["cons"]))] for s in n.specs[:6]]).T; rate = bad.sum(0) / N.sum()
        for E in (.5, 1, 2, 3, 10):
            e, R = .8 * E / 6, 20_000; L = lambda ee, sh: rng.laplace(0, 1 / ee, sh); P = len(N); c1 = np.maximum(bad[None] + L(e, (R,) + bad.shape), 0).sum(1); n1 = np.maximum(N[None] + L(.1 * E, (R, P)), 0).sum(1); g = lambda ee, sh: rng.geometric(1 - np.exp(-ee), sh) - rng.geometric(1 - np.exp(-ee), sh)
            c2 = np.maximum(bad.sum(0) + g(e, (R, 6)), 0); n2 = np.maximum(N.sum() + g(.1 * E, R), 1)
            for th in (.1, .3): o += [dict(data=d, report_eps=E, threshold=th, check=s["id"], bad_rate=rate[i], mechanism=m, wrong_pct=100 * ((c[:, i] / nn > th) != (rate[i] > th)).mean()) for i, s in enumerate(n.specs[:6]) for m, c, nn in (("tại chỗ", c1, n1), ("DSV+", c2, n2))]
    c = pd.DataFrame(o); c.to_csv(RES / "exp12c_native.csv", index=False); print(c.groupby(["data", "threshold", "mechanism", "report_eps"]).wrong_pct.mean().unstack().round(2).to_string()); print(c[(c.report_eps == 2) & (c.threshold == .1)].pivot(index=["data", "check", "bad_rate"], columns="mechanism", values="wrong_pct").round(2).to_string())
if "d" in (sys.argv[2] if len(sys.argv) > 2 else "abcdef"):
    # n thật của Mexico gộp thành P nhóm bang; ngưỡng đặt cách giá trị thật đúng d dòng; tìm d nhỏ nhất để sai <= 5 %
    o, e, R = [], .2, 200_000; units = con.execute("SELECT count(*) FROM mx WHERE DIABETES IS NOT NULL GROUP BY site, SECTOR ORDER BY site, SECTOR").fetchall(); u = np.array([r[0] for r in units])
    for P in (2, 4, 8, 16, 32, len(u)):
        v = np.array([p.sum() for p in np.array_split(u, P)]); z = np.sort(np.concatenate([np.maximum(v + rng.laplace(0, 1 / e, (R // 10, P)), 0).sum(1) - v.sum() for _ in range(10)])); w = np.sort(rng.geometric(1 - np.exp(-e), R) - rng.geometric(1 - np.exp(-e), R))
        o.append(dict(parties=P, local_gap=z[int(.95 * R)], local_theory=1.645 * np.sqrt(2 * P) / e, dsv_gap=w[int(.95 * R)], dsv_theory=np.log(10) / e, any_dp_lower_bound=np.log(19) / (2 * e), ratio=z[int(.95 * R)] / w[int(.95 * R)], sqrt_P=np.sqrt(P)))
    d = pd.DataFrame(o); d.to_csv(RES / "exp12d_gap.csv", index=False); print(d.round(2).to_string())
if "e" in (sys.argv[2] if len(sys.argv) > 2 else "abcdef"):
    # một nhóm có đúng 1 người trong hợp: công bố có che mất vi phạm k-ẩn danh (k = 5) không?
    o, R = [], 200_000
    for P in (4, 32):
        for e in (.05, .16, .5, 1, 2):
            v = np.zeros(P); v[0] = 1; l = rng.laplace(0, 1 / e, (R, P)); g = rng.geometric(1 - np.exp(-e), R) - rng.geometric(1 - np.exp(-e), R); cl = np.maximum(v + l, 0).sum(1)
            o.append(dict(parties=P, eps_cell=e, clipped_mean=cl.mean(), clipped_theory=1 + (P - 1 + np.exp(-e)) / (2 * e), hidden_clipped=100 * (np.rint(cl) >= 5).mean(), hidden_unclipped=100 * (np.rint(1 + l.sum(1)) >= 5).mean(), hidden_dsv=100 * (1 + g >= 5).mean()))
    e = pd.DataFrame(o); e.to_csv(RES / "exp12e_clip.csv", index=False); print(e.round(2).to_string())
if "f" in (sys.argv[2] if len(sys.argv) > 2 else "abcdef"):
    o = []
    for d, n, cells in (("UCI", U, {("sex",): 2, ("age", "sex"): 14}), ("Mexico", M, {("SEXO",): 2, ("SEXO", "TUOI"): 26})):      # tuổi và giới là trường bắt buộc
        P = len(n.V); sets = [(i,) for i in range(P)] + [tuple(rng.choice(P, k, replace=False)) for k in (2, 3, 4, 8, 16) if k < P for _ in range(100 if P > 4 else 6)]; ni = n.keys.index("n")
        for s in sets:
            keep = [i for i in range(P) if i not in s]; w = n.V[keep].sum(0); m = int(n.V[list(s), ni].sum()); st = Counter(dict(zip(n.keys, w.tolist())))
            for slack in (1, 2):                          # số dòng khai công khai: đúng, hoặc chỉ là chặn trên gấp đôi
                v = f.decide(n.plan, st, slack * m, cells); naive = n.verdict(w); o += [dict(data=d, missing_sites=len(s), missing_rows_pct=100 * m / n.V[:, ni].sum(), bound_factor=slack, policy=i, decided=v[i] is not None, wrong=v[i] is not None and v[i] != n.true[i], naive_wrong=naive[i] != n.true[i]) for i in n.true]
    g = pd.DataFrame(o); g.to_csv(RES / "exp12f_missing.csv", index=False); print(g.groupby(["data", "bound_factor", "missing_sites"])[["decided", "wrong", "naive_wrong"]].agg(["sum", "count"]).to_string()); print(g[(g.bound_factor == 1)].groupby(["data", "policy"])[["decided", "wrong", "naive_wrong"]].mean().round(3).to_string())
