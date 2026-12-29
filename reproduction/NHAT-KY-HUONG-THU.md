# Nhật ký các hướng thử thêm (29/12/2026)
Ghi giả thuyết trước khi đo, và ghi cả hướng không có tác dụng.

| Hướng | Căn cứ | Cách thử | Kết quả |
|---|---|---|---|
| RAM của laptop bị đầy, làm RDFValidator chậm ở cỡ lớn | Log của tác giả ghi RAM đã dùng 84% và 92% | Tính từ CSV của tác giả: thời gian RDFValidator trên mỗi dòng | Loại: 2,2 ms mỗi dòng ở 42.944 dòng, 2,3 ms ở 343.552 dòng, tức không chậm đi ở cỡ lớn |
| Hai lần đo của chính tác giả chênh nhau nhiều | Lịch sử git có hai bản CSV của RDFValidator | So bản ngày 21/11 với bản cuối | Loại: ở 171.776 dòng là 370,3 s và 380,7 s, lệch 3% |
| Trang nhớ lớn (THP) bật cho mọi tiến trình | Log của tác giả ghi nhân Debian 12 (6.1.0-26-amd64). Máy GitHub dùng Ubuntu | Đo xen kẽ hai chế độ, 4 vòng, trên 2 máy (`.github/workflows/thu-thp.yml`) | **Có tác dụng.** Trên máy Intel Xeon 8573C, 4 vòng xen kẽ: framework nhanh hơn 6% ở 42.944 dòng, 15% ở 343.552 dòng, 18% ở 1.374.208 dòng; RDFValidator chỉ đổi 1%. Đọc cấu hình trong chính gói nhân `linux-image-6.1.0-26-amd64` của Debian: THP đặt là `always`. Máy thứ hai, EPYC 7763: framework nhanh hơn 19% ở 343.552 dòng và 22% ở 1.374.208 dòng, RDFValidator không đổi. Đo lại đủ cỡ trên 9 máy, 27 lần: trung vị 1.736 lần (1.556 đến 2.269). Yếu tố này có thật, nhưng một mình nó không cho ra đúng 1.782 trên mọi máy: Xeon còn thấp hơn, EPYC vượt quá |
| CPU AMD EPYC 7763 cho lại số của bài báo | 4 máy loại này trong lần đo chính thức cho 1.792 đến 1.799 lần | Viết giả thuyết trước, rồi đo trên 3 máy mới | Đạt: 1.746 lần (1.604 đến 1.812), và Hình 14c lệch 2% đến 4% về số giây. Hình 14a vẫn nhanh hơn 22% đến 26% |
| Máy Intel cùng thế hệ với laptop của tác giả | GitHub có máy macOS dùng Core i7-8700B | 3 máy, 9 lần cho Hình 14b; 2 lượt Hình 14c | Không dùng được làm bằng chứng: tỉ số dao động từ 558 đến 2.882 lần |
| Máy ảo Linux trên máy Intel đó | Bỏ khác biệt giữa macOS và Linux | Máy ảo Lima, 4 CPU, 12 GB | Quá chậm: framework 6,7 s ở 343.552 dòng, RDFValidator không xong trong 260 phút; Hình 14a và 14c chậm hơn bài báo khoảng 3,6 đến 6,8 lần |
| Hình 14a: tiến trình mới, chạy một lần | Tác giả chỉ chạy một lần, chúng tôi lặp 10 lần trong một tiến trình | 12 máy, 10 vòng xen kẽ | Lần đầu chậm hơn khoảng 7%. Vẫn thấp hơn bài báo 22% trên EPYC 7763 |
| Hình 14a: đồ thị lúc đo lớn hơn | Mã ghi thêm kế hoạch vào `sdm.ttl` mỗi lần chạy | Ba bản đồ thị tác giả đã commit, cùng 12 máy | Không phải: đồ thị nhiều hơn 1,5 lần chỉ làm chậm khoảng 1% |
| Hình 14a: trang nhớ lớn | Như Hình 14b | Cùng 12 máy | Không phải: đổi khoảng 1% |
| Bản Python của tác giả, trên Kaggle | Bản này không có PGO | 4 phiên x 2 vòng, từng cặp | Có tác dụng: tỉ số Hình 14b tăng 1,33 lần (1.163 lên 1.511) vì RDFValidator chậm đi. Vẫn dưới 1.782 trên máy Kaggle |
| Bản mã khác theo ngày đo | Log của tác giả ghi giờ chạy: framework 23:03 ngày 24/11/2024, RDFValidator ngày 25/11/2024 | Đối chiếu log với lịch sử git | Bản framework ngay trước lần đo là `4819bfd` (09:05 cùng ngày). Tới ngày 15/12, các commit không đổi mã được bấm giờ. RDFValidator chỉ thêm hai mốc đo thời gian. Đây chính là hai bản đang dùng để đo lại, nên không còn bản nào khác hợp lý hơn |
| Script gốc tình cờ đo một policy nhanh hơn | `framework_benchmark.py` lấy dòng đầu của một truy vấn không có thứ tự, nên policy được đo thay đổi theo lần chạy | Đếm policy được chọn qua 100 hạt giống băm, rồi đo xen kẽ cả 4 policy, 15 lần, ở 343.552 dòng (`e32_policy_picked.py`) | Loại: script chọn p1 đến p4 gần như đều nhau (19, 27, 29, 25 lần), nhưng thời gian chỉ lệch 4% (0,412 đến 0,429 s), vì gần như toàn bộ là đọc tệp CSV |

## Lỗi đã sửa
- Soát độc lập (Codex) thấy `e6_report.py` ghi thời gian framework của một thí nghiệm cạnh thời gian RDFValidator của thí nghiệm khác, trong khối `fig14b` của `summary.json`. Ba trường đã sửa: 0,417 thành 0,448 s; 25,98 thành 26,70 s; 0,022 thành 0,026 s. README và báo cáo không dùng tỉ số từ hai trường này.
- Soát README với tệp thô: sửa khoảng tỉ lệ SHACL, khoảng của Hình 14a (bỏ p1, vì hình của bài báo không có p1), một ô 0,98 thành 0,99, và ghi rõ tệp nguồn cho lưới Hình 14c trên container.
