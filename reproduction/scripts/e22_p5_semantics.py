"""P5 (Data Consistency) of the published repo: what does the generated UDF answer, and what should it answer?
p5.json is an ODRL prohibition with two constraints: Age gteq 25 and Age gteq 10. Read as a denial constraint (the paper's Table 2 and Sect. 4.2.2): no row may satisfy both.
Also shown: the opposite reading, in which every row must satisfy both constraints. The code runs with only the duplicate-id fix (PATCHES in common.py), without which P5 crashes at random."""
import contextlib, io, os, sys
import pandas as pd
import common
ROOT = common.private_copy("p5")
with contextlib.redirect_stdout(io.StringIO()): common.apply_patches(ROOT)
from rdflib import Graph
from Connector.ValidationFramework.planner.planner import DCParser
from Connector.ValidationFramework.translator import executor as ex
sdm = Graph().parse(os.path.join(ROOT, "FederatedComputationalGovernance/SemanticDataModel/sdm.ttl"))
src = pd.read_csv(os.path.join(ROOT, common.CSV)); age = "Age_at_scan_years"
def run(df):
    p = DCParser(common.DP1, sdm); p._read_contracts(); pc = p._parse_policy(ex.abox["p5"]); f = os.path.join(ROOT, "t.csv"); df.to_csv(f, index=False)
    try:
        with contextlib.redirect_stdout(io.StringIO()): r = ex.PCTranslator(pc.get_URI().split("#")[1], sdm + pc).translate()(f)
        return str(r) if not isinstance(r, pd.DataFrame) else "a DataFrame"
    except Exception as e: return f"{type(e).__name__}: {e}"[:80]
def table(*a): return pd.DataFrame({age: a, "ID": [str(i) for i in range(len(a))]})
cases = [("DP1 as published (671 rows)", src), ("30, 40", table(30., 40.)), ("30, 12", table(30., 12.)), ("12, 15", table(12., 15.)), ("5, 8", table(5., 8.)), ("30, 5", table(30., 5.)), ("30, 12, 5", table(30., 12., 5.))]
rows = []
for name, d in cases:
    a = d[age]; both = (a >= 25) & (a >= 10)
    rows.append(dict(ages=name, rows_with_both=int(both.sum()), rows=len(d), udf=run(d), should_be_as_prohibition=not both.any(), should_be_if_every_row_must_satisfy_both=bool(both.all())))
t = pd.DataFrame(rows); common.save("p5_semantics.csv", t); print(t.to_string()); print("Age min / max in DP1:", src[age].min(), src[age].max())
