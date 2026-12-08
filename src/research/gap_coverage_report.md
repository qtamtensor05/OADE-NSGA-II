# Độ phủ DTLZ7 và đối chứng DTLZ1–7 với năm mục tiêu

Mỗi vùng của front DTLZ7 được xác định bởi bốn tọa độ mục tiêu đầu. Mỗi tọa độ có hai khoảng Pareto, tạo ra 16 tổ hợp. Nhãn 0/1 ứng với khoảng thấp/cao. Nghiệm gần đúng được gán theo phía của trung điểm khoảng trống; cột inside trong CSV đếm riêng các nghiệm có đủ bốn tọa độ nằm trong các khoảng Pareto. IGD vùng dùng các điểm tham chiếu của vùng đó và toàn bộ tập nghiệm.

Để phân rã HV chính xác, chia hộp đo thành 16 miền theo cùng bốn mặt cắt rồi lấy giao của mọi hộp bị chi phối với từng miền. Tổng HV của 16 miền khớp HV toàn front cho từng seed (sai số tuyệt đối dưới 1e-10). HV theo miền có thể do nghiệm ở miền khác đóng góp. CSV còn ghi HV độc quyền khi loại cả nhóm nghiệm, số seed có nghiệm và sai lệch mục tiêu cuối so với g=1 tại cùng bốn tọa độ. Các HV độc quyền không cộng thành tổng.

## Mỗi miền, trung bình 30 seed

| Vùng | Số nghiệm OADE | Số nghiệm cũ | Số nghiệm mới | HV miền OADE | HV miền cũ | HV miền mới |
|---|---:|---:|---:|---:|---:|
| 0000 | 10.20000 | 8.80000 | 17.20000 | 0.01822 | 0.01565 | 0.03249 |
| 0001 | 5.36667 | 4.33333 | 9.93333 | 0.03404 | 0.02867 | 0.06427 |
| 0010 | 5.16667 | 5.56667 | 10.56667 | 0.03475 | 0.03116 | 0.06333 |
| 0011 | 4.80000 | 5.76667 | 5.86667 | 0.06657 | 0.06049 | 0.10816 |
| 0100 | 5.20000 | 4.36667 | 10.90000 | 0.03329 | 0.02848 | 0.06429 |
| 0101 | 4.23333 | 4.83333 | 5.50000 | 0.06495 | 0.05750 | 0.10874 |
| 0110 | 4.66667 | 5.10000 | 5.06667 | 0.06405 | 0.05777 | 0.10608 |
| 0111 | 6.50000 | 7.40000 | 2.26667 | 0.12015 | 0.11380 | 0.16362 |
| 1000 | 4.80000 | 5.60000 | 10.66667 | 0.03394 | 0.02986 | 0.06486 |
| 1001 | 4.03333 | 4.70000 | 4.86667 | 0.06349 | 0.05730 | 0.10903 |
| 1010 | 3.40000 | 4.93333 | 5.36667 | 0.06441 | 0.05932 | 0.10760 |
| 1011 | 5.60000 | 5.36667 | 1.96667 | 0.11713 | 0.11246 | 0.16533 |
| 1100 | 4.36667 | 5.50000 | 4.83333 | 0.06266 | 0.05832 | 0.10547 |
| 1101 | 5.53333 | 5.70000 | 1.76667 | 0.11606 | 0.11221 | 0.16480 |
| 1110 | 7.30000 | 7.20000 | 1.90000 | 0.11681 | 0.11268 | 0.16611 |
| 1111 | 18.83333 | 14.83333 | 1.33333 | 0.19744 | 0.20086 | 0.23924 |

OADE gốc và relaxed cùng có nghiệm gán vào trung bình 15,6/16 vùng. Mười miền có một hoặc hai tọa độ cao chiếm 0,05328 trong mức hụt HV 0,07143 (74,6%). Sai lệch trung bình của mục tiêu cuối so với g=1 tại cùng bốn tọa độ là 0,04582 cho OADE và 0,09209 cho relaxed. Với cấu hình mới, sai lệch giảm còn 0,000089 và HV cộng của mười miền này tăng từ 0,46887 lên 0,90180. Điều này cho thấy cần xét cả chất lượng nghiệm trong vùng lẫn số vùng có đại diện.

## Thiết kế biến thể

Khi thăm dò một tọa độ chỉ làm thay đổi một mục tiêu, lưu giá trị tọa độ tốt nhất đã thử. Khi chưa phát hiện chuẩn bất biến, áp dụng các giá trị đã học cho khoảng ba phần tư vị trí con ngoài nhóm thăm dò. Nếu front không bị trội vượt kích thước quần thể, giữ các cực trị từng mục tiêu rồi chọn tham lam theo mức tăng HV ước lượng trên 512 hướng Sobol cố định trong hệ mục tiêu chuẩn hóa theo front. Khi các hướng không phân biệt được ứng viên, ưu tiên khoảng cách đến tập đã chọn. Giới hạn vùng Pareto, front thật và điểm tham chiếu đánh giá chỉ dùng cho chẩn đoán/chấm điểm.

## Tách riêng ảnh hưởng của chọn lọc

| Biến thể · seed 701–708 | IGD trung bình | HV trung bình |
|---|---:|---:|
| repair | 0.371322 | 1.201418 |
| directional | 0.292799 | 1.824182 |

## Chạy lại DTLZ1–7

Quần thể 100, cùng seed 301–330, trần 20.000 lượt đánh giá thực. Chạy mới 210 lượt cho cấu hình đã chọn, ghép với 1.050 lượt đối chứng đã lưu. Các cột dùng trung bình cộng. GapSearch đời đầu và relaxed là hai biến thể nghiên cứu trước đó. Kiểm định Wilcoxon hai phía, hiệu chỉnh Holm chung cho 70 phép so sánh; bộ DTLZ7 độc lập dùng họ bốn kiểm định riêng.

### IGD

| Bài | OADE gốc | GDE3 | NSDE | GapSearch đời đầu | Relaxed | Mới |
|---|---:|---:|---:|---:|---:|---:|
| DTLZ1 | 3.037358 | 40.58122 | 34.68182 | 0.6835908 | 0.08618333 | 0.08618333 |
| DTLZ2 | 0.4166571 | 0.7553974 | 0.7416569 | 0.2593209 | 0.2488466 | 0.2488466 |
| DTLZ3 | 64.9378 | 435.5422 | 443.132 | 4.065849 | 0.266243 | 0.266243 |
| DTLZ4 | 0.3669837 | 0.6278871 | 0.6422008 | 0.3169209 | 0.243886 | 0.2454641 |
| DTLZ5 | 0.08572504 | 0.3358866 | 0.3077403 | 0.07388681 | 0.006723278 | 0.006723278 |
| DTLZ6 | 0.1994313 | 8.206306 | 8.175235 | 0.3103245 | 0.006218993 | 0.006218993 |
| DTLZ7 | 0.3879544 | 0.6590614 | 0.6659713 | 0.3749297 | 0.3759444 | 0.2944816 |

### HV

| Bài | OADE gốc | GDE3 | NSDE | GapSearch đời đầu | Relaxed | Mới |
|---|---:|---:|---:|---:|---:|---:|
| DTLZ1 | 0.002720051 | 0 | 0 | 0.0135225 | 0.07502357 | 0.07502357 |
| DTLZ2 | 0.4708724 | 0.04182129 | 0.04857443 | 1.100636 | 1.115098 | 1.115098 |
| DTLZ3 | 0 | 0 | 0 | 0.05236032 | 1.047323 | 1.047323 |
| DTLZ4 | 0.6666692 | 0.1267444 | 0.1226923 | 0.9368985 | 1.153141 | 1.146361 |
| DTLZ5 | 0.01243589 | 0.002091131 | 0.001799371 | 0.01232545 | 0.01530718 | 0.01530718 |
| DTLZ6 | 0.01167174 | 0 | 0 | 0.01040506 | 0.01533835 | 0.01533835 |
| DTLZ7 | 1.207963 | 0.271233 | 0.2592645 | 1.164181 | 1.136529 | 1.833394 |

### DTLZ7 độc lập, seed 801–830

| Thuật toán | IGD ↓ | HV ↑ |
|---|---:|---:|
| OADE | 0.3866003 | 1.2065339 |
| relaxed | 0.3758544 | 1.1503454 |
| directional | 0.2924314 | 1.8291545 |

[Tổng hợp 16 vùng](dtlz7_region_summary.csv) · [Đối chiếu ghép cặp](gap_coverage_paired.csv) · [Dữ liệu 210 lượt mới](gap_coverage_confirm.csv) · [Bộ seed độc lập](gap_coverage_holdout.csv)
