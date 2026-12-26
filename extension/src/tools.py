"""Cùng 4 luật trên từng công cụ. Mỗi hàm nhận đường dẫn CSV, trả {luật: đạt?}.
R1 ẩn danh  : ID rỗng ở mọi dòng            (p1)
R2 đầy đủ   : >= 99% Age khác rỗng          (p2)
R3 lược đồ  : ID là chuỗi                   (p3)
R4 nhất quán: mọi dòng có Age >= 10         (p5 theo nghĩa của mã gốc; dòng rỗng là vi phạm)
"""
import sys
from common import *

AGE, IDC = "Age_at_scan_years", "ID"
POL = {"p1": "R1", "p2": "R2", "p3": "R3", "p5": "R4"}


def prep_original(patched=True):
    DCParser, PCTranslator, sdm = load_original(patched)
    from rdflib import Namespace
    P = DCParser(DP, sdm)
    P._read_contracts()
    udfs = {}
    with quiet():
        for p, r in POL.items():
            pc = P._parse_policy(Namespace(P.g.namespace_manager.store.namespace("ab") or "")[p])
            udfs[r] = PCTranslator(str(pc.URI).split("#")[1], sdm + pc).translate()
    def run(csv):
        out = {}
        for r, f in udfs.items():   # đúng như bài báo: mỗi UDF tự đọc lại CSV và ghi lại SDM
            v = f(str(csv))
            out[r] = bool(v) if not hasattr(v, "columns") else False
        return out
    return run


def prep_dsv(backend):
    import dsvplus as d
    from rdflib import Graph
    r = repo(True)
    _, _, sdm = load_original(True)
    dc = sdm.value(d.AB[DP], d.TB.hasDC)
    sdm.remove((dc, d.TB.hasPolicy, d.AB["p1v2"]))     # p1v2 cần huấn luyện mô hình, ngoài phạm vi 4 luật
    pcs = d.FastPlanner(sdm, r / "Connector/ValidationFramework/planner/rules").plan([d.AB[DP]])
    plan = d.FusedPlan([d.to_spec(u, g) for u, g in pcs])
    if backend == "dsv_cudf":            # khởi tạo CUDA ngoài phần đo, như import pandas/duckdb
        import cudf
        cudf.Series([1.0]).sum()
    run = {"dsv_pandas": plan.run_pandas, "dsv_duckdb": plan.run_duckdb, "dsv_cudf": plan.run_cudf,
           "dsv_duckdb1": lambda c: plan.run_duckdb(c, threads=1)}[backend]
    return lambda csv: {POL[k]: v for k, v in plan.verdicts(run(csv)).items()}


def prep_pandas():
    import pandas as pd
    def run(csv):
        df = pd.read_csv(csv)
        return {"R1": bool(df[IDC].isna().all()), "R2": bool(df[AGE].notna().mean() * 100 >= 99),
                "R3": bool(pd.api.types.is_string_dtype(df[IDC])), "R4": bool((df[AGE] >= 10).all())}
    return run


def prep_pandera():
    import pandas as pd, pandera.pandas as pa
    C = lambda f, n: pa.Check(f, name=n, ignore_na=False)
    schema = pa.DataFrameSchema({
        IDC: pa.Column(nullable=True, checks=[C(lambda s: s.isna(), "R1"),
                                              C(lambda s: pd.api.types.is_string_dtype(s), "R3")]),
        AGE: pa.Column(nullable=True, checks=[C(lambda s: s.notna().mean() * 100 >= 99, "R2"),
                                              C(lambda s: s >= 10, "R4")])})
    def run(csv):
        bad = set()
        try:
            schema.validate(pd.read_csv(csv), lazy=True)
        except pa.errors.SchemaErrors as e:
            bad = set(e.failure_cases["check"].astype(str))
        return {r: r not in bad for r in ("R1", "R2", "R3", "R4")}
    return run


def prep_gx():
    import logging, pandas as pd
    import great_expectations as gx, great_expectations.expectations as E
    logging.disable(logging.WARNING)
    ctx = gx.get_context(mode="ephemeral")
    try:
        ctx.variables.progress_bars = {"globally": False, "metric_calculations": False}
    except Exception:
        pass
    b = ctx.data_sources.add_pandas("p").add_dataframe_asset("a").add_batch_definition_whole_dataframe("b")
    suite = ctx.suites.add(gx.ExpectationSuite(name="s", expectations=[
        E.ExpectColumnValuesToBeNull(column=IDC, meta={"r": "R1"}),
        E.ExpectColumnValuesToNotBeNull(column=AGE, mostly=0.99, meta={"r": "R2"}),
        E.ExpectColumnValuesToBeOfType(column=IDC, type_="str", meta={"r": "R3"}),
        E.ExpectColumnValuesToBeBetween(column=AGE, min_value=10, meta={"r": "R4"}),
        E.ExpectColumnValuesToNotBeNull(column=AGE, meta={"r": "R4"})]))
    def run(csv):
        res = b.get_batch({"dataframe": pd.read_csv(csv)}).validate(suite, result_format="BOOLEAN_ONLY")
        out = {}
        for x in res.results:
            r = x.expectation_config.meta["r"]
            out[r] = out.get(r, True) and bool(x.success)
        return out
    return run


SHAPES = """@prefix sh: <http://www.w3.org/ns/shacl#> . @prefix xsd: <http://www.w3.org/2001/XMLSchema#> .
@prefix ab: <http://www.semanticweb.org/acraf/ontologies/2024/healthmesh/abox#> .
ab:R1 a sh:NodeShape ; sh:targetClass ab:Row ; sh:property [ sh:path ab:ID ; sh:maxCount 0 ; sh:message "R1" ] .
ab:R3 a sh:NodeShape ; sh:targetClass ab:Row ; sh:property [ sh:path ab:ID ; sh:datatype xsd:string ; sh:message "R3" ] .
ab:R4 a sh:NodeShape ; sh:targetClass ab:Row ; sh:property [ sh:path ab:Age_at_scan_years ;
   sh:minCount 1 ; sh:minInclusive 10.0 ; sh:message "R4" ] .
ab:R2 a sh:NodeShape ; sh:targetNode ab:Row ; sh:sparql [ a sh:SPARQLConstraint ; sh:message "R2" ;
   sh:select \"\"\"SELECT $this WHERE { ?r a $this .
     OPTIONAL { ?r <http://www.semanticweb.org/acraf/ontologies/2024/healthmesh/abox#Age_at_scan_years> ?a } }
     GROUP BY $this HAVING (100.0 * COUNT(?a) / COUNT(?r) < 99)\"\"\" ] .
"""


def prep_shacl(mode):
    """paper: mã chuyển RDF, shape và inference='rdfs' của bài báo (shape không khớp nút nào).
    fair_rdfs / fair: đúng 4 luật R1-R4, chỉ chuyển 2 cột cần thiết, có / không có suy diễn RDFS."""
    import importlib.util, pandas as pd, pyshacl
    from rdflib import Graph, Literal, Namespace, RDF, URIRef
    exp = repo() / "Connector/ValidationFramework/experiments/framework_comparision"
    ab = Namespace("http://www.semanticweb.org/acraf/ontologies/2024/healthmesh/abox#")
    tb = Namespace("http://www.semanticweb.org/acraf/ontologies/2024/healthmesh/tbox#")
    if mode == "paper":
        cwd = os.getcwd(); os.chdir(WORK)      # shacl_benchmark.py mở file log ở thư mục hiện hành
        s = importlib.util.spec_from_file_location("sb", exp / "shacl_benchmark.py")
        sb = importlib.util.module_from_spec(s); s.loader.exec_module(sb); os.chdir(cwd)
        def run(csv):
            df = pd.read_csv(csv)
            g = sb.extract_tbox_from_dataframe(df, tb) + sb.convert_to_rdf(df, ab)
            return {"vacuous": bool(sb.validate_graph(g, str(exp / "shacl_shape.ttl"))[0])}
        return run
    shapes = Graph().parse(data=SHAPES, format="turtle")
    SH = Namespace("http://www.w3.org/ns/shacl#")
    def run(csv):
        df = pd.read_csv(csv, usecols=[IDC, AGE])
        g = Graph()
        for i, (a, b) in enumerate(zip(df[IDC].tolist(), df[AGE].tolist())):
            s = URIRef(ab + f"row{i}")
            g.add((s, RDF.type, ab.Row))
            if a == a:
                g.add((s, ab.ID, Literal(a)))
            if b == b:
                g.add((s, ab[AGE], Literal(b)))
        _, rep, _ = pyshacl.validate(g, shacl_graph=shapes, advanced=True, inference="rdfs" if mode == "fair_rdfs" else "none")
        bad = {str(m) for m in rep.objects(None, SH.resultMessage)}
        return {r: r not in bad for r in ("R1", "R2", "R3", "R4")}
    return run


TOOLS = {"original": prep_original, "dsv_pandas": lambda: prep_dsv("dsv_pandas"),
         "dsv_duckdb": lambda: prep_dsv("dsv_duckdb"), "dsv_duckdb1": lambda: prep_dsv("dsv_duckdb1"),
         "dsv_cudf": lambda: prep_dsv("dsv_cudf"),
         "pandas_manual": prep_pandas, "pandera": prep_pandera, "great_expectations": prep_gx,
         "shacl_paper": lambda: prep_shacl("paper"), "shacl_fair_rdfs": lambda: prep_shacl("fair_rdfs"),
         "shacl_fair": lambda: prep_shacl("fair")}

if __name__ == "__main__":      # python tools.py <công cụ> <csv> : một lần đo trong tiến trình riêng
    import time
    hwm = lambda: int(next(l for l in open("/proc/self/status") if l.startswith("VmHWM")).split()[1]) / 1024
    t0 = time.perf_counter()
    fn = TOOLS[sys.argv[1]]()
    t1 = time.perf_counter()
    base = hwm()            # không dùng ru_maxrss: giá trị đó thừa hưởng RSS của tiến trình cha
    v = fn(sys.argv[2])
    t2 = time.perf_counter()
    print("@@" + json.dumps(dict(prep_s=t1 - t0, run_s=t2 - t1, rss_base_MB=base,
          rss_peak_MB=hwm(), verdicts=v)))
