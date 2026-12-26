import sys,time,os,io,contextlib,cProfile,pstats
sys.path.insert(0,sys.argv[1]); import matplotlib; matplotlib.use('Agg')
from rdflib import *
from Connector.ValidationFramework.planner.planner import DCParser,tbox,abox
from Connector.ValidationFramework.translator.executor import PCTranslator
R=sys.argv[1]
g=Graph().parse(R+'/FederatedComputationalGovernance/SemanticDataModel/sdm.ttl')
for s in g.subjects(RDF.type,tbox.PolicyChecker): pass
print(len(g))
dp="UPENN-GBM_clinical_info_v21csv"
P=DCParser(dp,g); pols,m=P._read_contracts(); print(pols,m)
csv=R+'/DataProductLayer/DataProduct/Data/Explotation/UPENN-GBM_clinical_info_v2.1.csv'
for p in pols:
    t=time.time(); pc=P._parse_policy(p); t1=time.time()-t
    G=g+pc
    b=io.StringIO()
    try:
        with contextlib.redirect_stdout(b):
            t=time.time(); f=PCTranslator(str(pc.URI).split('#')[1],G).translate(); t2=time.time()-t
            t=time.time(); r=f(csv); t3=time.time()-t
        print(p.split('#')[1],len(pc),t1,t2,t3,type(r),repr(r)[:80])
    except Exception as e: print(p,'ERR',type(e),e, b.getvalue()[-600:])
pr=cProfile.Profile(); pr.enable(); P.parse_contracts(); pr.disable()
pstats.Stats(pr).sort_stats('cumtime').print_stats(22)
