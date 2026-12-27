"""After the authors' own Fig. 14b benchmark (commit fe91780) has run, what does the Fig. 13a query answer for DP1 and P2?
The benchmark enlarges the CSV by duplicating it, and the generated UDF writes every verdict into the semantic data model.
usage: python e25_fig13a_false.py <sdm.ttl before> <sdm.ttl after> <out.csv>"""
import sys, pandas as pd
from rdflib import Graph
Q = """PREFIX tb: <http://www.semanticweb.org/acraf/ontologies/2024/healthmesh/tbox#>
SELECT ?dp ?p ?pc ?result WHERE { ?pc a tb:PolicyChecker . ?pc tb:validates ?dp . ?pc tb:accordingTo ?p . ?pc tb:nextStep+ ?rep . ?rep a tb:Report . ?rep tb:result ?result . }"""
short = lambda u: str(u).split("#")[-1]
seen = {}
for when, f in (("before", sys.argv[1]), ("after", sys.argv[2])):
    for r in Graph().parse(f).query(Q):
        if short(r.dp).startswith("UPENN") and short(r.p) == "p2": seen.setdefault(short(r.pc), {}).setdefault(when, set()).add(str(r.result))
t = pd.DataFrame([dict(policy_checker=k, before=" + ".join(sorted(v.get("before", []))), after=" + ".join(sorted(v.get("after", [])))) for k, v in seen.items()], columns=["policy_checker", "before", "after"]).sort_values("policy_checker")
t.to_csv(sys.argv[3], index=False); print(t.to_string(index=False))
