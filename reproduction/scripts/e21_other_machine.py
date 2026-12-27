"""The timed parts of Figs. 14a, 14b and 14c on any machine (Linux, Windows, macOS), all in one session, one process at a time.
For every size the order is UDF x3, RDFValidator x1, UDF x3, so that both sides of the speed-up see the same machine state. Every run is written out.
Functions timed: the authors' own (planner, generated UDF, convert_to_rdf, validate_graph), at commit 9b88655.
usage: python e21_other_machine.py <out.jsonl> [largest n, default 9 = 343,552 rows] [sessions, default 1]"""
import contextlib, gc, io, json, os, platform, subprocess, sys, time
import common

def cpu_name():
    try:
        if sys.platform == "win32":
            import winreg
            return winreg.QueryValueEx(winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"HARDWARE\DESCRIPTION\System\CentralProcessor\0"), "ProcessorNameString")[0].strip()
        if sys.platform == "darwin": return subprocess.check_output(["sysctl", "-n", "machdep.cpu.brand_string"], text=True).strip()
        return next(l.split(":")[1].strip() for l in open("/proc/cpuinfo") if l.startswith("model name"))
    except Exception: return platform.processor()

def emit(**k):
    with open(OUT, "a", encoding="utf-8") as f: f.write(json.dumps(k) + "\n")
def timed(f):
    gc.collect(); t = time.perf_counter(); r = f(); return r, time.perf_counter() - t

if sys.argv[1] == "one":
    part, n, session, OUT = sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
    ROOT = common.private_copy("other_machine"); SRC = os.path.join(ROOT, common.CSV); size = 671 * 2**n
    import pandas as pd
    if part == "rdf":
        EXP = os.path.join(ROOT, "Connector/ValidationFramework/experiments/framework_comparision"); os.chdir(EXP); sys.path.insert(0, EXP)
        with contextlib.redirect_stdout(io.StringIO()): import shacl_benchmark as sb
        TB, AB = (sb.Namespace(f"http://www.semanticweb.org/acraf/ontologies/2024/healthmesh/{b}#") for b in ("tbox", "abox"))
        df = pd.concat([pd.read_csv(SRC)] * 2**n, ignore_index=True)
        g, a = timed(lambda: sb.extract_tbox_from_dataframe(df, TB) + sb.convert_to_rdf(df, AB)); _, b = timed(lambda: sb.validate_graph(g, "shacl_shape.ttl"))
        emit(session=session, part="rdfvalidator", size=size, s=a + b, rdf_s=a, shacl_s=b)
    else:
        from rdflib import Graph
        with contextlib.redirect_stdout(io.StringIO()):
            from Connector.ValidationFramework.planner.planner import DCParser
            from Connector.ValidationFramework.translator import executor as ex
        sdm = Graph().parse(os.path.join(ROOT, "FederatedComputationalGovernance/SemanticDataModel/sdm.ttl"), format="turtle")
        def plan(): p = DCParser(common.DP1, sdm); p._read_contracts(); return p._parse_policy(ex.abox["p2"])
        pc = plan()
        if part == "planner":
            for r in range(10): emit(session=session, part="planner", size=0, s=timed(plan)[1])
        else:
            with contextlib.redirect_stdout(io.StringIO()): udf = ex.PCTranslator(pc.get_URI().split("#")[1], sdm + pc).translate()
            tmp = os.path.join(ROOT, "temp.csv"); pd.concat([pd.read_csv(SRC)] * 2**n, ignore_index=True).to_csv(tmp, index=False)
            for r in range(3):
                with contextlib.redirect_stdout(io.StringIO()): v, s = timed(lambda: udf(tmp))
                emit(session=session, part="udf", size=size, s=s, result=str(v))
    sys.exit()

OUT = os.path.abspath(sys.argv[1]); top = int(sys.argv[2]) if len(sys.argv) > 2 else 9; sessions = int(sys.argv[3]) if len(sys.argv) > 3 else 1
import psutil
emit(part="machine", cpu=cpu_name(), cores=os.cpu_count(), ram_gb=round(psutil.virtual_memory().total / 2**30, 1), os=platform.platform(), python=sys.version, compiler=platform.python_compiler())
common.base_repo(); env = dict(os.environ, MPLBACKEND="Agg", PYTHONIOENCODING="utf-8")
def one(part, n, session):
    p = subprocess.run([sys.executable, os.path.abspath(__file__), "one", part, str(n), str(session), OUT], env=env, capture_output=True, text=True, encoding="utf-8", errors="replace")
    print(part, 671 * 2**n if part != "planner" else "", "ok" if p.returncode == 0 else "FAILED " + p.stderr[-400:], flush=True)
    if p.returncode: emit(session=session, part=part, size=671 * 2**n, error=p.stderr[-200:])
    return p.returncode == 0
for s in range(1, sessions + 1):
    one("planner", 0, s); alive = True
    for n in range(top + 1):
        one("udf", n, s); alive = alive and one("rdf", n, s); one("udf", n, s)
    one("planner", 0, s)
