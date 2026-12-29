"""DSV+ mở rộng, xây trên dsvplus.py. Mỗi phần trả lời một khoảng trống của bài báo:
1. JointPlan : mẫu chính sách mới (công bằng, k-ẩn danh, suy luận thuộc tính, phụ thuộc hàm, duy nhất) dùng chung MỘT
               trạng thái khả hợp là biểu đồ tần suất H(X, Y); quét một lần bằng GROUPING SETS.
2. lint      : đọc nghĩa của chính sách trước khi chạy: ngược chiều chỉ số, luôn đúng, không thể đạt, mâu thuẫn, thừa.
3. SecureSum, dp_noise : gộp trạng thái giữa nhiều bên mà không lộ số đếm của từng bên.
4. trace     : ghi mã đã sinh, trạng thái, kết luận và dòng vi phạm mẫu trở lại đồ thị tri thức.
5. remedy    : sinh khung nhìn SQL tuân thủ chính sách từ chính đặc tả đã dùng để kiểm tra.
"""
import hashlib, itertools, json, math, shutil
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from rdflib import Graph, Literal, RDF, URIRef, XSD
import dsvplus as d
from dsvplus import AB, CMP, ODRL, SQL, TB, FastPlanner, FusedPlan

PROV = "http://www.w3.org/ns/prov#"
# chỉ số: (chiều tốt, giá trị nhỏ nhất, giá trị lớn nhất). Bài báo không lưu chiều tốt ở đâu nên không phát hiện được chính sách viết ngược.
METRICS = {"Completeness": ("higher", 0, 100), "KAnonymity": ("higher", 0, math.inf), "Uniqueness": ("higher", 0, 100),
           "DemographicParity": ("lower", 0, 1), "AttributeInferenceAccuracy": ("lower", 0, 100), "AttributeInferenceAdvantage": ("lower", 0, 100),
           "MembershipInferenceAccuracy": ("lower", 0, 100), "FDError": ("lower", 0, 100)}


# ---------------------------------------------------------------- 1. biểu đồ tần suất chung
def metric(name, h):
    """h: {(x, y): số dòng}, x là bộ giá trị của các cột đã biết, y là giá trị cột đích (hoặc None)."""
    n = sum(h.values())
    if not n: return 0.0
    gx = defaultdict(Counter)
    for (x, y), c in h.items(): gx[x][y] += c
    if name == "KAnonymity": return min(sum(g.values()) for g in gx.values())
    if name == "Uniqueness": return 100.0 * len(gx) / n
    if name == "DemographicParity":                       # tỉ lệ được dự đoán dương, lớn nhất trừ nhỏ nhất (như fairlearn)
        r = [sum(c for y, c in g.items() if y is not None and float(y) == 1) / sum(g.values()) for g in gx.values()]
        return max(r) - min(r)
    hit = sum(max(g.values()) for g in gx.values())       # đoán y bằng giá trị hay gặp nhất trong nhóm x
    if name == "FDError": return 100.0 * (n - hit) / n     # sai số g3 của phụ thuộc hàm X -> Y
    if name == "AttributeInferenceAccuracy": return 100.0 * hit / n
    if name == "AttributeInferenceAdvantage":
        gy = Counter()
        for g in gx.values(): gy.update(g)
        return 100.0 * (hit - max(gy.values())) / n
    raise ValueError(name)


def to_spec(pc, g):
    n = g.value(pc, TB.nextStep)
    while n is not None and g.value(n, TB.hasAbstract) in (None, AB.LoadData): n = g.value(n, TB.nextStep)
    name = str(g.value(n, TB.hasAbstract)).split("#")[-1] if n is not None else ""
    if name not in METRICS: return d.to_spec(pc, g)
    attrs = lambda p: sorted(str(x)[len(str(AB)):] for x in g.objects(n, p) if str(x).startswith(str(AB)) and x not in (AB.data, AB.boolean))
    x, y, c = attrs(TB.hasGiven), attrs(TB.hasTarget), g.value(n, TB.nextStep)
    ins = list(g.objects(c, TB.hasInput))
    op = next(d.op_name(i) for i in ins if "odrl" in str(i)); val = next(float(i) for i in ins if isinstance(i, Literal) and "odrl" not in str(i))
    s = dict(id=str(g.value(pc, TB.accordingTo)).split("#")[-1], kind="hist", metric=name, x=x, y=y[0] if y else None, cons=[(op, val)])
    if name == "DemographicParity" and not x:             # p4 của bài báo: nhóm nhạy cảm là hasInput, nhãn dự đoán do mô hình sinh ra
        s.update(x=[a for a in attrs(TB.hasInput)][:1], y="prediction_label")
    if name == "MembershipInferenceAccuracy" and not x: s.update(y=attrs(TB.hasInput)[0], underspecified=True)
    return s


class JointPlan(FusedPlan):
    """FusedPlan cộng thêm các chỉ số trên biểu đồ tần suất. bins: {cột: độ rộng} để rời rạc hoá cột số trước khi đếm."""

    def __init__(self, specs, semantics="odrl", bins=None):
        super().__init__([s for s in specs if s["kind"] != "hist"], semantics)
        self.hs, self.bins = [s for s in specs if s["kind"] == "hist"], bins or {}
        self.keys = sorted({self._key(s) for s in self.hs}, key=str)
        self.base, self.allcols = list(self.cols), sorted(set(self.cols) | {c for k in self.keys for c in k[0] + ((k[1],) if k[1] else ())})

    @staticmethod
    def _key(s): return tuple(s["x"]), s["y"]

    def sql(self, src):
        q = lambda c: '"' + c.replace('"', '""') + '"'
        num = lambda c: f"TRY_CAST({q(c)} AS DOUBLE)"
        e = {"n": "count(*)"}
        for a in self.nn: e["nn|" + a] = f"count({q(a)})"
        for a in self.ty: e["str|" + a] = f"count(*) FILTER ({q(a)} IS NOT NULL AND {num(a)} IS NULL)"
        p = {c: f"coalesce({num(c[0])} {SQL[c[1]]} {c[2]!r}, false)" for c in self.pred}
        for c in self.pred: e["ok|%s|%s|%s" % c] = f"count(*) FILTER ({p[c]})"
        for cs in self.conj: e["all|" + json.dumps(cs)] = "count(*) FILTER (%s)" % " AND ".join(p[c] for c in cs)
        dims = sorted({c for k in self.keys for c in k[0] + ((k[1],) if k[1] else ())}); g = {c: f"g{i}" for i, c in enumerate(dims)}
        disc = [(f"floor({num(c)}/{self.bins[c]})::VARCHAR" if c in self.bins else q(c)) + f" AS {g[c]}" for c in dims]
        sets = ["(" + ", ".join(sorted({g[c] for c in k[0] + ((k[1],) if k[1] else ())})) + ")" for k in self.keys]; sets = list(dict.fromkeys(sets)) + ["()"]      # A -> B và B -> A dùng chung một tập nhóm
        gid = f"grouping_id({', '.join(g.values())})" if dims else "0"
        return e, dims, (f"SELECT {gid} AS gid, {', '.join(list(g.values()) + list(e.values()))} FROM (SELECT *{''.join(', ' + x for x in disc)} FROM {src})"
                         + (f" GROUP BY GROUPING SETS ({', '.join(sets)})" if dims else ""))

    @staticmethod
    def csv(path): return f"read_csv('{path}', header=true, all_varchar=true, nullstr=['', 'NA', 'NaN', 'null', 'N/A'])"

    def run(self, src, con=None, threads=None):
        """src: biểu thức bảng của DuckDB (read_csv, read_parquet, tên DataFrame đã đăng ký). Trả về trạng thái (Counter)."""
        import duckdb
        con = con or duckdb.connect(config={"threads": threads} if threads else {})
        e, dims, q = self.sql(src); st, total, m = Counter(), Counter(), len(dims)
        full = defaultdict(list)                          # một tập cột có thể phục vụ nhiều chính sách (A -> B, B -> A, k-ẩn danh trên A, B)
        for k in self.keys:                               # mã grouping_id: bit 1 ở cột không thuộc tập nhóm
            cs = k[0] + ((k[1],) if k[1] else ()); full[sum(1 << (m - 1 - i) for i, c in enumerate(dims) if c not in cs)].append(k)
        for row in con.execute(q).fetchall():
            gid, gv, ev = row[0], row[1:1 + m], row[1 + m:]
            if gid == (1 << m) - 1 and (m or not self.keys): st.update(dict(zip(e, ev))); continue
            v = dict(zip(dims, gv))
            for k in full[gid]: st["h|" + json.dumps([k, [v[c] for c in k[0]], v[k[1]] if k[1] else None], ensure_ascii=False)] = ev[0]; total[k] += ev[0]
        bad = [k for k in self.keys if total[k] != st["n"]]
        if bad: raise RuntimeError(f"biểu đồ không đếm đủ {st['n']} dòng: {bad}")      # không để biểu đồ thiếu trôi qua thành chỉ số 0
        return st

    def values(self, st):
        hs = defaultdict(dict)
        for key, c in st.items():
            if key.startswith("h|") and c:
                k, x, y = json.loads(key[2:]); hs[tuple(k[0]), k[1]][tuple(x), y] = c
        return {s["id"]: metric(s["metric"], hs[self._key(s)]) for s in self.hs}

    def verdicts(self, st):
        r = super().verdicts(st) if self.specs else {}
        for i, v in self.values(st).items():
            s = next(s for s in self.hs if s["id"] == i); r[i] = all(CMP[o](v, x) for o, x in s["cons"])
        return r


# ---------------------------------------------------------------- 2. kiểm tra nghĩa của chính sách
class Set1:
    """Tập con của R, là hợp các khoảng (a, a đóng?, b, b đóng?). Đủ cho sáu toán tử so sánh của ODRL."""

    def __init__(self, iv): self.iv = [i for i in iv if i[0] < i[2] or (i[0] == i[2] and i[1] and i[3])]

    @classmethod
    def of(cls, op, v):
        I = math.inf
        return cls({"gteq": [(v, 1, I, 0)], "gt": [(v, 0, I, 0)], "lteq": [(-I, 0, v, 1)], "lt": [(-I, 0, v, 0)],
                    "eq": [(v, 1, v, 1)], "neq": [(-I, 0, v, 0), (v, 0, I, 0)]}[op])

    def __and__(self, o):
        r = []
        for a in self.iv:
            for b in o.iv:
                lo = max((a[0], 1 - a[1]), (b[0], 1 - b[1])); hi = min((a[2], a[3]), (b[2], b[3])); r.append((lo[0], 1 - lo[1], hi[0], hi[1]))
        return Set1(r)

    def __invert__(self):
        r, lo, c = [], -math.inf, 0
        for a in sorted(self.iv): r.append((lo, c, a[0], 1 - a[1])); lo, c = a[2], 1 - a[3]
        return Set1(r + [(lo, c, math.inf, 0)])

    def empty(self): return not self.iv
    def within(self, o): return (self & ~o).empty()


def requirement(s):
    """Đặc tả -> (đại lượng, tập giá trị cho phép, miền giá trị). Prohibition: đại lượng là giá trị của cột trên từng dòng."""
    k, R = s["kind"], Set1([(-math.inf, 0, math.inf, 0)])
    rng = lambda m: Set1([(METRICS[m][1], 1, METRICS[m][2], 1 if METRICS[m][2] < math.inf else 0)])
    def inter(cs):
        a = R
        for o, v in cs: a = a & Set1.of(o, v)
        return a
    if k == "allnull": return ("Completeness", s["attr"]), Set1([(0, 1, 0, 1)]), rng("Completeness")
    if k == "nonnull_pct": return ("Completeness", s["attr"]), inter(s["cons"]), rng("Completeness")
    if k == "hist": return (s["metric"], tuple(s["x"]), s["y"]), inter(s["cons"]), rng(s["metric"])
    if k == "rows" and len({c[0] for c in s["cons"]}) == 1: return ("value", s["cons"][0][0]), ~inter([c[1:] for c in s["cons"]]), R
    return None, None, None


def lint(specs):
    out, req = [], {}
    for s in specs:
        q, ok, rng = requirement(s)
        if s.get("underspecified"): out.append(("thiếu đặc tả", s["id"], None, "không nói kẻ tấn công biết những cột nào"))
        name = s.get("metric") or ("Completeness" if s["kind"] == "nonnull_pct" else None)
        for o, v in (s.get("cons") or []) if name else []:
            if (METRICS[name][0] == "lower") == (o in ("gteq", "gt")) and o not in ("eq", "neq"):
                out.append(("ngược chiều", s["id"], None, f"{name} càng {'thấp' if METRICS[name][0] == 'lower' else 'cao'} càng tốt nhưng chính sách đòi {SQL[o]} {v:g}"))
        if q is None: continue
        if (ok & rng).empty(): out.append(("không thể đạt", s["id"], None, str(q)))
        elif rng.within(ok): out.append(("luôn đúng", s["id"], None, str(q)))
        if s["kind"] == "rows":                            # ràng buộc thừa bên trong một phép hội
            for i, c in enumerate(s["cons"]):
                rest = [x for j, x in enumerate(s["cons"]) if j != i]
                a = Set1([(-math.inf, 0, math.inf, 0)])
                for x in rest: a = a & Set1.of(*x[1:])
                if rest and a.within(Set1.of(*c[1:])): out.append(("ràng buộc thừa", s["id"], None, f"{c[0]} {SQL[c[1]]} {c[2]:g}")); break
        for j, (q2, ok2, _) in req.items():
            if q == q2:
                if (ok & ok2 & rng).empty(): out.append(("mâu thuẫn", j, s["id"], str(q)))
                elif (ok & rng).within(ok2) or (ok2 & rng).within(ok): out.append(("thừa", j, s["id"], str(q)))
        req[s["id"]] = (q, ok, rng)
    for s in specs:                                        # cột phải rỗng hết thì không thể vừa có kiểu chuỗi vừa duy nhất
        for t in specs if s["kind"] == "allnull" else []:
            if t["kind"] == "is_string" and t["attr"] == s["attr"] or t["kind"] == "hist" and t["metric"] == "Uniqueness" and s["attr"] in t["x"]:
                out.append(("mâu thuẫn", s["id"], t["id"], f"{s['attr']} phải rỗng hết"))
    return out


def probe(fn, name, make):
    """Thử cài đặt của một chỉ số trên hai bảng đối cực. make(True): bảng xấu nhất, make(False): bảng tốt nhất.
    Trả về (giá trị xấu, giá trị tốt, cài đặt có đi đúng chiều đã khai báo không)."""
    w, b = fn(make(True)), fn(make(False)); return w, b, (w > b) == (METRICS[name][0] == "lower") and w != b


# ---------------------------------------------------------------- 3. gộp trạng thái giữa nhiều bên
class SecureSum:
    """Mặt nạ cộng từng cặp trên Z_2^64 (ý tưởng của Bonawitz et al. 2017, bản không xử lý bên bỏ cuộc). Trạng thái là số đếm và phép gộp
    là phép cộng, nên tổng sau khi mặt nạ triệt tiêu ĐÚNG BẰNG trạng thái hợp. seeds[i, j] là khoá chung giả định đã trao đổi an toàn."""

    def __init__(self, parties, seed=None):
        rng = np.random.default_rng(seed); self.n = parties
        self.seeds = {(i, j): rng.bytes(32) for i in range(parties) for j in range(i + 1, parties)}

    def message(self, i, keys, state):
        lost = set(state) - set(keys)
        if lost: raise ValueError(f"giá trị ngoài miền đã thoả thuận: {sorted(lost)[:3]}")
        v = np.array([int(state.get(k, 0)) % 2 ** 64 for k in keys], dtype=np.uint64)     # số âm (sau khi cộng nhiễu) biểu diễn theo bù hai
        for (a, b), s in self.seeds.items():
            if i in (a, b):
                r = np.random.Generator(np.random.Philox(key=np.frombuffer(hashlib.sha256(s).digest()[:16], dtype=np.uint64))).integers(0, 2 ** 64, len(keys), dtype=np.uint64)
                v = v + r if i == a else v - r
        return v

    @staticmethod
    def combine(keys, messages): return Counter(dict(zip(keys, (int(x) for x in np.sum(messages, axis=0, dtype=np.uint64).astype(np.int64)))))


def public_keys(plan, domain):
    """Danh sách khoá thoả thuận trước, sinh từ chính sách và miền giá trị công khai của từng cột, KHÔNG sinh từ dữ liệu:
    nếu mỗi bên tự liệt kê khoá mình có thì riêng danh sách đó đã làm lộ nhóm nào tồn tại ở bên nào."""
    e, dims, _ = plan.sql("t"); keys = list(e)
    for k in plan.keys:
        for x in itertools.product(*(domain[c] + [None] for c in k[0])):
            for y in domain[k[1]] + [None] if k[1] else [None]: keys.append("h|" + json.dumps([k, list(x), y], ensure_ascii=False))
    return keys


def dp_noise(rng, eps, size):
    """Nhiễu Laplace rời rạc (hiệu hai biến hình học), độ nhạy 1 cho mỗi số đếm."""
    p = 1 - math.exp(-eps); return rng.geometric(p, size) - rng.geometric(p, size)


def noise_share(rng, eps, parties, size):
    """Phần nhiễu của MỘT bên: hiệu hai biến nhị thức âm NB(1/P). Cộng đủ P phần thì được đúng một nhiễu Laplace rời rạc,
    nên chỉ tổng có nhiễu, không bên nào (kể cả bên gộp) thấy tổng sạch."""
    p = 1 - math.exp(-eps); return rng.negative_binomial(1 / parties, p, size) - rng.negative_binomial(1 / parties, p, size)


# ---------------------------------------------------------------- 4. lưu vết
def trace(g, plan, pcs, src, st, verdicts, con=None, evidence=5, when=None):
    """Nối vào nút tb:Report của từng PC: mã đã sinh, băm của trạng thái, giá trị đo, kết luận, vài dòng vi phạm."""
    import duckdb
    con = con or duckdb.connect(); code = plan.sql(src)[2]; run = d.fresh(); vals = plan.values(st)
    g.add((run, RDF.type, URIRef(PROV + "Activity"))); g.add((run, TB.hasCode, Literal(code))); g.add((run, TB.rows, Literal(st["n"])))
    g.add((run, TB.stateHash, Literal(hashlib.sha256(json.dumps(sorted(st.items())).encode()).hexdigest())))
    if when: g.add((run, URIRef(PROV + "endedAtTime"), Literal(when, datatype=XSD.dateTime)))
    for uri, pc in pcs:
        pid = str(pc.value(uri, TB.accordingTo)).split("#")[-1]
        if pid not in verdicts: continue
        rep = next(pc.subjects(RDF.type, TB.Report)); g.add((rep, URIRef(PROV + "wasGeneratedBy"), run)); g.add((rep, TB.result, Literal(verdicts[pid])))
        if pid in vals: g.add((rep, TB.measured, Literal(float(vals[pid]))))
        s = next(s for s in plan.specs + plan.hs if s["id"] == pid); w = violating(s)
        if w and not verdicts[pid]:
            for (rn,) in con.execute(f"SELECT rn FROM (SELECT row_number() OVER () AS rn, * FROM {src}) WHERE {w} LIMIT {evidence}").fetchall(): g.add((rep, TB.violatingRow, Literal(rn)))
    return run


def violating(s):
    """Điều kiện SQL của dòng vi phạm (None nếu chính sách không quy được về từng dòng)."""
    q = lambda c: '"' + c.replace('"', '""') + '"'
    num = lambda c: f"TRY_CAST({q(c)} AS DOUBLE)"
    if s["kind"] == "allnull": return f"{q(s['attr'])} IS NOT NULL"
    if s["kind"] == "nonnull_pct": return f"{q(s['attr'])} IS NULL"
    if s["kind"] == "rows": return " AND ".join(f"coalesce({num(a)} {SQL[o]} {v!r}, false)" for a, o, v in s["cons"])
    if s["kind"] == "is_string": return f"{num(s['attr'])} IS NOT NULL"
    return None


# ---------------------------------------------------------------- 5. khung nhìn tuân thủ
def remedy(specs, src, cols, verdicts, bins=None):
    """Khung nhìn chỉ sửa chính sách đang vi phạm: che cột, bỏ dòng, ép kiểu, thay giá trị bằng đầu khoảng, bỏ nhóm nhỏ hơn k.
    Trả về (SQL, các chính sách phải sửa ở nguồn). Sửa một luật có thể làm lệch luật khác, nên phải kiểm tra lại sau khi sửa."""
    q = lambda c: '"' + c.replace('"', '""') + '"'
    bins, bad = bins or {}, [s for s in specs if not verdicts[s["id"]]]
    null = {s["attr"] for s in bad if s["kind"] == "allnull"}; cast = {s["attr"] for s in bad if s["kind"] == "is_string"}
    ks = [s for s in bad if s["kind"] == "hist" and s["metric"] == "KAnonymity"]; gen = {c for s in ks for c in s["x"] if c in bins}
    where = [f"NOT ({violating(s)})" for s in bad if s["kind"] in ("rows", "nonnull_pct")]
    sel = ", ".join(f"NULL::VARCHAR AS {q(c)}" if c in null else f"(floor(TRY_CAST({q(c)} AS DOUBLE)/{bins[c]})*{bins[c]})::VARCHAR AS {q(c)}" if c in gen
                    else f"{q(c)}::VARCHAR AS {q(c)}" if c in cast else q(c) for c in cols)
    v = f"SELECT {sel} FROM {src}" + (" WHERE " + " AND ".join(where) if where else "")
    for s in ks: v = f"SELECT * FROM ({v}) QUALIFY count(*) OVER (PARTITION BY {', '.join(q(c) for c in s['x'])}) >= {s['cons'][0][1]:g}"
    return v, [s["id"] for s in bad if s["kind"] == "hist" and s["metric"] != "KAnonymity"]


# ---------------------------------------------------------------- viết chính sách bằng đúng từ vựng của bài báo
CTX = {"odrl": str(ODRL), "tb": str(TB), "ab": str(AB), "dqv": "http://www.w3.org/ns/dqv#", "xsd": str(XSD)}


def policy(pid, kind, attr=None, cons=None, metric=None, given=()):
    val = lambda v: {"@value": str(v), "@type": "xsd:decimal"}
    if kind == "allnull": b = {"@type": "odrl:Privacy", "odrl:duty": {"@id": f"ab:{pid}-d", "odrl:target": {"@id": f"ab:{attr}"}, "odrl:action": {"@id": "odrl:anonymize"}}}
    elif kind == "nonnull_pct":
        b = {"@type": "dqv:QualityPolicy", "odrl:duty": {"@id": f"ab:{pid}-d", "odrl:target": {"@id": f"ab:{attr}"}, "odrl:constraint": {"@id": f"ab:{pid}-c", "odrl:operator": f"odrl:{cons[0][0]}",
             "odrl:rightOperand": val(cons[0][1]), "odrl:leftOperand": {"@id": "ab:qM", "@type": "dqv:QualityMeasurement"}}}}
    elif kind == "hist":
        b = {"@type": "tb:JointMetricPolicy", "odrl:duty": {"@id": f"ab:{pid}-d", **({"odrl:target": {"@id": f"ab:{attr}"}} if attr else {}), "odrl:constraint": {"@id": f"ab:{pid}-c",
             "odrl:leftOperand": {"@id": f"ab:{metric}"}, "odrl:operator": f"odrl:{cons[0][0]}", "odrl:rightOperand": val(cons[0][1]), "tb:given": [{"@id": f"ab:{x}"} for x in given]}}}
    return {"@context": CTX, "@id": f"ab:{pid}", **b}


def attach(g, dp, policies):
    dc = g.value(AB[dp], TB.hasDC)
    for p in policies:
        g.parse(data=json.dumps(p), format="json-ld"); g.add((dc, TB.hasPolicy, AB[p["@id"].split(":")[1]]))


def rules_dir(repo_rules, out):
    """Luật của bài báo cộng MỘT luật mới; thêm mẫu chính sách không phải sửa mã planner."""
    out = Path(out)
    if not out.exists(): shutil.copytree(repo_rules, out)
    shutil.copy(Path(__file__).parent / "rules_ext/JointMetric.sparql", out / "Layer2/JointMetric.sparql"); return out


# ---------------------------------------------------------------- xuất và nhập ODRL 2.2 hợp chuẩn
def to_odrl22(src):
    """Đồ thị chính sách theo cách viết của bài báo -> ODRL 2.2 hợp chuẩn. Phần ODRL không diễn đạt được (kiểu mẫu, toán tử viết dạng chuỗi)
    để ở nút chú thích riêng tb:about, vì hình SHACL của odrl-validator không cho thêm thuộc tính lạ vào Policy và Constraint."""
    g, out = Graph(), Graph(); g += src
    for a, b in CTX.items(): out.bind(a, b)
    def note(s, p, o): n = URIRef(f"{s}-note"); out.add((n, TB.about, s)); out.add((n, p, o))
    pols = {p for q in (ODRL.duty, ODRL.prohibition, ODRL.permission) for p in g.subjects(q) if (p, RDF.type, ODRL.Duty) not in g}
    rules = {r for p in pols for q in (ODRL.duty, ODRL.prohibition, ODRL.permission) for r in g.objects(p, q)}
    for s, p, o in g:
        if s in pols and p == RDF.type: note(s, TB.pattern, o); continue
        if s in pols and p == ODRL.duty: p = ODRL.obligation
        if isinstance(o, Literal) and str(o).startswith("odrl:"): o = ODRL[str(o)[5:]]; note(s, TB.operatorAsText, Literal(True))   # bài báo viết toán tử khi thì chuỗi, khi thì IRI
        if s in rules and p == ODRL.action and (o, ODRL.refinement, None) in g:     # hành động có refinement: dùng rdf:value như Information Model 2.5
            for t in g.predicate_objects(o): out.add((o, *t)) if t[0] != RDF.type else None
            out.add((o, RDF.value, ODRL.anonymize)); out.add((o, RDF.type, ODRL.Action))
        out.add((s, p, o))
    for p in pols: out.add((p, RDF.type, ODRL.Set)); out.add((p, RDF.type, ODRL.Policy)); out.add((p, ODRL.uid, p)); out.add((p, ODRL.profile, TB.DataValidationProfile))
    for r in rules:
        if (r, ODRL.action, None) not in out: out.add((r, ODRL.action, ODRL.use if (None, ODRL.prohibition, r) in g else TB.satisfyConstraint))
        for t in out.objects(r, ODRL.target): out.add((t, RDF.type, ODRL.Asset))
    for o in set(out.objects(None, ODRL.leftOperand)): out.add((o, RDF.type, ODRL.LeftOperand))
    return out


def profile(graphs):
    """Hồ sơ ODRL khai báo các đại lượng và hành động mà bài báo dùng ngoài từ vựng chuẩn."""
    out = Graph()
    for g in graphs:
        for o in g.objects(None, ODRL.leftOperand): out.add((o, RDF.type, ODRL.LeftOperand))
    out.add((TB.satisfyConstraint, RDF.type, ODRL.Action)); return out


def from_odrl22(src):
    """Chiều ngược lại, để các luật SPARQL của bài báo đọc được mà không phải sửa."""
    out = Graph(); about = dict(src.subject_objects(TB.about)); text = {about[n] for n in src.subjects(TB.operatorAsText)}
    for s, p, o in src:
        if s in about:
            if p != TB.pattern: continue
            s, p = about[s], RDF.type
        elif p == RDF.type and o in (ODRL.Set, ODRL.Policy, ODRL.Asset, ODRL.LeftOperand) or p in (ODRL.uid, ODRL.profile, RDF.value): continue
        elif p == ODRL.obligation: p = ODRL.duty
        elif p == ODRL.action and o in (TB.satisfyConstraint, ODRL.use): continue
        elif p == ODRL.operator and s in text: o = Literal("odrl:" + str(o)[len(str(ODRL)):])
        out.add((s, p, o))
    return out


# ---------------------------------------------------------------- dữ liệu DICOM
def dicom_table(paths, specs):
    """Phần đầu tệp DICOM thành bảng, mỗi tệp một dòng, chỉ các thẻ mà chính sách nhắc tới; không đọc điểm ảnh, không đổi sang RDF.
    Thẻ có mặt nhưng độ dài 0 là rỗng, đúng như một ô CSV rỗng, nên cùng một JointPlan dùng được cho cả bảng lẫn ảnh."""
    import pandas as pd, pydicom
    tags = sorted({s["attr"] for s in specs if "attr" in s} | {c for s in specs if s["kind"] == "hist" for c in s["x"] + ([s["y"]] if s["y"] else [])} | {c[0] for s in specs if s["kind"] == "rows" for c in s["cons"]})
    get = lambda h, t: None if getattr(h, t, None) in (None, "") else str(getattr(h, t))
    return pd.DataFrame([{t: get(h, t) for t in tags} for h in (pydicom.dcmread(p, stop_before_pixels=True, specific_tags=tags) for p in paths)], columns=tags, dtype=object)
