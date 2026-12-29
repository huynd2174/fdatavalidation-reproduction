# Tái hiện thực nghiệm: Hmimou et al., *Operationalizing and Automating Data Validation in Data Spaces* (DSE 2025)

Mã của tác giả: github.com/HealthMesh/Fdatavalidation, commit `9b88655`. Đã đối chiếu với toàn văn PDF (Mục 1 đến 6, các hình, Bảng 2, Thuật toán 1).

## Cách chạy
Mở `reproduction_kaggle.ipynb` trên Kaggle, bật Internet, chọn GPU T4 x2, rồi **Save & Run All**. Kết quả ở `/kaggle/working/results` và `results.zip`. Các script nằm trong `scripts/`, notebook tự chứa đủ.

## Lần đo công khai ngày 29/12/2026 (đọc phần này trước)
Mọi lần chạy dưới đây chạy trên máy của GitHub, nhật ký ai cũng xem được. Tiêu chí của lần đo chính thức được [viết trước khi đo](TIEU-CHI.md). Các phép đo thêm (xác nhận trên EPYC 7763, trang nhớ lớn, máy ảo, Hình 14a) được viết sau khi xem số của các đợt trước, nhưng trước khi chạy từng phép đó; cách chấm hệ số góc cũng được sửa sau khi đã thấy một số kết quả, và việc sửa có ghi lại. Các hướng đã thử, kể cả hướng không có tác dụng: [NHAT-KY-HUONG-THU.md](NHAT-KY-HUONG-THU.md). Tệp thô: `results/chung_minh/tho/`.

**Kết quả chính: lần đo chính thức và phép thử xác nhận**

| Con số | Bài báo | Lần đo chính thức, mọi máy Linux: trung vị (thấp nhất đến cao nhất) | Lệch | Phép thử xác nhận, ba máy EPYC 7763 mới | Lệch |
|---|---|---|---|---|---|
| Hình 14b, nhanh hơn bao nhiêu lần, 343.552 dòng | 1.782 lần | 1.694 lần (1.350 đến 1.878; 9 máy, 27 lần) | −5% | 1.746 lần (1.604 đến 1.812; 9 lần) | −2% |
| Hình 14b, RDFValidator, 343.552 dòng | 793,9 s | 534,0 s (425,1 đến 723,6) | −33% | 668,2 s (659,8 đến 690,0) | −16% |
| Hình 14b, framework, 343.552 dòng | 0,445 s | 0,375 s (0,250 đến 0,396) | −16% | 0,382 s (0,376 đến 0,415) | −14% |
| Hình 14b, framework, 21.987.328 dòng | 27,6 s | 24,7 s (17,2 đến 26,0) | −10% | 25,3 s (24,9 đến 25,7) | −8% |
| Hình 14c, 30 data product | 30,7 s | 21,6 s (17,6 đến 26,6; 3 máy) | −30% | 30,2 s (28,7 đến 33,5) | −2% |
| Hình 14c, 60 data product | 129,5 s | 89,3 s (73,9 đến 107,2) | −31% | 125,0 s (120,3 đến 126,1) | −4% |
| Hình 14c, 90 data product | 307,8 s | 225,7 s (179,7 đến 247,5) | −27% | 295,0 s (290,8 đến 310,3) | −4% |
| Hình 14a, trung vị các policy | 597 ms | 435 ms (253 đến 437; 3 máy) | −27% | 463, 442 và 443 ms; từng policy 437 đến 507 ms | −22% đến −26% |

**Tỉ số của Hình 14b so những gì.** Tử số là thời gian RDFValidator, gồm đổi dữ liệu sang RDF và chạy pySHACL. Mẫu số chỉ là thời gian chạy UDF, đúng như script của tác giả đo, chưa tính lập kế hoạch và dịch. Shape SHACL công bố kèm mã không chọn được nút nào để kiểm (`shacl_shape_check.csv`), nên hai bên không kiểm cùng một tập luật. Các khoảng 1.350 đến 1.878 và 1.604 đến 1.812 là giá trị thấp nhất và cao nhất của từng lần chạy, không phải của trung vị từng máy.

![Hình 14c](results/chung_minh/hinh/so_sanh_14c_epyc7763.png)

**Vì sao chọn loại CPU này, và giới hạn của việc chọn.** Trong lần đo chính thức, 4 trên 9 máy có CPU EPYC 7763 và cho trung vị 1.794 lần; các CPU khác cho thấp hơn. Vì nhận ra điều đó sau khi xem số, chúng tôi viết giả thuyết (trung vị trên máy mới lệch không quá 5%) rồi mới xin máy mới. GitHub cấp 32 máy, 3 máy đúng loại, và giả thuyết đạt. Các loại CPU khác vẫn được nêu ở dưới. EPYC 7763 không phải CPU của tác giả, nên kết quả này không cho thấy máy của chúng tôi giống máy của họ. Trên loại máy này chỉ có tỉ số của Hình 14b và thời gian của Hình 14c lệch không quá 4%; RDFValidator vẫn lệch 16%, framework 14%, và Hình 14a đến 26%.

![Hình 14b, ba đợt đo](results/chung_minh/hinh/so_sanh_14b_ba_dot.png)

| Hình 14b, 343.552 dòng | Máy / lần chạy | Nhanh hơn bao nhiêu lần, trung vị (thấp nhất đến cao nhất) |
|---|---|---|
| Bài báo | 1 / 1 | 1.782 |
| Lần đo chính thức, mọi máy Linux | 9 / 27 | **1.694 (1.350 đến 1.878)** |
| trong đó: EPYC 7763 | 4 / 12 | 1.794 (1.739 đến 1.878) |
| EPYC 9V45 | 1 / 3 | 1.694 (1.602 đến 1.752) |
| Xeon 6975P-C | 3 / 9 | 1.492 (1.442 đến 1.538) |
| Xeon 6973P-C | 1 / 3 | 1.395 (1.350 đến 1.406) |
| Xác nhận, EPYC 7763 mới | 3 / 9 | 1.746 (1.604 đến 1.812) |
| Đo thêm, trang nhớ lớn (THP) đặt như Debian 12 | 9 / 27 | 1.736 (1.556 đến 2.269) |
| trong đó: EPYC 7763 | 2 / 6 | 2.138 (1.825 đến 2.266) |

Các khoảng trong bảng trên chỉ là của máy GitHub. Máy Kaggle (Intel Xeon 2,20 GHz) cho tỉ số thấp hơn, đo cùng ngày, 9 phiên:

| Kaggle, 343.552 dòng, trung vị (thấp nhất đến cao nhất) | Phiên x vòng | Nhanh hơn bao nhiêu lần | RDFValidator | Framework |
|---|---|---|---|---|
| Thử cặp: Python giống bản của tác giả (Freedesktop SDK) | 4 x 2 | 1.511 (1.301 đến 1.635) | 1.072,7 s (902,3 đến 1.147,7) | 0,709 s (0,566 đến 0,860) |
| Thử cặp: Python 3.11.18 do uv cài | 4 x 2 | 1.163 (1.062 đến 1.217) | 799,3 s (689,3 đến 879,6) | 0,705 s (0,567 đến 0,796) |
| Đo lặp riêng, Python 3.11.18 do uv cài | 5 x 3 | 1.029 (895 đến 1.123) | 713,7 s (696,2 đến 764,4) | 0,686 s (0,680 đến 0,794) |

Trong từng cặp cùng phiên, cùng vòng, bản Python của tác giả làm tỉ số tăng 1,33 lần (1,15 đến 1,37), cùng hướng ở cả 4 phiên. Phần tăng đến từ RDFValidator chậm đi; framework gần như không đổi. Vì vậy bản Python là một nguyên nhân thật của chỗ lệch ở tỉ số. Hai bản khác nhau cả số phiên bản, trình biên dịch và cờ biên dịch, nên không quy cho riêng yếu tố nào. Tính theo giây thì RDFValidator trên Kaggle với bản của tác giả lại xa mốc 793,9 s hơn. Hai đợt uv (1.163 và 1.029) dùng hai vòng đo khác nhau và chúng tôi chưa rõ vì sao chúng lệch nhau, nên không gộp chúng. Số liệu: `results/chung_minh/kaggle/`, chép từ log của từng phiên.

**Một yếu tố của môi trường đã được kiểm chứng: trang nhớ lớn.** Log của tác giả ghi nhân `6.1.0-26-amd64` của Debian 12. Gói nhân đó đặt THP là `always`, còn Ubuntu của GitHub đặt `madvise`. Đo xen kẽ 4 vòng trên hai máy: bật `always` thì framework nhanh hơn 15% (Xeon 8573C) và 19% (EPYC 7763) ở 343.552 dòng, còn RDFValidator đổi dưới 1,5% ở 85.888 dòng. Vì vậy tỉ số phụ thuộc cả cấu hình hệ điều hành. Nếu tác giả giữ mặc định của Debian thì EPYC 7763 cho tỉ số cao hơn của họ, còn các máy Xeon cho gần hơn. Máy của họ thật sự đặt thế nào thì không kiểm tra được.

**Lần đo chính thức, chấm theo tiêu chí viết trước.** "Tương đương" nghĩa là giá trị của bài báo nằm giữa lần chạy thấp nhất và cao nhất trên ít nhất một loại máy; mỗi dòng có thể đạt trên một loại máy khác nhau. Khoảng càng rộng thì mức này càng dễ đạt, nên cần đọc cùng trung vị.

| Con số | Bài báo | GitHub Linux | Intel thế hệ 8 | Intel thế hệ 8, Linux | Mức | Loại máy khớp nhất, trung vị lệch |
|---|---|---|---|---|---|---|
| Hình 14b, RDFValidator, 343.552 dòng | 793,9 s | 534,0 s (425,1 s đến 723,6 s, 27 lần) | 1.347,5 s (992,9 s đến 2.028,4 s, 9 lần) | không đo | **Chưa khớp** | GitHub Linux, −33% |
| Hình 14b, framework, 343.552 dòng | 0,445 s | 0,375 s (0,250 s đến 0,396 s, 27 lần) | 1,030 s (0,704 s đến 2,645 s, 9 lần) | không đo | **Gần** | GitHub Linux, −16% |
| Hình 14b, nhanh hơn bao nhiêu lần, 343.552 dòng | 1.782 lần | 1.694 lần (1.350 lần đến 1.878 lần, 27 lần) | 1.248 lần (558 lần đến 2.882 lần, 9 lần) | không đo | **Tương đương** | GitHub Linux, −5% |
| Hình 14b, tỉ lệ thời gian SHACL, 343.552 dòng | 69,7% | 69,8% (67,1% đến 70,9%, 27 lần) | 67,5% (57,6% đến 72,1%, 9 lần) | không đo | **Tương đương** | GitHub Linux, +0% |
| Hình 14b, framework, 21.987.328 dòng | 27,6 s | 24,7 s (17,2 s đến 26,0 s, 27 lần) | 112,8 s (65,7 s đến 213,6 s, 9 lần) | không đo | **Gần** | GitHub Linux, −10% |
| Hình 14b, hệ số góc của RDFValidator, mọi cỡ | 0,993 | 1,014 (1,001 đến 1,032, 27 lần) | 1,012 (0,954 đến 1,040, 9 lần) | không đo | **Tương đương** | Intel thế hệ 8, +2% |
| Hình 14b, hệ số góc của framework, mọi cỡ | 0,699 | 0,742 (0,714 đến 0,762, 27 lần) | 0,762 (0,746 đến 0,826, 9 lần) | không đo | **Tương đương** | GitHub Linux, +6% |
| Hình 14c, 30 data product, 3 policy | 30,7 s | 21,6 s (17,6 s đến 26,6 s, 3 lần) | 52,4 s (37,1 s đến 67,8 s, 2 lần) | không đo | **Chưa khớp** | GitHub Linux, −30% |
| Hình 14c, 60 data product, 6 policy | 129,5 s | 89,3 s (73,9 s đến 107,2 s, 3 lần) | 201,4 s (154,6 s đến 248,3 s, 2 lần) | không đo | **Chưa khớp** | GitHub Linux, −31% |
| Hình 14c, 90 data product, 9 policy | 307,8 s | 225,7 s (179,7 s đến 247,5 s, 3 lần) | 458,1 s (454,5 s đến 461,6 s, 2 lần) | không đo | **Chưa khớp** | GitHub Linux, −27% |
| Hình 14a, planner mỗi policy (trung vị) | 597 ms | 435 ms (253 ms đến 437 ms, 3 lần) | 989 ms (821 ms đến 1.102 ms, 3 lần) | không đo | **Chưa khớp** | GitHub Linux, −27% |
| Bảng 2, số mẫu policy chạy được (mã đã sửa ba lỗi) | 5 | 5: 3 lần | không đo | không đo | **Trùng** | GitHub Linux, 3/3 lần giống |
| Hình 12, DP2 với P1 | false | false: 3 lần | không đo | không đo | **Trùng** | GitHub Linux, 3/3 lần giống |
| Hình 13a, DP1 với P2: mã 21/11/2024, dữ liệu gốc | false | true: 19 lần; không ghi báo cáo: 11 lần | không đo | không đo | **Chưa khớp** | GitHub Linux, 0/30 lần giống |
| Hình 13a, DP1 với P2: mã 21/11/2024, dữ liệu nhân bản 16 lần | false | không ghi báo cáo: 12 lần; false: 18 lần | không đo | không đo | **Trùng một phần** | GitHub Linux, 18/30 lần giống |
| Hình 13a, DP1 với P2: mã 24/11/2024, dữ liệu nhân bản 16 lần | false | true: 30 lần | không đo | không đo | **Chưa khớp** | GitHub Linux, 0/30 lần giống |
| Hình 13b, hàm in trên hình | count()/len()*100 | có trong kết quả: 3 lần | không đo | không đo | **Trùng** | GitHub Linux, 3/3 lần giống |
| Cỡ bị hỏng, RDFValidator (dòng) | 687.104 | 687.104: 1 lần | không đo | không đo | **Trùng** | GitHub Linux, 1/1 lần giống |
| Cỡ bị hỏng, framework (dòng) | 43.974.656 | 43.974.656: 1 lần | không đo | không đo | **Trùng** | GitHub Linux, 1/1 lần giống |

- **Máy Intel thế hệ 8 (macOS):** cùng thế hệ CPU với laptop của tác giả nhưng dao động rất mạnh (tỉ số từ 558 đến 2.882 lần trong 9 lần chạy), nên chúng tôi không dùng nó làm bằng chứng. Chậm hơn bài báo khoảng 1,7 lần ở RDFValidator và 1,5 lần ở Hình 14c.
- **Máy ảo Linux trên máy Intel đó:** quá chậm để dùng. Lần chạy duy nhất của framework mất 6,7 s ở 343.552 dòng và 3.372 s ở 21.987.328 dòng (bài báo 0,445 và 27,6 s), và RDFValidator chưa xong khi hết giới hạn 260 phút. Tệp thô: `results/chung_minh/may_ao/`. Hình 14a mất trung vị 2.156 ms mỗi policy (1.308 đến 4.975). Hình 14c mất 158 và 199 s ở 30 data product, 801 và 881 s ở 60, 2.001 s ở 90; lượt thứ hai bị dừng sau mốc 70 vì hết giờ. Như vậy máy ảo chậm hơn bài báo khoảng 3,6 đến 6,8 lần. Lần chạy có bật trang nhớ lớn chưa có kết quả lúc 21h00 ngày 29/12/2026.
- **Hình 14a** chưa khớp ở mọi loại máy: máy Linux của GitHub nhanh hơn bài báo khoảng 17% đến 58% (trung vị từng máy, tính cả 12 máy đo thêm bên dưới), máy macOS chậm hơn khoảng 1,7 lần. Riêng Kaggle A (đo ngày 24/12) cho 538 đến 642 ms, gần bài báo nhất, nhưng Kaggle A lại lệch ở các hình khác.

**Đi tìm nguyên nhân của Hình 14a.** Trên EPYC 7763, Hình 14c lệch 2% đến 4% mà Hình 14a lệch 22% đến 26%, nên tốc độ máy không đủ để giải thích. Ba giả thuyết được viết trước, rồi đo xen kẽ 10 vòng trên 12 máy, mỗi lần một tiến trình mới (`e34_fig14a_conditions.py`, `e35_fig14a_effects.py`, `results/chung_minh/fig14a_conditions_effects.csv`):

| Giả thuyết | Thời gian planner thay đổi thế nào, trung vị (thấp nhất đến cao nhất) | Kết luận |
|---|---|---|
| Lần chạy đầu của tiến trình chậm hơn; tác giả chỉ chạy một lần | lần sau bằng 0,93 lần đầu (0,89 đến 0,99) | Khoảng 7% trên GitHub, không lặp lại trên Kaggle (xem dưới); không đủ |
| Đồ thị lúc đo lớn hơn bản công bố | đồ thị 16/12/2024, nhiều bộ ba hơn 1,5 lần: 1,01 (0,99 đến 1,03); 24/11/2024: 0,90 (0,85 đến 0,94); 21/11/2024: 0,94 (0,85 đến 1,01) | Không phải |
| Trang nhớ lớn như Debian 12 | 1,01 (0,99 đến 1,03) | Không phải |

**Phép đo độc lập trên Kaggle** (một phiên, Xeon 2,20 GHz, Python 3.11.18, 8 vòng, quy tắc viết trước: có tác dụng khi từ 1,10 lần và 6/8 vòng cùng chiều) cho cùng kết luận về đồ thị: bản 16/12/2024 bằng 1,005 lần bản công bố, thêm 5 lượt kế hoạch thừa 1,017 lần, thêm 20 lượt (nhiều bộ ba gấp 4,3 lần) 1,008 lần. Riêng về lần chạy đầu thì hai nơi khác nhau: trên GitHub lần đầu chậm hơn các lần sau khoảng 7%, trên Kaggle không thấy khác (0,996 lần, từ 0,98 đến 1,08). Phép đo này chỉ bấm giờ bước lập kế hoạch và không nạp môi trường pycaret, nên chỉ dùng tỉ số, không so số mili giây với Hình 14a. Số từng vòng, chép từ bản tóm tắt của phiên vì bảng thô 576 lần đo chưa tải về: `results/chung_minh/kaggle/fig14a_do_thi_29-12.csv`. Quy tắc, mã đo và bản tóm tắt: `hinh14a_quy_tac.md`, `hinh14a_script.ipynb`, `hinh14a_ket_qua.md` trong cùng thư mục.

Số chính, lần chạy đầu trên bốn máy EPYC 7763, có trung vị 467 ms (451 đến 498), thấp hơn 22% so với 597 ms của bài báo. Tiêu chí 5% **không đạt**. Con số này khác các số 463, 442, 443 ms ở bảng đầu trang vì hai phép đo khác nhau: ở đây là bốn máy khác và chỉ lấy lần chạy đầu của mỗi tiến trình mới, còn ở bảng đầu trang là ba máy xác nhận, lấy trung vị 10 lần chạy liền trong một tiến trình, nên phần lớn là các lần chạy sau, vốn nhanh hơn. Nguyên nhân của phần còn lại chưa biết. Tác giả chỉ chạy một lần, và log của họ trong tháng 12/2024 ghi RAM đã dùng 84% và 92%, nên máy đang bận là một khả năng, nhưng chúng tôi không kiểm tra được.
- **Bảng 2:** cả 5 mẫu policy chạy được trong cả 3 lần. So với kết luận in trong `demo.ipynb` của tác giả, sáu cặp data product và policy trùng 3/3 lần, riêng p1v2 trùng 2/3 lần: mã của policy này chia dữ liệu và dựng rừng ngẫu nhiên mà không cố định hạt giống.
- **Hình 13b:** chữ "Trùng" ở bảng trên là cho truy vấn trong `demo.ipynb`. Truy vấn in ngay trên hình của bài báo trả về 0 dòng trên cả 3 máy.
- **Chế độ trang nhớ lớn** không được lưu ở 9 máy chính thức và 3 máy EPYC 7763. Chúng tôi suy ra là `madvise` vì đó là mặc định của Ubuntu, và hai máy cùng loại trong phép thử xen kẽ ghi lại đúng mặc định này.
- **Bản Python trên máy macOS** là bản của python.org, không phải bản dựng giống của tác giả. Đó là thêm một lý do không dùng máy này làm bằng chứng.
- **Một lần chạy Hình 14b nằm ngoài 27 lần:** phép thử tìm cỡ dữ liệu làm hỏng chương trình (`tho/gioi-han`, EPYC 9V45) cũng đi qua 343.552 dòng và cho 1.758 lần. Lần này không được cộng vào trung vị vì mục đích đo khác.
- **Hình 13a:** false chỉ xuất hiện khi chạy mã ngày 21/11/2024 trên dữ liệu nhân bản 16 lần (18/30 lần; 12 lần còn lại không ghi báo cáo). Trên dữ liệu gốc không lần nào false.

Tính lại: `scripts/e29_verdicts.py`, `e31_every_point.py`, `e33_added_runs.py`, `e30_figures.py`.

## Các lần đo trước 29/12: kết quả đã tương đương bài báo chưa?
- **Tương đương về kết luận và xu hướng, trừ Hình 13a.** Framework nhanh hơn RDFValidator khoảng 1.000 đến 1.690 lần tuỳ máy (bài báo 1.782 lần; gần nhất là 1.688 lần, trên một máy GitHub); hai bên dừng ở đúng các cỡ dữ liệu như tác giả; số phép toán ở Hình 14c khớp 100/100 điểm; tỉ lệ thời gian SHACL là 68% đến 73% khi dùng Python như tác giả (container 68,4% đến 69,6%, bốn máy GitHub 71,8% đến 73,0%; CSV của tác giả: 69,7%).
- **Số giây tuyệt đối khác, và khác theo máy.** Với framework, planner và Hình 14c, số của bài báo nằm trong khoảng giữa máy nhanh nhất và máy chậm nhất của chúng tôi. RDFValidator của bài báo (793,9 s) cao hơn các số trong bảng, nhưng cùng mã đó mất 814,4 s ở một phiên Kaggle khác và 1.011,0 s trên container ngày 26/12.
- **Khi đo mọi phần xen kẽ trong cùng một buổi (26/12), sáu tỉ lệ giữa các phần bằng 0,84 đến 1,17 lần bài báo.** Riêng tỉ lệ chính ở 343.552 dòng vẫn thấp hơn: khoảng 1.400 lần, bài báo 1.782 lần. Trên ba máy GitHub dùng CPU AMD EPYC 9V74 (27/12), tỉ lệ này là 1.600, 1.611 và 1.688 lần.
- **Kết luận chưa khớp:** Hình 13a, nếu chạy trên dữ liệu gốc. Ngoài ra, hai nhận định của bài không đúng với chính số liệu của tác giả: RDFValidator tăng tuyến tính chứ không theo hàm mũ, và cột Executor ở Hình 14a đo một lệnh rỗng.

## Bảng các chỗ lệch
"Đã kiểm chứng" nghĩa là đã chạy thử hoặc tính lại từ tệp của tác giả. "Suy luận" nghĩa là phù hợp với số liệu nhưng không thử trực tiếp được.

| Chỗ lệch | Lệch bao nhiêu | Nguyên nhân | Loại | Bằng chứng | Mức chắc chắn |
|---|---|---|---|---|---|
| Hình 14b, thời gian RDFValidator | 0,45 đến 1,27 lần bài báo (0,84 lần trên EPYC 7763) | Tác giả dùng một bản Python chạy chậm hơn, và máy của họ khác máy của chúng tôi. | cách cài đặt và phần cứng | Bản Python dựng lại làm RDFValidator chậm thêm khoảng 22% ở 85.888 dòng, trung vị 5 lần đo xen kẽ. Cùng các hàm gốc, đổi máy hoặc buổi đo thì ra từ 358 đến 1.011 s | Bản Python chậm hơn: đã kiểm chứng. Tác giả dùng nó khi đo, và phần lệch còn lại do máy: suy luận |
| Hình 14b, thời gian framework | 0,56 đến 1,6 lần ở cỡ lớn | Máy khác nhau. | phần cứng | Đổi bản Python hay thư viện không làm thay đổi thời gian ở cỡ lớn (lệch dưới 4%). Bài báo (27,6 s) nằm giữa container (23,5 s) và Kaggle (34,1 và 44,3 s) | Không do phần mềm: đã kiểm chứng. Do máy: suy luận |
| Hình 14b, framework nhanh hơn bao nhiêu lần | Các máy Linux trước 29/12: 1.004 đến 1.688 lần. Lần đo chính thức trên máy GitHub: trung vị 1.694 (1.350 đến 1.878). Kaggle 29/12: trung vị 1.511 với Python của tác giả. Bài báo 1.782 | Mỗi loại CPU làm hai phần nhanh chậm khác nhau, trang nhớ lớn làm riêng framework nhanh hơn 15% đến 19%, và bản Python của tác giả làm riêng RDFValidator chậm hơn. | cách cài đặt và phần cứng | Riêng các lần đo của chúng tôi đã chênh nhau 1,7 lần. Cùng bản Python, cùng mã: bốn máy Linux của GitHub cho từ 1.412 đến 1.688 lần. Đo lại trong một buổi ở đủ cỡ (UDF trước và sau RDFValidator): 1.404 lần | Tỉ số đổi theo máy và theo cấu hình bộ nhớ: đã kiểm chứng. EPYC 7763 cho lại con số của bài báo, xác nhận trên 3 máy mới. Cấu hình thật của máy tác giả: không biết |
| Hình 14a, thời gian planner | 244 đến khoảng 825 ms trên các máy Linux, bài báo 526 đến 616 ms | Máy khác nhau, và một phần chưa rõ. Máy của tác giả có thể còn đang bận. | phần cứng, một phần chưa biết | Kaggle A cho 538 đến 642 ms với cùng mã, container ngày 26/12 cho 761 đến 825 ms. Tỉ lệ giữa planner và Hình 14c, đo cùng buổi, bằng 0,98 đến 1,09 lần bài báo. Log của tác giả ngày 9 và 13/12/2024 ghi RAM đã dùng 84% và 92%; hình được thêm ngày 23/12 | Mã giống hệt: đã kiểm chứng. Do máy: suy luận |
| Hình 14c, planner tháng 11/2024 | 0,96 đến 0,98 lần ở 30, 60, 90 DP trên EPYC 7763; các máy khác 0,61 đến 1,20 lần ở các mốc 10, 20, ... 100 DP (1,09 đến 1,31 lần trên cả 91 điểm có policy của Kaggle); 1,3 đến 1,6 lần ở 10 và 20 DP ngày 26/12 | Máy khác nhau. | phần cứng | Số phép toán khớp 100/100, và tỉ lệ gần như không đổi theo cỡ trên Kaggle. Bài báo nằm giữa container và Kaggle | Khối lượng việc giống nhau: đã kiểm chứng. Do máy: suy luận |
| Hình 14c, planner hiện tại | 1,33 đến 2,6 lần | Tác giả sửa planner sau khi đo: thêm luật và sao chép đồ thị cho mỗi policy. | phiên bản mã | Trên cùng máy, planner hiện tại chậm hơn planner cũ 1,7 đến 2,2 lần | Đã kiểm chứng |
| Hình 13a, P2 trên DP1 | true, bài báo false | Hình không khớp với dữ liệu và mã đã công bố: cột Age không thiếu giá trị nào, nên đạt ngưỡng 99%. | bài báo và mã công bố không khớp | 280 lần chạy trên 8 phiên bản mã, không lần nào false. Đổi sang cột thật sự thiếu dữ liệu thì mã và truy vấn của Hình 13a trả false như phải có (mục 3 bên dưới). Mã cũ ngày 21/11/2024 có hàm đếm sai, nên trả false khi dữ liệu bị nhân bản tới 10.736 dòng, và ghi false vào đồ thị (mục 3) | Trên dữ liệu gốc không ra false, và cơ chế sinh false ở mã cũ: đã kiểm chứng. Hình lấy từ đồ thị cũ đó: suy luận |
| Hình 13b, truy vấn in trong bài | 0 dòng | Truy vấn in trong bài khác truy vấn trong mã. | lỗi in của bài báo | Truy vấn trong `demo.ipynb` trả về đúng hàm như hình | Đã kiểm chứng |
| Tỉ lệ thời gian SHACL "khoảng 75%" | 62% đến 73% | Câu chữ trong bài cao hơn số liệu của chính tác giả. | bài báo | CSV của tác giả cho 69,7% ở cỡ cuối | Đã kiểm chứng |
| Cỡ dữ liệu ban đầu | 671, bài báo ghi 672 | CSV có 671 dòng dữ liệu và 1 dòng tiêu đề; có lẽ bài đếm cả dòng tiêu đề. | bài báo | CSV kết quả của tác giả cũng bắt đầu từ 671 | 671 là đúng: đã kiểm chứng. Do dòng tiêu đề: suy luận |
| RDFValidator qua được 687.104 dòng trong một lần chạy Kaggle | bài báo hỏng ở cỡ này | Script của chúng tôi giải phóng đồ thị cũ, và máy đó nhiều RAM hơn. | cách đo | Script gốc trên máy 15,7 GB RAM hỏng đúng ở 687.104 dòng | Script gốc hỏng đúng cỡ: đã kiểm chứng. Lý do lần kia qua được: suy luận |
| Bảng 2, p1v2 và p5 với mã gốc | p1v2 hỏng mọi lần, p5 hỏng khoảng một nửa | Mã công bố có lỗi: thiếu lệnh import và trùng mã định danh. | lỗi mã công bố | Sửa ba lỗi trong mã thì 5/5 mẫu policy chạy được | Đã kiểm chứng |

## Vì sao số giây khác bài báo
Giả thuyết ban đầu là "CPU khác nhau", tức mọi phần chậm đi cùng một tỉ lệ. **Giả thuyết này không đủ.** Trên Kaggle A, RDFValidator bằng 0,96 lần bài báo còn UDF bằng 1,50 lần (trung vị các cỡ từ 5.368 dòng). Chúng tôi đã thử từng nguyên nhân có thể:
- **Thư viện: không phải nguyên nhân.** Chạy với các gói đúng phiên bản trong `requirements.txt` của tác giả, kể cả những gói trước đây chưa khớp. Các bước rdflib, pySHACL và planner lệch khoảng 3% trở xuống, UDF khoảng 5% trở xuống (`cause_package_pins.jsonl`).
- **Bản Python: là một phần nguyên nhân.** Log pycaret của tác giả (`DataProductLayer/DataProduct3/Code/logs.log`, commit `9918558`) ghi `3.11.9 (main, Nov 10 2011, 15:00:00) [GCC 13.2.0]` và `Linux-6.1.0-26-amd64-x86_64-with-glibc2.38`. Ngày biên dịch lạ đó là mốc thời gian cố định của Freedesktop SDK, nền của các ứng dụng Flatpak. Bản SDK 23.08.17 có đúng Python 3.11.9, GCC 13.2.0 và glibc 2.38. Công thức biên dịch của nó không bật tối ưu PGO. Chúng tôi dựng lại theo công thức đó (với GCC 13.3) rồi đo xen kẽ với Python hệ thống:

| Bước | Python như tác giả so với Python hệ thống |
|---|---|
| SHACL (pySHACL) | chậm hơn 21% đến 28% |
| CSV sang RDF (rdflib) | chậm hơn 7% đến 12% |
| Planner, một policy | chậm hơn 8% |
| Hình 14c, 30 và 60 DP (2 lần mỗi bản) | chậm hơn 42% và 17%; hai lần đo lệch nhau nhiều nên chỉ cho biết hướng |
| UDF pandas, từ 42.944 dòng | không đổi (lệch dưới 2%) |

- **Phần còn lại.** Với Python như tác giả, container chạy bằng 0,66 lần bài báo ở RDFValidator, 0,68 lần ở Hình 14c và 0,75 lần ở UDF (trung vị), tức các phần đã lệch gần đều nhau. Phần lệch này phù hợp với việc máy của tác giả (laptop i5-8350U, ra mắt năm 2017) chậm hơn, nhưng chúng tôi không có máy đó để thử.
- **Thử một hệ số máy duy nhất** (`scripts/e15_one_machine_factor.py`, `cause_one_machine_factor.csv`). Lấy hệ số chỉ từ Hình 14c (trung vị bài báo / chúng tôi), rồi nhân vào các phép đo khác, không chỉnh gì thêm. Số sau khi nhân là phép tính để kiểm tra giả thuyết, không phải kết quả đo.

| Phép đo, sau khi nhân hệ số, so với bài báo | Container, Python như tác giả (hệ số 1,480) | Kaggle A (hệ số 0,849) |
|---|---|---|
| RDFValidator, 21.472 / 85.888 / 343.552 dòng | 0,91 / 0,98 / 1,00 | 0,81 / 0,81 / 0,78 |
| UDF, 343.552 / 21.987.328 dòng | 1,24 / 1,26 | 1,30 / 1,36 |
| Planner, một policy (bài báo đọc từ hình, khoảng 0,6 s) | 0,70 | 0,78 |

  Trên container, một hệ số giải thích được Hình 14c và RDFValidator, nhưng không giải thích được UDF và planner. Trên Kaggle nó không khớp phép đo nào. Vì vậy "máy chậm hơn một tỉ lệ cố định" chỉ là lời giải thích một phần.
- **Đo xen kẽ trong cùng một buổi (26/12).** Các phép đo trước được chạy vào những lúc khác nhau, trong khi máy đám mây có thể đổi máy chủ giữa hai buổi: ngày 26/12 planner chậm hơn ngày 25/12 khoảng 2,5 đến 3 lần, dù mã và bản Python không đổi. Vì vậy chúng tôi đo planner, RDFValidator, UDF và Hình 14c lần lượt theo vòng, trong hai buổi độc lập (`scripts/e18_interleaved.sh`, `e19_ratios_between_workloads.py`, `interleaved_*.jsonl`, `cause_ratios_between_workloads.csv`). Mỗi ô là tỉ lệ giữa hai phần, chia cho tỉ lệ tương ứng của bài báo; 1,00 là trùng. Buổi 1 có 6 vòng, vòng cuối bị cắt do hết giờ nên thiếu UDF và Hình 14c; buổi 2 có 4 vòng. Lấy trung vị mọi vòng, không bỏ vòng nào.

| Tỉ lệ giữa hai phần | Bài báo | Buổi 1 | Buổi 2 | Container 25/12 (không xen kẽ) | Kaggle A (không xen kẽ) |
|---|---|---|---|---|---|
| Hình 14c ở 10 DP / planner | 6,03 | 1,06 | 1,08 | 1,36 | 1,20 |
| Hình 14c ở 20 DP / planner | 24,80 | 0,98 | 1,09 | 1,31 | 1,17 |
| RDFValidator 10.736 dòng / planner | 38,83 | 0,96 | 0,92 | 1,35 | 1,01 |
| RDFValidator 10.736 dòng / UDF 343.552 dòng | 52,03 | 1,17 | 0,87 | 0,76 | 0,62 |
| Hình 14c ở 20 DP / UDF 5.496.832 dòng | 2,24 | 1,03 | 1,17 | 0,75 | 0,66 |
| RDFValidator 10.736 dòng / Hình 14c ở 20 DP | 1,57 | 0,99 | 0,84 | 1,03 | 0,87 |

  Kết luận: cùng mã, tỉ lệ giữa các phần vẫn đổi theo máy và buổi đo, và mức đổi đó đủ lớn để bao phần lệch 24% đến 30% của UDF và planner ở bảng trên. Không cần giả định mã của tác giả khác mã đã công bố. **Giới hạn:** máy hôm đó dao động mạnh (từng vòng lệch nhau tới khoảng 2 lần), các cỡ dữ liệu ở đây nhỏ, và số giây tuyệt đối vẫn khác: buổi 1 và 2 chậm hơn bài báo khoảng 1,1 đến 1,6 lần.
- **Tỉ lệ chính ở đủ 343.552 dòng, trong một buổi** (`scripts/e20_headline_interleaved.sh`, `interleaved_headline.jsonl`). RDFValidator 1.011,0 s (một lần chạy; chuyển sang RDF 316,4 s, SHACL 694,6 s, tức 68,7%), UDF trung vị 0,720 s (18 lần, trước và sau), tức nhanh hơn **1.404 lần**. Bài báo: 1.782 lần. Đo cùng buổi không đưa số này lại gần bài báo hơn.
- **Laptop chậm dần khi chạy lâu: bị loại.** Nếu đúng, tỉ lệ bài báo / chúng tôi phải tăng theo thời gian chạy. Số liệu của tác giả cho thấy ngược lại: với RDFValidator tỉ lệ giảm từ 1,93 ở 671 dòng xuống 1,49 ở 343.552 dòng, với UDF giảm từ 2,16 xuống 1,17.
- **Giới hạn.** Log trên ghi ngày 9 và 13/12/2024, còn Hình 14b và 14c được đo trong tháng 11/2024. Notebook tháng 10/2024 của tác giả cũng ghi Python 3.11.9, nên nhiều khả năng họ dùng cùng một bản, nhưng log của chính các lần đo không ghi bản Python. Cùng một container cũng dao động tới khoảng 20% giữa các buổi đo, nên mức chậm do Python chỉ được tính từ các lần đo xen kẽ trong cùng buổi.

Tính lại: `scripts/e13_cause_table.py`; số liệu: `cause_ratios_to_paper.csv`, `cause_python_builds*`, `runs_authors_python/`. Dựng bản Python: `scripts/e11_build_python.sh`.

## Đo trên loại máy khác (27/12/2026)
Các lần đo trước đều chạy trên máy đám mây dùng CPU Xeon đời cũ. Để biết phần lệch có phải do máy không, chúng tôi chạy cùng một script (`scripts/e21_other_machine.py`) trên 5 máy của GitHub Actions và một laptop. Mỗi máy đo tất cả các phần trong một buổi, mỗi lúc một tiến trình: planner 10 lần, rồi ở mỗi cỡ UDF 3 lần, RDFValidator 1 lần, UDF 3 lần, cuối cùng planner 10 lần. Bốn máy Linux dùng bản Python dựng lại như tác giả; máy Windows và laptop dùng bản Python 3.11.9 cho Windows. Mọi lần đo đều được giữ, không lần nào hỏng.

Framework nhanh hơn RDFValidator bao nhiêu lần (thời gian RDFValidator chia cho trung vị 6 lần UDF):

| Số dòng | Bài báo | GitHub 1 (Intel) | GitHub 2 (AMD) | GitHub 3 (AMD) | GitHub 4 (AMD) | GitHub Windows | Laptop, phiên 1 | Laptop, phiên 2 |
|---|---|---|---|---|---|---|---|---|
| 671 | 49 | 51 | 51 | 52 | 52 | 42 | 44 | 51 |
| 1.342 | 93 | 91 | 91 | 95 | 89 | 75 | 76 | 95 |
| 2.684 | 173 | 166 | 147 | 170 | 173 | 140 | 138 | 157 |
| 5.368 | 363 | 297 | 297 | 285 | 294 | 252 | 291 | 262 |
| 10.736 | 671 | 490 | 520 | 510 | 500 | 427 | 477 | 458 |
| 21.472 | 934 | 688 | 714 | 738 | 734 | 651 | 625 | 600 |
| 42.944 | 1.259 | 940 | 995 | 1.026 | 1.019 | 872 | 794 | 799 |
| 85.888 | 1.152 | 1.065 | 1.146 | 1.174 | 1.164 | 1.121 | không đo | không đo |
| 171.776 | 1.702 | 1.286 | 1.495 | 1.480 | 1.533 | 1.280 | không đo | không đo |
| 343.552 | 1.782 | 1.412 | 1.600 | 1.688 | 1.611 | 1.425 | không đo | không đo |

Ở cỡ lớn nhất mà mỗi máy đo (trong ngoặc: so với bài báo):

| Máy | Số dòng | RDFValidator | UDF, trung vị | Tỉ lệ SHACL | Planner mỗi policy |
|---|---|---|---|---|---|
| GitHub 1, Intel Xeon 8573C | 343.552 | 573,2 s (0,72 lần) | 0,406 s (0,91 lần) | 72,3% | 473 ms |
| GitHub 2, AMD EPYC 9V74 | 343.552 | 498,5 s (0,63 lần) | 0,312 s (0,70 lần) | 71,9% | 396 ms |
| GitHub 3, AMD EPYC 9V74 | 343.552 | 538,8 s (0,68 lần) | 0,319 s (0,72 lần) | 73,0% | 431 ms |
| GitHub 4, AMD EPYC 9V74 | 343.552 | 494,2 s (0,62 lần) | 0,307 s (0,69 lần) | 71,8% | 384 ms |
| GitHub, Windows, AMD EPYC 9V45 | 343.552 | 357,9 s (0,45 lần) | 0,251 s (0,56 lần) | 69,0% | 280 ms |
| Laptop i3-1115G4, phiên 1 | 42.944 | 68,7 s (0,74 lần) | 0,087 s (1,17 lần) | 70,0% | 353 ms |
| Laptop i3-1115G4, phiên 2 | 42.944 | 57,6 s (0,62 lần) | 0,072 s (0,97 lần) | 71,6% | 331 ms |

- **Tỉ số này đổi theo máy:** với cùng mã và cùng cách dựng Python, bốn máy Linux cho từ 1.412 đến 1.688 lần. Ở lần đo này chỉ có một máy Linux dùng CPU Intel, và máy AMD chạy Windows cho 1.425 lần, nên chưa thể quy cho hãng CPU. Số gần bài báo nhất là 1.688 lần, thấp hơn 5%. Đây là một trong nhiều lần đo, không phải kết quả đại diện.
- **Vẫn chưa khớp hẳn:** ở 343.552 dòng, chưa máy nào vượt 1.782 lần. Từ 5.368 dòng trở lên, trung vị của tỉ số trên các máy bằng 0,66 đến 0,82 lần bài báo. Số của bài báo là từ một lần chạy.
- **Số giây:** cả 5 máy GitHub đều nhanh hơn máy của tác giả ở RDFValidator và planner; UDF nhanh hơn hoặc ngang (cao nhất 1,01 lần).
- **Giới hạn của laptop:** máy có 3,7 GB RAM, lúc đo chỉ trống 0,3 đến 1,2 GB và vẫn mở chương trình khác, nên chỉ đo tới 42.944 dòng. Số của laptop chỉ để tham khảo.

Số liệu thô: `gh_linux_*.jsonl`, `gh_windows_1.jsonl`, `other_machine_pc.csv`; bảng tính: `other_machines.csv` (`scripts/e26_compare_machines.py`).

## Kết quả so với bài báo
Bài báo dùng i5-8350U, 16 GB RAM. Ba máy chạy lại, đều 4 lõi:
- **Container**: máy ảo cloud 4 nhân, 15,7 GB RAM, đo ngày 25/12/2026, mỗi lúc chỉ một chương trình, bằng script gốc của Hình 14a và 14b (phần tính toán giữ nguyên, chỉ thay đường dẫn tuyệt đối trên máy tác giả). Hình 14c không có script gốc sinh ra lưới công bố, nên dùng script dựng lại từ các hàm của tác giả. Có hai cột:
  - **Python như tác giả**: bản Python 3.11.9 dựng lại theo dấu vết trong log của tác giả (xem "Vì sao số giây khác bài báo"), CPU Xeon 2.30 GHz. Đây là điều kiện sát bài báo nhất.
  - **Python hệ thống**: Python 3.11.18 của Ubuntu. **Đính chính:** README trước ghi CPU của cột này là Xeon 2.10 GHz. Thật ra máy ảo đã đổi CPU giữa hai ngày: 2.10 GHz ở các lần đo ngày 24/12, 2.30 GHz ở lần đo ngày 25/12 (tên CPU được ghi lúc kết thúc). Lượt 1 của Hình 14c thuộc ngày 24/12. Kết quả Bảng 2, Hình 12 và Hình 13a cũng đo ngày 24/12.
- **Kaggle A**: notebook `fdatavalidation-full-cpu`, Xeon 2.20 GHz, 31,3 GB RAM.
- **Kaggle B**: notebook `fdatavalidation-full`, Xeon 2.00 GHz, 31,3 GB RAM, có GPU T4. Bảng này chỉ gồm phần chạy trên CPU của máy đó.

Cả ba dùng Python 3.11, rdflib 7.0.0, pyshacl 0.25.0, pandas 2.2.2, numpy 2.1.0 (đúng `requirements.txt`). Riêng Hình 14a, Bảng 2, Hình 12 và Hình 13a dùng môi trường thứ hai có pycaret (cần cho p4), với pandas 2.1.4 và numpy 1.26.4.

| Thực nghiệm | Bài báo | Container, Python như tác giả | Container, Python hệ thống | Kaggle A | Kaggle B | Số lần chạy (container / mỗi máy Kaggle) |
|---|---|---|---|---|---|---|
| Hình 14b: RDFValidator, 343.552 dòng | 793,93 s | 534,4 s (522,3 / 534,4 / 543,1) | 501,2 s (483,0 / 501,2 / 516,5) | 731,3 s | 571,9 s | trung vị 3 / 1 |
| Hình 14b: tỉ lệ thời gian SHACL | "khoảng 75%" (số của tác giả: 69,7%) | 68,4% đến 69,6% | 62,4% đến 63,8% | 68,1% | 68,4% | 3 / 1 |
| Hình 14b: RDFValidator hỏng ở mức kế tiếp, 687.104 dòng | có | không thử | **có**, tiến trình bị hệ thống dừng vì hết RAM | không thử | không thử | 1 |
| Hình 14b: UDF, 343.552 dòng | 0,445 s | 0,372 s (0,339 / 0,372 / 0,381) | 0,417 s (0,409 / 0,417 / 0,430) | 0,684 s | 0,569 s | trung vị 3 |
| Hình 14b: UDF, 21.987.328 dòng | 27,58 s | 23,5 s (22,6 / 23,5 / 26,2) | 26,0 s (25,1 / 26,0 / 27,3) | 44,3 s | 34,1 s | trung vị 3 |
| Hình 14b: framework dừng ở 43.974.656 dòng | có (log của tác giả) | không thử | **có**, hết bộ nhớ | không thử | không thử | 1 |
| Hình 14b: lập kế hoạch + dịch + UDF, 343.552 / 21.987.328 dòng | không có số riêng | không đo | 0,84 / 27,1 s (đo ngày 24/12, script của chúng tôi) | 1,60 / 45,2 s | 1,34 / 34,9 s | trung vị 3; trên Kaggle, phần lập kế hoạch và dịch đo 1 lần |
| Hình 14b: framework nhanh hơn RDFValidator, 343.552 dòng, chỉ UDF | 1.782 lần | 1.436 lần | 1.200 lần | 1.069 lần | 1.004 lần | |
| Hình 14a: planner mỗi policy | 526 đến 616 ms (đọc từ điểm ảnh của `policy_times.png`, sai số khoảng 1,6% mỗi điểm ảnh) | 271 đến 316 ms; 26/12: 761 đến 825 ms | 298 đến 405 ms | 538 đến 642 ms | 414 đến 455 ms | trung vị 10 |
| Hình 14a: "Executor" mỗi policy | khoảng 0,03 đến 0,05 ms | 0,03 ms | 0,03 ms | 0,04 ms | 0,03 ms | trung vị 10 |
| Hình 14c: 30 DP, 3 P, 180 OP | 30,7 s | 20,9 s (20,5 đến 23,0) | 21,9 s (20,1 đến 24,6) | 36,4 s | không đo tuần tự | trung vị 3 / 1 |
| Hình 14c: 60 DP, 6 P, 720 OP | 129,5 s | 94,6 s (87,9 đến 95,2) | 99,5 s (81,4 đến 99,8) | 155,2 s | không đo tuần tự | trung vị 3 / 1 |
| Hình 14c: 90 DP, 9 P, 1620 OP | 307,8 s | 203,4 s (201,5 đến 216,2) | 224,2 s (191,3 đến 264,3) | 361,1 s | không đo tuần tự | trung vị 3 / 1 |
| Hình 14c: 10, 20, ... 100 DP | `results.csv` | 0,61 đến 0,73 lần, trung vị 0,68 lần | 0,63 đến 0,78 lần, trung vị 0,73 lần | 1,09 đến 1,20 lần, trung vị 1,18 lần | không đo tuần tự | trung vị 3 / 1 |
| Hình 14c: tổng thời gian cả lưới 100 điểm | 11.690,1 s | không đo | không đo | 13.754,6 s, tức 1,18 lần | không đo tuần tự | 1 |
| Hình 14c: số OP trên cả lưới 100 điểm | `results.csv` | khớp 10/10 điểm đã đo | khớp 100/100 (lưới chạy song song trong `superseded_fig14c/`, chỉ dùng số OP) | khớp 100/100 | khớp 100/100 | 1 |
| Bảng 2: 5 mẫu policy, mã đã sửa 3 lỗi | 5/5 | không đo | 5/5 | 5/5 | 5/5 | 20 |
| Bảng 2: số lần hỏng với mã gốc, p1v2 / p5 | không ghi | không đo | 20/20 và 10/20 | 20/20 và 7/20 | 20/20 và 11/20 | 20 |
| Hình 12, Ví dụ 9: DP2 (DICOM), P1 | false | không đo | false | false | false | 20 |
| Hình 13a: DP1, P2 | false | không đo | **true** | **true** | **true** | 20 |

**Hình 14c trên Kaggle đã kiểm tra bằng tệp thô (25/12/2026).** Mọi số đọc từ log trước đây đều đúng. Nguồn: notebook `fdatavalidation-14c-tuantu-v3`, là phiên khác với `full-cpu` nhưng cùng loại CPU (Xeon 2.20 GHz), dùng đúng planner và `dp1.json` của commit `c5f519e`. Tổng thời gian các điểm đo là 17.247 s trong 17.344 s của cả notebook, nên các điểm chạy lần lượt, không chồng nhau. Trên 91 điểm có policy (từ 10 DP), tỉ lệ so với bài báo từ 1,09 đến 1,31 lần, trung vị 1,18 lần; chỉ điểm 13 DP vượt 1,25 lần. Bảng từng điểm: `results/fig14c_kaggle_sequential.csv`.

**Điểm hỏng ở Hình 14b giờ khớp bài báo.** `shacl_benchmark.py` gốc, chạy trên máy 15,7 GB RAM, bị hệ thống dừng ở 687.104 dòng. Log của nó kết thúc ngay sau dòng "Starting SHACL benchmark iteration 11, size: 687104", giống hệt log của tác giả. `framework_benchmark.py` gốc hết bộ nhớ ở 43.974.656 dòng (chúng tôi đặt giới hạn 15 GB cho cả hai script, để gần máy 16 GB của tác giả), cũng đúng mức log của tác giả dừng. Trước đó, trên Kaggle với giới hạn 15 GB, RDFValidator chạy qua được 687.104 dòng (1.757,6 s; cùng lần đó 343.552 dòng mất 814,4 s). Lý do có khả năng nhất: script của chúng tôi giải phóng đồ thị RDF của bước trước, còn script gốc giữ nó trong RAM; máy Kaggle cũng có nhiều RAM hơn (31,3 GB).

**Số đo container ngày 24/12 (điều kiện kém sát hơn), giữ trong `results/earlier_container_runs/`:** RDFValidator 552,7 và 635,2 s, đo khi có 2 đến 3 tiến trình khác chạy cùng; UDF 0,448 và 26,7 s với script của chúng tôi và mã hiện tại; planner 313 đến 349 ms; Hình 14c 24,6 / 99,5 / 264,3 s ở 30 / 60 / 90 DP, một lần mỗi điểm (lần này được tính vào trung vị 3 lần ở bảng trên).

**Đính chính ngày 24/12/2026.** Bản README trước ghi 25,3 / 110,0 / 249,4 s và trung vị 0,87 lần cho Hình 14c. Các số đó dùng `dp1.json` hiện tại (3 ánh xạ) thay vì bản tháng 11/2024 (2 ánh xạ), và chạy song song. Số liệu cũ, gồm cả lưới 100 điểm, nằm trong `results/superseded_fig14c/`. Cả lưới 100 điểm với cấu hình đúng đã được đo tuần tự trên Kaggle (cột Kaggle A ở bảng trên). Trong `kaggle/`, thời gian ở `fig14c*` của hai notebook `full`, `full-cpu` và mọi thời gian Hình 14c của `v3-14c` cũng đo khi 3 tiến trình chạy song song: số OP dùng được, thời gian thì không.

## Thiết lập trong bài báo và trong notebook
| Mục | Bài báo ghi | Notebook dùng | Khác? |
|---|---|---|---|
| Dữ liệu | UPENN-GBM, CSV và 1 tệp DICOM | cùng tệp trong repo | không |
| Cỡ dữ liệu | S0 = 672, S(n) = S0·2^n | 671·2^n, n = 0..15 | CSV có 671 dòng dữ liệu và 1 dòng tiêu đề; CSV kết quả của tác giả cũng bắt đầu từ 671 |
| Hình 14b, thời gian framework | gồm lập kế hoạch, dịch, chạy UDF | báo cáo cả tổng (`total_time`) và riêng UDF (`execution_time`) | script công bố chỉ đo UDF; 0,445 s và 27,58 s là số chỉ có UDF |
| Hình 14b, policy | không ghi | p2 (ví dụ chính), thêm p1, p3, p5 | script gốc lấy policy đầu tiên của một truy vấn không có thứ tự, nên không biết tác giả đo policy nào. Với bản mã ngày 24/11/2024, 100 lần chạy với hạt giống băm khác nhau chọn p1, p2, p3 và p4 lần lượt 19, 27, 29 và 25 lần (`fig14b_policy_picked_by_seed.csv`). Việc chọn policy chỉ làm trung vị đổi nhiều nhất 9%: đo xen kẽ 15 lần ở 343.552 dòng, trung vị từ 0,426 s (p2) đến 0,464 s (p3), trong khi từng lần chạy dao động từ 0,40 đến 0,57 s. Đây là số đo lại lúc 21h12 ngày 29/12/2026; lần đo trước cho khoảng hẹp hơn (4%) nhưng tệp số của nó bị rỗng do lỗi ghi tệp trong script, nên không dùng nữa (`scripts/e32_policy_picked.py`, `fig14b_policy_picked_times.csv`). Log của tác giả ghi ngày 24/11/2024, còn p1v2 được thêm ngày 15/12/2024, nên họ không thể đã đo p1v2 |
| RDFValidator | CSV sang RDF rồi SHACL | mã và shape của tác giả | không |
| Hình 14c | lưới DP và P, bảng 30/60/90 | 1 đến 100 DP, P = DP // 10, như `results.csv` | script công bố không sinh ra lưới này; dựng lại từ chính các hàm của tác giả, số OP khớp ở mọi điểm |
| Hình 14a, phiên bản mã | không ghi | bản hiện tại | không: phần được đo giống hệt commit `8326dc3` (commit thêm hình) |
| Hình 14b, phiên bản mã | không ghi | framework: commit `4819bfd`, bản cuối trước lúc tác giả đo (log 24/11/2024 23:03); RDFValidator: bản hiện tại | framework: `parser.py` ở commit này đọc tên thư mục luật cũ, nên phải thêm 2 liên kết tên. RDFValidator: phần được đo giống hệt commit `9918558` (commit thêm CSV) |
| Hình 14c, phiên bản planner | không ghi | commit `c5f519e` (commit thêm `results.csv`), kèm `dp1.json` của commit đó; so với bản hiện tại | xem mục dưới |
| Số lần lặp | không ghi | 1 đến 20, ghi trong bảng trên | |
| Mục 4.2.4 (EDC, FIWARE) | phân tích kiến trúc | không chạy | bài báo không có thực nghiệm ở mục này |

## Các điểm lệch và nguyên nhân đã kiểm chứng
1. **Hình 14c.** `results.csv` được thêm ngày 09/11/2024 và không thay đổi nữa, còn planner sau đó tăng từ 5 lên 7 luật SPARQL và sao chép cả đồ thị cho mỗi policy. Với đúng planner và `dp1.json` của commit đó, thời gian bằng khoảng 0,73 lần bài báo trên container với Python hệ thống, 0,68 lần với Python như tác giả (trung vị 3 lượt). Với planner hiện tại, đo một lần cùng buổi với lượt 1, thời gian là 40,8 / 187,5 / 529,3 s ở 30 / 60 / 90 DP, tức 1,33 / 1,45 / 1,72 lần bài báo, và 1,7 đến 2,0 lần planner cũ ở lượt 1. Con số "khoảng 1,9 lần bài báo" ở bản README trước được đo khi chạy song song, và cao hơn số đo tuần tự (ví dụ 249 s so với 187,5 s ở 60 DP). Số ánh xạ trong `dp1.json` không ảnh hưởng đáng kể: 3 ánh xạ cho 23,9 / 97,8 / 259,7 s, 2 ánh xạ cho 24,6 / 99,5 / 264,3 s.
   - **Trên Kaggle**, planner tháng 11/2024 chậm hơn bài báo 1,09 đến 1,20 lần ở các mốc 10, 20, ... 100 DP, còn container nhanh hơn. Tỉ lệ gần như không đổi theo cỡ, nên khối lượng việc giống nhau; phần lệch được phân tích ở mục "Vì sao số giây khác bài báo".
   - **Planner hiện tại trên Kaggle** mất 66,1 / 293,5 / 775,1 s ở 30 / 60 / 90 DP, chậm hơn planner cũ 1,72 lần ở 10 DP và tăng dần đến 2,19 lần ở 100 DP. Container cho cùng xu hướng: 1,66 / 1,88 / 2,00 lần ở 30 / 60 / 90 DP.
   - **Số chính xác của tác giả cho Hình 14a** (`scripts/e16_digitize_fig14a.py`, `e17_policy_times_versions.py`, `fig14a_digitized.csv`, `fig14a_versions_*.csv`). Bản hình ở commit `9918558` (16/12/2024) in sẵn số: 2.796,65 ms cho mọi policy của DP1 cộng lại (559 ms mỗi policy), và 604,91 ms cho P4. Chạy đúng script của commit đó trên container ngày 26/12 cho 4.164 ms và 790 ms (trung vị 10 lần, mỗi lần một tiến trình mới), tức chậm hơn 1,49 và 1,31 lần. Chuyển từ mã tháng 12/2024 sang mã hiện tại không làm thay đổi rõ rệt (713 đến 771 ms so với 761 đến 825 ms), nên phiên bản mã không phải nguyên nhân.
2. **Hình 14a, cột Executor.** `policy_times.py` truyền cả URI thay vì mã của policy checker, nên `translate()` không tìm thấy gì và trả về `None`. Số 0,03 ms là thời gian của lệnh rỗng. Sửa lại: dịch mất 22 đến 49 ms, chạy UDF 18 đến 285 ms (Kaggle A: 40 đến 85 ms và 33 đến 332 ms; Kaggle B: 32 đến 65 ms và 26 đến 257 ms). Planner vẫn chậm nhất, nhưng chênh lệch không phải 4 bậc độ lớn; với p4, chạy UDF (285 ms) gần bằng planner (292 ms).
3. **Hình 13a (P2 trên DP1: bài báo false, chạy lại true).** Đã dò toàn bộ lịch sử repo, 5 nhánh từ xa. Trên dữ liệu gốc, không bản mã, dữ liệu hay policy nào chạy ra false:
   - **Dữ liệu:** chỉ có 2 phiên bản CSV và 1 tệp Excel. Cột Age đủ 100% ở cả ba, nên 100 ≥ 99, 100 ≥ 99,9 và 100 > 99 đều là true.
   - **Policy:** mọi phiên bản của P2 đều dùng `gteq 99`. Bài báo in khác: `gt 99.0` (Hình 5d) và `gte 99.9` (Hình 13).
   - **Mã:** chạy P2 với 8 phiên bản mã chạy được (từ 10/2024 đến nay), 20 hash seed mỗi bản: 160/160 lần true. Đổi ngưỡng thành `gteq 99.9`: 40/40 true. Đổi thành `gt 99.0` hoặc `gte 99.9` như bài báo in: bản 10/2024 trả true, 7 bản sau trả `None` vì chưa cài hai toán tử này. Không lần nào false (`fig13a_history_all_versions.csv`, 280 lần). Năm bản mã khác không chạy được P2 từ trạng thái đã commit.
   - **Hàm đo:** mọi đoạn mã từng gắn với P2 trong 6 phiên bản `code_metadata.json` đều cho true hoặc báo lỗi trên cột Age.
   - **Output của tác giả:** mọi notebook `demo.ipynb` có in kết quả P2 đều in true.
   - **False của DP1 thuộc về P1:** chúng tôi đọc mọi đồ thị `.ttl` và notebook trong toàn bộ lịch sử repo rồi lần từ báo cáo ngược về policy. Trong các đồ thị có P2, P2 luôn là true (hoặc 100.0 ở các bản đầu), còn false trên DP1 là của P1 và P1v2 (quyền riêng tư), trừ đồ thị nêu ở ý sau. Hình 13a có thể đã ghép nhầm kết quả của policy riêng tư với P2, nhưng đây chỉ là giả thuyết. Không đọc được 5 tệp (4 tệp đăng ký dữ liệu và 1 bản `sdm.ttl`) vì tệp đã commit còn dấu xung đột git.
   - **Nguồn của giá trị false (tìm ra ngày 27/12/2026):** đồ thị `sdm.ttl` ở commit `fe91780` (21/11/2024) có 4 báo cáo của P2 chứa cả "true" lẫn "false". Ở commit đó, hàm đếm giá trị có mặt là `sum(sum(1 for _ in data[data[attr] == val]) for val in data[attr].unique()) / len(data) * 100`. Duyệt một bảng pandas cho ra tên cột, nên hàm tính số tuổi khác nhau x số cột / số dòng, tức 626 x 12 / 671 = 1.119,5% ở dữ liệu gốc. Script đo Hình 14b nhân bản dữ liệu, nên từ 10.736 dòng giá trị còn 70% và P2 thành false dù cột Age không thiếu gì. UDF ghi mỗi kết quả vào cùng một báo cáo trong đồ thị. Chạy lại script gốc của commit này, từ đồ thị đã xoá các policy checker cũ, cho báo cáo "true" + "false" như đồ thị đã lưu: 15/20 lần (`fig13a_false_by_seed.csv`; đợt thử đầu được 11/20 nhưng không lưu tệp); các lần còn lại không có báo cáo nào được ghi, vì mã định danh ngẫu nhiên làm đổi thứ tự (`scripts/e24_old_framework_version.py`, `e25_fig13a_false.sh`, `old_framework_version.jsonl`, `fig13a_false_by_seed.csv`). Commit `4819bfd` (24/11/2024) đã sửa hàm thành `(data[attr].count()/len(data))*100`, đúng như Hình 13b in. Vậy cơ chế sinh ra false: **đã kiểm chứng**. Hình 13a lấy từ đồ thị cũ đó: **suy luận**. Bản README trước giải thích giá trị false bằng việc P2 và P5 dùng chung mã `odrl:c1`; lời giải thích đó sai.
   - **Bộ số cũ của Hình 14b cũng do hàm này:** CSV của commit `fe91780` ghi framework mất 1,041 s ở 343.552 dòng, còn CSV của bài báo ghi 0,445 s, tức 2,34 lần. Trên cùng container, mã cũ mất 1,22 s và mã mới 0,56 s, tức 2,17 lần (trung vị 3).
   - **Khi nào thì ra false** (`scripts/e14_fig13a_conditions.py`, `fig13a_conditions.csv`, 78 tổ hợp cột, toán tử, ngưỡng và phiên bản CSV; mã giữ nguyên, chỉ đổi policy và dữ liệu). Truy vấn in ở Hình 13a luôn trả đúng giá trị mà UDF tính ra. Có 7 tổ hợp cho false: cột `ID` với ngưỡng 99,9 trên CSV được commit đầu tiên (đủ 99,85%, với ngưỡng 99 thì true), và cột `PsP_TP_score` (đủ 8,94%). Cột Age, tức cột mà hình vẽ, không cho false ở tổ hợp nào. Vậy khung phát hiện được dữ liệu thiếu; chỗ sai nằm ở tổ hợp in trên hình. Hình có thể được chụp khi ID còn thiếu một giá trị, nhưng không commit nào có P2 đặt trên ID, nên đây chỉ là giả thuyết. Kết quả so với bài báo vẫn ghi là **không khớp**.
4. **Hình 13b.** Truy vấn in trong bài (`?imp tb:forOP ?op`) trả về 0 dòng trên đồ thị của repo; bản trong `demo.ipynb` (`?op tb:hasTranslation ?imp`) trả về đúng hàm `(data[attr].count()/len(data))*100`.

## Nhận xét về tính đúng đắn của thực nghiệm gốc
- **SHACL không kiểm tra dòng nào.** Shape nhắm vào `tb:ID` còn dữ liệu dùng `ab:ID`: 0 focus node, xoá 100 ID vẫn báo hợp lệ. Chỉ sửa namespace vẫn chưa đủ, vì shape chọn dòng theo chính thuộc tính mà nó yêu cầu phải có. Khi chọn dòng theo `ab:Gender`, SHACL báo đúng 100 lỗi (`shacl_shape_check.csv`).
- **Phần lớn thời gian SHACL là suy luận RDFS.** Với shape đã sửa namespace và tắt suy luận, SHACL ở 343.552 dòng mất khoảng 12 đến 14 s thay vì 390 đến 423 s (đo ngày 24/12); tổng còn khoảng 200 s, vẫn chậm hơn framework nhiều. Trên Kaggle cũng vậy: 16,9 s thay vì 497,7 s (A), 14,1 s thay vì 391,4 s (B).
- **RDFValidator tăng tuyến tính, không phải "exponential".** Bài báo viết (Mục 4.2.3): "RDFValidator exhibits a exponential execution time". Số của chính tác giả không cho thấy điều đó: mỗi lần dữ liệu tăng gấp đôi, thời gian tăng 1,80 đến 2,09 lần, và chi phí mỗi dòng gần như không đổi (2,1 đến 2,5 ms). Độ dốc log-log từ 5.368 dòng trở lên là 1,02 (tác giả, R² = 0,99996), 1,05 (container), 1,02 (Kaggle A) và 1,02 (Kaggle B); 1 nghĩa là tuyến tính. Thứ tăng theo luỹ thừa là cỡ dữ liệu S(n) = S0·2^n.
- **Framework cũng tăng tuyến tính ở cỡ lớn** (độ dốc từ 343.552 dòng: 1,00 với số của tác giả, 1,01 và 0,99 trên Kaggle A và B). Vì vậy lợi thế của framework là một hệ số gần như không đổi, khoảng 1.000 đến 1.800 lần tuỳ máy ở 343.552 dòng, chứ không phải bậc tăng trưởng thấp hơn. Kết luận framework nhanh hơn nhiều vẫn đúng.
- **65.323 s là ngoại suy**, không phải nội suy hay đo thật. Tính lại từ CSV của tác giả ra đúng 65.323,05 s, dùng độ dốc 1,06 của riêng hai điểm cuối. Nếu giữ nguyên chi phí mỗi dòng ở điểm cuối thì chỉ khoảng 50.800 s. Cùng cách ngoại suy của tác giả cho 45.228 s (Kaggle A), 41.510 s (Kaggle B) và 20.287 đến 22.465 s (container, 3 lần). Phép ngoại suy này rất nhạy với hai điểm cuối.
- **p1v2 không tất định.** Đoạn mã dùng `train_test_split` và `RandomForestClassifier` không đặt seed. Sau khi sửa lỗi import, 77 trong 80 lần chạy cho true và 3 lần cho false (1 ở Kaggle B, 2 ở notebook `fdatavalidation-v3-14c`), dù dữ liệu không đổi.

## Các thay đổi mã
Bản `original` giữ nguyên mã tác giả, chỉ đổi đường dẫn tuyệt đối. Bản `patched` sửa ba lỗi (`PATCHES` trong `scripts/common.py`):
1. p1v2 thiếu hai lệnh import scikit-learn, luôn hỏng.
2. p5: hai đoạn mã trùng mã định danh `ab:Imp4Code`, nên chọn ngẫu nhiên và hỏng khoảng một nửa số lần.
3. p4: đường dẫn tập test và tên thuộc tính ghi đè nhau theo thứ tự ngẫu nhiên. Lỗi này xuất hiện ở lần chạy thử với `sdm.ttl` có sẵn, không xuất hiện trong 20 lần chạy từ đầu.

## GPU (bổ sung, không có trong bài báo)
Bài báo chỉ dùng CPU. rdflib, SPARQL và pySHACL là Python thuần, không dùng GPU. Phần này chạy chính các UDF do framework sinh ra bằng `cudf.pandas` trên GPU Tesla T4, so với pandas CPU trên cùng máy Kaggle. Hai phiên Kaggle riêng, mỗi điểm là trung vị 3 lần.

| Số dòng | p2, CPU | p2, GPU | p3, CPU | p3, GPU |
|---|---|---|---|---|
| 671 | 0,024 / 0,025 s | 0,036 / 0,045 s | 0,023 / 0,026 s | 0,032 / 0,036 s |
| 10.736 | 0,040 / 0,037 s | 0,032 / 0,035 s | 0,039 / 0,037 s | 0,031 / 0,034 s |
| 343.552 | 0,574 / 0,578 s | 0,054 / 0,057 s | 0,567 / 0,572 s | 0,052 / 0,054 s |
| 10.993.664 | 17,66 / 18,07 s | 0,476 / 0,565 s | 17,58 / 18,15 s | 0,466 / 0,475 s |

Số trước dấu "/" là phiên `fdatavalidation-full`, số sau là phiên `fdatavalidation-gpu-t4`. GPU nhanh hơn 32 đến 38 lần ở 10.993.664 dòng, ngang CPU ở khoảng 10.000 dòng, và chậm hơn CPU ở cỡ gốc 671 dòng. Lần chạy GPU đầu tiên ở một số cỡ chậm hơn hẳn (cao nhất 4,6 s), nên trung vị phản ánh trạng thái đã khởi động. Cả 180 lần chạy GPU đều cho kết quả true, giống CPU. Không so trực tiếp các số này với Hình 14b của bài báo.

## Tệp
`results/`: `summary.json`, `fig14a_*.csv`, `fig14b_*.csv`, `fig14c.csv`, `tp3_*`, `tp4_*`, `tp5_*`, `shacl_shape_check.csv`, `machine_*.json`, `figures/`, `runs/` (số liệu thô từng lần chạy), `earlier_container_runs/` (số đo container ngày 24/12, điều kiện kém sát hơn), và `superseded_fig14c/` (số đo Hình 14c sai cấu hình, không dùng). `runs/fig14b_authors_*` là kết quả của script gốc; cách chạy ở `scripts/e8_authors_scripts.sh`.

`kaggle/`: tệp thô tải từ Kaggle, mỗi notebook một thư mục, kèm `trung_vi.csv` (trung vị theo từng tệp). Đã tính lại từ tệp thô và khớp. Gồm cả lần đo Hình 14c tuần tự (`fdatavalidation-14c-tuantu-v3`). Hình vẽ từ lần đo này: `results/figures/fig14c_two_machines.png` (hai máy và bài báo) và `fig14c_3d.png` (dạng 3D như bài báo, đặt cạnh số của tác giả); tạo bằng `scripts/e9_fig14c_kaggle.py`.
