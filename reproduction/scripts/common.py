"""Shared helpers: locate / prepare the authors' repository and record the machine."""
import os, sys, json, shutil, subprocess, platform

REPO_URL = "https://github.com/HealthMesh/Fdatavalidation"
REPO_COMMIT = "9b88655"
AUTHOR_ROOT = "/home/acraf/psr/Fdatavalidation"   # absolute path hard-coded in the published sdm.ttl
WORK = os.environ.get("REPRO_WORK", os.path.abspath("work"))
OUT = os.environ.get("REPRO_OUT", os.path.abspath("results"))
AB = "http://www.semanticweb.org/acraf/ontologies/2024/healthmesh/abox#"
DP1 = "UPENN-GBM_clinical_info_v21csv"
CSV = "DataProductLayer/DataProduct/Data/Explotation/UPENN-GBM_clinical_info_v2.1.csv"


def base_repo():
    path = os.path.join(WORK, "Fdatavalidation")
    if not os.path.isdir(path):
        os.makedirs(WORK, exist_ok=True)
        subprocess.check_call(["git", "clone", "-q", REPO_URL, path])
        subprocess.check_call(["git", "-C", path, "checkout", "-q", REPO_COMMIT])
    return path


def private_copy(name):
    """Each experiment gets its own copy: the authors' code overwrites sdm.ttl on every call."""
    dst = os.path.join(WORK, "run_" + name)
    shutil.rmtree(dst, ignore_errors=True)
    shutil.copytree(base_repo(), dst, ignore=shutil.ignore_patterns(".git"))
    sdm = os.path.join(dst, "FederatedComputationalGovernance/SemanticDataModel/sdm.ttl")
    text = open(sdm, encoding="utf-8").read().replace(AUTHOR_ROOT, dst.replace(os.sep, "/"))
    open(sdm, "w", encoding="utf-8").write(text)
    sys.path.insert(0, dst)
    return dst


# (file, published text, replacement, why)
VF = "Connector/ValidationFramework/translator/"
PATCHES = [
    (VF + "executor.py", "import pyshacl\n",
     "import pyshacl\ntry:\n    from sklearn.ensemble import RandomForestClassifier\n    from sklearn.model_selection import train_test_split\nexcept ImportError:\n    pass\n",
     "policy p1v2: the generated UDF uses two scikit-learn names that nothing imports (always NameError)"),
    (VF + "executor.py", "inputs = self.g.objects(subject=operation, predicate=tbox.hasInput)",
     "inputs = sorted(self.g.objects(subject=operation, predicate=tbox.hasInput), key=lambda x: isinstance(x, Literal))",
     "policy p4: the test-set path and the attribute name overwrite each other in set order (random FileNotFoundError)"),
    (VF + "code_metadata.json", '"@id": "ab:Imp4Code",\n          "@type": "tb:Code",\n          "tb:code": "data if not',
     '"@id": "ab:Imp234Code",\n          "@type": "tb:Code",\n          "tb:code": "data if not',
     "policy p5: two different code snippets share the id ab:Imp4Code, one is picked in set order (random TypeError)"),
]


def apply_patches(root):
    for rel, old, new, why in PATCHES:
        p = os.path.join(root, rel)
        text = open(p, encoding="utf-8").read()
        assert text.count(old) == 1, (rel, old, text.count(old))
        open(p, "w", encoding="utf-8").write(text.replace(old, new))
        print("patch:", why)


def save(name, obj):
    p = os.path.join(OUT, name)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    if name.endswith(".json"):
        json.dump(obj, open(p, "w", encoding="utf-8"), indent=2, ensure_ascii=False, default=str)
    else:
        obj.to_csv(p, index=False)
    print("saved", p, flush=True)


def machine():
    import psutil
    cpu = platform.processor()
    try:
        cpu = [l.split(":")[1].strip() for l in open("/proc/cpuinfo") if l.startswith("model name")][0]
    except Exception:
        pass
    import rdflib, pandas, numpy
    return dict(cpu=cpu, cores=os.cpu_count(), ram_gb=round(psutil.virtual_memory().total / 2**30, 1),
                python=platform.python_version(), rdflib=rdflib.__version__, pandas=pandas.__version__,
                numpy=numpy.__version__, repo_commit=REPO_COMMIT)
