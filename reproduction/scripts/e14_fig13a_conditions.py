"""Fig. 13a - under which conditions does the published framework report `false` for P2?
Unmodified code at HEAD. Only the policy instance changes (attribute, operator, threshold), and the CSV is one of the three versions in the git history.
The answer is read back with the query printed in Fig. 13a, from the graph the framework itself writes after running the UDF."""
import os, io, contextlib, subprocess
import common
ROOT = common.private_copy("fig13a_conditions")
import pandas as pd
from rdflib import Graph, Literal, URIRef, XSD, Namespace, OWL
Graph.serialize = lambda self, *a, **k: self      # the authors' code rewrites sdm.ttl on every call; keep every case independent
from Connector.ValidationFramework.planner.planner import DCParser
from Connector.ValidationFramework.translator import executor as ex
O = Namespace("http://www.w3.org/ns/odrl/2/"); T, A = ex.tbox, ex.abox
SDM = Graph().parse(os.path.join(ROOT, "FederatedComputationalGovernance/SemanticDataModel/sdm.ttl"))
DATA = os.path.dirname(os.path.join(ROOT, common.CSV))
Q = """PREFIX tb: <http://www.semanticweb.org/acraf/ontologies/2024/healthmesh/tbox#>
SELECT ?dp ?p ?pc ?result WHERE { ?pc a tb:PolicyChecker . ?pc tb:validates ?dp . ?pc tb:accordingTo ?p . ?pc tb:nextStep+ ?rep . ?rep a tb:Report . ?rep tb:result ?result . }"""
COLUMN = {}
for f in set(SDM.objects(None, T.hasFeature)): COLUMN[str(f).split("#")[-1]] = f
duty = next(SDM.objects(A.p2, O.duty)); con = next(SDM.objects(duty, O.constraint)); target0 = next(SDM.objects(duty, O.target))
print("published P2 target:", target0, "| features:", sorted(COLUMN)[:40])
def run(attr, op, thr, csv):
    g = Graph()
    for t in SDM: g.add(t)
    column = None
    if attr:                                       # rename the column behind ab:Age's mapping, so that planner and executor stay untouched
        for s, p, o in list(g):
            if p == OWL.sameAs and s == A.Age or o == A.Age and p == OWL.sameAs: raise SystemExit("unexpected mapping form")
            if str(o).split("#")[-1] == "Age_at_scan_years": g.remove((s, p, o)); g.add((s, p, type(o)(str(o).replace("Age_at_scan_years", attr))))
    g.set((con, O.operator, Literal("odrl:" + op))); g.set((con, O.rightOperand, Literal(thr, datatype=XSD.decimal)))
    q = DCParser(common.DP1, g); q._read_contracts()
    err = ""; value = None
    with contextlib.redirect_stdout(io.StringIO()):
        pc = q._parse_policy(A.p2); used = [str(x).split("#")[-1] for x in pc.objects(None, T.hasInput)]
        tr = ex.PCTranslator(pc.get_URI().split("#")[1], g + pc); udf = tr.translate()
        try: value = udf(os.path.join(DATA, csv))
        except Exception as e: err = f"{type(e).__name__}: {e}"[:80]
    fig = [str(r.result) for r in tr.g.query(Q) if r.pc == pc.get_URI()]
    return dict(attribute=attr or "Age_at_scan_years", in_plan=(attr or "Age_at_scan_years") in used, operator=op, threshold=thr, csv=csv, non_null_pct=round(pd.read_csv(os.path.join(DATA, csv))[attr or "Age_at_scan_years"].notna().mean() * 100, 2),
                udf_returns=str(value), fig13a_query="|".join(fig) or "(no row)", error=err)
rows = []
NEW, OLD, FIRST = "UPENN-GBM_clinical_info_v2.1.csv", "UPENN-GBM_clinical_info_v2.1_old.csv", "first committed version (blob 9875aaa)"
with open(os.path.join(DATA, FIRST), "wb") as f: f.write(subprocess.run(["git", "-C", common.base_repo(), "cat-file", "blob", "9875aaa"], check=True, capture_output=True).stdout)
for op, thr in (("gteq", 99), ("gteq", 99.9), ("gt", 99.0), ("gte", 99.9)):
    rows += [run(None, op, thr, c) for c in (NEW, OLD, FIRST)]
for attr in pd.read_csv(os.path.join(DATA, NEW)).columns:
    if attr != "Age_at_scan_years": rows += [run(attr, "gteq", thr, c) for thr in (99, 99.9) for c in (NEW, OLD, FIRST)]
d = pd.DataFrame(rows); common.save("fig13a_conditions.csv", d); print(d.drop(columns="error").to_string()); print(d.error.unique())
