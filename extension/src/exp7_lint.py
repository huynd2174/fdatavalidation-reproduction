"""TN7. Hiểu đúng nghĩa của chính sách trước khi chạy.
7a hợp chuẩn ODRL 2.2 (odrl-validator, công cụ độc lập) trước và sau khi chuẩn hoá; kế hoạch sinh ra có giữ nguyên không
7b lint trên chính sách của bài báo; mã p1v2 và p4 trên hai bảng đối cực
7c luật ngẫu nhiên 2 đến 4 ràng buộc: lint và odrl-validator so với đáp án vét cạn
dùng: EXT_JS=<thư mục có node_modules/odrl-validator> [EXT_JS_ALL='{"phiên bản": "thư mục"}'] exp7_lint.py"""
import glob, itertools, subprocess, sys, time, warnings
import numpy as np, pandas as pd
from rdflib import Graph, RDF
import dsvx as x
from common import *
from dsvplus import AB, CMP, FastPlanner, canonical
warnings.filterwarnings("ignore")
JS = os.environ.get("EXT_JS", "/tmp/w/t/js"); ALL = json.loads(os.environ.get("EXT_JS_ALL", json.dumps({"0.2.0": JS}))); CAT = repo() / "FederatedComputationalGovernance/ComputationalCatalogues"
TMP = WORK / "lint"; TMP.mkdir(exist_ok=True)


def validator(files, js=JS):
    out = {}
    for i in range(0, len(files), 100):
        p = subprocess.run(["node", str(HERE / "js/validate.mjs"), *map(str, files[i:i + 100])], capture_output=True, text=True, env=dict(os.environ, ODRL_JS=js))
        out.update(json.loads(p.stdout[p.stdout.index("@@") + 2:]))
    return out


# 7a
src = {Path(f).stem: Graph().parse(f, format="json-ld") for f in sorted(glob.glob(str(CAT / "*.json")))}
for k, g in src.items(): g.serialize(TMP / f"{k}_goc.ttl", format="turtle"); x.to_odrl22(g).serialize(TMP / f"{k}_chuan.ttl", format="turtle")
x.profile(src.values()).serialize(TMP / "profile.ttl", format="turtle"); os.environ.update(EXT_PROFILE=str(TMP / "profile.ttl"), EXT_PROFILE_URI=str(x.TB.DataValidationProfile))
V = {name: validator([TMP / f"{k}_{t}.ttl" for k in src for t in ("goc", "chuan")], js) for name, js in ALL.items()}
rules = x.rules_dir(repo() / "Connector/ValidationFramework/planner/rules", WORK / "rules_all"); _, _, sdm = load_original()
def plans(convert):
    """Thay chính sách trong SDM bằng các tệp JSON-LD của bài báo: để nguyên, hoặc cho đi vòng qua ODRL 2.2."""
    g = Graph(); g += sdm
    for s in src.values():
        for u, p, o in s: g.remove((u, p, None)) if p != RDF.type else None
    for s in src.values(): g += x.from_odrl22(x.to_odrl22(s)) if convert else s
    P = FastPlanner(g, rules); return {str(pc.value(u, x.TB.accordingTo)).split("#")[-1] + "@" + str(pc.value(u, x.TB.validates)).split("#")[-1]: canonical(u, pc) for u, pc in P.plan([AB[a] for a in ("UPENN-GBM_clinical_info_v21csv", "0002DCM", "modelpkl")])}
a, b = plans(False), plans(True)
rows = [dict(policy=k, tool=name, valid_before=v[str(TMP / f"{k}_goc.ttl")]["valid"], valid_after=v[str(TMP / f"{k}_chuan.ttl")]["valid"], conflicts_after=len(v[str(TMP / f"{k}_chuan.ttl")]["conflicts"]),
             message_before="; ".join(map(str, v[str(TMP / f"{k}_goc.ttl")]["sample"]))[:200], same_plan=all(a[i] == b.get(i) for i in a if i.split("@")[0] == k)) for name, v in V.items() for k in src]
r = pd.DataFrame(rows); r.to_csv(RES / "exp7a_conformance.csv", index=False); print(r.drop(columns="message_before").to_string(), "| plans", len(a), len(b))

if sys.argv[1:] == ["a"]: sys.exit()

# 7b
P = FastPlanner(sdm, rules); specs = {}
for u, pc in P.plan([AB[a] for a in ("UPENN-GBM_clinical_info_v21csv", "modelpkl")]): s = x.to_spec(u, pc); specs[s["id"]] = s
L = pd.DataFrame(x.lint(list(specs.values())), columns=["finding", "policy", "other", "detail"]); L.to_csv(RES / "exp7b_paper_policies.csv", index=False); print(L.to_string())
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
import pandas
df = pd.read_csv(source_csv()); attr = "Age_at_scan_years"; rng = np.random.default_rng(0)
code = next(c["tb:code"] for i in json.load(open(repo() / "Connector/ValidationFramework/translator/code_metadata.json"))["@graph"] if i["@id"] == "ab:Imp30000" for c in i["tb:hasCode"])
def leak(bad):                                             # xấu nhất: bảng có sẵn bản sao của Age; tốt nhất: mọi cột khác độc lập với Age
    d = df[[attr]].copy(); d["c"] = d[attr] if bad else rng.normal(size=len(d)); return d
rows = []
for i in range(20):
    w, b, ok = x.probe(lambda data: eval(code, dict(globals(), data=data)), "MembershipInferenceAccuracy", leak); rows.append(dict(rep=i, leaked=w, independent=b, paper_verdict_leaked=w < 50, paper_verdict_independent=b < 50, direction_ok=ok))
r = pd.DataFrame(rows); r.to_csv(RES / "exp7b_p1v2_probe.csv", index=False); print(code[:80], "\n", r.describe().loc[["min", "50%", "max"]].to_string(), "\n", r[["paper_verdict_leaked", "paper_verdict_independent", "direction_ok"]].sum().to_dict())
real = [eval(code, dict(globals(), data=df)) for _ in range(20)]; print("dữ liệu thật", np.median(real), min(real), max(real))
pd.DataFrame(dict(rep=range(20), paper_value_real=real)).to_csv(RES / "exp7b_p1v2_real.csv", index=False)

# 7c: luật có 2 đến 4 ràng buộc trên cùng một tỉ lệ phần trăm; đáp án vét cạn trên lưới gồm mọi mốc và điểm giữa hai mốc
ops, rows, files, D = list(CMP), [], [], TMP / "7c"; D.mkdir(exist_ok=True)
for i in range(3000):
    n = int(rng.integers(2, 5)); cons = [(str(rng.choice(ops)), float(rng.choice([0, 5, 20, 50, 80, 95, 99, 100]))) for _ in range(n)]
    s = [dict(id=f"q{i}", kind="nonnull_pct", attr="A", cons=cons)]
    cut = sorted({0.0, 100.0, *[c[1] for c in cons]}); grid = cut + [(p + q) / 2 for p, q in zip(cut, cut[1:])]; wide = grid + [-1.0, 101.0]
    sat = lambda g: [v for v in g if all(CMP[o](v, w) for o, w in cons)]
    truth = "không thể đạt" if not sat(grid) else "luôn đúng" if len(sat(grid)) == len(grid) else "được"
    t = time.perf_counter(); got = [f for f, *_ in x.lint(s) if f in ("không thể đạt", "luôn đúng")]; us = 1e6 * (time.perf_counter() - t)
    pair = any(not [v for v in wide if CMP[a[0]](v, a[1]) and CMP[b[0]](v, b[1])] for a, b in itertools.combinations(cons, 2))
    why = "" if truth != "không thể đạt" else "một cặp ràng buộc mâu thuẫn" if pair else "ba ràng buộc trở lên" if not sat(wide) else "cần biết miền 0 đến 100"
    f = D / f"c{i}.ttl"; files.append(f)
    f.write_text("@prefix odrl: <http://www.w3.org/ns/odrl/2/> . @prefix ex: <http://example.org/> . ex:p a odrl:Set ; odrl:permission [ a odrl:Permission ; odrl:target ex:r ; odrl:action odrl:use ; odrl:constraint "
        + " , ".join(f"[ a odrl:Constraint ; odrl:leftOperand odrl:percentage ; odrl:operator odrl:{o} ; odrl:rightOperand {w} ]" for o, w in cons) + " ] . ex:r a odrl:Asset .")
    rows.append(dict(i=i, n=n, cons=json.dumps(cons), truth=truth, why=why, dsv=got[0] if got else "được", dsv_us=us))
r = pd.DataFrame(rows); print("7c DSV+ khớp vét cạn", int((r.truth == r.dsv).sum()), "/", len(r), "| trung vị", round(r.dsv_us.median(), 1), "µs")
for name, js in ALL.items():
    vv = validator(files, js); r["valid_" + name] = [vv[str(f)].get("valid") for f in files]; r["conflict_" + name] = [bool(vv[str(f)].get("conflicts")) for f in files]; r["ms_" + name] = [vv[str(f)].get("ms") for f in files]
r.to_csv(RES / "exp7c_lint_random.csv", index=False); out = []
for name in ["dsv"] + [c[9:] for c in r if c.startswith("conflict_")]:
    hit = r.dsv == "không thể đạt" if name == "dsv" else r["conflict_" + name]; b = r.truth == "không thể đạt"
    out.append(dict(tool="DSV+ lint" if name == "dsv" else "odrl-validator " + name, unsat=int(b.sum()), found=int((hit & b).sum()), false_alarm=int((hit & ~b).sum()), **{w: f"{int((hit & (r.why == w)).sum())}/{int((r.why == w).sum())}" for w in sorted(set(r.why) - {""})},
                    invalid=0 if name == "dsv" else int((r["valid_" + name] == False).sum()), median_ms=r.dsv_us.median() / 1000 if name == "dsv" else r["ms_" + name].median()))
o = pd.DataFrame(out); o.to_csv(RES / "exp7c_summary.csv", index=False); print(o.to_string())
