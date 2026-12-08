# Độ nhạy với tịnh tiến và đổi thang đo trên DTLZ1–7, năm mục tiêu

Dùng runner chính thức của OADE gốc và OADE-GapSearch. Mỗi bài dùng 30 seed 301–330, quần thể uniform 100 cá thể giống nhau theo seed, trần 20.000 lượt đánh giá. Số biến tương ứng DTLZ1–7 là 9, 14, 14, 14, 14, 14 và 24.

Thuật toán nhận f′ = a ⊙ f + b. Tất cả hệ số nhân đều dương nên quan hệ trội Pareto được bảo toàn. IGD và HV được chấm sau tối ưu trong hệ tọa độ gốc, cùng front tham chiếu và điểm tham chiếu HV của repo. Kiểm tra lại f′ từ X cuối cho từng lượt. Việc chấm điểm nằm ngoài ngân sách tìm kiếm.

| Kịch bản | a | b |
|---|---|---|
| identity | 1 | 0 |
| shift | 1 | (−2, −1, 0, 1, 2) |
| uniform | 10 | 0 |
| scale | (0,1; 0,5; 1; 2; 10) | 0 |
| combined | (0,1; 0,5; 1; 2; 10) | (−2, −1, 0, 1, 2) |

Đủ 2.100 lượt, 2100 hợp lệ. Cả 420 lượt identity tái lập dữ liệu đã lưu về IGD, HV, số đánh giá và trạng thái. Số lượt đánh giá thực dùng từ 19901 đến 20.000.

## Chất lượng trung bình khi đổi hệ tọa độ

Mỗi ô là IGD ↓ / HV ↑. Mỗi hàng dùng cùng seed trên cả năm cột.

| Bài | Thuật toán | identity | shift | uniform | scale | combined |
|---|---|---:|---:|---:|---:|---:|
| DTLZ1 | OADE | 3.03736 / 0.00272005 | 3.76365 / 0.00312587 | 2.61593 / 0.00101759 | 3.08551 / 0.00157531 | 4.22618 / 0.000680288 |
| DTLZ1 | GapSearch | 0.0861833 / 0.0750236 | 0.722041 / 0.0197499 | 0.087218 / 0.075023 | 0.418206 / 0.0328421 | 2.14993 / 0.0101131 |
| DTLZ2 | OADE | 0.416657 / 0.470872 | 0.382235 / 0.535312 | 0.415053 / 0.47469 | 0.416496 / 0.469801 | 0.368381 / 0.563726 |
| DTLZ2 | GapSearch | 0.248847 / 1.1151 | 0.38894 / 0.539286 | 0.248577 / 1.11399 | 0.22162 / 1.23856 | 0.368333 / 0.594065 |
| DTLZ3 | OADE | 64.9378 / 0 | 72.7156 / 0 | 69.4223 / 0 | 68.0481 / 0 | 55.6114 / 0 |
| DTLZ3 | GapSearch | 0.266243 / 1.04732 | 3.85782 / 0.0792373 | 0.2647 / 1.0522 | 2.17962 / 0.137685 | 1.6049 / 0.188195 |
| DTLZ4 | OADE | 0.366984 / 0.666669 | 0.319197 / 0.876159 | 0.365642 / 0.66945 | 0.357544 / 0.688697 | 0.31687 / 0.883311 |
| DTLZ4 | GapSearch | 0.245464 / 1.14636 | 0.262454 / 1.04754 | 0.244928 / 1.14648 | 0.211641 / 1.24162 | 0.259447 / 1.06291 |
| DTLZ5 | OADE | 0.085725 / 0.0124359 | 0.0933548 / 0.011011 | 0.0778435 / 0.0127731 | 0.075126 / 0.0128002 | 0.0967278 / 0.0107549 |
| DTLZ5 | GapSearch | 0.00672328 / 0.0153072 | 0.0815289 / 0.00992602 | 0.00656847 / 0.015299 | 0.0589777 / 0.0140492 | 0.0767944 / 0.0111776 |
| DTLZ6 | OADE | 0.199431 / 0.0116717 | 0.258867 / 0.00848106 | 0.223253 / 0.0112965 | 0.211869 / 0.0115061 | 0.214144 / 0.0113018 |
| DTLZ6 | GapSearch | 0.00621899 / 0.0153384 | 0.290778 / 0.00648461 | 0.00602574 / 0.0153349 | 0.191821 / 0.0114388 | 0.388072 / 0.00782038 |
| DTLZ7 | OADE | 0.387954 / 1.20796 | 0.386732 / 1.19298 | 0.386502 / 1.21523 | 0.382707 / 1.22848 | 0.383386 / 1.20592 |
| DTLZ7 | GapSearch | 0.294482 / 1.83339 | 0.296263 / 1.82909 | 0.293316 / 1.83271 | 0.293908 / 1.83117 | 0.294976 / 1.83115 |

## So sánh ghép cặp

Ba họ kiểm định Wilcoxon hai phía, hiệu chỉnh Holm riêng ở mức 0,05. Within (112 phép) so mỗi thuật toán với chính nó ở identity. Between (70 phép) so GapSearch với OADE trong cùng kịch bản. Interaction (56 phép) so thay đổi theo seed của GapSearch với thay đổi của OADE. Trong CSV, mean_loss dương luôn biểu thị suy giảm. Chênh lệch tuyệt đối ≤ 10⁻¹² được xem là hòa. Hướng trong bảng dưới dựa vào trung vị của chênh lệch ghép cặp.

| Kịch bản | OADE suy giảm /14 | GapSearch suy giảm /14 | GapSearch nhạy hơn /14 | GapSearch tốt hơn OADE /14 |
|---|---:|---:|---:|---:|
| shift | 2 | 12 | 10 | 6 |
| uniform | 0 | 0 | 0 | 14 |
| scale | 0 | 8 | 6 | 12 |
| combined | 1 | 12 | 9 | 6 |

[Dữ liệu từng seed](affine_five_runs.csv) · [Trung bình và trung vị](affine_five_summary.csv) · [Kiểm định và cỡ chênh lệch](affine_five_paired.csv) · [Mã chạy](affine_five.py)
