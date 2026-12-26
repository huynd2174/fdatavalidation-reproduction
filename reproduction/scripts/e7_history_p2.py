"""Fig. 13a - does any published version of the authors' code report P2 = false for DP1?
Runs policy p2 with the planner, executor, rules, code metadata, sdm.ttl and CSV of ONE commit, in a fresh process with a fixed hash seed.
usage: PYTHONHASHSEED=<seed> e7_history_p2.py <tree> <commit> <variant>      variant: asis | gteq99.9 | gte99.9 | gt99.0"""
import os, sys, io, json, contextlib, importlib, glob
tree, commit, variant = sys.argv[1:4]
row = dict(commit=commit, variant=variant, seed=os.environ.get("PYTHONHASHSEED"), result="", abstract="", implementation="", error="")
try:
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        sys.path.insert(0, tree); os.chdir("/tmp")
        import rdflib
        from rdflib import Graph, Namespace, Literal, RDF, XSD, URIRef
        T = Namespace("http://www.semanticweb.org/acraf/ontologies/2024/healthmesh/tbox#"); A = Namespace("http://www.semanticweb.org/acraf/ontologies/2024/healthmesh/abox#"); O = Namespace("http://www.w3.org/ns/odrl/2/")
        find = lambda *n: [os.path.relpath(p, tree)[:-3].replace(os.sep, ".") for x in n for p in glob.glob(f"{tree}/**/{x}", recursive=True)][0]
        P = importlib.import_module(find("planner/planner.py", "parser/parser.py")); X = importlib.import_module(find("translator/executor.py", "translator/translator.py"))
        Graph.serialize_orig = Graph.serialize
        Graph.serialize = lambda self, *a, **k: self          # the authors' code rewrites sdm.ttl on every call; not needed here
        g = Graph().parse(f"{tree}/FederatedComputationalGovernance/SemanticDataModel/sdm.ttl", format="turtle")
        if variant != "asis":
            op, thr = {"gteq99.9": ("gteq", "99.9"), "gte99.9": ("gte", "99.9"), "gt99.0": ("gt", "99.0")}[variant]
            for d in list(g.objects(A.p2, O.duty)):
                for c in list(g.objects(d, O.constraint)):
                    g.remove((c, O.operator, None)); g.remove((c, O.rightOperand, None))
                    g.add((c, O.operator, Literal("odrl:" + op))); g.add((c, O.rightOperand, Literal(thr, datatype=XSD.decimal)))
        dp = "UPENN-GBM_clinical_info_v21csv"
        if (A[dp], T.hasDC, None) not in g: raise RuntimeError("committed sdm.ttl has no contract for DP1")
        q = P.DCParser(dp, g); getattr(q, "_read_contracts", None) and q._read_contracts() or q.read_contracts()
        pc = (getattr(q, "_parse_policy", None) or q.parse_policy)(A.p2)
        gg = g + pc
        t = X.PCTranslator(str(pc.get_URI()).split("#")[1], gg); f = t.translate()
        ops = [o for o in pc.subjects(RDF.type, T.Operation)]
        mid = [o for o in ops if any(str(a).split("#")[-1] in ("qM", "FairnessDegree") or "qualit" in str(a).lower() for a in pc.objects(o, T.hasAbstract))]
        row["abstract"] = "+".join(sorted(str(a).split("#")[-1] for o in mid for a in pc.objects(o, T.hasAbstract)))
        row["implementation"] = "+".join(sorted(str(a).split("#")[-1] for o in mid for a in t.g.objects(o, T.hasTranslation)))
        r = f(f"{tree}/DataProductLayer/DataProduct/Data/Explotation/UPENN-GBM_clinical_info_v2.1.csv")
        row["result"] = str(r) if len(str(r)) < 40 else type(r).__name__
except BaseException as e:
    import traceback; row["tb"] = traceback.format_exc()[-500:] if os.environ.get("TB") else ""; row["error"] = f"{type(e).__name__}: {e}"[:200].replace("\n", " ")
print("ROW " + json.dumps(row))
