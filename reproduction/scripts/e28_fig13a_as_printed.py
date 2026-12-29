"""Fig. 13a end to end: plan P2 for DP1, generate the UDF, run it, let it store its report in the semantic data model, then ask the query of the figure.
Condition A: the code of commit fe91780 (2024-11-21) on the file as published (671 rows). Condition B: the same code on the file duplicated 16 times
(10,736 rows), which is what the authors' own Fig. 14b benchmark feeds to it. Condition C: B with the code of commit 4819bfd (2024-11-24).
Checkers left over in the stored graph are removed first; nothing else is changed. The paper prints: false.
usage: python e28_fig13a_as_printed.py [repeats, default 10]"""
import collections, contextlib, io, os, subprocess, sys
import common
Q = """PREFIX tb: <http://www.semanticweb.org/acraf/ontologies/2024/healthmesh/tbox#>
SELECT ?dp ?p ?pc ?result WHERE { ?pc a tb:PolicyChecker . ?pc tb:validates ?dp . ?pc tb:accordingTo ?p . ?pc tb:nextStep+ ?rep . ?rep a tb:Report . ?rep tb:result ?result . }"""
G = "FederatedComputationalGovernance/SemanticDataModel/sdm.ttl"
if sys.argv[1:2] == ["child"]:
    root, copies = sys.argv[2], int(sys.argv[3]); sys.path.insert(0, root); import pandas as pd
    from rdflib import Graph, Namespace
    with contextlib.redirect_stdout(io.StringIO()):
        from Connector.ValidationFramework.parser.parser import DCParser
        from Connector.ValidationFramework.translator.translator import PCTranslator
        tb = Namespace("http://www.semanticweb.org/acraf/ontologies/2024/healthmesh/tbox#"); path = os.path.join(root, G); g = Graph().parse(path)
        for pc in set(g.subjects(tb.accordingTo, None)): g.remove((pc, None, None))
        g.remove((None, tb.result, None)); full = g + DCParser(common.DP1, g).parse_contracts()
        pc = next(s for s, p in full.subject_objects(tb.accordingTo) if str(p).endswith("#p2")); udf = PCTranslator(str(pc).split("#")[1], full).translate()
        f = os.path.join(root, "data.csv"); d = pd.read_csv(os.path.join(root, common.CSV)); pd.concat([d] * copies, ignore_index=True).to_csv(f, index=False, na_rep="NA"); direct = udf(f)
        stored = [str(r.result) for r in Graph().parse(path).query(Q) if str(r.pc) == str(pc)]   # the UDF saved the graph itself; only this run's checker
    print(f"{len(d) * copies}|{str(direct).lower()}|{' + '.join(sorted(stored)) or 'no report stored'}"); sys.exit()
import shutil, pandas as pd
reps = int(sys.argv[1]) if len(sys.argv) > 1 else 10
def tree(commit, name):
    import tarfile
    d = os.path.join(common.WORK, name); shutil.rmtree(d, ignore_errors=True); os.makedirs(d); tarfile.open(fileobj=io.BytesIO(subprocess.run(["git", "-C", common.base_repo(), "archive", commit], check=True, capture_output=True).stdout)).extractall(d)
    r = os.path.join(d, "Connector/ValidationFramework/parser/rules")
    if os.path.isdir(os.path.join(r, "Layer1")): shutil.copytree(os.path.join(r, "Layer1"), os.path.join(r, "initOP")); shutil.copytree(os.path.join(r, "Layer2"), os.path.join(r, "OPS"))
    return d
out = []
for cond, commit, copies in (("A", "fe91780", 1), ("B", "fe91780", 16), ("C", "4819bfd", 16)):
    base = tree(commit, "e28_base")
    for rep in range(1, reps + 1):
        d = os.path.join(common.WORK, "e28_run"); shutil.rmtree(d, ignore_errors=True); shutil.copytree(base, d); p = os.path.join(d, G); t = open(p, encoding="utf-8").read().replace(common.AUTHOR_ROOT, d.replace(os.sep, "/")); open(p, "w", encoding="utf-8").write(t)
        r = subprocess.run([sys.executable, os.path.abspath(__file__), "child", d, str(copies)], capture_output=True, text=True, env=dict(os.environ, PYTHONHASHSEED=str(rep))); last = (r.stdout.strip().split("\n") or [""])[-1].split("|")
        out.append(dict(condition=cond, commit=commit, run=rep, rows=last[0], udf_returned=last[1] if len(last) == 3 else (r.stderr.strip().split("\n") or ["?"])[-1][:120], fig13a_query=last[2] if len(last) == 3 else "failed", paper="false")); print(out[-1], flush=True)
t = pd.DataFrame(out); common.save("fig13a_as_printed.csv", t); print(t.groupby(["condition", "commit", "rows", "udf_returned", "fig13a_query"]).size().to_string())
