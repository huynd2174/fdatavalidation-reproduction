"""TN11. Gộp an toàn khi có bên mất kết nối, và mức riêng tư khi có bên vắng hoặc thông đồng.
11a đúng: ngẫu nhiên số bên, ngưỡng, bên mất trước / sau khi gửi; tổng phải đúng bằng tổng các bên còn, hoặc giao thức từ chối
11b chi phí theo số bên và số khoá
11c eps thật khi chỉ còn một phần nhiễu (tính từ hàm khối), so với cách góp NB(1/h); sai số đo so với công thức
dùng: exp11_secure.py"""
import time
import numpy as np, pandas as pd
import fedsafe as f
from common import *
rng = np.random.default_rng(11)

# 11a
rows = []
for k in range(600):
    P = int(rng.integers(3, 11)); t = int(rng.integers(P // 2 + 1, P + 1)); ids = list(range(1, P + 1)); a = int(rng.integers(0, P // 2 + 1)); before = set(rng.choice(ids, a, replace=False).tolist()); left = [i for i in ids if i not in before]
    after = set(rng.choice(left, int(rng.integers(0, len(left) // 3 + 1)), replace=False).tolist()); V = {i: rng.integers(-10 ** 6, 10 ** 6, 40) for i in ids}; should = P - len(before) - len(after) >= t
    try: z = f.federate(V, t, before, after); got = "đúng tổng" if (z == sum(V[i] for i in left)).all() else "SAI"
    except (PermissionError, ValueError): got = "từ chối"
    rows.append(dict(parties=P, threshold=t, lost_before=len(before), lost_after=len(after), should_finish=should, outcome=got))
a = pd.DataFrame(rows); a.to_csv(RES / "exp11a_dropout.csv", index=False); print(pd.crosstab(a.should_finish, a.outcome).to_string())
old = 0                                                  # bản cũ (mặt nạ cặp, không phục hồi) khi một bên mất
import dsvx as x
for k in range(100): s = x.SecureSum(4, k); V = [{"a": int(rng.integers(0, 1000))} for _ in range(4)]; z = s.combine(["a"], [s.message(i, ["a"], V[i]) for i in range(3)]); old += z["a"] == sum(v["a"] for v in V[:3])
print("bản cũ, mất 1 trong 4 bên: đúng", old, "/ 100")

# 11b
rows = []
for P in (4, 16, 32, 64):
    for m in (1000, 100_000):
        for lost in (0, P // 4):
            for rep in range(3):
                t = P // 2 + 1; V = {i: np.ones(m, np.int64) for i in range(1, P + 1)}; T = time.perf_counter
                t0 = T(); Ps = {i: f.Party(i, t) for i in V}; pk = {i: p.keys() for i, p in Ps.items()}; out = {i: p.share(pk) for i, p in Ps.items()}
                for i, p in Ps.items(): p.receive({j: out[j][i] for j in out})
                alive = [i for i in V if i > lost]; ys = {i: Ps[i].masked(V[i]) for i in alive}; an = {i: Ps[i].unmask(set(ys)) for i in alive}; t1 = T(); z = f.unseal(ys, pk, an, t); t2 = T(); assert (z == len(alive)).all()
                rows.append(dict(parties=P, keys=m, lost=lost, rep=rep, party_ms=1000 * (t1 - t0) / P, server_ms=1000 * (t2 - t1), kB_per_party=(8 * m + 64 + (P - 1) * 148 + 66 * P) / 1000))
b = pd.DataFrame(rows).groupby(["parties", "keys", "lost"]).median().drop(columns="rep").reset_index(); b.to_csv(RES / "exp11b_cost.csv", index=False); print(b.round(1).to_string())

# 11c: P = 32 bên (số bang của Mexico) và P = 4 (số bệnh viện của UCI); g bên vắng hoặc thông đồng
rows = []
for P, gs in ((4, (0, 1, 2)), (32, (0, 1, 4, 8, 16))):
    for e in (.2, 1, 2):
        for g in gs:
            h = P - max(gs); r = P - g; N = 200_000; old = sum(f.share_noise(rng, e, P, N) for _ in range(r)); new = sum(f.share_noise(rng, e, h, N) for _ in range(r)); q = 1 - np.exp(-e); sd = lambda s: np.sqrt(2 * s * (1 - q)) / q
            rows.append(dict(parties=P, eps=e, absent_or_colluding=g, old_eps=f.loss(e, r / P), new_h=h, new_eps=f.loss(e, r / h), old_sd=old.std(), old_sd_theory=sd(r / P), new_sd=new.std(), new_sd_theory=sd(r / h), local_sd_theory=np.sqrt(2 * r) / e))
c = pd.DataFrame(rows); c.to_csv(RES / "exp11c_privacy.csv", index=False); print(c.round(3).to_string())

# 11d. Lấy VÀ của từng nơi sai theo chiều nào (mệnh đề M2): bảng ngẫu nhiên chia ngẫu nhiên cho 2 đến 4 nơi
import duckdb
H = lambda i, m, xs, y, op, v: dict(id=i, kind="hist", metric=m, x=xs, y=y, cons=[(op, v)]); con, cnt = duckdb.connect(), {}
for k in range(1500):
    n, P = int(rng.integers(20, 200)), int(rng.integers(2, 5)); lean = rng.random((P, 2)); site = rng.integers(0, P, n); s = (rng.random(n) < rng.random(P)[site]).astype(int)
    d = pd.DataFrame(dict(s=s.astype(str), q=rng.integers(0, 3, n).astype(str), y=(rng.random(n) < (lean.mean(1)[site] if k % 2 else lean[site, s])).astype(int).astype(str), a=np.where(rng.random(n) < rng.random(P)[site] * .3, None, "1"), v=(rng.random(n) < .01).astype(int).astype(str)))
    pl = x.JointPlan([dict(id="tỉ lệ đầy đủ >= 85%", kind="nonnull_pct", attr="a", cons=[("gteq", 85)]), dict(id="không dung thứ", kind="rows", cons=[("v", "gt", 0.0)]), H("k-ẩn danh >= 5", "KAnonymity", ["q", "s"], None, "gteq", 5), H("chênh lệch nhân khẩu <= 0,1", "DemographicParity", ["s"], "y", "lteq", .1), H("lợi thế suy luận <= 10", "AttributeInferenceAdvantage", ["q", "s"], "y", "lteq", 10)])
    st = []
    for j in range(P):
        e = d[site == j]
        if len(e): con.register("t", e); st.append(pl.run("t", con))
    u = pl.verdicts(x.FusedPlan.merge(st)); w = [pl.verdicts(z) for z in st]
    for i in u: c = cnt.setdefault(i, dict(trials=0, sites_fail_union_pass=0, sites_pass_union_fail=0)); g = all(z[i] for z in w); c["trials"] += 1; c["sites_fail_union_pass"] += u[i] and not g; c["sites_pass_union_fail"] += g and not u[i]
g = pd.DataFrame(cnt).T.rename_axis("policy").reset_index(); g.to_csv(RES / "exp11d_and.csv", index=False); print(g.to_string())
