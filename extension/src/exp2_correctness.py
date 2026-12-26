"""TN2. Độ đúng. 2A: toán tử ODRL trên chính sách; 2B: tiêm lỗi vào dữ liệu; 2C: tính khả hợp; 2D: nhiều DCPolicy."""
import random, sys
import numpy as np, pandas as pd
from rdflib import Graph, Literal, RDF, URIRef, XSD
import dsvplus as d
from common import *
from tools import TOOLS, AGE, IDC
from dsvplus import AB, ODRL, TB

DCParser, PCTranslator, BASE = load_original(patched=True)
RULES = repo(True) / "Connector/ValidationFramework/planner/rules"
DQV = d.NS["dqv"]
SURV = "Survival_from_surgery_days_UPDATED"
CDM = {AGE: AB.Age, SURV: AB.Survival, IDC: AB.Subject}


def sdm_with(add, drop_p5=False):
    """SDM chỉ còn chính sách mới: gỡ mọi hasPolicy của DP1 rồi thêm chính sách cần thử."""
    g = Graph()
    for t in BASE:
        g.add(t)
    dc = g.value(AB[DP], TB.hasDC)
    g.remove((dc, TB.hasPolicy, None))
    if drop_p5:            # để mã gốc không lấy nhầm ràng buộc của p5 (xem 2D), chỉ còn xét xử lý toán tử
        g.remove((AB.p5, None, None)); g.remove((None, ODRL.constraint, AB.c4)); g.remove((None, ODRL.constraint, AB.c5))
    for p in add(g):
        g.add((dc, TB.hasPolicy, p))
    return g


def quality(g, pid, attr, op, val):
    p, du, c = AB[pid], AB[pid + "_d"], AB[pid + "_c"]
    for t in [(p, RDF.type, DQV.QualityPolicy), (p, ODRL.duty, du), (du, ODRL.target, attr), (du, ODRL.constraint, c),
              (c, ODRL.leftOperand, AB.qM), (c, ODRL.operator, op), (c, ODRL.rightOperand, Literal(val, datatype=XSD.decimal))]:
        g.add(t)
    return p


def denial(g, pid, cons):
    p, pr = AB[pid], AB[pid + "_p"]
    g.add((p, RDF.type, TB.DCPolicy)); g.add((p, ODRL.prohibition, pr))
    for i, (attr, op, val) in enumerate(cons):
        c = AB[f"{pid}_c{i}"]
        for t in [(pr, ODRL.constraint, c), (c, RDF.type, ODRL.Constraint), (c, ODRL.leftOperand, attr),
                  (c, ODRL.operator, op), (c, ODRL.rightOperand, Literal(val, datatype=XSD.decimal))]:
            g.add(t)
    return p


def ask_original(g, pid, csv):
    """Trả về True/False, hoặc 'none' (không có kết luận boolean), hoặc 'error:...'."""
    try:
        with quiet():
            P = DCParser(DP, g); P._read_contracts()
            pc = P._parse_policy(AB[pid])
            v = PCTranslator(str(pc.URI).split("#")[1], g + pc).translate()(str(csv))
        return bool(v) if isinstance(v, (bool, np.bool_)) else "none"
    except Exception as e:
        return "error:" + type(e).__name__


def ask_dsv(g, csv, sem):
    try:
        plan = d.FusedPlan([d.to_spec(u, x) for u, x in d.FastPlanner(g, RULES).plan([AB[DP]])], sem)
        a, b = plan.verdicts(plan.run_pandas(csv, chunksize=37)), plan.verdicts(plan.run_duckdb(csv))
        assert a == b, (a, b)
        return a
    except AssertionError:
        raise
    except Exception as e:
        return "error:" + type(e).__name__


def grade(v, truth):
    return "đúng" if v is truth else "sai" if isinstance(v, bool) else "không kết luận" if v == "none" else "lỗi"


def exp2a():
    df = pd.read_csv(source_csv()).head(100).copy()
    df[AGE] = np.arange(100) / 2 + 20.0          # 20.0 .. 69.5
    df[SURV] = np.arange(100) + 1                # 1 .. 100
    q = df.copy(); q.loc[q.index[:5], AGE] = np.nan            # đầy đủ đúng 95%
    fq, fr = WORK / "2a_q.csv", WORK / "2a_r.csv"
    q.to_csv(fq, index=False); df.to_csv(fr, index=False)
    qual = {"gteq": (95, 96), "gt": (94, 95), "lteq": (95, 94), "lt": (96, 95), "eq": (95, 94), "neq": (94, 95)}  # (đạt, vi phạm)
    # cấm: Age <op> v VÀ Survival >= 1 (vế hai luôn đúng) -> vi phạm khi có dòng thoả Age <op> v
    den = {"gteq": (70, 69.5), "gt": (69.5, 69), "lteq": (19, 20), "lt": (20, 20.5), "eq": (19, 20), "neq": (None, 20)}
    rows = []
    for enc, mk in (("chuỗi 'odrl:x'", lambda o: Literal("odrl:" + o)), ("IRI chuẩn", lambda o: ODRL[o])):
        for pat, table, csv in (("chất lượng", qual, fq), ("cấm (denial)", den, fr)):
            for op, vals in table.items():
                for truth, val in zip((True, False), vals):
                    f = csv
                    if val is None:                         # neq đạt: mọi Age bằng nhau
                        f, val = WORK / "2a_const.csv", 20
                        df.assign(**{AGE: 20.0}).to_csv(f, index=False)
                    add = (lambda g: [quality(g, "t", AB.Age, mk(op), val)]) if pat == "chất lượng" else \
                          (lambda g: [denial(g, "t", [(AB.Age, mk(op), val), (AB.Survival, mk("gteq"), 1)])])
                    g = sdm_with(add, drop_p5=True)
                    o, n = ask_original(g, "t", f), ask_dsv(g, f, "odrl")
                    n = n if isinstance(n, str) else n["t"]
                    rows.append(dict(encoding=enc, pattern=pat, operator=op, threshold=val, truth=truth, original=o,
                                     original_grade=grade(o, truth), dsv=n, dsv_grade=grade(n, truth)))
    r = pd.DataFrame(rows); r.to_csv(RES / "exp2a_operators.csv", index=False)
    print(r.groupby(["pattern", "encoding"])[["original_grade", "dsv_grade"]].agg(lambda s: dict(s.value_counts())).to_string())


def mutate(kind, faulty, rng):
    df = pd.read_csv(source_csv()); n = len(df); i = rng.randrange(n)
    if kind == "R1":
        ids = df[IDC].copy(); df[IDC] = None
        if faulty: df.loc[i, IDC] = ids[i]
    elif kind == "R2":
        df.loc[rng.sample(range(n), 7 if faulty else 6), AGE] = np.nan       # 98,96% so với 99,11%
    elif kind == "R3" and faulty:
        df[IDC] = range(100000, 100000 + n)
    elif kind == "R4" and faulty:
        df.loc[i, AGE] = round(rng.uniform(0, 9.9), 1)
    elif kind == "R4-null" and faulty:
        df.loc[i, AGE] = np.nan
    return df


def exp2b(seeds=10):
    names = ["original", "dsv_pandas", "dsv_duckdb", "pandas_manual", "pandera", "great_expectations", "shacl_fair"]
    fns = {t: TOOLS[t]() for t in names}
    rows = []
    for kind in ("R1", "R2", "R3", "R4", "R4-null"):
        for faulty in (False, True):
            for s in range(seeds):
                f = WORK / "2b.csv"; mutate(kind, faulty, random.Random(1000 * s + 7)).to_csv(f, index=False)
                for t, fn in fns.items():
                    try:
                        with quiet(): v = fn(str(f))[kind[:2]]
                    except Exception as e:
                        v = "error:" + type(e).__name__
                    rows.append(dict(fault=kind, faulty=faulty, seed=s, tool=t, verdict=v, correct=v is (not faulty)))
    r = pd.DataFrame(rows); r.to_csv(RES / "exp2b_faults.csv", index=False)
    print(r.pivot_table(index="tool", columns=["fault", "faulty"], values="correct", aggfunc="sum").to_string())


def exp2c(trials=200):
    """merge(chunk_state(phần)) == chunk_state(toàn bộ) với cách chia và thứ tự ngẫu nhiên, và pandas == DuckDB."""
    rng = np.random.default_rng(0); df = pd.read_csv(source_csv()); ok = 0; sql_ok = 0
    g = sdm_with(lambda g: [quality(g, "a", AB.Age, ODRL.gteq, 99), quality(g, "b", AB.Subject, ODRL.eq, 100), AB.p1, AB.p3,
                            denial(g, "c", [(AB.Age, ODRL.gteq, 60), (AB.Survival, ODRL.lt, 100)])])
    pcs = d.FastPlanner(g, RULES).plan([AB[DP]])
    for t in range(trials):
        x = df.copy(); x.loc[rng.random(len(x)) < rng.random() * .3, AGE] = np.nan
        plan = d.FusedPlan([d.to_spec(u, y) for u, y in pcs], ["paper", "odrl"][t % 2])
        cuts = np.sort(rng.integers(0, len(x) + 1, rng.integers(1, 12)))
        parts = np.split(np.arange(len(x)), cuts); rng.shuffle(parts := list(parts))
        whole = plan.chunk_state(x)
        norm = lambda st: {k: (v > 0 if k.startswith("str|") else v) for k, v in st.items() if v}
        ok += norm(plan.merge(plan.chunk_state(x.iloc[p]) for p in parts)) == norm(whole)
        if t < 20:
            f = WORK / "2c.csv"; x.to_csv(f, index=False); sql_ok += norm(plan.run_duckdb(f)) == norm(whole)
    pd.DataFrame([dict(check="chia ngẫu nhiên rồi hợp = quét toàn bộ", passed=ok, total=trials),
                  dict(check="DuckDB = pandas", passed=sql_ok, total=20)]).to_csv(RES / "exp2c_monoid.csv", index=False)
    print("2C", ok, "/", trials, "| duckdb", sql_ok, "/ 20")


def exp2d(m=8):
    """m DCPolicy cùng lúc, mỗi chính sách một ngưỡng Age riêng: PC có kiểm tra đúng ngưỡng của chính sách mình không?"""
    want = {f"d{i}": {20.0 + i, 0.0} for i in range(m)}
    g = sdm_with(lambda g: [denial(g, p, [(AB.Age, Literal("odrl:gteq"), max(w)), (AB.Survival, Literal("odrl:gteq"), 0)])
                            for p, w in want.items()])
    vals = lambda x: {float(o) for s in x.subjects(TB.hasAbstract, ODRL.LConstraint) for o in x.objects(s, TB.hasInput)
                      if isinstance(o, Literal) and not str(o).startswith("odrl:")}
    P = DCParser(DP, g); P._read_contracts(); rows = []
    for p in want:
        with quiet(): pc = P._parse_policy(AB[p])
        rows.append(dict(planner="gốc", policy=p, wanted=sorted(want[p]), got=sorted(vals(pc)), correct=vals(pc) == want[p]))
    for u, x in d.FastPlanner(g, RULES).plan([AB[DP]]):
        p = str(x.value(u, TB.accordingTo)).split("#")[1]
        rows.append(dict(planner="DSV+", policy=p, wanted=sorted(want[p]), got=sorted(vals(x)), correct=vals(x) == want[p]))
    r = pd.DataFrame(rows); r.to_csv(RES / "exp2d_multi_denial.csv", index=False)
    print(r.to_string())


if __name__ == "__main__":
    json.dump(env_info(), open(RES / "machine_exp2.json", "w"), indent=1)
    {"a": exp2a, "b": exp2b, "c": exp2c, "d": exp2d}[sys.argv[1]]()
