# GapSearch trên DTLZ1–7 với 3 và 5 mục tiêu

Bốn thuật toán dùng cùng quần thể uniform 100 cá thể theo seed 301–330 và trần 20.000 lượt đánh giá. Số biến bằng M + k − 1, với k = 5 cho DTLZ1, 20 cho DTLZ7 và 10 cho các bài còn lại. OADE chạy qua runner chính thức. GDE3 và NSDE dùng cấu hình của repo. IGD dùng front tham chiếu DTLZ của repo. Điểm tham chiếu HV bằng cực đại từng mục tiêu trên front tham chiếu cộng 0,1.

Biến thể giữ 16 nghiệm thăm dò một biến và 24 nghiệm chuyển tọa độ từ neo. Để sinh tối đa 18 nghiệm nội suy, thuật toán chuẩn hóa từng mục tiêu theo miền giá trị của front hạng 1, nối mỗi nghiệm với ba láng giềng gần nhất rồi loại cạnh trùng. Thuật toán ưu tiên trung điểm trong không gian mục tiêu xa các nghiệm hiện có và xa các trung điểm đã chọn. Con thực tế là trung điểm của hai cha trong không gian biến quyết định, được đánh giá như các con khác. Cấu hình dùng chung cho mọi bài và cả hai số mục tiêu.

Bảng trình bày trung bình cộng trên các lượt hợp lệ của từng thuật toán. Kiểm định Wilcoxon hai phía dùng các seed hợp lệ ở cả hai bên. Hiệu chỉnh Holm chung cho 84 phép so sánh, với α = 0,05.

Đã chạy đủ 1.680 lượt, 1680 lượt hợp lệ.

## 3 mục tiêu · IGD ↓

| Bài | OADE | GDE3 | NSDE | GapSearch |
|---|---:|---:|---:|---:|
| DTLZ1 | 0.06255783 | 0.03902195 | 0.03824942 | **0.02943667** |
| DTLZ2 | 0.07767727 | 0.0723686 | **0.07218568** | 0.07228897 |
| DTLZ3 | 3.093507 | 84.09072 | 79.66281 | **0.07495982** |
| DTLZ4 | 0.07752036 | 0.07175493 | **0.07052502** | 0.07724503 |
| DTLZ5 | 0.005978753 | 0.005563239 | 0.005573003 | **0.005276948** |
| DTLZ6 | **0.00516493** | 0.1920003 | 0.1950447 | 0.005234206 |
| DTLZ7 | 0.3490411 | 0.07950742 | 0.07897491 | **0.07654018** |

## 3 mục tiêu · HV ↑

| Bài | OADE | GDE3 | NSDE | GapSearch |
|---|---:|---:|---:|---:|
| DTLZ1 | 0.171101 | 0.1793113 | 0.1799855 | **0.1845373** |
| DTLZ2 | 0.6853653 | 0.6792385 | 0.6790349 | **0.7106074** |
| DTLZ3 | 0.01326361 | 0 | 0 | **0.6988181** |
| DTLZ4 | 0.68506 | 0.6850484 | 0.6875027 | **0.6983421** |
| DTLZ5 | 0.1504896 | 0.1507655 | 0.1506888 | **0.1513506** |
| DTLZ6 | 0.1513274 | 0.03833869 | 0.03733332 | **0.1514486** |
| DTLZ7 | 1.050449 | 1.169028 | 1.170579 | **1.213182** |

## 5 mục tiêu · IGD ↓

| Bài | OADE | GDE3 | NSDE | GapSearch |
|---|---:|---:|---:|---:|
| DTLZ1 | 3.037358 | 40.58122 | 34.68182 | **0.6835908** |
| DTLZ2 | 0.4166571 | 0.7553974 | 0.7416569 | **0.2593209** |
| DTLZ3 | 64.9378 | 435.5422 | 443.132 | **4.065849** |
| DTLZ4 | 0.3669837 | 0.6278871 | 0.6422008 | **0.3169209** |
| DTLZ5 | 0.08572504 | 0.3358866 | 0.3077403 | **0.07388681** |
| DTLZ6 | **0.1994313** | 8.206306 | 8.175235 | 0.3103245 |
| DTLZ7 | 0.3879544 | 0.6590614 | 0.6659713 | **0.3749297** |

## 5 mục tiêu · HV ↑

| Bài | OADE | GDE3 | NSDE | GapSearch |
|---|---:|---:|---:|---:|
| DTLZ1 | 0.002720051 | 0 | 0 | **0.0135225** |
| DTLZ2 | 0.4708724 | 0.04182129 | 0.04857443 | **1.100636** |
| DTLZ3 | 0 | 0 | 0 | **0.05236032** |
| DTLZ4 | 0.6666692 | 0.1267444 | 0.1226923 | **0.9368985** |
| DTLZ5 | **0.01243589** | 0.002091131 | 0.001799371 | 0.01232545 |
| DTLZ6 | **0.01167174** | 0 | 0 | 0.01040506 |
| DTLZ7 | **1.207963** | 0.271233 | 0.2592645 | 1.164181 |

## So sánh ghép cặp

| M | Chỉ tiêu | Đối chứng | GapSearch tốt hơn | Chưa phân định | GapSearch kém hơn |
|---:|---|---|---:|---:|---:|
| 3 | IGD | OADE | 4 | 3 | 0 |
| 3 | IGD | GDE3 | 2 | 4 | 1 |
| 3 | IGD | NSDE | 3 | 3 | 1 |
| 3 | HV | OADE | 6 | 1 | 0 |
| 3 | HV | GDE3 | 7 | 0 | 0 |
| 3 | HV | NSDE | 6 | 1 | 0 |
| 5 | IGD | OADE | 4 | 3 | 0 |
| 5 | IGD | GDE3 | 7 | 0 | 0 |
| 5 | IGD | NSDE | 7 | 0 | 0 |
| 5 | HV | OADE | 2 | 5 | 0 |
| 5 | HV | GDE3 | 6 | 1 | 0 |
| 5 | HV | NSDE | 6 | 1 | 0 |

[Dữ liệu theo seed](gap_dtlz_many.csv) · [Các phép kiểm định](gap_dtlz_many_paired.csv) · [Mã nghiên cứu](gap_dtlz_many.py)
