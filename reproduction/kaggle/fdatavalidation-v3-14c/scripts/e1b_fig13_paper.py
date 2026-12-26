"""Fig. 13 exactly as printed: the paper's own policy variants for P2 and its literal query text.
The paper prints two different versions of P2 (Fig. 5d: gt 99.0, Fig. 13: gte 99.9) and the repository a third (gteq 99);
Fig. 13a reports `false`. This checks which combination of policy and published CSV gives that answer."""
import os, io, contextlib
import common
ROOT = common.private_copy("fig13_paper"); common.apply_patches(ROOT)
import pandas as pd
from rdflib import Graph, Literal, URIRef, XSD
from Connector.ValidationFramework.planner.planner import DCParser
from Connector.ValidationFramework.translator import executor as ex
SDM = os.path.join(ROOT, "FederatedComputationalGovernance/SemanticDataModel/sdm.ttl")
DATA = os.path.dirname(os.path.join(ROOT, common.CSV))
O = "http://www.w3.org/ns/odrl/2/"; C1 = URIRef(O + "c1")
rows = []
for variant, op, thr in (("repository: gteq 99", "odrl:gteq", 99), ("Fig. 13: gte 99.9", "odrl:gteq", 99.9), ("Fig. 5d: gt 99.0", "odrl:gt", 99.0)):
    for csv in ("UPENN-GBM_clinical_info_v2.1.csv", "UPENN-GBM_clinical_info_v2.1_old.csv"):
        g = Graph().parse(SDM)
        g.set((C1, URIRef(O + "operator"), Literal(op))); g.set((C1, URIRef(O + "rightOperand"), Literal(thr, datatype=XSD.decimal)))
        parser = DCParser(common.DP1, g); parser._read_contracts()
        pc = parser._parse_policy(ex.abox["p2"]); full = g + pc
        with contextlib.redirect_stdout(io.StringIO()):
            tr = ex.PCTranslator(pc.get_URI().split("#")[1], full)
            udf = tr.translate()
            try:
                res = str(udf(os.path.join(DATA, csv)))
            except Exception as e:
                res = f"{type(e).__name__}: {e}"
        age = pd.read_csv(os.path.join(DATA, csv)).get("Age_at_scan_years")
        rows.append(dict(p2_variant=variant, csv=csv, age_non_null_pct=None if age is None else round(age.count() / len(age) * 100, 3), report=res, paper_fig13a="false"))
        if variant.startswith("repo") and "old" not in csv:
            after = tr.g
common.save("tp4_fig13_policy_variants.csv", pd.DataFrame(rows)); print(pd.DataFrame(rows).to_string())

P = "PREFIX tb: <http://www.semanticweb.org/acraf/ontologies/2024/healthmesh/tbox#> PREFIX ab: <http://www.semanticweb.org/acraf/ontologies/2024/healthmesh/abox#>\n"
HEAD = "SELECT ?dp ?p ?pc ?op ?code WHERE { ?pc a tb:PolicyChecker . ?pc tb:validates ?dp . ?pc tb:accordingTo ?p . FILTER(?p = ab:p2) ?pc tb:nextStep+ ?op . %s ?imp tb:hasCode ?codeclass . ?codeclass tb:code ?code . }"
q = {"as printed in Fig. 13b (?imp tb:forOP ?op)": "?imp tb:forOP ?op .", "repository demo (?op tb:hasTranslation ?imp)": "?op tb:hasTranslation ?imp ."}
out = []
for name, link in q.items():
    r = {(str(x.pc).split('#')[1], str(x.code)) for x in after.query(P + HEAD % link)}
    out.append(dict(query=name, rows=len(r), codes=" | ".join(sorted({c for _, c in r}))))
common.save("tp5_fig13b_query_text.csv", pd.DataFrame(out)); print(pd.DataFrame(out).to_string())
