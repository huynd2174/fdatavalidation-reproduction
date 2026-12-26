"""DSV+ : phần mở rộng cho planner và executor của Hmimou et al. (DSE 2025).

1. FastPlanner : cùng luật SPARQL, cùng policy checker (PC), nhưng
     inplace  - thêm PC vào đồ thị tại chỗ thay vì chép cả đồ thị (g = g + pc)
     dispatch - chỉ chạy luật có kiểu chính sách khớp
     prepared - phân tích cú pháp mỗi luật một lần rồi gắn tham số
     memo     - luật Layer1 chỉ phụ thuộc data product, luật Layer2 chỉ phụ thuộc chính sách
2. FusedPlan   : gộp mọi PC của một data product vào một lần quét; mỗi PC là một trạng thái
     khả hợp (monoid) nên chạy được theo khối, theo phần thêm mới và theo từng bên.
"""
import json, operator, re, uuid
from collections import Counter
from pathlib import Path

import pandas as pd
from rdflib import Graph, Literal, Namespace, RDF, URIRef, Variable
from rdflib.plugins.sparql import prepareQuery

TB = Namespace("http://www.semanticweb.org/acraf/ontologies/2024/healthmesh/tbox#")
AB = Namespace("http://www.semanticweb.org/acraf/ontologies/2024/healthmesh/abox#")
ODRL = Namespace("http://www.w3.org/ns/odrl/2/")
NS = {"odrl": ODRL, "tb": TB, "ab": AB, "dqv": Namespace("http://www.w3.org/ns/dqv#")}


def fresh():
    return AB[str(uuid.uuid4())]


# ---------------------------------------------------------------- planner
class FastPlanner:
    def __init__(self, graph, rules_dir, inplace=True, dispatch=True, prepared=True, memo=True, fix_rules=True):
        self.g, self.f = graph, dict(inplace=inplace, dispatch=dispatch, prepared=prepared, memo=memo,
                              fix_rules=fix_rules)
        self.l1 = [self._rule(p) for p in sorted(Path(rules_dir, "Layer1").iterdir())]
        self.l2 = [self._rule(p) for p in sorted(Path(rules_dir, "Layer2").iterdir())]
        self._m1, self._m2 = {}, {}

    def _rule(self, path):
        text = path.read_text()
        if self.f["fix_rules"]:
            # Lỗi luật gốc DataCorrectness: truy vấn con LIMIT 1 không gắn với chính sách đang xét, nên khi
            # SDM có từ hai DCPolicy thì mọi PC có thể nhận ràng buộc của cùng một chính sách.
            text = text.replace("            ?prohibition odrl:constraint ?constraint1 .",
                                "            <{policy_uri}> odrl:prohibition ?prohibition .\n"
                                "            ?prohibition odrl:constraint ?constraint1 .")
        m = re.search(r"\?policy\s+a\s+(\w+):(\w+)", text)
        ptype = NS[m[1]][m[2]] if m else None
        # <{x}> -> biến; policy_uri gắn thẳng vào ?policy để không phải duyệt mọi chính sách
        q = re.sub(r"<\{(\w+)\}>", lambda k: "?policy" if k[1] == "policy_uri" else f"?p_{k[1]}", text)
        return dict(text=text, type=ptype, q=prepareQuery(q) if self.f["prepared"] else None)

    def _run(self, rule, b):
        if rule["q"] is not None:
            bind = {("policy" if k == "policy_uri" else "p_" + k): v for k, v in b.items()}
            return list(self.g.query(rule["q"], initBindings=bind))
        t = rule["text"]
        for k, v in b.items():
            t = t.replace(f"<{{{k}}}>", f"<{v}>")
        return list(self.g.query(t))

    def _layer1(self, dp, pc):
        key = dp if self.f["memo"] else None
        if key not in self._m1 or key is None:
            op = fresh()
            ts = [t for r in self.l1 for t in self._run(r, dict(dp=dp, pc=pc, op_uri=op))]
            self._m1[key] = (pc, op, ts)
        pc0, op0, ts = self._m1[key]
        return _rename(ts, {pc0: pc})

    def _layer2(self, dp, policy, last):
        key = policy if self.f["memo"] else None
        if key not in self._m2 or key is None:
            types = set(self.g.objects(policy, RDF.type))
            rules = [r for r in self.l2 if not self.f["dispatch"] or r["type"] in types]
            b = dict(dp=dp, op_uri=fresh(), last_op=last, policy_uri=policy)
            self._m2[key] = (last, [t for r in rules for t in self._run(r, b)])
        last0, ts = self._m2[key]
        return _rename(ts, {last0: last})

    def plan(self, dps):
        """Sinh PC cho mọi (data product, chính sách); trả về danh sách (pc_uri, Graph)."""
        out = []
        for dp in dps:
            pols, amap = [], {}
            for dc in self.g.objects(dp, TB.hasDC):
                pols += list(self.g.objects(dc, TB.hasPolicy))
                for m in self.g.objects(dc, TB.hasMapping):
                    amap[self.g.value(m, TB.mto)] = self.g.value(m, TB.mfrom)
            for policy in pols:
                uri, pc = fresh(), Graph()
                for t in ((RDF.type, TB.PolicyChecker), (TB.accordingTo, policy), (TB.validates, dp)):
                    pc.add((uri, *t))
                ops = self._layer1(dp, uri)
                load = _last(ops, uri)
                ops = ops + self._layer2(dp, policy, load)
                for s, p, o in ops:
                    pc.add((s, p, amap.get(o, o) if p in (TB.hasInput, TB.hasGiven, TB.hasTarget) else o))
                rep = fresh()
                pc.add((_last(ops, uri), TB.nextStep, rep))
                pc.add((rep, RDF.type, TB.Report))
                if self.f["inplace"]:
                    self.g += pc
                else:
                    self.g = self.g + pc
                out.append((uri, pc))
        return out


def _rename(ts, m):
    """Đổi tên nút: các URI toán tử được cấp mới cho mỗi lần dùng lại."""
    m = dict(m)
    for s, p, o in ts:
        if p == RDF.type and o == TB.Operation:
            m.setdefault(s, fresh())
    return [(m.get(s, s), p, m.get(o, o)) for s, p, o in ts]


def _last(ts, start):
    nxt = {s: o for s, p, o in ts if p == TB.nextStep}
    n = start
    while n in nxt:
        n = nxt[n]
    return n


def canonical(pc_uri, g):
    """Dạng chuẩn của PC (bỏ UUID): dùng để so kế hoạch của planner gốc và FastPlanner."""
    out, n = [str(g.value(pc_uri, TB.accordingTo)), str(g.value(pc_uri, TB.validates))], g.value(pc_uri, TB.nextStep)
    while n is not None:
        out.append(tuple(sorted((str(p), o.n3()) for p, o in g.predicate_objects(n) if p != TB.nextStep)))
        n = g.value(n, TB.nextStep)
    return tuple(out)


# ---------------------------------------------------------------- PC -> biểu diễn trung gian
CMP = {"gteq": operator.ge, "gt": operator.gt, "lteq": operator.le, "lt": operator.lt,
       "eq": operator.eq, "neq": operator.ne}
SQL = {"gteq": ">=", "gt": ">", "lteq": "<=", "lt": "<", "eq": "=", "neq": "<>"}


def op_name(x):
    n = re.split(r"[/#:]", str(x))[-1]
    if n not in CMP and n != "isA":
        raise ValueError(f"toán tử ODRL chưa hỗ trợ: {x}")
    return n


def to_spec(pc_uri, g):
    """Đọc chuỗi Operation của PC thành đặc tả {kind, attr, cons}. Gặp thứ không hiểu thì báo lỗi."""
    steps, n = [], g.value(pc_uri, TB.nextStep)
    while n is not None:
        a = g.value(n, TB.hasAbstract)
        if a is not None and a != AB.LoadData:
            d = {"abs": a}
            for x in g.objects(n, TB.hasInput):
                if isinstance(x, URIRef) and x in (AB.data, AB.boolean):
                    continue
                if isinstance(x, URIRef) and x.startswith(str(AB)):
                    d["attr"] = x[len(str(AB)):]
                elif str(x).startswith("odrl:") or (isinstance(x, URIRef) and x.startswith(str(ODRL))):
                    d["op"] = op_name(x)
                elif str(x).endswith("string"):
                    d["val"] = "string"
                else:
                    d["val"] = float(x)
            steps.append(d)
        n = g.value(n, TB.nextStep)
    if not steps:
        raise ValueError("PC không có toán tử kiểm tra")
    pid = str(g.value(pc_uri, TB.accordingTo)).split("#")[-1]
    s0 = steps[0]
    if s0["abs"] == ODRL.anonymize:
        return dict(id=pid, kind="allnull", attr=s0["attr"])
    if s0["abs"] == AB.qM:
        return dict(id=pid, kind="nonnull_pct", attr=s0["attr"], cons=[(steps[1]["op"], steps[1]["val"])])
    if s0["abs"] == ODRL.Constraint and s0.get("op") == "isA":
        return dict(id=pid, kind="is_string", attr=s0["attr"])
    if s0["abs"] == ODRL.LConstraint:
        return dict(id=pid, kind="rows", attr=s0["attr"], cons=[(s["attr"], s["op"], s["val"]) for s in steps])
    raise ValueError(f"mẫu chưa hỗ trợ: {s0['abs']}")


# ---------------------------------------------------------------- executor gộp, trạng thái khả hợp
class FusedPlan:
    """semantics='paper': chuỗi ràng buộc đạt nếu có một ràng buộc đúng với mọi dòng (như mã gốc).
    semantics='odrl' : prohibition bị vi phạm khi có dòng thoả TẤT CẢ ràng buộc (ODRL 2.2)."""

    def __init__(self, specs, semantics="paper"):
        self.specs, self.sem = specs, semantics
        self.nn = sorted({s["attr"] for s in specs if s["kind"] in ("allnull", "nonnull_pct")})
        self.ty = sorted({s["attr"] for s in specs if s["kind"] == "is_string"})
        self.pred, self.conj = [], []
        for s in specs:
            if s["kind"] == "rows":
                cs = tuple(map(tuple, s["cons"]))
                self.pred += [c for c in cs if c not in self.pred]
                if cs not in self.conj:
                    self.conj.append(cs)
        self.cols = sorted(set(self.nn) | set(self.ty) | {c[0] for c in self.pred})

    # monoid: phần tử không = Counter(), phép hợp = cộng Counter
    def chunk_state(self, df):
        st = Counter(n=len(df))
        for a in self.nn:
            st["nn|" + a] = int(df[a].notna().sum())
        for a in self.ty:
            st["str|" + a] = int(str(df[a].dtype) in ("object", "str", "string") and bool(len(df)))
        num = {a: self._num(df[a]) for a in {c[0] for c in self.pred}}
        ok = {c: CMP[c[1]](num[c[0]], c[2]) & num[c[0]].notna() for c in self.pred}
        for c, m in ok.items():
            st["ok|%s|%s|%s" % c] = int(m.sum())
        if self.sem == "odrl":
            for cs in self.conj:
                m = ok[cs[0]]
                for c in cs[1:]:
                    m = m & ok[c]
                st["all|" + json.dumps(cs)] = int(m.sum())
        return st

    @staticmethod
    def _num(s):
        """Giá trị không phải số (ví dụ 'Not Available') coi như rỗng, giống TRY_CAST của SQL."""
        if str(s.dtype) not in ("object", "str", "string"):
            return s
        if type(s).__module__.startswith("cudf"):
            import cudf
            return cudf.to_numeric(s, errors="coerce")
        return pd.to_numeric(s, errors="coerce")

    @staticmethod
    def merge(states):
        out = Counter()
        for s in states:
            out.update(s)
        return out

    def verdicts(self, st):
        r, n = {}, st["n"]
        for s in self.specs:
            a, k = s.get("attr"), s["kind"]
            if k == "allnull":
                v = st["nn|" + a] == 0
            elif k == "nonnull_pct":
                op, val = s["cons"][0]
                v = n > 0 and CMP[op](100.0 * st["nn|" + a] / n, val)
            elif k == "is_string":
                v = st["str|" + a] > 0
            elif self.sem == "odrl":
                v = st["all|" + json.dumps(tuple(map(tuple, s["cons"])))] == 0
            else:
                v = any(st["ok|%s|%s|%s" % tuple(c)] == n for c in s["cons"])
            r[s["id"]] = bool(v)
        return r

    def run_pandas(self, path, chunksize=250_000, usecols=True):
        kw = dict(usecols=self.cols) if usecols else {}
        if chunksize:
            with pd.read_csv(path, chunksize=chunksize, **kw) as it:
                return self.merge(self.chunk_state(c) for c in it)
        return self.chunk_state(pd.read_csv(path, **kw))

    def run_cudf(self, path):
        """Cùng trạng thái, tính trên GPU (RAPIDS cuDF)."""
        import cudf
        return self.chunk_state(cudf.read_csv(str(path), usecols=self.cols))

    def run_duckdb(self, path, threads=None):
        """Cùng đặc tả, dịch thành MỘT câu SQL gộp; cho thấy PC không phụ thuộc công nghệ."""
        import duckdb
        con = duckdb.connect(config={"threads": threads} if threads else {})
        q = lambda c: '"' + c.replace('"', '""') + '"'
        num = lambda c: f"TRY_CAST({q(c)} AS DOUBLE)"
        p = {c: f"coalesce({num(c[0])} {SQL[c[1]]} {c[2]!r}, false)" for c in self.pred}
        e = {"n": "count(*)"}
        for a in self.nn:
            e["nn|" + a] = f"count({q(a)})"
        for a in self.ty:
            e["str|" + a] = f"count(*) FILTER ({q(a)} IS NOT NULL AND {num(a)} IS NULL)"
        for c in self.pred:
            e["ok|%s|%s|%s" % c] = f"count(*) FILTER ({p[c]})"
        if self.sem == "odrl":
            for cs in self.conj:
                e["all|" + json.dumps(cs)] = "count(*) FILTER (%s)" % " AND ".join(p[c] for c in cs)
        row = con.execute(f"SELECT {', '.join(e.values())} FROM read_csv(?, header=true, all_varchar=true, "
                          "nullstr=['', 'NA', 'NaN', 'null', 'N/A'])", [str(path)]).fetchone()
        con.close()
        return Counter(dict(zip(e, row)))
