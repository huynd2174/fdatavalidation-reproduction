"""Sect. 4.2.1 (simplicity / clarity) and 4.2.2 (fitness for use).
Rebuilds the semantic data model from nothing with the authors' own notebooks (the demo.ipynb pipeline),
plans + translates + executes every (data product, policy) pair, then runs the two SPARQL queries of Fig. 13.
usage: e1_workflow.py original|patched [tag]
"patched" makes three small repairs to the published code (see PATCHES) without which some policies fail, or fail at random."""
import os, sys, json, io, contextlib, traceback, warnings
warnings.filterwarnings("ignore")
import common

MODE = sys.argv[1]
TAG = sys.argv[2] if len(sys.argv) > 2 else "0"
ROOT = common.private_copy(f"workflow_{MODE}_{TAG}")
if MODE == "patched":
    common.apply_patches(ROOT)
SDM = os.path.join(ROOT, "FederatedComputationalGovernance/SemanticDataModel/sdm.ttl")


def run_nb(rel, stop_before=None, **params):
    """Execute the code cells of an authors' notebook with injected parameters (what papermill does in demo.ipynb);
    '!pip' lines are skipped, nothing else is changed."""
    nb = json.load(open(os.path.join(ROOT, rel), encoding="utf-8"))
    ns = {"__name__": "__main__", **params}
    with contextlib.redirect_stdout(io.StringIO()):
        for c in nb["cells"]:
            if c["cell_type"] != "code":
                continue
            src = "\n".join(l for l in "".join(c["source"]).split("\n") if not l.lstrip().startswith("!"))
            exec(compile(src, rel, "exec"), ns)
    return ns


print("1. federation metadata")
run_nb("FederatedComputationalGovernance/federated_layer_populator.ipynb",
       folder=os.path.join(ROOT, "FederatedComputationalGovernance/"))
print("2. register data products")
for f in [common.CSV, "DataProductLayer/DataProduct2/Data/0002.DCM",
          "DataProductLayer/DataProduct3/Data/Explotation/model.pkl",
          "DataProductLayer/DataProduct3/Data/Explotation/test.csv"]:
    run_nb("DataPlatformLayer/Registration/profiler.ipynb",
           folder=os.path.join(ROOT, "DataPlatformLayer/Registration"), file_path=os.path.join(ROOT, f))
print("3. data contracts")
for i in (1, 2, 3):
    run_nb("DataPlatformLayer/Integration/federator.ipynb",
           folder=os.path.join(ROOT, "DataPlatformLayer/Integration"),
           dp_meta_path=os.path.join(ROOT, f"DataPlatformLayer/Integration/dp{i}.json"))

from rdflib import Graph
PFX = """PREFIX odrl: <http://www.w3.org/ns/odrl/2/>
PREFIX tb: <http://www.semanticweb.org/acraf/ontologies/2024/healthmesh/tbox#>
PREFIX ab: <http://www.semanticweb.org/acraf/ontologies/2024/healthmesh/abox#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
"""
short = lambda u: str(u).split("#")[-1]

g = Graph().parse(SDM)
dps = sorted({short(r.dataset) for r in g.query(PFX + """
SELECT ?dataset WHERE { ?dataset tb:hasDC ?dcc . ?dcc tb:hasPolicy ?p . ?p odrl:prohibition|odrl:duty ?d .
  ?d odrl:target ?t . ab:Patient_Data tb:hasFeature ?t . }""")})
print("4. planner on", dps)
from Connector.ValidationFramework.planner.planner import DCParser
for dp in dps:
    DCParser(dp, Graph().parse(SDM)).parse_contracts()

print("5. executor")
import Connector.ValidationFramework.translator.executor as ex
g = Graph().parse(SDM)
pcs = sorted([(short(r.dp), short(r.p), short(r.pc)) for r in g.query(PFX + """
SELECT ?pc ?dp ?p WHERE { ?pc a tb:PolicyChecker ; tb:validates ?dp ; tb:accordingTo ?p }""")])

import pandas as pd
rows = []
for dp, p, pc in pcs:
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            sdm = Graph().parse(SDM)
            udf = ex.PCTranslator(pc, sdm).translate()
            res = udf(sdm.value(sdm.value(ex.abox[pc], ex.tbox.nextStep), ex.tbox.hasInput))
        row = dict(code=MODE, run=TAG, dp=dp, policy=p, ok=True, result=str(res), error="")
    except Exception as e:
        row = dict(code=MODE, run=TAG, dp=dp, policy=p, ok=False, result="", error=f"{type(e).__name__}: {e}"[:200])
    rows.append(row)
    print("  ", MODE, dp, p, row["result"], row["error"], flush=True)
common.save(f"runs/tp3_{MODE}_{TAG}.csv", pd.DataFrame(rows))
if TAG != "0":
    sys.exit()

print("6. Fig. 13 queries")
g = Graph().parse(SDM)
q_a = PFX + """
SELECT ?dp ?p ?pc ?result WHERE { ?pc a tb:PolicyChecker . ?pc tb:validates ?dp . ?pc tb:accordingTo ?p .
  ?pc tb:nextStep+ ?rep . ?rep a tb:Report . ?rep tb:result ?result . }"""
q_b = PFX + """
SELECT ?dp ?p ?pc ?op ?code WHERE { ?pc a tb:PolicyChecker . ?pc tb:validates ?dp . ?pc tb:accordingTo ?p .
  FILTER (?p = ab:p2) ?pc tb:nextStep+ ?op . ?op tb:hasTranslation ?imp . ?imp tb:hasCode ?cc . ?cc tb:code ?code . }"""
a = pd.DataFrame([dict(dp=short(r.dp), policy=short(r.p), report=str(r.result)) for r in g.query(q_a)]).sort_values(["dp", "policy"])
b = pd.DataFrame([dict(dp=short(r.dp), policy=short(r.p), op=short(r.op), code=str(r.code)) for r in g.query(q_b)])
expected = {("0002DCM", "p1"): "false", (common.DP1, "p1"): "false", (common.DP1, "p2"): "true", ("modelpkl", "p4"): "false",
            (common.DP1, "p5"): "true", (common.DP1, "p1v2"): "true", (common.DP1, "p3"): "true"}
a["authors_demo_output"] = [expected.get((r.dp, r.policy)) for r in a.itertuples()]
a["match"] = a.report.str.lower() == a.authors_demo_output
common.save(f"tp4_reports_fig13a_{MODE}.csv", a); common.save(f"tp5_clarity_fig13b_{MODE}.csv", b)
print(a.to_string()); print(b.to_string())
common.save("machine_e1.json", common.machine())
