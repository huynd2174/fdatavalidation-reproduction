# Hình 14a: phép thử kích thước đồ thị và lượt chạy đầu

Viết 29/12/2026 20:27 giờ Việt Nam, trước khi chạy. Một phiên Kaggle CPU, 8 vòng, không chạy bù, không chạy lại để lấy số đẹp.

Căn cứ trong mã:
- `parse_contracts` của tác giả ghi kế hoạch mới sinh trở lại `sdm.ttl`, nên đồ thị lớn dần sau mỗi lần chạy. Bản `sdm.ttl` commit 16/12/2024 (`9918558`) có 1.620 dòng, bản hiện tại 1.051 dòng. Hình 14a được thêm ngày 16 và 23/12/2024.
- `policy_times.py` đo mỗi policy một lần trong một tiến trình mới. Bản chạy lại lặp 10 lượt trong cùng một tiến trình rồi lấy trung vị.

Điều kiện: G0 đồ thị hiện tại; G1 đồ thị commit 16/12/2024; G2 G0 cộng 5 lượt kế hoạch còn sót; G3 G0 cộng 20 lượt. Mỗi vòng chạy cả bốn, mỗi điều kiện một tiến trình mới, thứ tự xoay theo vòng. Mỗi tiến trình đo 3 lượt; lượt 1 giống cách của tác giả, lượt 2 và 3 giống cách lặp.

Số chính: trung vị của các policy trừ p1, ở lượt 1. Tỉ lệ so với G0 cùng vòng.
- Có tác dụng: trung vị 8 tỉ lệ từ 1,10 trở lên và ít nhất 6/8 vòng cùng chiều.
- Lượt đầu có tác dụng: tỉ lệ lượt 1 chia trung vị lượt 2 và 3, ở G0, cùng ngưỡng.
- Để một mình giải thích được khoảng lệch thì cần khoảng 1,3 lần. Kết quả chỉ nói cơ chế có làm chậm hay không, không nói đồ thị của tác giả hôm đo lớn cỡ nào.
