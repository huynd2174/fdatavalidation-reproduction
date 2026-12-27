"""P3 (Schema Validation) of the published repo: which mandated types can the generated UDF check?
The paper: 'the rightOperand can be the mandated type. The PC includes an operation that returns a boolean value'."""
import contextlib, io, json, os
import pandas as pd
import common
ROOT = common.private_copy("p3")
with contextlib.redirect_stdout(io.StringIO()): common.apply_patches(ROOT)
from rdflib import Graph
from Connector.ValidationFramework.planner.planner import DCParser
from Connector.ValidationFramework.translator import executor as ex
SDM = os.path.join(ROOT, "FederatedComputationalGovernance/SemanticDataModel/sdm.ttl")
text = open(SDM).read()
def run(df, typ):
    sdm = Graph().parse(data=text, format="turtle")
    dc = next(s for s in sdm.subjects() if str(s).endswith("healthmesh/abox#p3") or str(s).endswith("/ab:p3")) if False else None
    from rdflib import Literal, Namespace, URIRef
    odrl = Namespace("http://www.w3.org/ns/odrl/2/")
    for s, p, o in list(sdm.triples((None, odrl.rightOperand, None))):
        if str(o) == "xsd:string": sdm.set((s, p, Literal(typ)))
    p = DCParser(common.DP1, sdm); p._read_contracts(); pc = p._parse_policy(ex.abox["p3"]); f = os.path.join(ROOT, "t.csv"); df.to_csv(f, index=False)
    try:
        with contextlib.redirect_stdout(io.StringIO()): r = ex.PCTranslator(pc.get_URI().split("#")[1], sdm + pc).translate()(f)
        return str(r)
    except Exception as e: return f"{type(e).__name__}: {e}"[:90]
text_id = pd.DataFrame({"ID": ["UPENN-1", "UPENN-2"]}); int_id = pd.DataFrame({"ID": [1, 2]}); mixed = pd.DataFrame({"ID": ["UPENN-1", 2, None]})
rows = [dict(column=n, mandated=t, udf=run(d, t)) for n, d in (("text", text_id), ("integers", int_id), ("text, a number and a gap", mixed)) for t in ("xsd:string", "xsd:integer", "xsd:date")]
t = pd.DataFrame(rows); common.save("p3_types.csv", t); print(t.to_string())
