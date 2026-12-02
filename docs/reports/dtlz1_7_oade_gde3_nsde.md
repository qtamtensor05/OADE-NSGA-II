# OADE-NSGA-II, GDE3 và NSDE trên DTLZ1–7

Mỗi tổ hợp bài toán và số mục tiêu (2, 3, 5) dùng 20 seed ghép cặp từ 42 đến 61, quần thể 100, ngân sách 20.000 lượt đánh giá và 5 worker. Đợt bổ sung DTLZ5–7 gồm 540 lượt. Tổng cộng có 1259 lượt hợp lệ trên 1.260 lượt.

## So sánh theo seed

Wilcoxon ghép cặp sử dụng các seed hợp lệ cho cả hai thuật toán. Hiệu chỉnh Holm trên 42 so sánh cho mỗi chỉ tiêu (21 cấu hình × 2 đối thủ), mức ý nghĩa 0,05. Mỗi ô đếm số cấu hình theo kết quả của OADE. Bảng phần DTLZ5–7 bên dưới cũng dùng hiệu chỉnh trên toàn bộ DTLZ1–7.

| Phạm vi | Chỉ tiêu | Đối thủ | OADE tốt hơn | Chưa thấy khác biệt | Đối thủ tốt hơn |
|---|---|---|---:|---:|---:|
| DTLZ5–7 | IGD | GDE3 | 5 | 3 | 1 |
| DTLZ5–7 | IGD | NSDE | 5 | 3 | 1 |
| DTLZ5–7 | HV | GDE3 | 5 | 2 | 2 |
| DTLZ5–7 | HV | NSDE | 5 | 2 | 2 |
| DTLZ1–7 | IGD | GDE3 | 11 | 6 | 4 |
| DTLZ1–7 | IGD | NSDE | 11 | 7 | 3 |
| DTLZ1–7 | HV | GDE3 | 7 | 9 | 5 |
| DTLZ1–7 | HV | NSDE | 7 | 9 | 5 |

## Trung vị của đợt bổ sung

IGD nhỏ hơn và HV lớn hơn biểu thị kết quả tốt hơn trong cùng cấu hình. Các trung vị dùng những lượt hợp lệ của từng thuật toán.

| Bài | M | IGD OADE | IGD GDE3 | IGD NSDE | HV OADE | HV GDE3 | HV NSDE |
|---|---:|---:|---:|---:|---:|---:|---:|
| DTLZ5 | 2 | 0.00502488 | 0.00486924 | 0.00483824 | 0.419011 | 0.419923 | 0.419937 |
| DTLZ5 | 3 | 0.00593576 | 0.00565174 | 0.00553572 | 0.150398 | 0.150707 | 0.150758 |
| DTLZ5 | 5 | 0.0856759 | 0.320226 | 0.326866 | 0.0132131 | 0.00177094 | 0.00124269 |
| DTLZ6 | 2 | 0.00490814 | 0.0515161 | 0.0359789 | 0.419955 | 0.336998 | 0.363099 |
| DTLZ6 | 3 | 0.00507384 | 0.202915 | 0.189715 | 0.151315 | 0.0356873 | 0.0393136 |
| DTLZ6 | 5 | 0.209494 | 8.09906 | 8.28402 | 0.0116284 | 0 | 0 |
| DTLZ7 | 2 | 0.0052947 | 0.00516401 | 0.00516392 | 0.75142 | 0.750579 | 0.750636 |
| DTLZ7 | 3 | 0.0858995 | 0.0771071 | 0.0791566 | 1.19668 | 1.17039 | 1.17317 |
| DTLZ7 | 5 | 0.387255 | 0.643927 | 0.656234 | 1.22283 | 0.284903 | 0.252866 |

## Lượt bị loại

- dtlz4_m2, NSDE, 1 lượt, seed 52 (collapsed_front).

## Dữ liệu nguồn

- [DTLZ1–4 – bảng chỉ tiêu từng thuật toán](../../results/experiments/dtlz1_4_oade_gde3_nsde/20261202T043326Z_b78ef057/derived/algorithm_benchmark_igd_hv_summary.csv)
- [DTLZ5–7 – bảng chỉ tiêu từng thuật toán](../../results/experiments/dtlz5_7_oade_gde3_nsde/20261202T045249Z_2d9679e5/derived/algorithm_benchmark_igd_hv_summary.csv)
