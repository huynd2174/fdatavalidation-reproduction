"""Đóng gói scripts/ thành notebook Kaggle tự chứa: reproduction_kaggle.ipynb."""
import json,os
H=os.path.dirname(os.path.abspath(__file__)); D=os.path.join(H,"scripts",''); md=lambda s:dict(cell_type='markdown',metadata={},source=s.splitlines(True)); co=lambda s:dict(cell_type='code',metadata={},execution_count=None,outputs=[],source=s.splitlines(True))
C=[md("""# Tái hiện thực nghiệm: *Operationalizing and Automating Data Validation in Data Spaces* (DSE 2025)
Mã gốc: [HealthMesh/Fdatavalidation](https://github.com/HealthMesh/Fdatavalidation), commit `9b88655`.

**Cách chạy trên Kaggle:** Settings → *Internet: On*, *Accelerator: GPU T4 x2* (hoặc P100) → *Run All*. Kết quả nằm trong `/kaggle/working/results`.

| Mục trong bài báo | Script | Kết quả |
|---|---|---|
| 4.2.1 truy vấn SPARQL (Hình 13) và 4.2.2 mẫu policy | `e1_workflow.py`, `e1b_fig13_paper.py` | `tp3_*`, `tp4_*`, `tp5_*` |
| 4.2.3 Hình 14a | `e2_policy_times.py` | `fig14a_*.csv` |
| 4.2.3 Hình 14b | `e3_framework_vs_rdf.py` | `fig14b_*.csv` |
| 4.2.3 Hình 14c | `e4_ecosystem.py` | `fig14c.csv` |
| Bổ sung, không có trong bài báo: GPU | `e5_gpu.py` | `gpu_comparison.csv` |

Bài báo chỉ dùng CPU. rdflib, SPARQL và pySHACL là Python thuần nên không dùng được GPU; chỉ phần pandas trong UDF dùng được, và được đo riêng ở mục 5.
Mục 4.2.4 (EDC, FIWARE) trong bài báo là phân tích kiến trúc, không có thực nghiệm để chạy."""),
co("""# FULL=True: đủ 100 điểm của Hình 14c (khoảng vài giờ). FULL=False: chỉ các bội số của 10.
FULL = True
import os, subprocess, sys
BASE = "/kaggle/working" if os.path.isdir("/kaggle/working") else os.getcwd()
CODE, WORK = f"{BASE}/scripts", ("/kaggle/tmp/work" if os.path.isdir("/kaggle") else f"{BASE}/work")
os.makedirs(CODE, exist_ok=True); os.makedirs(WORK, exist_ok=True); os.chdir(CODE)
os.environ.update(REPRO_WORK=WORK, REPRO_OUT=f"{BASE}/results", MPLBACKEND="Agg", PYTHONUNBUFFERED="1")
!nproc; free -g | head -2; nvidia-smi -L""")]
for f in ['common.py','e1_workflow.py','e1b_fig13_paper.py','e2_policy_times.py','e3_framework_vs_rdf.py','e4_ecosystem.py','e5_gpu.py','e6_report.py']:
    C.append(co('%%writefile '+f+'\n'+open(D+f).read()))
C+=[md("## 0. Môi trường\nHai môi trường Python 3.11: `main` dùng đúng phiên bản trong `requirements.txt` của tác giả; `ml` có thêm pycaret (cần cho policy p4), vốn không cài chung được với pandas 2.2.2 / numpy 2.1.0."),
co("""%%bash
set -e
pip install -q uv
cd $REPRO_WORK
[ -d main ] || uv venv -q --python 3.11 main
uv pip install -q --python main/bin/python rdflib==7.0.0 owlrl==6.0.2 pyshacl==0.25.0 pandas==2.2.2 numpy==2.1.0 scipy==1.14.1 matplotlib==3.9.2 Jinja2==3.1.4 autopep8==2.3.1 psutil==6.0.0 pydicom==2.4.4 pyparsing==3.1.4 scikit-learn==1.5.2
[ -d ml ] || uv venv -q --python 3.11 ml
uv pip install -q --python ml/bin/python pycaret==3.3.2 fairlearn==0.13.0 rdflib==7.0.0 owlrl==6.0.2 pyshacl==0.25.0 Jinja2==3.1.4 autopep8==2.3.1 pydicom==2.4.4
cd $OLDPWD
$REPRO_WORK/main/bin/python -c "import common; common.base_repo(); print(common.machine())"
"""),
md("## 1. Mục 4.2.1 và 4.2.2: quy trình đầy đủ, 5 mẫu policy, truy vấn Hình 13\n`original` = mã công bố; `patched` = sửa 3 lỗi (xem `PATCHES` trong `common.py`). Chạy lặp vì hai lỗi chỉ xuất hiện ngẫu nhiên."),
co("""%%bash
PY=$REPRO_WORK/ml/bin/python
$PY e1_workflow.py original 0 2>&1 | grep -v Warn
$PY e1_workflow.py patched 0 2>&1 | grep -v Warn
for m in original patched; do seq 1 19 | xargs -P $(nproc) -I% sh -c "$PY e1_workflow.py $m % > /dev/null 2>&1"; done
$REPRO_WORK/main/bin/python e1b_fig13_paper.py
ls $REPRO_OUT/runs | wc -l
"""),
md("## 2. Hình 14a: thời gian lập kế hoạch theo mẫu policy"),
co("!$REPRO_WORK/ml/bin/python e2_policy_times.py 2>&1 | grep -v Warn"),
md("## 3. Hình 14b: framework so với RDFValidator\nChạy tuần tự từng tiến trình để số đo không ảnh hưởng nhau. RDFValidator tới 343.552 dòng; framework tới 21.987.328 dòng.\nTheo bài báo (mục 4.2.3), thời gian của framework gồm lập kế hoạch + dịch + chạy UDF (`total_time`); script công bố chỉ đo UDF (`execution_time`). Notebook báo cáo cả hai."),
co("""!$REPRO_WORK/main/bin/python e3_framework_vs_rdf.py framework p2 15 3
!$REPRO_WORK/main/bin/python e3_framework_vs_rdf.py framework p1 12 3 | tail -3
!$REPRO_WORK/main/bin/python e3_framework_vs_rdf.py framework p3 12 3 | tail -3
!$REPRO_WORK/main/bin/python e3_framework_vs_rdf.py framework p5 12 3 | tail -3"""),
co("!$REPRO_WORK/main/bin/python e3_framework_vs_rdf.py shacl 0,1,2,3,4,5,6,7,8,9 all\n!$REPRO_WORK/main/bin/python e3_framework_vs_rdf.py shape_check"),
md("""## 4. Hình 14c: khả năng mở rộng của planner
`results.csv` của tác giả được tạo ngày 09/11/2024 và không chạy lại, trong khi planner đổi sau đó (5 lên 7 luật SPARQL, thêm một lần sao chép toàn bộ đồ thị cho mỗi policy).
Vì vậy lưới 100 điểm chạy bằng planner và `dp1.json` (2 ánh xạ) của commit `c5f519e` (`nov2024`); planner hiện tại (`head`) chạy ở các bội số của 10 để đo ảnh hưởng của thay đổi đó."""),
co("""# Chạy tuần tự, một tiến trình mỗi lúc, để số đo không ảnh hưởng nhau
tens = list(range(10, 101, 10))
grid = tens + [n for n in range(1, 100) if n % 10] if FULL else tens
for version, ns in (("nov2024", grid), ("head", tens)):
    subprocess.run([f"{WORK}/main/bin/python", "e4_ecosystem.py", "0", ",".join(map(str, ns)), version], check=True)"""),
md("## 5. Bổ sung: UDF trên GPU (không có trong bài báo)\nCùng UDF do framework sinh ra, pandas được thay bằng `cudf.pandas`. So với pandas CPU trong cùng môi trường Kaggle."),
co("""%%bash
if nvidia-smi -L >/dev/null 2>&1 && python -c "import cudf" 2>/dev/null; then
  [ -d $REPRO_WORK/gpu ] || uv venv -q --system-site-packages --python $(which python) $REPRO_WORK/gpu
  uv pip install -q --python $REPRO_WORK/gpu/bin/python rdflib==7.0.0 owlrl==6.0.2 pyshacl==0.25.0 autopep8 pydicom
  $REPRO_WORK/gpu/bin/python e5_gpu.py 14 3 | grep -v saved
  $REPRO_WORK/gpu/bin/python -m cudf.pandas e5_gpu.py 14 3 | grep -v saved
else echo "Không có GPU hoặc cudf: bỏ qua mục này"; fi"""),
md("## 6. Tổng hợp, so với số công bố"),
co("""!$REPRO_WORK/main/bin/python e6_report.py
from IPython.display import Image, display
import glob
for f in sorted(glob.glob(f"{BASE}/results/figures/*.png")): display(Image(f, width=850))
!cd {BASE} && zip -qr results.zip results && ls -la results.zip""")]
json.dump(dict(cells=C,metadata=dict(kernelspec=dict(name='python3',display_name='Python 3',language='python'),language_info=dict(name='python'),kaggle=dict(accelerator='gpu',isInternetEnabled=True,isGpuEnabled=True)),nbformat=4,nbformat_minor=4),open(os.path.join(H,'reproduction_kaggle.ipynb'),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
