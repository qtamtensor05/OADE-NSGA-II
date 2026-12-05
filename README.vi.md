# OADE-NSGA-II

[English](README.md) | **Tiếng Việt**

OADE-NSGA-II là thuật toán tối ưu đa mục tiêu kết hợp tiến hóa vi phân và lai ghép nhị phân mô phỏng với cơ chế chọn lọc của NSGA-II. Dự án có bản Python và tùy chọn tăng tốc bằng Rust.

## Kết quả thực nghiệm

Mỗi lần chạy có ngân sách 20.000 lượt đánh giá hàm mục tiêu. IGD đo khoảng cách từ mặt Pareto tham chiếu đến tập nghiệm và càng thấp càng tốt. HV đo siêu thể tích mà tập nghiệm chi phối và càng cao càng tốt.

| Bộ bài toán | Kết quả |
|---|---|
| ZDT · 2 mục tiêu | OADE đạt IGD trung bình thấp nhất và HV trung bình cao nhất trên ZDT1, ZDT2, ZDT3 và ZDT6. NSGA-II dẫn đầu trên ZDT4. Khi so với năm thuật toán đối chứng, 44/50 phép so sánh nghiêng về OADE có ý nghĩa thống kê sau hiệu chỉnh Holm. Sáu phép còn lại chưa cho thấy khác biệt rõ rệt (899/900 lần chạy hợp lệ). |
| DTLZ1–7 · 2 mục tiêu | Xét riêng từng đối thủ GDE3 và NSDE, mỗi đối thủ đạt HV cao hơn OADE có ý nghĩa thống kê trên bốn trong bảy bài toán. OADE đạt HV cao hơn mỗi đối thủ trên một bài. |
| DTLZ1–7 · 3 mục tiêu | So với từng đối thủ, OADE đạt IGD tốt hơn trên hai bài và kém hơn trên ba bài. Với HV, năm trong bảy bài chưa cho thấy khác biệt có ý nghĩa thống kê với từng đối thủ. |
| DTLZ1–7 · 5 mục tiêu | OADE đạt IGD thấp hơn cả GDE3 và NSDE có ý nghĩa thống kê trên cả bảy bài, đồng thời đạt HV cao hơn trên năm bài. Hai bài còn lại chưa cho thấy khác biệt có ý nghĩa thống kê về HV với từng đối thủ. |

Thí nghiệm DTLZ có 1.259/1.260 lần chạy hợp lệ. Trên ZDT, lợi thế phụ thuộc vào vị trí nghiệm tối ưu. Khi dịch nghiệm vào bên trong miền tìm kiếm, NSGA-II vượt OADE về IGD trên ZDT1–3.

### ZDT

Trung bình trên các lần chạy hợp lệ. Giá trị tốt nhất trên mỗi dòng được in đậm.

**IGD ↓**

| Bài toán | NSGA-II | D-NSGA-II | CGDE-NSGA-II | GDE3 | NSDE | OADE-NSGA-II |
|---|---:|---:|---:|---:|---:|---:|
| ZDT1 | 5.175e-3 | 5.633e-3 | 5.202e-3 | 4.961e-3 | 4.872e-3 | **4.47e-3** |
| ZDT2 | 5.405e-3 | 5.881e-3 | 5.539e-3 | 8.597e-2 | 1.665e-1 | **4.71e-3** |
| ZDT3 | 7.191e-3 | 5.568e-3 | 6.126e-3 | 5.349e-3 | 5.186e-3 | **4.998e-3** |
| ZDT4 | **9.953e-3** | 1.997e-2 | 2.32e0 | 8.542e0 | 6.938e0 | 3.979e-2 |
| ZDT6 | 1.637e-2 | 2.259e-2 | 4.828e-3 | 1.154e-2 | 2.588e-2 | **3.881e-3** |

**HV ↑**

| Bài toán | NSGA-II | D-NSGA-II | CGDE-NSGA-II | GDE3 | NSDE | OADE-NSGA-II |
|---|---:|---:|---:|---:|---:|---:|
| ZDT1 | 8.681e-1 | 8.671e-1 | 8.699e-1 | 8.686e-1 | 8.689e-1 | **8.708e-1** |
| ZDT2 | 5.341e-1 | 5.327e-1 | 5.365e-1 | 4.78e-1 | 4.218e-1 | **5.377e-1** |
| ZDT3 | 1.047e0 | 1.047e0 | 1.051e0 | 1.048e0 | 1.048e0 | **1.051e0** |
| ZDT4 | **8.594e-1** | 8.467e-1 | 1.647e-2 | 0 | 0 | 8.139e-1 |
| ZDT6 | 4.179e-1 | 4.089e-1 | 4.379e-1 | 4.249e-1 | 4.175e-1 | **4.381e-1** |

### DTLZ1–7 · 2 mục tiêu

| Bài toán | GDE3 IGD ↓ | NSDE IGD ↓ | OADE IGD ↓ | GDE3 HV ↑ | NSDE HV ↑ | OADE HV ↑ |
|---|---:|---:|---:|---:|---:|---:|
| DTLZ1 | **0.002152** | 0.0021947 | 0.0022372 | 0.2334 | **0.23341** | 0.23324 |
| DTLZ2 | 0.0050022 | **0.0049256** | 0.0050875 | **0.41989** | 0.41984 | 0.41896 |
| DTLZ3 | 62.965 | 49.026 | **1.3754** | 0 | 0 | **0.07653** |
| DTLZ4 | 0.041919 | 0.04385 | **0.0051036** | 0.40442 | 0.40359 | **0.41887** |
| DTLZ5 | 0.0048942 | **0.0048705** | 0.0050283 | **0.41989** | 0.41984 | 0.41896 |
| DTLZ6 | 0.05143 | 0.036248 | **0.0049786** | 0.33729 | 0.36309 | **0.4199** |
| DTLZ7 | 0.0051824 | **0.0051745** | 0.074715 | 0.75054 | **0.75065** | 0.70712 |

### DTLZ1–7 · 3 mục tiêu

| Bài toán | GDE3 IGD ↓ | NSDE IGD ↓ | OADE IGD ↓ | GDE3 HV ↑ | NSDE HV ↑ | OADE HV ↑ |
|---|---:|---:|---:|---:|---:|---:|
| DTLZ1 | 0.044413 | 0.042903 | **0.028733** | 0.17716 | 0.17747 | **0.18498** |
| DTLZ2 | 0.072544 | **0.072279** | 0.075634 | 0.67813 | 0.67966 | **0.68517** |
| DTLZ3 | 78.98 | 79.155 | **2.6145** | 0 | 0 | **0.052278** |
| DTLZ4 | **0.0716** | 0.072236 | 0.078493 | 0.68237 | **0.68423** | 0.68266 |
| DTLZ5 | 0.0057733 | **0.0055894** | 0.0058815 | 0.15072 | **0.15072** | 0.15042 |
| DTLZ6 | 0.19809 | 0.19075 | **0.0051463** | 0.03614 | 0.038802 | **0.1513** |
| DTLZ7 | 0.092683 | **0.078636** | 0.24952 | 1.1629 | **1.1743** | 1.1077 |

### DTLZ1–7 · 5 mục tiêu

| Bài toán | GDE3 IGD ↓ | NSDE IGD ↓ | OADE IGD ↓ | GDE3 HV ↑ | NSDE HV ↑ | OADE HV ↑ |
|---|---:|---:|---:|---:|---:|---:|
| DTLZ1 | 40.043 | 42.883 | **1.4346** | 0 | 0 | **0.0050822** |
| DTLZ2 | 0.7371 | 0.74411 | **0.41012** | 0.044787 | 0.04559 | **0.49976** |
| DTLZ3 | 422.05 | 445.55 | **55.542** | **0** | **0** | **0** |
| DTLZ4 | 0.61536 | 0.64136 | **0.35983** | 0.13054 | 0.11588 | **0.68064** |
| DTLZ5 | 0.32043 | 0.33317 | **0.083825** | 0.0018291 | 0.0016681 | **0.013006** |
| DTLZ6 | 8.0726 | 8.2547 | **0.21884** | 0 | 0 | **0.011304** |
| DTLZ7 | 0.65408 | 0.67433 | **0.38548** | 0.27952 | 0.2597 | **1.2236** |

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
