# OADE-NSGA-II

[English](README.md) | **Tiếng Việt**

OADE-NSGA-II là thuật toán tối ưu đa mục tiêu kết hợp tiến hóa vi phân và lai ghép nhị phân mô phỏng với cơ chế chọn lọc của NSGA-II. Dự án có bản Python và tùy chọn tăng tốc bằng Rust.

**OADE-NSGA-II gốc** được chốt tại [oade_nsga2](src/oade_nsga2/) và dùng [cấu hình đối chứng](config/algorithms/oade_nsga2.yaml). **OADE-GapSearch** là thuật toán nâng cấp từ OADE, có [package riêng](src/oade_nsga2_gapsearch/) và [cấu hình benchmark riêng](config/algorithms/oade_gapsearch.yaml). Thuật toán dùng GapSearch cho hai, ba và năm mục tiêu. Nhánh năm mục tiêu kết hợp sửa tọa độ với chọn lọc theo hướng. Các số mục tiêu khác dùng toán tử OADE gốc.

## Kết quả thực nghiệm

Mỗi lần chạy có ngân sách 20.000 lượt đánh giá hàm mục tiêu. IGD đo khoảng cách từ mặt Pareto tham chiếu đến tập nghiệm và càng thấp càng tốt. HV đo siêu thể tích mà tập nghiệm chi phối và càng cao càng tốt.

| Bộ bài toán | Kết quả |
|---|---|
| ZDT · 2 mục tiêu | OADE-GapSearch đạt IGD trung bình thấp nhất và HV trung bình cao nhất trên cả năm bài đã thử khi so với NSGA-II và OADE gốc. |
| DTLZ1–7 · 2 mục tiêu | OADE-GapSearch đạt IGD trung bình thấp nhất trên cả bảy bài và HV trung bình cao nhất trên sáu bài. NSDE dẫn đầu về HV trung bình trên DTLZ4. |
| DTLZ1–7 · 3 mục tiêu | GapSearch đạt HV trung bình cao nhất trên cả bảy bài. So với OADE gốc, kiểm định ghép cặp nghiêng về GapSearch trên sáu bài về HV và bốn bài về IGD. |
| DTLZ1–7 · 5 mục tiêu | OADE-GapSearch đạt IGD trung bình thấp nhất và HV trung bình cao nhất trên cả bảy bài khi so với OADE gốc, GDE3 và NSDE. |

Thí nghiệm dịch chuyển nghiệm ZDT dùng OADE gốc. Khi dịch nghiệm vào bên trong miền tìm kiếm, NSGA-II vượt OADE về IGD trên ZDT1–3.

### ZDT

Các bảng trình bày giá trị trung bình trên 30 seed ghép cặp (301–330), quần thể 100 và trần 20.000 lượt đánh giá mỗi lần chạy. OADE-GapSearch tái lập chính xác IGD, HV và số lượt đánh giá của cả 150 lượt chạy GapSearch đã lưu. [ZDT1–3](src/research/gap_zdt123.csv) · [ZDT4, ZDT6](src/research/coordinate_confirm.csv)

**IGD ↓**

| Bài toán | NSGA-II | OADE gốc | OADE-GapSearch |
|---|---:|---:|---:|
| ZDT1 | 0.0051747 | 0.0045372 | **0.0042292** |
| ZDT2 | 0.0053092 | 0.0048136 | **0.0046573** |
| ZDT3 | 0.0055486 | 0.0053806 | **0.0050030** |
| ZDT4 | 0.0240074 | 0.0142259 | **0.0041649** |
| ZDT6 | 0.0157107 | 0.0039244 | **0.0034392** |

**HV ↑**

| Bài toán | NSGA-II | OADE gốc | OADE-GapSearch |
|---|---:|---:|---:|
| ZDT1 | 0.8681924 | 0.8708826 | **0.8712954** |
| ZDT2 | 0.5342883 | 0.5376612 | **0.5380459** |
| ZDT3 | 1.3256677 | 1.3288226 | **1.3290390** |
| ZDT4 | 0.8404367 | 0.8529244 | **0.8712879** |
| ZDT6 | 0.4832952 | 0.5026359 | **0.5040961** |

### DTLZ1–7 · 2 mục tiêu

Cả 840 lượt chạy đều hợp lệ. Mỗi bài dùng 30 seed ghép cặp (301–330). Bốn thuật toán dùng cùng quần thể khởi tạo uniform gồm 100 cá thể theo từng seed và trần 20.000 lượt đánh giá. Hai bảng trình bày trung bình cộng. So với OADE gốc, kiểm định Wilcoxon ghép cặp cho thấy GapSearch tốt hơn trên 5/7 bài về IGD và 7/7 bài về HV sau hiệu chỉnh Holm chung cho 42 phép so sánh (α = 0,05). [Kết quả theo seed](src/research/gap_dtlz2obj.csv) · [Kiểm định ghép cặp](src/research/gap_dtlz2obj_paired.csv)

**IGD ↓**

| Bài toán | GDE3 | NSDE | OADE gốc | OADE-GapSearch |
|---|---:|---:|---:|---:|
| DTLZ1 | 0.0021846 | 0.0021921 | 0.0024257 | **0.0020787** |
| DTLZ2 | 0.0050530 | 0.0050148 | 0.0050700 | **0.0048776** |
| DTLZ3 | 59.2384144 | 47.9526669 | 1.8349765 | **0.0049087** |
| DTLZ4 | 0.0050111 | 0.0051230 | 0.0050590 | **0.0048561** |
| DTLZ5 | 0.0049285 | 0.0049096 | 0.0050006 | **0.0047362** |
| DTLZ6 | 0.0517835 | 0.0358290 | 0.0049584 | **0.0048239** |
| DTLZ7 | 0.0051241 | 0.0051729 | 0.0823890 | **0.0049186** |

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

### DTLZ1–7 · 3 mục tiêu

Trung bình trên 30 seed ghép cặp (301–330), quần thể 100 và trần 20.000 lượt đánh giá. Runner chính thức tái lập chính xác IGD, HV và số lượt đánh giá của cả 210 lượt GapSearch đã lưu. Trên DTLZ4, GDE3 và NSDE đạt IGD thấp hơn GapSearch. [CSV](src/research/gap_dtlz_many.csv) · [Kiểm định ghép cặp](src/research/gap_dtlz_many_paired.csv)

**IGD ↓**

| Bài toán | GDE3 | NSDE | OADE gốc | OADE-GapSearch |
|---|---:|---:|---:|---:|
| DTLZ1 | 0.03902195 | 0.03824942 | 0.06255783 | **0.02943667** |
| DTLZ2 | 0.0723686 | **0.07218568** | 0.07767727 | 0.07228897 |
| DTLZ3 | 84.09072 | 79.66281 | 3.093507 | **0.07495982** |
| DTLZ4 | 0.07175493 | **0.07052502** | 0.07752036 | 0.07724503 |
| DTLZ5 | 0.005563239 | 0.005573003 | 0.005978753 | **0.005276948** |
| DTLZ6 | 0.1920003 | 0.1950447 | **0.00516493** | 0.005234206 |
| DTLZ7 | 0.07950742 | 0.07897491 | 0.3490411 | **0.07654018** |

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

### DTLZ1–7 · 5 mục tiêu

Các bảng trình bày trung bình trên 30 seed ghép cặp (301–330), quần thể 100 và trần 20.000 lượt đánh giá. Cả 210 lượt chạy OADE-GapSearch chính thức khớp chính xác với bản nghiên cứu về IGD, HV, số lượt đánh giá và trạng thái hợp lệ. [CSV](src/research/gap_coverage_confirm.csv) · [Mã đối chiếu](src/research/verify_gap_five.py)

**IGD ↓**

| Bài toán | GDE3 | NSDE | OADE gốc | OADE-GapSearch |
|---|---:|---:|---:|---:|
| DTLZ1 | 40.58122 | 34.68182 | 3.037358 | **0.08618333** |
| DTLZ2 | 0.7553974 | 0.7416569 | 0.4166571 | **0.2488466** |
| DTLZ3 | 435.5422 | 443.132 | 64.9378 | **0.266243** |
| DTLZ4 | 0.6278871 | 0.6422008 | 0.3669837 | **0.2454641** |
| DTLZ5 | 0.3358866 | 0.3077403 | 0.08572504 | **0.006723278** |
| DTLZ6 | 8.206306 | 8.175235 | 0.1994313 | **0.006218993** |
| DTLZ7 | 0.6590614 | 0.6659713 | 0.3879544 | **0.2944816** |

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

## Chỉ mục báo cáo và hướng dẫn tái lập

- [Kết quả từng bài toán ZDT](docs/reports/zdt_six_fixed_oade_report.md)
- [Kết quả DTLZ theo số mục tiêu](docs/reports/dtlz1_7_oade_gde3_nsde.md)
- [Đồ thị mặt Pareto](docs/reports/oade_zdt_pareto_fronts.md)
- [Ảnh hưởng của vị trí nghiệm tối ưu](docs/reports/bias_location_check_report.md)
- [Ảnh hưởng của từng thành phần thuật toán](docs/reports/mechanism_zdt46_report.md)
- [Độ nhạy tham số](docs/reports/mechanism_sensitivity_report.md)
- [Cài đặt thuật toán](docs/protocols/oade_implementations.md)
- [Quy trình tái lập thí nghiệm ZDT](docs/protocols/zdt_six_fixed_oade.md)
- [Biên dịch Rust và kiểm tra tính nhất quán](CHANGELOG.md)
- [Mục lục tài liệu](docs/index.md)

Khi sử dụng lại nội dung dự án, cần xin phép trước bằng văn bản và trích dẫn phiên bản đã dùng. Xem [điều khoản và mẫu trích dẫn](LICENSE).
