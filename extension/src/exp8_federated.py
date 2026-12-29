"""TN8. Kiểm định chung trên dữ liệu của nhiều bệnh viện mà không gom dữ liệu. So với cơ chế của Tomášik et al. 2026 (nhiễu Laplace ở từng nơi).
8a mỗi bệnh viện tự kết luận rồi lấy VÀ, so với kết luận trên hợp dữ liệu
8b tỉ lệ kết luận sai theo ngân sách riêng tư: nhiễu tại chỗ, gộp an toàn cộng một nhiễu, gộp an toàn chính xác
8c luật không dung thứ (0 dòng vi phạm): đo và cận dưới lý thuyết của mọi cơ chế DP
8d sai số theo số bên; 8e chi phí gộp an toàn
dùng: exp8_federated.py [số lần thử]"""
import itertools, sys, time, urllib.request
import numpy as np, pandas as pd, duckdb
import dsvx as x
from collections import Counter
from common import *

T = int(sys.argv[1]) if len(sys.argv) > 1 else 2000
rng = np.random.default_rng(2026)
# UCI Heart Disease (Janosi et al. 1988, CC BY 4.0): 920 bệnh nhân, 4 bệnh viện, giá trị thiếu là thật. Bản CSV gộp đăng lại trên GitHub.
URL = "https://raw.githubusercontent.com/AammarTufail/six-months_python_for_data_science-mentorship-program/HEAD/00_projects/01_heart_disease_prediction/heart_disease_uci.csv"
MD5 = "bde77728726675cb665f948df8ade988"
f = WORK / "heart_disease_uci.csv"
if not f.exists(): urllib.request.urlretrieve(URL, f)
import hashlib; assert hashlib.md5(f.read_bytes()).hexdigest() == MD5
h = pd.read_csv(f, dtype=str); h.loc[h.id == "304", "dataset"] = "Hungary"      # dòng đầu của tệp Hungary bị gắn nhầm; sửa thì đúng 303/294/123/200 như UCI công bố
h["disease"] = (h.num.astype(int) > 0).astype(int).astype(str)
sites = {k: g.drop(columns="dataset").reset_index(drop=True) for k, g in h.groupby("dataset")}; names = list(sites); print({k: len(v) for k, v in sites.items()})

# 10 chính sách. Cột được chọn sau khi xem tỉ lệ thiếu của từng nơi; ngưỡng lấy từ nguồn có sẵn. 90 % là ngưỡng cảnh báo mặc định (10 % lỗi) của bài Tomášik; 0,1 là ngưỡng của p4 nhưng đúng chiều; k = 5.
S = lambda i, kind, **k: dict(id=i, kind=kind, **k)
specs = [S("đủ chol >= 90%", "nonnull_pct", attr="chol", cons=[("gteq", 90)]), S("đủ trestbps >= 90%", "nonnull_pct", attr="trestbps", cons=[("gteq", 90)]),
         S("đủ thalch >= 90%", "nonnull_pct", attr="thalch", cons=[("gteq", 90)]),
         S("cấm chol <= 0", "rows", cons=[("chol", "lteq", 0.0)]), S("cấm trestbps <= 0", "rows", cons=[("trestbps", "lteq", 0.0)]), S("cấm age < 18", "rows", cons=[("age", "lt", 18.0)]),
         S("k-ẩn danh (tuổi, giới) >= 5", "hist", metric="KAnonymity", x=["age", "sex"], y=None, cons=[("gteq", 5)]),
         S("k-ẩn danh (tuổi, giới, cp) >= 5", "hist", metric="KAnonymity", x=["age", "cp", "sex"], y=None, cons=[("gteq", 5)]),
         S("chênh tỉ lệ bệnh theo giới <= 0,1", "hist", metric="DemographicParity", x=["sex"], y="disease", cons=[("lteq", 0.1)]),
         S("lợi thế đoán bệnh từ cp <= 10 điểm", "hist", metric="AttributeInferenceAdvantage", x=["cp"], y="disease", cons=[("lteq", 10)])]
plan = x.JointPlan(specs, bins={"age": 10}); con = duckdb.connect()
dom = {"age": [f"{i}.0" for i in range(2, 9)], "sex": ["Male", "Female"], "cp": ["asymptomatic", "atypical angina", "non-anginal", "typical angina"], "disease": ["0", "1"]}
def state(df): con.register("t", df); return plan.run("t", con)
st = {k: state(v) for k, v in sites.items()}; union = state(pd.concat(sites.values())); true = plan.verdicts(union); keys = x.public_keys(plan, dom)

# 8a
loc = {k: plan.verdicts(s) for k, s in st.items()}; vals = lambda s: {**{p["id"]: round(100 * s["nn|" + p["attr"]] / s["n"], 1) for p in specs if p["kind"] == "nonnull_pct"},
    **{p["id"]: s["all|" + json.dumps(p["cons"])] for p in specs if p["kind"] == "rows"}, **{k: round(v, 3) for k, v in plan.values(s).items()}}
a = pd.DataFrame([dict(policy=i, **{k: vals(st[k])[i] for k in names}, **{"đạt " + k: loc[k][i] for k in names}, all_sites=all(loc[k][i] for k in names), union_value=vals(union)[i], union=true[i]) for i in true])
a["differs"] = a.all_sites != a.union; a.to_csv(RES / "exp8a_sites.csv", index=False); print(a.to_string())

# gộp an toàn cho ĐÚNG trạng thái của hợp
ss = x.SecureSum(4, 1); got = ss.combine(keys, [ss.message(i, keys, st[k]) for i, k in enumerate(names)]); assert +got == +union and x.FusedPlan.merge(st.values()) == union

# 8b. Nhóm phát hành: n; mỗi bộ đếm; mỗi biểu đồ. Chia ngân sách E của một báo cáo như mã của họ: 10 % cho tổng số bệnh nhân, 80 % chia đều cho các kết quả.
K = np.array(keys); V = np.array([[s.get(k, 0) for k in keys] for s in st.values()]); grp = np.array([k if not k.startswith("h|") else "h|" + json.dumps(json.loads(k[2:])[0]) for k in keys])
used = {"n"} | {"nn|" + p["attr"] for p in specs if p["kind"] == "nonnull_pct"} | {"all|" + json.dumps(p["cons"]) for p in specs if p["kind"] == "rows"} | {g for g in grp if g.startswith("h|")}
G = sorted(used - {"n"}); cells = Counter(grp); mask = np.isin(grp, list(used))
def eps(E, split):                                     # split: mỗi ô của biểu đồ chia nhau ngân sách (mã của họ); không split: các ô rời nhau nên hợp song song
    return np.array([.1 * E if g == "n" else .8 * E / len(G) / (cells[g] if split else 1) if g in used else np.inf for g in grp])
def verdict(v): return plan.verdicts(Counter(dict(zip(keys, v.tolist()))))
def lap(e, size): return np.where(np.isinf(e), 0, rng.laplace(0, 1 / np.where(np.isinf(e), 1, e), size))
def tomasik(E, sup=0):                                 # từng nơi thêm nhiễu Laplace, chặn dưới 0, (tuỳ chọn) xoá số nhỏ hơn ngưỡng; máy chủ cộng lại, làm tròn
    y = np.maximum(V + lap(eps(E, True), V.shape), 0); y[y < sup] = 0; return np.rint(y.sum(0))
def tomasik_parallel(E): return np.rint(np.maximum(V + lap(eps(E, False), V.shape), 0).sum(0))
def dsv(E, split=False):                               # mỗi bên thêm một phần nhiễu rồi che mặt nạ; bên gộp chỉ thấy tổng đã có MỘT nhiễu
    e = eps(E, split); z = V.sum(0).astype(np.int64)
    for u in np.unique(e[~np.isinf(e)]): i = e == u; z[i] += sum(x.noise_share(rng, u, len(V), int(i.sum())) for _ in V)
    return np.maximum(z, 0)
M = {"nhiễu tại chỗ (Tomášik)": lambda E: tomasik(E), "nhiễu tại chỗ + xoá số < 10": lambda E: tomasik(E, 10), "nhiễu tại chỗ, hợp song song": tomasik_parallel,
     "gộp an toàn + 1 nhiễu, chia ô": lambda E: dsv(E, True), "DSV+: gộp an toàn + 1 nhiễu": dsv}
rows, t0 = [], time.time()
for E in (0.5, 1, 2, 3, 10):
    for m, fn in M.items():
        bad = Counter()
        for _ in range(T):
            v = verdict(fn(E)); bad.update(i for i in true if v[i] != true[i])
        rows += [dict(report_eps=E, mechanism=m, policy=i, wrong_pct=100 * bad[i] / T) for i in true]
b = pd.DataFrame(rows); b.to_csv(RES / "exp8b_verdict_flip.csv", index=False); print(round(time.time() - t0), "s;", len(G), "nhóm phát hành;", len(keys), "khoá")
print(b.groupby(["mechanism", "report_eps"]).wrong_pct.mean().unstack().round(1).to_string()); print(b[b.report_eps == 2].pivot(index="policy", columns="mechanism", values="wrong_pct").to_string())

# 8c. Một dòng vi phạm trong 920 dòng (thay trestbps = 0 bằng số có thật trong dữ liệu: đúng 1 dòng). Ngưỡng quyết định tối ưu cho từng cơ chế.
rows, n1 = [], 1
for e in (0.1, 0.2, 0.5, 1, 2, 3, 5):
    N, one = 200_000, np.array([1, 0, 0, 0])               # f(c): N lần phát hành khi các nơi có c dòng vi phạm; nhiễu tại chỗ được chọn cách có lợi nhất: chặn dưới 0 hay không
    D = lambda c: c.sum() + sum(x.noise_share(rng, e, 4, N) for _ in range(4)); raw = lambda c: (c + rng.laplace(0, 1 / e, (N, 4))).sum(1); clip = lambda c: np.maximum(c + rng.laplace(0, 1 / e, (N, 4)), 0).sum(1)
    def best(f): f0, f1 = np.sort(f(0 * one)), np.sort(f(one)); t = np.unique(np.r_[f0[::50], f1[::50]]); return np.maximum(1 - np.searchsorted(f0, t) / N, np.searchsorted(f1, t) / N).min()      # báo trượt khi số công bố >= t
    rows.append(dict(eps=e, lower_bound=100 / (1 + np.exp(e)), one_noise=100 * best(D), local_noise=100 * min(best(raw), best(clip)), secure_sum=0.0))
c = pd.DataFrame(rows); c.to_csv(RES / "exp8c_zero_tolerance.csv", index=False); print(c.round(1).to_string())

# 8d. Sai số của một số đếm theo số bên, mỗi số đếm có eps = 0,2 (mặc định của họ cho mỗi phép kiểm)
rows, e = [], 0.2
for P in (2, 4, 8, 16, 32, 64, 128):
    N = 20_000; l = rng.laplace(0, 1 / e, (N, P)).sum(1); d = sum(x.noise_share(rng, e, P, N) for _ in range(P)); q = 1 - np.exp(-e)
    rows.append(dict(parties=P, local_rmse=np.sqrt((l ** 2).mean()), local_theory=np.sqrt(2 * P) / e, dsv_rmse=np.sqrt((d.astype(float) ** 2).mean()), dsv_theory=np.sqrt(2 * (1 - q)) / q))
d = pd.DataFrame(rows); d.to_csv(RES / "exp8d_parties.csv", index=False); print(d.round(2).to_string())

# 8e. Chi phí: che, gửi, gộp
rows = []
for P in (4, 16, 64):
    for m in (len(keys), 10_000, 1_000_000):
        if P * m > 2e7: continue
        s = x.SecureSum(P, 0); ks = list(range(m)); z = {}; t = time.perf_counter(); y = s.message(0, ks, z); one = time.perf_counter() - t; ys = [y] * P; t = time.perf_counter(); np.sum(ys, axis=0, dtype=np.uint64)
        rows.append(dict(parties=P, keys=m, party_ms=1000 * one, server_ms=1000 * (time.perf_counter() - t), kB_per_party=8 * m / 1000))
e = pd.DataFrame(rows); e.to_csv(RES / "exp8e_cost.csv", index=False); print(e.round(2).to_string())
