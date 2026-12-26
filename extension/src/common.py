"""Tiện ích chung: nạp mã gốc của bài báo, sinh dữ liệu, ghi kết quả."""
import contextlib, io, json, os, platform, shutil, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = Path(os.environ.get("EXT_OUT", HERE.parent))
WORK = Path(os.environ.get("EXT_WORK", "/tmp/dsv_ext"))
REPO_URL = "https://github.com/HealthMesh/Fdatavalidation"
REPO_COMMIT = "9b88655"
DP = "UPENN-GBM_clinical_info_v21csv"
RES, FIG = OUT / "results", OUT / "figures"
for _d in (RES, FIG, WORK):
    _d.mkdir(parents=True, exist_ok=True)


def repo(patched=False):
    """Bản sao mã gốc. patched=True chỉ sửa @id bị trùng (ab:Imp4Code) trong code_metadata.json."""
    base = WORK / "repo"
    if not base.exists():
        subprocess.run(["git", "clone", "-q", REPO_URL, str(base)], check=True)
        subprocess.run(["git", "-C", str(base), "checkout", "-q", REPO_COMMIT], check=True)
    if not patched:
        return base
    dst = WORK / "repo_patched"
    if not dst.exists():
        shutil.copytree(base, dst)
        f = dst / "Connector/ValidationFramework/translator/code_metadata.json"
        d = json.loads(f.read_text())
        for g in d["@graph"]:
            if g["@id"] == "ab:Imp234":
                g["tb:hasCode"][0]["@id"] = "ab:Imp234Code"
        f.write_text(json.dumps(d, indent=2))
    return dst


def load_original(patched=True):
    """Trả về (DCParser, PCTranslator, SDM graph) của bài báo, không sửa logic."""
    import matplotlib
    matplotlib.use("Agg")
    r = repo(patched)
    sys.path.insert(0, str(r))
    with quiet():
        from Connector.ValidationFramework.planner.planner import DCParser
        from Connector.ValidationFramework.translator.executor import PCTranslator
    from rdflib import Graph
    sdm = subprocess.run(["git", "-C", str(r), "show", "HEAD:FederatedComputationalGovernance/SemanticDataModel/sdm.ttl"],
                         capture_output=True, text=True, check=True).stdout
    return DCParser, PCTranslator, Graph().parse(data=sdm, format="turtle")


@contextlib.contextmanager
def quiet():
    with contextlib.redirect_stdout(io.StringIO()):
        yield


def source_csv():
    return repo() / "DataProductLayer/DataProduct/Data/Explotation/UPENN-GBM_clinical_info_v2.1.csv"


def data(k):
    """CSV 671 * 2^k dòng, nhân đôi dữ liệu gốc như framework_benchmark.py của bài báo."""
    f = WORK / f"data_{k}.csv"
    if not f.exists():
        head, _, body = source_csv().read_bytes().partition(b"\n")
        body = body if body.endswith(b"\n") else body + b"\n"
        tmp = f.with_suffix(".tmp")
        with open(tmp, "wb") as o:
            o.write(head + b"\n")
            block = body * min(2 ** k, 1024)
            for _ in range(max(1, 2 ** k // 1024)):
                o.write(block)
        tmp.rename(f)
    return f


def env_info():
    from importlib.metadata import version, PackageNotFoundError
    v = {}
    for p in ["pandas", "numpy", "rdflib", "pyparsing", "pyshacl", "duckdb", "pandera", "great_expectations", "cudf-cu12"]:
        try:
            v[p] = version(p)
        except PackageNotFoundError:
            v[p] = None
    cpu = next((l.split(":")[1].strip() for l in open("/proc/cpuinfo") if "model name" in l), "?")
    ram = int(next(l for l in open("/proc/meminfo") if "MemTotal" in l).split()[1]) / 2 ** 20
    try:
        gpu = subprocess.run(["nvidia-smi", "-L"], capture_output=True, text=True).stdout.strip() or None
    except FileNotFoundError:
        gpu = None
    return {"gpu": gpu, "python": platform.python_version(), "cpu": cpu, "cores": os.cpu_count(),
            "ram_GiB": round(ram, 1), "libs": v, "repo_commit": REPO_COMMIT}
