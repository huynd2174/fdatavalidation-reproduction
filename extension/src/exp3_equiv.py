"""TN3 kèm theo: FastPlanner sinh đúng tập PC như planner gốc (so dạng chuẩn, bỏ UUID)."""
from collections import Counter
import dsvplus as d
from common import *
from dsvplus import AB, ODRL, TB
from exp2_correctness import DCParser, denial, quality, sdm_with, RULES, BASE
from rdflib import Graph, Literal
import itertools, pandas as pd
rows = []
def orig(g, dp):
    P = DCParser(dp, g); pols, _ = P._read_contracts(); r = Counter()
    for p in pols:
        with quiet(): pc = P._parse_policy(p)
        r[d.canonical(pc.URI, pc)] += 1
    return r
many = sdm_with(lambda g: [quality(g, f"q{i}", a, ODRL[o], 90 + i) for i, (a, o) in enumerate(itertools.product((AB.Age, AB.Subject, AB.Survival), d.CMP))]
                + [AB.p1, AB.p1v2, AB.p2, AB.p3, AB.p5])
for name, g, dps in [("SDM gốc: DP1, DP2, DP3", BASE, [DP, "0002DCM", "modelpkl"]), ("23 chính sách trên DP1 (một DCPolicy)", many, [DP])]:
    a = sum((orig(g, x) for x in dps), Counter())
    for fl in itertools.product((True, False), repeat=4):
        h = Graph()
        for t in g: h.add(t)
        f = dict(zip(("inplace", "dispatch", "prepared", "memo"), fl))
        b = Counter(d.canonical(u, x) for u, x in d.FastPlanner(h, RULES, **f).plan([AB[x] for x in dps]))
        rows.append(dict(case=name, **f, checkers=sum(a.values()), equal=a == b))
r = pd.DataFrame(rows); r.to_csv(RES / "exp3_equivalence.csv", index=False)
print(r.groupby("case")[["checkers", "equal"]].agg(["min", "count"]))
