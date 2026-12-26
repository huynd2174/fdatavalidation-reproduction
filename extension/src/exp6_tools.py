"""TN6. Thêm công cụ ngoài, cùng 4 luật R1-R4 và cùng tệp CSV với TN1; mỗi lần đo một tiến trình riêng, tuần tự.
SHACL    : Apache Jena, TopBraid, rudof (cùng shape với shacl_fair của TN1; CSV -> N-Triples bằng DuckDB, tính riêng)
hợp đồng : Data Contract CLI (ODCS, chạy trên DuckDB) ; Deequ : Spark local
dùng: exp6_tools.py run <số lần> <tệp kết quả> <công cụ:k1,k2,...> ...   |   exp6_tools.py one <công cụ> <csv>
Biến môi trường EXT_TOOLS: thư mục chứa jena/, tb/, deequ.jar và các venv dc, dq, od."""
import subprocess, sys, time
from common import *
from tools import AGE, IDC, SHAPES
T = Path(os.environ.get("EXT_TOOLS", "/tmp/w/t")); XMX = os.environ.get("EXT_XMX", "12g")
RULES = ("R1", "R2", "R3", "R4")
AB_ = "http://www.semanticweb.org/acraf/ontologies/2024/healthmesh/abox#"
hwm = lambda: int(next(l for l in open("/proc/self/status") if l.startswith("VmHWM")).split()[1]) / 1024


def to_nt(csv, out):
    duckdb.sql(f"""COPY (SELECT unnest([ '<{AB_}row' || i || '> <http://www.w3.org/1999/02/22-rdf-syntax-ns#type> <{AB_}Row> .',
        '<{AB_}row' || i || '> <{AB_}{IDC}> "' || "{IDC}" || '" .',
        '<{AB_}row' || i || '> <{AB_}{AGE}> "' || "{AGE}" || '"^^<http://www.w3.org/2001/XMLSchema#double> .']) AS t
      FROM (SELECT row_number() OVER () AS i, "{IDC}", "{AGE}" FROM read_csv('{csv}', header=true, all_varchar=true)))
      TO '{out}' (HEADER false, QUOTE '', ESCAPE '', DELIMITER '\x01')""")
    # dòng rỗng sinh ra từ giá trị thiếu là hợp lệ trong N-Triples


def shacl(kind, csv):
    nt, sh = WORK / f"x_{os.getpid()}.nt", WORK / f"x_{os.getpid()}.ttl"; sh.write_text(SHAPES)
    import duckdb; globals()["duckdb"] = duckdb
    t = time.perf_counter(); to_nt(csv, nt); conv = time.perf_counter() - t
    try:
        if kind == "rudof":
            import pyrudof as r
            t = time.perf_counter(); R = r.Rudof(r.RudofConfig()); R.read_shacl(SHAPES); R.read_data(str(nt), r.RDFFormat.NTriples)
            load = time.perf_counter() - t; t = time.perf_counter(); rep = R.validate_shacl()
            res = rep.violations() if callable(rep.violations) else rep.violations
            bad = {k for x in res for k in RULES if k in str(getattr(x, "message", None) or getattr(x, "messages", None) or getattr(x, "details", None) or x)}
            d = dict(load_s=load, validate_s=time.perf_counter() - t, results=len(res), bad=",".join(sorted(bad)), peak_MB=hwm())
        else:
            cp = {"jena": T / "jena/apache-jena-6.4.0/lib/*", "topbraid": T / "tb/shacl-1.5.0/lib/*"}[kind]
            cls = {"jena": "JenaBench", "topbraid": "TopBraidBench"}[kind]; out = WORK / "java_classes"
            if not (out / f"{cls}.class").exists():
                subprocess.run(["javac", "-nowarn", "-cp", str(cp), "-d", str(out), str(HERE / f"java/{cls}.java")], check=True, capture_output=True)
            p = subprocess.Popen(["java", f"-Xmx{XMX}", "-cp", f"{cp}:{out}", cls, str(nt), str(sh)], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            peak = 0
            while p.poll() is None:                       # RSS đỉnh của tiến trình Java
                try: peak = max(peak, int(next(l for l in open(f"/proc/{p.pid}/status") if l.startswith("VmHWM")).split()[1]) / 1024)
                except (StopIteration, OSError): pass
                time.sleep(.02)
            o, e = p.stdout.read(), p.stderr.read()
            if "@@" not in o: raise RuntimeError((e or o)[-300:])
            d = dict(json.loads(o[o.index("@@") + 2:].splitlines()[0]), peak_MB=peak)
    finally:
        nt.unlink(missing_ok=True); sh.unlink(missing_ok=True)
    bad = set(d.pop("bad").split(","))
    return dict(prep_s=0, convert_s=conv, run_s=conv + d["load_s"] + d["validate_s"], verdicts={r: r not in bad for r in RULES}, **d)


def contract(csv):
    import logging; logging.disable(logging.WARNING)
    from datacontract.data_contract import DataContract
    q = lambda sql, name: f"""          - {{type: sql, name: {name}, query: '{sql}', mustBe: 0}}\n"""
    y = f"""apiVersion: v3.0.2
kind: DataContract
id: dp1
version: 1.0.0
status: active
servers: [{{server: local, type: local, path: '{csv}', format: csv}}]
schema:
  - name: dp
    physicalType: table
    quality:
{q(f'SELECT count("{IDC}") FROM dp', 'R1')}{q(f'SELECT CASE WHEN 100.0*count("{AGE}")/count(*) >= 99 THEN 0 ELSE 1 END FROM dp', 'R2')}{q(f'SELECT count(*) FROM dp WHERE TRY_CAST("{IDC}" AS DOUBLE) IS NOT NULL', 'R3')}{q(f'SELECT count(*) FROM dp WHERE NOT coalesce("{AGE}" >= 10, false)', 'R4')}    properties:
      - {{name: {IDC}, logicalType: string, physicalType: varchar}}
      - {{name: {AGE}, logicalType: number, physicalType: double}}
""".replace("          - {type: sql", "      - {type: sql")
    t = time.perf_counter(); r = DataContract(data_contract_str=y, server="local").test(); dt = time.perf_counter() - t
    st = {}
    for c in r.checks:
        m = [k for i, k in enumerate(RULES) if (c.key or "").endswith(f"quality_sql_{i}")]      # thứ tự khai báo trong hợp đồng
        if m: st[m[0]] = getattr(c.result, "value", str(c.result))
    if set(st) != set(RULES): raise RuntimeError(str([(c.name, c.key, str(c.result), c.reason) for c in r.checks])[:900])
    return dict(prep_s=0, run_s=dt, peak_MB=hwm(), verdicts={k: st[k] == "passed" for k in RULES}, checks=len(r.checks))


def deequ(csv):
    os.environ.setdefault("SPARK_VERSION", "3.5"); t = time.perf_counter()
    from pyspark.sql import SparkSession
    sp = SparkSession.builder.master("local[4]").config("spark.jars", str(T / "deequ.jar")).config("spark.driver.memory", "8g").config("spark.ui.enabled", "false").getOrCreate()
    sp.sparkContext.setLogLevel("ERROR"); sp.range(10).count()
    from pydeequ.checks import Check, CheckLevel, ConstrainableDataTypes
    from pydeequ.verification import VerificationResult, VerificationSuite
    prep = time.perf_counter() - t; t = time.perf_counter()
    df = sp.read.option("header", True).schema(", ".join(f"`{c}` " + ("DOUBLE" if c == AGE else "STRING") for c in open(csv).readline().strip().split(","))).csv(str(csv))
    C = lambda n: Check(sp, CheckLevel.Error, n)
    s = VerificationSuite(sp).onData(df).addCheck(C("R1").hasCompleteness(IDC, lambda x: x == 0)).addCheck(C("R2").hasCompleteness(AGE, lambda x: x >= .99)) \
        .addCheck(C("R3").hasDataType(IDC, ConstrainableDataTypes.String, lambda x: x >= 1)).addCheck(C("R4").satisfies(f"coalesce(`{AGE}` >= 10, false)", "r4", lambda x: x == 1)).run()
    v = {r["check"]: r["check_status"] == "Success" for r in VerificationResult.checkResultsAsDataFrame(sp, s).collect()}; dt = time.perf_counter() - t
    pid = int(subprocess.run(["pgrep", "-P", str(os.getpid()), "java"], capture_output=True, text=True).stdout.split()[0])
    peak = int(next(l for l in open(f"/proc/{pid}/status") if l.startswith("VmHWM")).split()[1]) / 1024
    return dict(prep_s=prep, run_s=dt, peak_MB=peak, verdicts={k: v[k] for k in RULES})


ONE = {"shacl_jena": lambda c: shacl("jena", c), "shacl_topbraid": lambda c: shacl("topbraid", c), "shacl_rudof": lambda c: shacl("rudof", c),
       "datacontract": contract, "deequ": deequ}
PYS = {"shacl_rudof": "od", "datacontract": "dc", "deequ": "dq"}

if __name__ == "__main__":
    if sys.argv[1] == "one":
        print("@@" + json.dumps(ONE[sys.argv[2]](sys.argv[3])), flush=True); os._exit(0)
    import pandas as pd
    if sys.argv[1] == "faults":            # 5 tệp nhỏ có lỗi biết trước, so kết luận với đáp án
        df = pd.read_csv(source_csv()); rows = []
        def case(name, truth, **ch):
            d = df.copy()
            for c, (i, v) in ch.items(): d[c] = d[c].astype(object); d.loc[i, c] = v
            f = WORK / f"f6_{name}.csv"; d.to_csv(f, index=False); return name, truth, f
        T4 = lambda **k: dict(dict(R1=False, R2=True, R3=True, R4=True), **k); last = df.index[-1]
        cases = [case("goc", T4()), case("tuoi_nho", T4(R4=False), **{AGE: (last, 3.0)}), case("mot_o_rong", T4(R4=False), **{AGE: (last, None)}),
                 case("rong_2pt", T4(R2=False, R4=False), **{AGE: (df.index[-14:], None)}), case("ID_rong_het", T4(R1=True, R3=None), **{IDC: (df.index, None)})]
        for name, truth, f in cases:
            for t in sys.argv[2:] or ONE:
                p = subprocess.run([str(T / PYS[t] / "bin/python" if t in PYS else sys.executable), str(HERE / "exp6_tools.py"), "one", t, str(f)], capture_output=True, text=True)
                l = [x for x in p.stdout.splitlines() if x.startswith("@@")]; v = json.loads(l[0][2:])["verdicts"] if l else {}
                rows.append(dict(case=name, tool=t, verdicts=json.dumps(v), correct=bool(v) and all(v[k] == x for k, x in truth.items() if x is not None), error="" if l else p.stderr[-200:])); print(rows[-1], flush=True)
        pd.DataFrame(rows).to_csv(RES / "exp6_faults.csv", index=False); sys.exit()
    reps, out, rows = int(sys.argv[2]), sys.argv[3], []
    for arg in sys.argv[4:]:
        tool, ks = arg.split(":")
        for k in map(int, ks.split(",")):
            f = data(k)
            with open(f, "rb") as h:
                while h.read(1 << 24): pass
            for rep in range(reps):
                r = dict(tool=tool, rows=671 * 2 ** k, rep=rep, ok=False)
                py = T / PYS[tool] / "bin/python" if tool in PYS else sys.executable
                try:
                    p = subprocess.run([str(py), str(HERE / "exp6_tools.py"), "one", tool, str(f)], capture_output=True, text=True, timeout=600)
                    l = [x for x in p.stdout.splitlines() if x.startswith("@@")]
                    if l: r.update(json.loads(l[0][2:]), ok=True)
                    else: r["error"] = p.stderr.strip()[-300:]
                except subprocess.TimeoutExpired: r["error"] = "quá 600 s"
                rows.append(r); print({a: (round(b, 2) if isinstance(b, float) else b) for a, b in r.items()}, flush=True)
                pd.DataFrame(rows).to_csv(RES / "runs" / out, index=False)
                if not r["ok"]: break
            if not r["ok"]: break
