"""Kiểm thử cho các lỗi do vòng soát độc lập (29/12/2026) tìm ra, và đối chiếu ngẫu nhiên. dùng: python test_ext.py"""
import itertools
from collections import Counter
import duckdb, numpy as np, pandas as pd
import dsvx as x, fedsafe as f
from dsvplus import CMP
H = lambda i, m, xs, y, op, v: dict(id=i, kind="hist", metric=m, x=sorted(xs), y=y, cons=[(op, v)]); con = duckdb.connect(); rng = np.random.default_rng(29)


def shared_columns(T=300):
    """Nhiều chính sách trên cùng tập cột: chạy gộp phải bằng chạy từng cái, và bằng cách tính thẳng từ pandas."""
    for _ in range(T):
        d = pd.DataFrame({c: rng.integers(0, 4, int(rng.integers(5, 60))) for c in "a"}); d["b"] = np.where(rng.random(len(d)) < .5, d.a, rng.integers(0, 4, len(d))); d = d.astype(str); d.loc[rng.random(len(d)) < .1, "b"] = None; con.register("t", d)
        S = [H("ab", "FDError", ["a"], "b", "lteq", 0), H("ba", "FDError", ["b"], "a", "lteq", 0), H("k", "KAnonymity", ["a", "b"], None, "gteq", 5), H("u", "Uniqueness", ["a", "b"], None, "gteq", 50), H("adv", "AttributeInferenceAdvantage", ["a"], "b", "lteq", 10)]
        P = x.JointPlan(S); v = P.values(P.run("t", con)); alone = {}
        for s in S: p = x.JointPlan([s]); alone.update(p.values(p.run("t", con)))
        c = d.groupby(["a", "b"], dropna=False).size().unstack(fill_value=0); n = len(d)
        assert v == alone and np.isclose(v["ab"], 100 * (n - c.max(axis=1).sum()) / n) and np.isclose(v["ba"], 100 * (n - c.max(axis=0).sum()) / n) and v["k"] == c.values[c.values > 0].min()
    return T


def whole_interval(T=20000):
    """whole() so với vét cạn trên lưới nửa đơn vị, đủ sáu toán tử."""
    for _ in range(T):
        lo = int(rng.integers(0, 8)); hi = lo + int(rng.integers(0, 5)); v = int(rng.integers(-1, 14)); op = str(rng.choice(list(CMP))); g = {bool(CMP[op](p / 2, v)) for p in range(2 * lo, 2 * hi + 1)}
        assert f.whole(op, v, lo, hi) == (g.pop() if len(g) == 1 else None), (op, v, lo, hi)
    return T


def neq_with_missing():
    P = x.JointPlan([dict(id="ne", kind="nonnull_pct", attr="a", cons=[("neq", 50)])])
    assert f.decide(P, Counter({"n": 10, "nn|a": 5}), 10)["ne"] is None and f.decide(P, Counter({"n": 10, "nn|a": 9}), 1)["ne"] is True and f.decide(P, Counter({"n": 10, "nn|a": 5}), 0)["ne"] is False
    return 3


def noise_gap():
    """gap() của một nhiễu khớp công thức Laplace rời rạc; h = P/2 cần 17 dòng ở eps = 0,2 và khớp mô phỏng."""
    e, q = .2, np.exp(-.2); assert f.gap(e, 1) == next(k for k in range(1, 99) if q ** k / (1 + q) <= .05) == 12 and f.gap(e, 2) == 17
    z = sum(f.share_noise(rng, e, 16, 400_000) for _ in range(32)); assert (z >= 17).mean() < .0515 and (z >= 16).mean() > .05
    return 2


if __name__ == "__main__":
    for t in (shared_columns, whole_interval, neq_with_missing, noise_gap): print(t.__name__, "đạt", t())
