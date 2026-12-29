# Tái hiện và mở rộng: Data Validation in Data Spaces (DSE 2025)

Repo này chạy lại toàn bộ thực nghiệm của bài báo Hmimou et al., [*Operationalizing and Automating Data Validation in Data Spaces*](https://link.springer.com/article/10.1007/s41019-025-00317-7) (Data Science and Engineering, 2025), rồi đo một phần mở rộng tên là DSV+. Đây là bài làm độc lập, không phải repo của tác giả. Mã của tác giả nằm ở [HealthMesh/Fdatavalidation](https://github.com/HealthMesh/Fdatavalidation).

## Kết quả tái hiện
Mọi số là số đo thật, không chỉnh cho khớp; lần chạy nào không được tính vào trung vị thì được nêu rõ. Tiêu chí của lần đo chính thức được [viết trước khi đo](reproduction/TIEU-CHI.md). Các phép đo thêm (xác nhận trên EPYC 7763, trang nhớ lớn, máy ảo, Hình 14a) được viết sau khi xem số của các đợt trước, nhưng trước khi chạy từng phép đó; cách chấm hệ số góc cũng được sửa sau khi đã thấy một số kết quả, và việc sửa có ghi lại. Nhật ký chạy là công khai: [lần đo chính thức](https://github.com/huynd2174/fdatavalidation-reproduction/actions/runs/52480351606), xác nhận trên EPYC 7763 ([1](https://github.com/huynd2174/fdatavalidation-reproduction/actions/runs/52494213733), [2](https://github.com/huynd2174/fdatavalidation-reproduction/actions/runs/52494520187)), [bộ nhớ như Debian 12](https://github.com/huynd2174/fdatavalidation-reproduction/actions/runs/52496319722).

| Phép đo | Bài báo | Lần đo chính thức: máy Linux của GitHub, nhiều loại CPU | Phép thử xác nhận: 3 máy AMD EPYC 7763, loại CPU chọn sau khi xem lần đo chính thức |
|---|---|---|---|
| Hình 14b, thời gian RDFValidator chia cho thời gian chạy UDF của framework, 343.552 dòng | 1.782 lần | 1.694 lần (1.350 đến 1.878; 9 máy, 27 lần) | 1.746 lần (1.604 đến 1.812; 9 lần) |
| Hình 14b, RDFValidator, 343.552 dòng | 793,9 s | 534,0 s (−33%) | 668,2 s (−16%) |
| Hình 14b, framework, 343.552 / 21.987.328 dòng | 0,445 / 27,6 s | 0,375 / 24,7 s (−16% / −10%) | 0,382 / 25,3 s (−14% / −8%) |
| Hình 14b, tỉ lệ thời gian SHACL | 69,7% | 69,8% | |
| Hình 14c, 30 / 60 / 90 data product | 30,7 / 129,5 / 307,8 s | 21,6 / 89,3 / 225,7 s (3 máy; −27% đến −31%) | 30,2 / 125,0 / 295,0 s (−2% đến −4%) |
| Hình 14c, số phép toán | `results.csv` | khớp 300/300 | khớp 30/30 |
| Cỡ dữ liệu làm hỏng RDFValidator và framework | 687.104 và 43.974.656 dòng | trùng cả hai (1 lần) | |
| Hình 14a, planner mỗi policy | 526 đến 616 ms | trung vị từng máy 253 đến 437 ms (chưa khớp) | trung vị từng máy 463, 442, 443 ms (chưa khớp, −22% đến −26%); từng policy 437 đến 507 ms |
| Hình 12 | false | trùng 3/3 | |
| Bảng 2, 5 mẫu policy (mã đã sửa ba lỗi) | chạy được cả 5 | cả 5 chạy được, 3/3 lần; riêng kết luận của p1v2 trùng demo của tác giả 2/3 lần, vì mã không cố định hạt giống ngẫu nhiên | |
| Hình 13b, hàm `count()/len()` | in trên hình | truy vấn trong `demo.ipynb` của tác giả trả về đúng hàm này, 3/3; truy vấn in trên hình trả về 0 dòng, 3/3 | |
| **Hình 13a, P2 trên DP1** | **false** | false chỉ khi chạy mã ngày 21/11/2024 trên dữ liệu nhân bản 16 lần (18/30 lần); dữ liệu gốc: không lần nào | |

Tỉ số của Hình 14b chưa tính thời gian lập kế hoạch và dịch ở phía framework, và shape SHACL công bố kèm mã không chọn được nút nào để kiểm, nên đây không phải so sánh hai cách kiểm cùng một tập luật.

Số giây và tỉ số đổi theo loại CPU, theo bản Python, và theo cấu hình trang nhớ lớn của hệ điều hành. Khi đặt trang nhớ lớn như mặc định của Debian 12 (hệ điều hành trong log của tác giả), 9 máy cho 1.736 lần (1.556 đến 2.269), và EPYC 7763 cho 2.138 lần, cao hơn bài báo. Trên Kaggle (Xeon 2,20 GHz) tỉ số thấp hơn: trung vị 1.511 lần với bản Python giống của tác giả và 1.163 lần với bản Python khác, đo thành từng cặp. Vì vậy chỉ có tỉ số của Hình 14b và thời gian của Hình 14c trên EPYC 7763 lệch không quá 4% so với bài báo. Thời gian tuyệt đối của Hình 14b và Hình 14a còn lệch từ 8% đến 26% trên chính loại máy đó, và chúng tôi không khẳng định điều kiện đo giống của tác giả. Các lần đo trước trên container, Kaggle và laptop, bảng các chỗ lệch và mức chắc chắn nằm trong [reproduction/README.md](reproduction/README.md).

Phần mở rộng và các giới hạn của nó nằm trong [extension/README.md](extension/README.md).

## Chạy
Cần Linux, `git` và [`uv`](https://docs.astral.sh/uv/). Muốn chạy đủ cỡ thì cần khoảng 16 GB RAM.

```bash
./setup.sh     # clone mã tác giả ở commit 9b88655 vào work/ và dựng các môi trường Python
./check.sh     # chạy thử nhanh từng phần với cỡ nhỏ; kết quả ghi vào work/check, không phải số đo
```

Chạy đầy đủ dễ nhất là trên Kaggle: mở [reproduction_kaggle.ipynb](reproduction/reproduction_kaggle.ipynb) hoặc [extension_kaggle.ipynb](extension/extension_kaggle.ipynb), bật Internet, chọn GPU T4 x2, rồi **Save & Run All**. Khi đo thời gian, chỉ chạy một tiến trình mỗi lúc.

| Hình, bảng | Script trong `reproduction/scripts/` |
|---|---|
| Hình 12, Hình 13, Bảng 2 | `e1_workflow.py`, `e1b_fig13_paper.py` |
| Hình 13a: dò lịch sử mã, và dò điều kiện cho ra false | `e7_*`, `e14_fig13a_conditions.py` |
| Hình 14a | `e2_policy_times.py` |
| Hình 14b | `e3_framework_vs_rdf.py`; script gốc của tác giả: `e8_authors_scripts.sh`, `e12_authors_python.sh` |
| Hình 14c | `e4_ecosystem.py` |
| Tìm nguyên nhân lệch số giây | `e10_cause_probe.py`, `e11_build_python.sh`, `e13_cause_table.py`, `e15_one_machine_factor.py` |
| Số chính xác của Hình 14a, và các phiên bản mã | `e16_digitize_fig14a.py`, `e17_policy_times_versions.py` |
| Hình 14a: lần chạy đầu, cỡ đồ thị, trang nhớ lớn | `e34_fig14a_conditions.py`, `e35_fig14a_effects.py` |
| Đo xen kẽ trong cùng một buổi | `e18_interleaved.sh`, `e19_ratios_between_workloads.py`, `e20_headline_interleaved.sh` |
| Đo trên máy GitHub và laptop, so từng cỡ với bài báo | `e21_other_machine.py`, `e26_compare_machines.py`, `.github/workflows/other-machines.yml` |
| Lần đo công khai 29/12/2026: chạy nguyên script gốc, chấm, so từng điểm, vẽ hình | `e27_original_scripts.py`, `e28_fig13a_as_printed.py`, `e29_verdicts.py`, `e30_figures.py`, `e31_every_point.py`, `e33_added_runs.py`, `.github/workflows/` |
| Script gốc chọn policy nào để đo | `e32_policy_picked.py` |
| P5 và P3 trả lời được gì | `e22_p5_semantics.py`, `e23_p3_types.py` |
| Nguồn của giá trị false ở Hình 13a | `e24_old_framework_version.py`, `e25_fig13a_false.sh` |
| Bổ sung, không có trong bài báo: GPU | `e5_gpu.py` |

Các script `.sh` dùng thư mục `work/`, đổi được bằng biến `REPRO_BASE`. `e8`, `e12` và `e17` cần chạy `e7_prepare_history.sh` trước. `e12`, `e18` và `e20` còn cần bản Python dựng bằng `e11_build_python.sh`, với mã nguồn CPython 3.11.9 giải nén sẵn vào `work/fpy/cpython-3.11.9`, và hai môi trường `flatpak`, `flatpakml` tạo từ bản Python đó. `setup.sh` không tự làm bước này.

## Cấu trúc
- `reproduction/`: script, notebook, số liệu thô (`results/`) và kết quả các lần chạy Kaggle (`kaggle/`).
- `extension/`: mã DSV+ (`src/`), notebook, số liệu và hình.
- `requirements/`: phiên bản thư viện của từng môi trường.

## Nguồn và giấy phép
Xem [NOTICE.md](NOTICE.md).
