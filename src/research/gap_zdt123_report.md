# GapSearch trên ZDT1, ZDT2 và ZDT3

Mỗi thuật toán dùng quần thể 100 và trần 20.000 lượt đánh giá. Các cặp dùng cùng seed 301–330 và cùng quần thể ban đầu. Các lượt chạy tuần tự, luân phiên đủ sáu thứ tự thuật toán, với OMP, MKL và OpenBLAS giới hạn một luồng. Thời gian là giây chạy solver trên máy này, không gồm tính IGD, HV và kiểm tra lại nghiệm.

IGD dùng 1.000 điểm Pareto giải tích của pymoo, ZDT3 gồm 200 điểm trên mỗi đoạn. HV dùng điểm tham chiếu (1,1; 1,1). Benchmark kiểm tra từng front cuối và đánh giá lại nghiệm đầu ra.

| Bài | Thuật toán | IGD trung bình ↓ | HV trung bình ↑ | Giây trung vị ↓ | Giây trung bình | FE thực dùng |
|---|---|---:|---:|---:|---:|---:|
| ZDT1 | NSGA-II | 0.0051747 | 0.8681924 | 2.419 | 2.357 | 20000–20000 |
| ZDT1 | OADE | 0.0045372 | 0.8708826 | 2.882 | 2.790 | 19905–19998 |
| ZDT1 | GapSearch | 0.0042292 | 0.8712954 | 1.828 | 1.832 | 19903–20000 |
| ZDT2 | NSGA-II | 0.0053092 | 0.5342883 | 2.393 | 2.376 | 20000–20000 |
| ZDT2 | OADE | 0.0048136 | 0.5376612 | 2.810 | 2.906 | 19905–19999 |
| ZDT2 | GapSearch | 0.0046573 | 0.5380459 | 1.734 | 1.765 | 19901–19998 |
| ZDT3 | NSGA-II | 0.0055486 | 1.3256677 | 2.369 | 2.356 | 20000–20000 |
| ZDT3 | OADE | 0.0053806 | 1.3288226 | 3.031 | 2.959 | 19901–20000 |
| ZDT3 | GapSearch | 0.0050030 | 1.3290390 | 1.749 | 1.832 | 19901–20000 |

Chênh lệch tính bằng GapSearch trừ đối chứng theo từng seed. Kiểm định Wilcoxon hai phía, hiệu chỉnh Holm chung cho 18 phép so sánh. Cột thắng đếm số seed GapSearch có chỉ số tốt hơn.

| Bài | Đối chứng | Chỉ số | Thắng / 30 | Chênh lệch trung bình | p Holm |
|---|---|---|---:|---:|---:|
| ZDT1 | NSGA-II | IGD | 30 | -0.0009455 | 3.353e-08 |
| ZDT1 | NSGA-II | HV | 30 | +0.0031030 | 3.353e-08 |
| ZDT1 | NSGA-II | Giây | 24 | -0.5253300 | 2.766e-05 |
| ZDT1 | OADE | IGD | 27 | -0.0003080 | 4.163e-06 |
| ZDT1 | OADE | HV | 29 | +0.0004127 | 5.532e-07 |
| ZDT1 | OADE | Giây | 29 | -0.9575617 | 7.171e-07 |
| ZDT2 | NSGA-II | IGD | 29 | -0.0006519 | 5.532e-07 |
| ZDT2 | NSGA-II | HV | 30 | +0.0037576 | 3.353e-08 |
| ZDT2 | NSGA-II | Giây | 29 | -0.6106848 | 2.049e-07 |
| ZDT2 | OADE | IGD | 18 | -0.0001562 | 0.02933 |
| ZDT2 | OADE | HV | 25 | +0.0003847 | 4.768e-06 |
| ZDT2 | OADE | Giây | 28 | -1.1407632 | 2.049e-07 |
| ZDT3 | NSGA-II | IGD | 29 | -0.0005456 | 5.215e-08 |
| ZDT3 | NSGA-II | HV | 30 | +0.0033713 | 3.353e-08 |
| ZDT3 | NSGA-II | Giây | 25 | -0.5239861 | 0.0001771 |
| ZDT3 | OADE | IGD | 28 | -0.0003776 | 1.565e-07 |
| ZDT3 | OADE | HV | 27 | +0.0002164 | 7.171e-07 |
| ZDT3 | OADE | Giây | 29 | -1.1264604 | 5.215e-08 |
