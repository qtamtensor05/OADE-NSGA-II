# Kết quả DTLZ

[README](../../README.vi.md) · [ZDT](zdt_comparison.vi.md) · [English](dtlz_comparison.md)

GapSearch đạt HV trung bình cao nhất trên sáu bài khi M = 2 và cả bảy bài khi M = 3 và 5. DTLZ4 thể hiện sự khác nhau giữa hai chỉ số. NSDE dẫn đầu HV khi M = 2. Khi M = 3, GapSearch dẫn đầu HV còn NSDE dẫn đầu IGD. Kết quả năm mục tiêu bên dưới dùng hệ tọa độ mục tiêu gốc.

## Thiết lập đánh giá

30 seed ghép cặp (301–330), quần thể N = 100 khởi tạo uniform giống nhau giữa các thuật toán theo từng seed, trần 20.000 lượt đánh giá gồm cả OBL và restart. Bảng trình bày trung bình cộng và in đậm kết quả tốt nhất theo giá trị trước làm tròn. Với M = 2, 3, 5 mục tiêu, số biến D = M + k − 1, trong đó k = 5 cho DTLZ1, 10 cho DTLZ2–6 và 20 cho DTLZ7. Điểm tham chiếu HV là cực đại từng mục tiêu trên front tham chiếu cộng 0,1. GapSearch dùng các cặp kề nhau khi M = 2 và ba láng giềng gần nhất khi M = 3 hoặc 5. Nhánh năm mục tiêu dùng dung sai bán kính 3% và 512 hướng Sobol khi thỏa điều kiện của từng cơ chế chọn lọc.

| Thuật toán | Tham số đã dùng |
|---|---|
| [OADE](../../config/algorithms/oade_nsga2.yaml) | Xác suất DE ban đầu 0,5, năm láng giềng, trung bình F/CR ban đầu 0,65/0,5. SBX có xác suất 0,9, ηc = ηm = 20, xác suất đột biến mỗi biến 1/(D ln N). OBL mỗi 10 thế hệ kể từ chỉ số 0, tỷ lệ nhảy 0,2. Restart thích nghi sau 20 thế hệ trì trệ, dung sai 1e-4, ngưỡng đa dạng 0,02, tỷ lệ giữ cá thể ưu tú 0,8. |
| [OADE-GapSearch](../../config/algorithms/oade_gapsearch.yaml) | Kế thừa tham số OADE. Mỗi thế hệ dành 16 vị trí thăm dò một biến, 24 vị trí chuyển tọa độ, tối đa 18 vị trí nội suy trung điểm và các vị trí còn lại cho DE/SBX. |
| [GDE3](../../config/algorithms/gde3.yaml), [NSDE](../../config/algorithms/nsde.yaml) | DE/rand/1/bin, F = 0.5, CR = 0.5, γ = 1e-4, bounce-back. |

[Cơ chế OADE và OADE-GapSearch](../protocols/oade_implementations.md) · [Nguồn và bài báo của các đối chứng](../protocols/baselines.md)

## DTLZ1–7 · 2 mục tiêu

Cả 840 lượt chạy đều hợp lệ. Mỗi bài dùng 30 seed ghép cặp (301–330). Bốn thuật toán dùng cùng quần thể khởi tạo uniform gồm 100 cá thể theo từng seed và trần 20.000 lượt đánh giá. Hai bảng trình bày trung bình cộng. So với OADE gốc, kiểm định Wilcoxon ghép cặp cho thấy GapSearch tốt hơn trên 5/7 bài về IGD và 7/7 bài về HV sau hiệu chỉnh Holm chung cho 42 phép so sánh (α = 0,05). [Kết quả theo seed](../../src/research/gap_dtlz2obj.csv) · [Kiểm định ghép cặp](../../src/research/gap_dtlz2obj_paired.csv)

**IGD ↓**

| Bài toán | GDE3 | NSDE | OADE gốc | OADE-GapSearch |
|---|---:|---:|---:|---:|
| DTLZ1 | 2.18e-3 | 2.19e-3 | 2.43e-3 | **2.08e-3** |
| DTLZ2 | 5.05e-3 | 5.01e-3 | 5.07e-3 | **4.88e-3** |
| DTLZ3 | 5.92e1 | 4.80e1 | 1.83e0 | **4.91e-3** |
| DTLZ4 | 5.01e-3 | 5.12e-3 | 5.06e-3 | **4.86e-3** |
| DTLZ5 | 4.93e-3 | 4.91e-3 | 5.00e-3 | **4.74e-3** |
| DTLZ6 | 5.18e-2 | 3.58e-2 | 4.96e-3 | **4.82e-3** |
| DTLZ7 | 5.12e-3 | 5.17e-3 | 8.24e-2 | **4.92e-3** |

**HV ↑**

| Bài toán | GDE3 | NSDE | OADE gốc | OADE-GapSearch |
|---|---:|---:|---:|---:|
| DTLZ1 | 0.2333820 | 0.2334194 | 0.2330777 | **0.2335064** |
| DTLZ2 | 0.4198928 | 0.4198872 | 0.4190050 | **0.4201702** |
| DTLZ3 | 0.0000000 | 0.0000000 | 0.0769111 | **0.4200596** |
| DTLZ4 | 0.4198915 | **0.4199143** | 0.4189139 | 0.4198286 |
| DTLZ5 | 0.4198928 | 0.4198872 | 0.4190050 | **0.4201702** |
| DTLZ6 | 0.3364805 | 0.3638969 | 0.4199225 | **0.4202042** |
| DTLZ7 | 0.7505940 | 0.7506933 | 0.7022365 | **0.7517686** |

## DTLZ1–7 · 3 mục tiêu

Trung bình trên 30 seed ghép cặp (301–330), quần thể 100 và trần 20.000 lượt đánh giá. Runner chính thức tái lập chính xác IGD, HV và số lượt đánh giá của cả 210 lượt GapSearch đã lưu. Trên DTLZ4, GDE3 và NSDE đạt IGD thấp hơn GapSearch. [CSV](../../src/research/gap_dtlz_many.csv) · [Kiểm định ghép cặp](../../src/research/gap_dtlz_many_paired.csv)

**IGD ↓**

| Bài toán | GDE3 | NSDE | OADE gốc | OADE-GapSearch |
|---|---:|---:|---:|---:|
| DTLZ1 | 3.90e-2 | 3.82e-2 | 6.26e-2 | **2.94e-2** |
| DTLZ2 | 7.24e-2 | **7.22e-2** | 7.77e-2 | 7.23e-2 |
| DTLZ3 | 8.41e1 | 7.97e1 | 3.09e0 | **7.50e-2** |
| DTLZ4 | 7.18e-2 | **7.05e-2** | 7.75e-2 | 7.72e-2 |
| DTLZ5 | 5.56e-3 | 5.57e-3 | 5.98e-3 | **5.28e-3** |
| DTLZ6 | 1.92e-1 | 1.95e-1 | **5.16e-3** | 5.23e-3 |
| DTLZ7 | 7.95e-2 | 7.90e-2 | 3.49e-1 | **7.65e-2** |

**HV ↑**

| Bài toán | GDE3 | NSDE | OADE gốc | OADE-GapSearch |
|---|---:|---:|---:|---:|
| DTLZ1 | 0.1793113 | 0.1799855 | 0.171101 | **0.1845373** |
| DTLZ2 | 0.6792385 | 0.6790349 | 0.6853653 | **0.7106074** |
| DTLZ3 | 0 | 0 | 0.01326361 | **0.6988181** |
| DTLZ4 | 0.6850484 | 0.6875027 | 0.68506 | **0.6983421** |
| DTLZ5 | 0.1507655 | 0.1506888 | 0.1504896 | **0.1513506** |
| DTLZ6 | 0.03833869 | 0.03733332 | 0.1513274 | **0.1514486** |
| DTLZ7 | 1.169028 | 1.170579 | 1.050449 | **1.213182** |

## DTLZ1–7 · 5 mục tiêu

Các bảng trình bày trung bình trên 30 seed ghép cặp (301–330), quần thể 100 và trần 20.000 lượt đánh giá. Cả 210 lượt chạy OADE-GapSearch chính thức khớp chính xác với bản nghiên cứu về IGD, HV, số lượt đánh giá và trạng thái hợp lệ. [CSV](../../src/research/gap_coverage_confirm.csv) · [Mã đối chiếu](../../src/research/verify_gap_five.py)

**IGD ↓**

| Bài toán | GDE3 | NSDE | OADE gốc | OADE-GapSearch |
|---|---:|---:|---:|---:|
| DTLZ1 | 4.06e1 | 3.47e1 | 3.04e0 | **8.62e-2** |
| DTLZ2 | 7.55e-1 | 7.42e-1 | 4.17e-1 | **2.49e-1** |
| DTLZ3 | 4.36e2 | 4.43e2 | 6.49e1 | **2.66e-1** |
| DTLZ4 | 6.28e-1 | 6.42e-1 | 3.67e-1 | **2.45e-1** |
| DTLZ5 | 3.36e-1 | 3.08e-1 | 8.57e-2 | **6.72e-3** |
| DTLZ6 | 8.21e0 | 8.18e0 | 1.99e-1 | **6.22e-3** |
| DTLZ7 | 6.59e-1 | 6.66e-1 | 3.88e-1 | **2.94e-1** |

**HV ↑**

| Bài toán | GDE3 | NSDE | OADE gốc | OADE-GapSearch |
|---|---:|---:|---:|---:|
| DTLZ1 | 0 | 0 | 0.002720051 | **0.07502357** |
| DTLZ2 | 0.04182129 | 0.04857443 | 0.4708724 | **1.115098** |
| DTLZ3 | 0 | 0 | 0 | **1.047323** |
| DTLZ4 | 0.1267444 | 0.1226923 | 0.6666692 | **1.146361** |
| DTLZ5 | 0.002091131 | 0.001799371 | 0.01243589 | **0.01530718** |
| DTLZ6 | 0 | 0 | 0.01167174 | **0.01533835** |
| DTLZ7 | 0.271233 | 0.2592645 | 1.207963 | **1.833394** |

### Độ nhạy khi tịnh tiến và đổi thang mục tiêu

Cả 2.100 lượt trên DTLZ1–7 năm mục tiêu đều hợp lệ (30 seed ghép cặp, trần 20.000 lượt đánh giá). IGD và HV được chấm trong hệ tọa độ gốc. Trong 14 cặp bài toán–chỉ số, OADE-GapSearch suy giảm có ý nghĩa thống kê ở 12 cặp khi tịnh tiến, 8 cặp khi đổi thang riêng từng mục tiêu và 12 cặp khi kết hợp cả hai. Số cặp tương ứng của OADE gốc là 2, 0 và 1 (Wilcoxon ghép cặp, hiệu chỉnh Holm). Khi nhân đồng đều cả năm mục tiêu với 10, chưa phát hiện suy giảm có ý nghĩa ở cả hai thuật toán. Trên DTLZ6, phép biến đổi kết hợp làm IGD trung bình của GapSearch tăng từ 6.22e-3 lên 3.88e-1. OADE gốc đạt 2.14e-1 dưới cùng phép biến đổi. [Các phép biến đổi và kết quả ghép cặp](../../src/research/affine_five_report.md)
