"""Where does the time go? One fresh process per call; wall, user and system time and page faults of each step.
usage: e10_cause_probe.py <label> <planner|udf|rdf> <out.jsonl> [n,n,...]     size = 671 * 2^n
Interpreter-bound steps (planner, rdflib, pySHACL) and the bulk-data step (pandas UDF) are separated, because one CPU factor cannot explain both."""
import sys, os, io, gc, json, time, resource, contextlib
label, mode, out = sys.argv[1:4]; ns = [int(x) for x in sys.argv[4].split(",")] if len(sys.argv) > 4 else [0]
import common
ROOT = common.private_copy(f"probe_{label}_{mode}")
import pandas as pd
SRC = os.path.join(ROOT, common.CSV); CPU = common.machine()["cpu"]
def timed(f):
    a = resource.getrusage(resource.RUSAGE_SELF); t = time.perf_counter(); r = f(); w = time.perf_counter() - t; b = resource.getrusage(resource.RUSAGE_SELF)
    return r, dict(wall=w, user=b.ru_utime - a.ru_utime, sys=b.ru_stime - a.ru_stime, minflt=b.ru_minflt - a.ru_minflt)
def emit(**k):
    with open(out, "a") as f: f.write(json.dumps(dict(env=label, cpu=CPU, mode=mode, **k)) + "\n")
if mode == "rdf":
    EXP = os.path.join(ROOT, "Connector/ValidationFramework/experiments/framework_comparision"); os.chdir(EXP); sys.path.insert(0, EXP)
    import shacl_benchmark as sb
    TB, AB = (sb.Namespace(f"http://www.semanticweb.org/acraf/ontologies/2024/healthmesh/{b}#") for b in ("tbox", "abox")); df0 = pd.read_csv(SRC)
    for n in ns:
        df = pd.concat([df0] * 2**n, ignore_index=True); gc.collect()
        g, a = timed(lambda: sb.extract_tbox_from_dataframe(df, TB) + sb.convert_to_rdf(df, AB)); emit(step="csv_to_rdf", size=len(df), **a)
        _, a = timed(lambda: sb.validate_graph(g, "shacl_shape.ttl")); emit(step="shacl", size=len(df), **a); del g
else:
    from rdflib import Graph
    from Connector.ValidationFramework.planner.planner import DCParser
    from Connector.ValidationFramework.translator import executor as ex
    sdm = Graph().parse(os.path.join(ROOT, "FederatedComputationalGovernance/SemanticDataModel/sdm.ttl"))
    def plan():
        p = DCParser(common.DP1, sdm); p._read_contracts(); return p._parse_policy(ex.abox["p2"])
    plan()                                        # first call also imports and compiles; not counted
    if mode == "planner":
        for r in range(10): _, a = timed(plan); emit(step="planner_p2", size=0, **a)
    else:
        pc = plan()
        with contextlib.redirect_stdout(io.StringIO()): udf = ex.PCTranslator(pc.get_URI().split("#")[1], sdm + pc).translate()
        text = pd.read_csv(SRC).to_csv(index=False, na_rep="NA").encode(); i = text.index(b"\n") + 1; head, body = text[:i], text[i:]; tmp = os.path.join(ROOT, "temp.csv")
        for n in ns:
            with open(tmp, "wb") as f:
                f.write(head)
                for _ in range(2**n): f.write(body)
            gc.collect()
            with contextlib.redirect_stdout(io.StringIO()):
                for r in range(3): _, a = timed(lambda: udf(tmp)); emit(step="udf_p2", size=671 * 2**n, **a)
            os.remove(tmp)
