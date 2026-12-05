# OADE-NSGA-II

**Ngôn ngữ:** [English](README.md) | **Tiếng Việt**

Khi sử dụng lại tài liệu hoặc mã nguồn của dự án, bạn cần xin phép trước bằng văn bản và trích dẫn phiên bản đã dùng. Xem [điều khoản, cách xin phép và mẫu trích dẫn](LICENSE).

OADE-NSGA-II kết hợp sinh nghiệm DE/SBX, thích nghi F/CR, bơm đa dạng OBL định kỳ, adaptive restart và chọn lọc NSGA-II. Bản 0.2.0 tích hợp Rust vào solver OADE chính. Xem [lịch sử cập nhật, hướng dẫn build và kết quả đối chứng](CHANGELOG.md).

## Tóm tắt bằng chứng (cập nhật 27/11/2026)

- **Đứng vững — ZDT6:** OADE tốt hơn có ý nghĩa cả năm baseline về IGD và bốn baseline về HV. Khi dời nghiệm tối ưu vào trong miền, OADE vẫn có IGD tốt hơn NSGA-II khoảng 7 lần.
- **Chỉ đúng trên ZDT gốc — ZDT1/2/3:** ưu thế có ý nghĩa của OADE đảo chiều khi nghiệm tối ưu không nằm trên biên; khi đó NSGA-II tốt hơn OADE 20–40% về IGD.
- **Chưa thắng — ZDT4:** trên bài gốc, OADE không khác biệt có ý nghĩa với NSGA-II/D-NSGA-II. Khi nghiệm tối ưu không ở tâm miền, OADE kẹt ở front cục bộ 29/30 lượt. Lợi ích của OBL trên ZDT4 chủ yếu đến từ việc nghiệm tối ưu nằm ở tâm.
- **Cơ chế:** chưa có bằng chứng rằng thích nghi F/CR, thích nghi xác suất toán tử hay restart cải thiện chất lượng. Cố định F/CR tốt hơn bản đầy đủ trên ZDT4; chỉ dùng DE tốt hơn trên ZDT6.
- **Phạm vi:** chỉ ZDT hai mục tiêu và một mức ngân sách 20.000 FE. Đã hoàn tất đối chứng DTLZ1–7 với GDE3 và NSDE. WFG và bài thực tế vẫn chưa có kết quả với bộ thuật toán hiện tại.

Chi tiết ở [giới hạn khi đọc kết quả so sánh](#giới-hạn-khi-đọc-kết-quả-so-sánh) và [trạng thái nghiên cứu](#trạng-thái-nghiên-cứu).

## Thuật toán

| Thành phần | Cơ chế | Giá trị cố định |
|---|---|---|
| Khởi tạo | Uniform theo seed, dùng chung với mọi baseline | — |
| Sinh con | Mỗi cá thể sinh một con: DE với xác suất pDE, ngược lại SBX + đột biến đa thức | SBX η=20, p_c=0,9; đột biến η=20 |
| DE | 70% DE/current-to-pbest/1 trong 5 láng giềng gần nhất (không gian mục tiêu chuẩn hóa), 30% DE/rand/1 trên toàn quần thể; lai nhị phân; gene vượt biên được clip | 5 láng giềng |
| Thích nghi F/CR | F ~ Cauchy(μF; 0,1), CR ~ N(μCR; 0,1); μ cập nhật từ các DE trial không bị trội (Lehmer mean cho F), hệ số học 0,1 | μF=0,65, μCR=0,5 ban đầu |
| Thích nghi pDE | Theo tỷ lệ thành công của DE so với SBX, chuẩn hóa theo số trial, kẹp trong [0,2; 0,8] | pDE=0,5 ban đầu |
| OBL định kỳ | Mỗi 10 thế hệ, phản chiếu tĩnh (xl+xu−x) hoặc động (theo biên quần thể) một phần cá thể | Jump rate 0,2 |
| Restart | Khi điểm lý tưởng không đổi trong 20 thế hệ và đa dạng sụp đổ: giữ 80% elite, sinh lại phần còn lại bằng OBL/Gauss | Tolerance 10⁻⁴, ngưỡng đa dạng 0,02 |
| Chọn lọc | Sắp xếp không trội và crowding của NSGA-II, loại nghiệm trùng trong không gian mục tiêu | — |

Mọi đánh giá mục tiêu, kể cả OBL và restart, đều tính vào ngân sách. [Mô tả bản production và bản nghiên cứu](docs/protocols/oade_implementations.md) · [Mã nguồn](src/oade_nsga2/).

## Baseline so sánh hiện tại — sáu thuật toán

Từ 19/11/2026, nhóm so sánh chính gồm **OADE_NSGAII, NSGA2, DNSGA2, CGDE_NSGAII, GDE3, NSDE**. Bỏ CE-MOEA, R-NSGA-II và SDR-OLS khỏi bộ chạy chính; mã nguồn/cấu hình cũ được giữ để truy xuất lịch sử.

| Thuật toán | Triển khai | Vai trò đối chứng |
|---|---|---|
| OADE-NSGA-II | Solver production cục bộ, cấu hình cố định | Thuật toán đề xuất |
| NSGA-II | pymoo | Mốc nền NSGA-II |
| D-NSGA-II | pymoo | Phản ứng đa dạng; ở đây đo trên bài tĩnh |
| CGDE-NSGA-II | Bản tái dựng đã có, giữ nguyên | DE xuyên thế hệ và lân cận |
| GDE3 | pymoo 0.6.2+ | Cạnh tranh cha–con bằng DE |
| NSDE | pymoo 0.6.2+ | DE với sorting/survival NSGA-II |

GDE3/NSDE dùng trực tiếp thuật toán trong thư viện: `DE/rand/1/bin`, F=0,5, CR=0,5, gamma=10⁻⁴, bounce-back repair và RankAndCrowding mặc định. Cả sáu nhận cùng khởi tạo uniform theo bài/seed, không dùng LHS mặc định của NSDE. Không dựng lại toán tử tìm kiếm của hai thuật toán mới.

[Giao thức thực thi](docs/protocols/zdt_six_fixed_oade.md) · [Cấu hình bộ chạy](config/suites/zdt_six_fixed_oade.yaml) · [Danh mục baseline](docs/protocols/baselines.md).

## Cấu hình thí nghiệm và trạng thái kết quả

| Thành phần | Thiết lập |
|---|---|
| Bài toán | ZDT1/2/3: D=30; ZDT4/6: D=10; mọi bài M=2 |
| Quần thể / ngân sách | 100 / tối đa 20.000 đánh giá mục tiêu mỗi lượt |
| Seed | 42–71, 30 lượt mỗi thuật toán/bài |
| Tổng | **900 lượt chạy mới**, tối đa 18 triệu FE solver |
| Thống kê | OADE so với năm baseline: **50 endpoint**, Holm chung, alpha=0,05 |
| Chạy song song | Mặc định 8 process; đổi bằng `--jobs` |
| Output mới | `results/experiments/zdt_six_fixed_oade_v1/` |

<!-- six-solver-audited-results:start -->

**Đã hoàn tất 900 lượt, 899 hợp lệ.** Sau Holm chung 50 endpoint: **OADE tốt hơn 44, 6 NS, không có endpoint baseline tốt hơn có ý nghĩa**. Một lượt CGDE–ZDT4 seed 63 có front suy biến; nhóm này dùng 29 lượt hợp lệ, các nhóm khác 30. OADE có mean tốt nhất ở ZDT1/2/3/6; NSGA-II có mean tốt nhất trên ZDT4. [Audited report](docs/reports/zdt_six_fixed_oade_report.md).

Ô là mean (best run): min IGD/max HV; in đậm hai đại lượng riêng theo số chưa làm tròn. Best hai chỉ số có thể thuộc seed khác nhau; NS không chứng minh tương đương.

### IGD ↓ — mean (best)

| Problem | NSGA2 | DNSGA2 | CGDE_NSGAII | GDE3 | NSDE | OADE_NSGAII |
|---|---:|---:|---:|---:|---:|---:|
| ZDT1 | 5.175e-3 (4.417e-3) | 5.633e-3 (4.97e-3) | 5.202e-3 (4.584e-3) | 4.961e-3 (4.469e-3) | 4.872e-3 (4.373e-3) | **4.47e-3** (**3.952e-3**) |
| ZDT2 | 5.405e-3 (4.938e-3) | 5.881e-3 (5.189e-3) | 5.539e-3 (4.774e-3) | 8.597e-2 (4.764e-3) | 1.665e-1 (4.535e-3) | **4.71e-3** (**4.149e-3**) |
| ZDT3 | 7.191e-3 (4.695e-3) | 5.568e-3 (5.049e-3) | 6.126e-3 (5.246e-3) | 5.349e-3 (4.917e-3) | 5.186e-3 (4.565e-3) | **4.998e-3** (**4.453e-3**) |
| ZDT4 | **9.953e-3** (4.767e-3) | 1.997e-2 (**4.574e-3**) | 2.32e0 (4.666e-1) | 8.542e0 (5.599e0) | 6.938e0 (3.668e0) | 3.979e-2 (4.636e-3) |
| ZDT6 | 1.637e-2 (1.299e-2) | 2.259e-2 (1.699e-2) | 4.828e-3 (4.24e-3) | 1.154e-2 (8.408e-3) | 2.588e-2 (7.242e-3) | **3.881e-3** (**3.461e-3**) |

### HV ↑ — mean (best)

| Problem | NSGA2 | DNSGA2 | CGDE_NSGAII | GDE3 | NSDE | OADE_NSGAII |
|---|---:|---:|---:|---:|---:|---:|
| ZDT1 | 8.681e-1 (8.686e-1) | 8.671e-1 (8.683e-1) | 8.699e-1 (8.706e-1) | 8.686e-1 (8.693e-1) | 8.689e-1 (8.695e-1) | **8.708e-1** (**8.713e-1**) |
| ZDT2 | 5.341e-1 (5.349e-1) | 5.327e-1 (5.345e-1) | 5.365e-1 (5.373e-1) | 4.78e-1 (5.356e-1) | 4.218e-1 (5.359e-1) | **5.377e-1** (**5.38e-1**) |
| ZDT3 | 1.047e0 (1.049e0) | 1.047e0 (1.048e0) | 1.051e0 (1.051e0) | 1.048e0 (1.049e0) | 1.048e0 (1.049e0) | **1.051e0** (**1.052e0**) |
| ZDT4 | **8.594e-1** (8.686e-1) | 8.467e-1 (8.688e-1) | 1.647e-2 (2.453e-1) | 0 (0) | 0 (0) | 8.139e-1 (**8.693e-1**) |
| ZDT6 | 4.179e-1 (4.226e-1) | 4.089e-1 (4.17e-1) | 4.379e-1 (4.385e-1) | 4.249e-1 (4.297e-1) | 4.175e-1 (4.315e-1) | **4.381e-1** (**4.385e-1**) |

<!-- deb-metrics-results:start -->

Hai bảng bổ sung dùng cùng 899 run hợp lệ: CGDE–ZDT4 có 29 run, các nhóm khác 30. Mean và phương sai dân số (mẫu số R, `ddof=0`) được tính trên giá trị từng run. Cả Υ và Δ đều càng nhỏ càng tốt; in đậm mean nhỏ nhất theo bài, dựa trên số chưa làm tròn. Đây là thống kê mô tả; kiểm định Holm bên dưới chỉ áp dụng cho IGD/HV. Bảng II/III đánh số theo Deb et al. (2002).

### Bảng II — Convergence metric Υ ↓

Mỗi thuật toán: **dòng trên là Mean, dòng dưới là Variance**.

<table>
  <thead>
    <tr><th>Thuật toán</th><th>ZDT1</th><th>ZDT2</th><th>ZDT3</th><th>ZDT4</th><th>ZDT6</th></tr>
  </thead>
  <tbody>
    <tr><td rowspan="2">NSGA2</td><td align="right">2.2348e-03</td><td align="right">2.4863e-03</td><td align="right">1.3769e-03</td><td align="right"><strong>6.9653e-03</strong></td><td align="right">1.6054e-02</td></tr>
    <tr><td align="right">7.0131e-08</td><td align="right">1.3827e-07</td><td align="right">1.2695e-08</td><td align="right">1.4216e-05</td><td align="right">4.4706e-06</td></tr>
    <tr><td rowspan="2">DNSGA2</td><td align="right">2.8974e-03</td><td align="right">3.2709e-03</td><td align="right">1.6760e-03</td><td align="right">1.3031e-02</td><td align="right">2.2695e-02</td></tr>
    <tr><td align="right">1.5361e-07</td><td align="right">3.3720e-07</td><td align="right">2.6135e-08</td><td align="right">4.6938e-04</td><td align="right">8.9087e-06</td></tr>
    <tr><td rowspan="2">CGDE_NSGAII</td><td align="right"><strong>7.2046e-04</strong></td><td align="right"><strong>7.2782e-04</strong></td><td align="right"><strong>8.4640e-04</strong></td><td align="right">2.5441e+00</td><td align="right"><strong>5.6601e-04</strong></td></tr>
    <tr><td align="right">2.4015e-09</td><td align="right">3.2820e-09</td><td align="right">2.6503e-09</td><td align="right">3.1629e+00</td><td align="right">1.7199e-09</td></tr>
    <tr><td rowspan="2">GDE3</td><td align="right">1.8007e-03</td><td align="right">1.8516e-03</td><td align="right">1.4047e-03</td><td align="right">2.6912e+01</td><td align="right">1.0764e-02</td></tr>
    <tr><td align="right">2.2505e-08</td><td align="right">2.0834e-07</td><td align="right">9.2944e-09</td><td align="right">5.1855e+01</td><td align="right">2.1147e-06</td></tr>
    <tr><td rowspan="2">NSDE</td><td align="right">1.6374e-03</td><td align="right">1.3625e-03</td><td align="right">1.2684e-03</td><td align="right">2.6735e+01</td><td align="right">7.4932e-03</td></tr>
    <tr><td align="right">1.2610e-08</td><td align="right">4.6051e-07</td><td align="right">4.8345e-09</td><td align="right">5.1947e+01</td><td align="right">2.0685e-06</td></tr>
    <tr><td rowspan="2">OADE_NSGAII</td><td align="right">7.8155e-04</td><td align="right">7.4881e-04</td><td align="right">8.5883e-04</td><td align="right">3.8085e-02</td><td align="right">1.2273e-03</td></tr>
    <tr><td align="right">3.3734e-09</td><td align="right">3.7071e-09</td><td align="right">2.2691e-09</td><td align="right">5.9209e-03</td><td align="right">1.8040e-08</td></tr>
  </tbody>
</table>

### Bảng III — Diversity metric Δ ↓

Mỗi thuật toán: **dòng trên là Mean, dòng dưới là Variance**.

<table>
  <thead>
    <tr><th>Thuật toán</th><th>ZDT1</th><th>ZDT2</th><th>ZDT3</th><th>ZDT4</th><th>ZDT6</th></tr>
  </thead>
  <tbody>
    <tr><td rowspan="2">NSGA2</td><td align="right">3.4968e-01</td><td align="right">3.4559e-01</td><td align="right">5.5206e-01</td><td align="right">4.0147e-01</td><td align="right">3.3786e-01</td></tr>
    <tr><td align="right">8.1914e-04</td><td align="right">9.5195e-04</td><td align="right">6.1092e-04</td><td align="right">2.5620e-02</td><td align="right">6.0995e-04</td></tr>
    <tr><td rowspan="2">DNSGA2</td><td align="right"><strong>3.3776e-01</strong></td><td align="right"><strong>3.4071e-01</strong></td><td align="right">5.4211e-01</td><td align="right"><strong>3.9833e-01</strong></td><td align="right">3.5114e-01</td></tr>
    <tr><td align="right">5.6915e-04</td><td align="right">1.0573e-03</td><td align="right">3.4178e-04</td><td align="right">6.5907e-03</td><td align="right">7.1913e-04</td></tr>
    <tr><td rowspan="2">CGDE_NSGAII</td><td align="right">5.1806e-01</td><td align="right">5.5545e-01</td><td align="right">6.6530e-01</td><td align="right">8.1657e-01</td><td align="right">6.6988e-01</td></tr>
    <tr><td align="right">4.5954e-03</td><td align="right">3.5296e-03</td><td align="right">1.1084e-03</td><td align="right">3.2703e-03</td><td align="right">1.6770e-03</td></tr>
    <tr><td rowspan="2">GDE3</td><td align="right">3.5093e-01</td><td align="right">4.4231e-01</td><td align="right">5.3140e-01</td><td align="right">9.4363e-01</td><td align="right"><strong>3.3060e-01</strong></td></tr>
    <tr><td align="right">6.8594e-04</td><td align="right">4.8431e-02</td><td align="right">3.4406e-04</td><td align="right">5.9575e-03</td><td align="right">5.9186e-04</td></tr>
    <tr><td rowspan="2">NSDE</td><td align="right">3.4990e-01</td><td align="right">5.2035e-01</td><td align="right"><strong>5.2847e-01</strong></td><td align="right">9.2765e-01</td><td align="right">3.5644e-01</td></tr>
    <tr><td align="right">9.1802e-04</td><td align="right">8.3941e-02</td><td align="right">3.7982e-04</td><td align="right">1.2274e-02</td><td align="right">1.5135e-02</td></tr>
    <tr><td rowspan="2">OADE_NSGAII</td><td align="right">3.6366e-01</td><td align="right">3.6948e-01</td><td align="right">5.4395e-01</td><td align="right">4.0232e-01</td><td align="right">3.4681e-01</td></tr>
    <tr><td align="right">1.0134e-03</td><td align="right">8.4133e-04</td><td align="right">5.1888e-04</td><td align="right">2.5441e-02</td><td align="right">7.6387e-04</td></tr>
  </tbody>
</table>

Υ dùng 500 điểm tham chiếu xấp xỉ đều theo độ dài cung trên front giải tích ZDT. Δ dùng hai extreme thật và khoảng cách giữa các nghiệm nondominated liên tiếp; trên ZDT3, khoảng cách qua các đoạn rời vẫn được tính theo công thức gốc. [Phương pháp và giới hạn](docs/protocols/deb_metrics.md).

[CSV Υ](results/experiments/zdt_six_fixed_oade_v1/derived/deb_metrics/convergence_metric_results.csv) · [CSV Δ](results/experiments/zdt_six_fixed_oade_v1/derived/deb_metrics/diversity_metric_results.csv) · [Excel](results/experiments/zdt_six_fixed_oade_v1/derived/deb_metrics/experimental_results.xlsx) · [Per-run data](results/experiments/zdt_six_fixed_oade_v1/derived/deb_metrics/detailed_run_results.csv)

<!-- deb-metrics-results:end -->

Kết quả sau Holm, theo thứ tự **IGD / HV**; +: OADE tốt hơn có ý nghĩa, NS: chưa phát hiện khác biệt.

| Baseline | ZDT1 | ZDT2 | ZDT3 | ZDT4 | ZDT6 | OADE better / 10 |
|---|---|---|---|---|---|---:|
| NSGA2 | + / + | + / + | + / + | NS / NS | + / + | 8 |
| DNSGA2 | + / + | + / + | + / + | NS / NS | + / + | 8 |
| CGDE_NSGAII | + / + | + / + | + / + | + / + | + / NS | 9 |
| GDE3 | + / + | + / + | + / + | + / + | + / + | 10 |
| NSDE | + / + | + / + | NS / + | + / + | + / + | 9 |

![Paired effects after global Holm](docs/reports/figures/zdt_six/paired_effects.png)

Màu là rank-biserial (dương có lợi cho OADE), không phải phần trăm cải thiện. GDE3/NSDE nhanh hơn trong runtime đo được nhưng kém rõ trên ZDT4 (HV=0); NSDE–ZDT3 IGD và CGDE–ZDT6 HV vẫn NS. Audit khớp 900 primary, 30 summary và 50 kiểm định; sai lệch objective/IGD/HV bằng 0. [Dữ liệu kiểm định và giới hạn diễn giải](docs/reports/zdt_six_fixed_oade_report.md).

![IGD median and IQR, current six-solver study](docs/reports/figures/zdt_six/igd_log_comparison.png)

Điểm là median, đoạn là Q1–Q3, trục log10 chung; không phải CI. [Phân bố IGD đầy đủ](docs/reports/figures/zdt_six/igd_distribution.png) · [Phân bố HV](docs/reports/figures/zdt_six/hv_distribution.png) · [Runtime](docs/reports/figures/zdt_six/runtime_distribution.png) · [Pareto OADE từ dữ liệu mới](docs/reports/oade_zdt_pareto_fronts.md).

<!-- six-solver-audited-results:end -->

## So sánh trên DTLZ1–7

OADE-NSGA-II, GDE3 và NSDE chạy trên 21 cấu hình (7 bài × 2, 3 hoặc 5 mục tiêu), với quần thể 100, tối đa 20.000 lượt đánh giá, 5 worker và 20 seed ghép cặp (42–61). Trong 1.260 lượt, 1.259 lượt hợp lệ. Front của NSDE bị suy biến trên DTLZ4, M = 2, seed 52. Các thống kê của NSDE ở cấu hình này dùng 19 lượt.

Mỗi ô ghi trung bình (lượt tốt nhất) trên các seed hợp lệ. Số in đậm đánh dấu trung bình và lượt tốt nhất theo từng hàng, xét riêng trên giá trị trước khi làm tròn.

Các bảng kiểm định đếm kết quả trên 7 bài ở từng M. Kiểm định Wilcoxon ghép cặp dùng hiệu chỉnh Holm trên toàn bộ 42 so sánh của mỗi chỉ tiêu, với α = 0,05.

### M = 2

#### IGD ↓ — mean (best)

| Bài toán | GDE3 | NSDE | OADE_NSGAII |
|---|---:|---:|---:|
| DTLZ1 | **0.002152** (**0.002041**) | 0.002195 (0.002061) | 0.002237 (0.002125) |
| DTLZ2 | 0.005002 (0.004687) | **0.004926** (**0.004604**) | 0.005088 (0.004664) |
| DTLZ3 | 62.96 (45.36) | 49.03 (31.52) | **1.375** (**0.00981**) |
| DTLZ4 | 0.04192 (0.004745) | 0.04385 (**0.004689**) | **0.005104** (0.004788) |
| DTLZ5 | 0.004894 (0.004672) | **0.004871** (**0.00459**) | 0.005028 (0.004656) |
| DTLZ6 | 0.05143 (0.0428) | 0.03625 (0.02978) | **0.004979** (**0.004626**) |
| DTLZ7 | 0.005182 (0.004857) | **0.005174** (**0.00484**) | 0.07471 (0.004851) |

#### HV ↑ — mean (best)

| Bài toán | GDE3 | NSDE | OADE_NSGAII |
|---|---:|---:|---:|
| DTLZ1 | 0.2334 (0.2335) | **0.2334** (**0.2335**) | 0.2332 (0.2334) |
| DTLZ2 | **0.4199** (**0.4202**) | 0.4198 (0.4201) | 0.419 (0.4194) |
| DTLZ3 | 0 (0) | 0 (0) | **0.07653** (**0.4115**) |
| DTLZ4 | 0.4044 (0.4201) | 0.4036 (**0.4202**) | **0.4189** (0.4193) |
| DTLZ5 | **0.4199** (**0.4202**) | 0.4198 (0.4201) | 0.419 (0.4194) |
| DTLZ6 | 0.3373 (0.3537) | 0.3631 (0.3744) | **0.4199** (**0.4202**) |
| DTLZ7 | 0.7505 (0.7509) | **0.7507** (0.7511) | 0.7071 (**0.7518**) |

#### Kiểm định ghép cặp theo seed

| Chỉ tiêu | Đối thủ | OADE tốt hơn | Chưa thấy khác biệt có ý nghĩa | Đối thủ tốt hơn |
|---|---|---:|---:|---:|
| IGD | GDE3 | 2 | 4 | 1 |
| IGD | NSDE | 2 | 5 | 0 |
| HV | GDE3 | 1 | 2 | 4 |
| HV | NSDE | 1 | 2 | 4 |

### M = 3

#### IGD ↓ — mean (best)

| Bài toán | GDE3 | NSDE | OADE_NSGAII |
|---|---:|---:|---:|
| DTLZ1 | 0.04441 (**0.02615**) | 0.0429 (0.02731) | **0.02873** (0.02649) |
| DTLZ2 | 0.07254 (**0.06803**) | **0.07228** (0.06848) | 0.07563 (0.06981) |
| DTLZ3 | 78.98 (48.69) | 79.16 (59.08) | **2.615** (**0.1064**) |
| DTLZ4 | **0.0716** (0.06821) | 0.07224 (**0.06785**) | 0.07849 (0.07285) |
| DTLZ5 | 0.005773 (0.005313) | **0.005589** (**0.005194**) | 0.005881 (0.005321) |
| DTLZ6 | 0.1981 (0.148) | 0.1908 (0.1469) | **0.005146** (**0.004874**) |
| DTLZ7 | 0.09268 (0.0725) | **0.07864** (0.07205) | 0.2495 (**0.07192**) |

#### HV ↑ — mean (best)

| Bài toán | GDE3 | NSDE | OADE_NSGAII |
|---|---:|---:|---:|
| DTLZ1 | 0.1772 (**0.1863**) | 0.1775 (0.1856) | **0.185** (0.1862) |
| DTLZ2 | 0.6781 (0.6868) | 0.6797 (0.6884) | **0.6852** (**0.6961**) |
| DTLZ3 | 0 (0) | 0 (0) | **0.05228** (**0.5899**) |
| DTLZ4 | 0.6824 (**0.6966**) | **0.6842** (0.6964) | 0.6827 (0.6946) |
| DTLZ5 | 0.1507 (**0.1513**) | **0.1507** (0.1509) | 0.1504 (0.1508) |
| DTLZ6 | 0.03614 (0.05541) | 0.0388 (0.05349) | **0.1513** (**0.1515**) |
| DTLZ7 | 1.163 (1.19) | **1.174** (1.201) | 1.108 (**1.229**) |

#### Kiểm định ghép cặp theo seed

| Chỉ tiêu | Đối thủ | OADE tốt hơn | Chưa thấy khác biệt có ý nghĩa | Đối thủ tốt hơn |
|---|---|---:|---:|---:|
| IGD | GDE3 | 2 | 2 | 3 |
| IGD | NSDE | 2 | 2 | 3 |
| HV | GDE3 | 1 | 5 | 1 |
| HV | NSDE | 1 | 5 | 1 |

### M = 5

#### IGD ↓ — mean (best)

| Bài toán | GDE3 | NSDE | OADE_NSGAII |
|---|---:|---:|---:|
| DTLZ1 | 40.04 (13.45) | 42.88 (20.66) | **1.435** (**0.1231**) |
| DTLZ2 | 0.7371 (0.6662) | 0.7441 (0.6495) | **0.4101** (**0.3677**) |
| DTLZ3 | 422 (199.2) | 445.5 (290.8) | **55.54** (**17.12**) |
| DTLZ4 | 0.6154 (0.4654) | 0.6414 (0.5029) | **0.3598** (**0.3195**) |
| DTLZ5 | 0.3204 (0.2048) | 0.3332 (0.2456) | **0.08382** (**0.04724**) |
| DTLZ6 | 8.073 (7.073) | 8.255 (7.646) | **0.2188** (**0.1378**) |
| DTLZ7 | 0.6541 (0.5933) | 0.6743 (0.5905) | **0.3855** (**0.3665**) |

#### HV ↑ — mean (best)

| Bài toán | GDE3 | NSDE | OADE_NSGAII |
|---|---:|---:|---:|
| DTLZ1 | 0 (0) | 0 (0) | **0.005082** (**0.07045**) |
| DTLZ2 | 0.04479 (0.09509) | 0.04559 (0.1074) | **0.4998** (**0.6204**) |
| DTLZ3 | **0** (**0**) | **0** (**0**) | **0** (**0**) |
| DTLZ4 | 0.1305 (0.3268) | 0.1159 (0.2856) | **0.6806** (**0.8197**) |
| DTLZ5 | 0.001829 (0.00621) | 0.001668 (0.007099) | **0.01301** (**0.01408**) |
| DTLZ6 | 0 (0) | 0 (0) | **0.0113** (**0.01207**) |
| DTLZ7 | 0.2795 (0.4666) | 0.2597 (0.4156) | **1.224** (**1.288**) |

#### Kiểm định ghép cặp theo seed

| Chỉ tiêu | Đối thủ | OADE tốt hơn | Chưa thấy khác biệt có ý nghĩa | Đối thủ tốt hơn |
|---|---|---:|---:|---:|
| IGD | GDE3 | 7 | 0 | 0 |
| IGD | NSDE | 7 | 0 | 0 |
| HV | GDE3 | 5 | 2 | 0 |
| HV | NSDE | 5 | 2 | 0 |

[Báo cáo và dữ liệu DTLZ1–7](docs/reports/dtlz1_7_oade_gde3_nsde.md).

## Giới hạn khi đọc kết quả so sánh

### Ưu thế phụ thuộc vị trí nghiệm tối ưu

Trên ZDT gốc, nghiệm tối ưu nằm trên biên (ZDT1/2/3/6) hoặc ở tâm miền (ZDT4). Một nghiên cứu riêng gồm 3.720 lượt mới đã dời nghiệm tối ưu vào trong miền bằng ba vectơ dịch chuyển, giữ nguyên Pareto front. Bảng dưới là vòng xác nhận (seed 9100–9129):

| Bài | IGD(NSGA-II)/IGD(OADE), bài gốc | Sau dịch chuyển (3 vectơ) |
|---|---:|---:|
| ZDT1 | 1,17 (+) | 0,63–0,66 (−) |
| ZDT2 | 1,12 (+) | 0,79–0,80 (−) |
| ZDT3 | 1,06 (+) | 0,59–0,61 (−) |
| ZDT4 | 2,13 (NS) | 0,035–0,048 (−) |
| ZDT6 | 4,01 (+) | 6,98–7,30 (+) |

Tỷ lệ là median theo seed; lớn hơn 1 nghĩa là OADE tốt hơn. `+`/`−` theo Wilcoxon ghép cặp và Holm chung 160 endpoint, IGD và HV cùng chiều. Kết quả này mới so với NSGA-II, chưa chạy lại các baseline khác.

- Lợi ích của OBL trên ZDT4 giảm từ 80,7 lần xuống mức không có ý nghĩa khi nghiệm tối ưu không ở tâm; trên các bài khác OBL không tạo khác biệt.
- Sửa biên bằng clip chỉ tạo lợi thế khoảng 20% trên ZDT6 gốc; nó không giải thích ưu thế trên ZDT1/2/3.
- Với ZDT1/2/3/6, phép dịch chuyển |x − o| tạo một điểm gãy tại nghiệm tối ưu; ZDT4 là phép dịch thuần túy.

Vì vậy kết luận 44/50 endpoint ở trên chỉ áp dụng cho ZDT gốc. [Báo cáo](docs/reports/bias_location_check_report.md) · [Giao thức](docs/protocols/bias_location_check.md).

### Υ và Δ không cùng chiều với IGD/HV

OADE không có mean Υ nhỏ nhất ở bài nào: CGDE dẫn đầu ZDT1/2/3/6, NSGA-II dẫn đầu ZDT4, OADE đứng thứ hai trên ZDT1/2/3/6. Về Δ, OADE cũng không dẫn đầu bài nào và kém NSGA-II trên ZDT1/2 (0,364 so với 0,350; 0,369 so với 0,346). Δ vì vậy không cho thấy OADE phân bố nghiệm đều hơn. Υ/Δ là thống kê mô tả, chưa có kiểm định.

### Độ bền trên ZDT4

Median IGD của OADE trên ZDT4 (6,26×10⁻³) tốt hơn NSGA-II (8,09×10⁻³), nhưng phân bố có đuôi nặng: 9/30 lượt OADE có IGD > 10⁻², lượt tệ nhất 0,325. NSGA-II có 8/30 lượt như vậy, lượt tệ nhất chỉ 0,023. Đuôi này làm mean IGD của OADE cao gấp khoảng 4 lần NSGA-II.

Không đổi tên hoặc ghép dữ liệu cũ thành kết quả bộ mới. [Báo cáo ZDT v2 trước đây](docs/reports/zdt_seven_fixed_oade_v2_report.md), dữ liệu gốc được giữ như **bằng chứng lịch sử**, cùng họ 60 endpoint và các giới hạn triển khai ban đầu. Các nghiên cứu chỉ đo OADE ở phần dưới vẫn là bằng chứng riêng, không bị xóa hoặc dùng để điền baseline mới.

## Chạy bộ so sánh mới

```powershell
# Chỉ xem kế hoạch; không chạy solver.
.\.venv\Scripts\python.exe -m research benchmark-zdt-six --stage plan --jobs 8

$env:OMP_NUM_THREADS = "1"
$env:OPENBLAS_NUM_THREADS = "1"
$env:MKL_NUM_THREADS = "1"

# Lặp lại độc lập: dùng thư mục output MỚI.
.\.venv\Scripts\python.exe -m research benchmark-zdt-six --stage run --jobs 8 --out-dir results/experiments/zdt_six_replication

# Tiếp tục cùng source/configuration/môi trường và output.
.\.venv\Scripts\python.exe -m research benchmark-zdt-six --stage run --jobs 8 --resume
```

Dùng `--stage report --resume` để tái tạo bảng của bộ đã hoàn tất. Lần lặp độc lập dùng `--out-dir` mới; không chạy `benchmark-zdt-seven` để tái tạo thiết kế sáu thuật toán. Mọi đánh giá nội bộ tính vào cap; đọc FE thực khi xem convergence. Runtime đã được đo; giới hạn so sánh máy/worker/thread được nêu trong báo cáo.

## Ảnh hưởng của mức tham số trên ZDT4 và ZDT6

Nghiên cứu OFAT đã hoàn tất **2.100/2.100 lượt hợp lệ**: 35 cấu hình × 2 bài × 30 seed mới (7000–7029), quần thể 100, cap 20.000 FE/lượt. Sau Holm chung **124 endpoint**, mốc tốt hơn ở **15**, mức thử tốt hơn ở **5**, **104 chưa phát hiện khác biệt**. Endpoint là bài × mức so với mốc × chỉ số, không phải các thí nghiệm độc lập. [Báo cáo đã audit](docs/reports/mechanism_sensitivity_report.md) · [Bảng đầy đủ](docs/reports/mechanism_sensitivity_tables.md) · [Giao thức và các mức](docs/protocols/mechanism_sensitivity.md).

**Mốc so sánh:** tham số tĩnh so với full production; mean F/CR/pDE so với cùng tham số được **giữ cố định (held)** tại 0,65/0,5/0,5. Khi giữ một tham số, các tham số thích nghi khác vẫn hoạt động. Kết quả held không phải phép so trực tiếp với full adaptive. IGD thấp tốt hơn; HV cao tốt hơn.

### Tham số nào làm thay đổi kết quả?

Trong bảng, “tốt/kém hơn” là mức thử so với mốc, đã đạt p Holm <0,05; **NS** là chưa phát hiện khác biệt, không chứng minh tương đương. Mỗi endpoint dùng đủ 30 cặp seed.

| Tham số và mốc | ZDT4: IGD | ZDT4: HV | ZDT6: IGD | ZDT6: HV |
|---|---|---|---|---|
| OBL interval, mốc 10 | NS ở 5/20/40 | NS ở 5/20/40 | NS ở 5/20/40 | NS ở 5/20/40 |
| OBL jump rate, mốc 0,2 | **0,05 kém hơn**; 0,1/0,4 NS | **0,05 kém hơn**; 0,1/0,4 NS | NS ở mọi mức thử | NS ở mọi mức thử |
| Patience, tolerance, diversity threshold, elite ratio | NS ở mọi mức thử | NS ở mọi mức thử | NS ở mọi mức thử | NS ở mọi mức thử |
| Số láng giềng, mốc 5 | NS ở 3/10/20 | NS ở 3/10/20 | NS ở 3/10/20 | NS ở 3/10/20 |
| Mean F held, mốc 0,65 | **0,5 tốt hơn; 0,8/0,9 kém hơn**; 0,4 NS | **0,4/0,5 tốt hơn; 0,8/0,9 kém hơn** | **0,5 kém hơn**; 0,4/0,8/0,9 NS | **0,4/0,5 kém hơn**; 0,8/0,9 NS |
| Mean CR held, mốc 0,5 | NS ở mọi mức thử | NS ở mọi mức thử | **0,9 kém hơn**; 0,1/0,3/0,7 NS | **0,3 tốt hơn; 0,7/0,9 kém hơn**; 0,1 NS |
| pDE held, mốc 0,5 | **0,2 kém hơn**; 0,35/0,65/0,8 NS | **0,2 kém hơn**; 0,35/0,65/0,8 NS | NS ở mọi mức thử | **0,8 tốt hơn; 0,2 kém hơn**; 0,35/0,65 NS |

![Chênh lệch HV theo mức tham số trên ZDT4 và ZDT6](docs/reports/figures/mechanism_sensitivity/paired_hv_overview.png)

**Cách đọc:** dương là mức thử tốt hơn, âm là kém hơn; xanh ZDT4, nâu ZDT6. Chấm đặc theo Holm, chấm rỗng là NS; đoạn dọc là CI bootstrap 95% **chưa hiệu chỉnh**. Đại lượng hiển thị là median chênh lệch HV theo cặp chia cho median mốc, không phải phần trăm cải thiện của từng seed. Các panel có phạm vi riêng. [Tổng quan IGD](docs/reports/figures/mechanism_sensitivity/paired_igd_overview.png) dùng signed pseudo-log để giữ cả CI dài; [hướng dẫn đầy đủ cho 12 hình](docs/reports/mechanism_sensitivity_figures.md).

### Chất lượng đạt được ở các trường hợp tiêu biểu

Số dưới đây là **median nhóm (best run): mốc → mức thử**, không phải median chênh lệch theo cặp. Trong ngoặc là giá trị tốt nhất trong 30 lượt cho chỉ số đó. Kết luận vẫn dựa trên kiểm định theo cặp, không suy ra từ hai median hoặc best-run khác nhau.

| Bài | Thay đổi một tham số | IGD median (best) ↓ | HV median (best) ↑ | Kết luận sau Holm |
|---|---|---:|---:|---|
| ZDT4 | OBL jump rate 0,2 → 0,05 | **5.414e-3** (**4.68e-3**) → 7.216e-2 (4.858e-3) | **8.677e-1** (**8.696e-1**) → 7.627e-1 (8.693e-1) | Kém ở cả hai; p=0,005069 / 0,006915 |
| ZDT4 | Mean F held 0,65 → 0,5 | 4.805e-3 (**3.89e-3**) → **4.516e-3** (3.995e-3) | 8.692e-1 (8.704e-1) → **8.702e-1** (**8.71e-1**) | Tốt ở cả hai; p=0,005565 / 9,691×10⁻⁶ |
| ZDT6 | Mean F held 0,65 → 0,5 | **3.829e-3** (**3.442e-3**) → 4.028e-3 (3.613e-3) | **4.381e-1** (**4.385e-1**) → 4.377e-1 (4.382e-1) | Kém ở cả hai; p=0,006208 / 0,005069 |
| ZDT6 | Mean CR held 0,5 → 0,3 | 3.739e-3 (3.44e-3) → **3.669e-3** (**3.28e-3**) | 4.382e-1 (4.387e-1) → **4.385e-1** (**4.391e-1**) | IGD NS; HV tốt hơn, p=0,048311 |
| ZDT6 | pDE held 0,5 → 0,8 | 3.812e-3 (3.31e-3) → **3.663e-3** (**3.034e-3**) | 4.382e-1 (4.387e-1) → **4.388e-1** (**4.395e-1**) | IGD NS; HV tốt hơn, p=3,037×10⁻⁵ |

![Phân bố chất lượng theo mean F giữ cố định](docs/reports/figures/mechanism_sensitivity/levels_mean_F.png)

F thấp có lợi trên ZDT4 trong những so sánh cụ thể nhưng F=0,5 gây bất lợi trên ZDT6. Mỗi chấm là một seed, hộp là Q1–Q3, hình thoi là median; IGD dùng trục log10, HV tuyến tính. Đường dọc chấm là mốc held. Giữ đủ các đuôi sai số, không so độ cao giữa các panel có phạm vi khác nhau.

![Phân bố chất lượng theo xác suất OBL](docs/reports/figures/mechanism_sensitivity/levels_obl_jump_rate.png)

Giảm jump rate xuống 0,05 làm ZDT4 kém hơn; các mức còn lại chưa đủ bằng chứng xác định 0,2 là tối ưu. Cách đọc hộp/điểm như hình F; mốc ở đây là full production với jump rate=0,2.

**Kết luận thực nghiệm:** không có mức thay thế nào được chứng minh cải thiện đồng đều cả hai bài và hai chỉ số. CR=0,3 và pDE=0,8 chỉ có bằng chứng cải thiện HV trên ZDT6; riêng CR=0,3 có p sát ngưỡng. Ngưỡng restart có thể làm thay đổi hành vi mà chưa cải thiện chất lượng đạt ngưỡng: trên ZDT6, patience=5 tạo 102 restart trong 19/30 seed so với 8 restart trong 6/30 seed của full, nhưng IGD/HV vẫn NS. Trên ZDT4, full và các mức tham số restart đã thử không có restart hoàn tất.

Đây là OFAT trên hai bài, không kiểm định tương tác hay tối ưu tổ hợp tham số. Không cộng các mức thắng thành cấu hình mới, không suy rộng sang DTLZ/WFG và không tự đổi production. Bộ này không chạy lại các đối thủ nên không thay kết luận của bộ so sánh sáu thuật toán ở trên. [Audit dữ liệu và 124 kiểm định](results/experiments/mechanism_sensitivity_v1/derived/audit.json).

## Nghiên cứu thành phần khác và tài liệu

Mã nguồn và giao thức nghiên cứu thành phần vẫn còn. Kết quả thành phần cũ đã được xóa. Bộ chạy mới 480 lượt trên ZDT4/ZDT6 đã có [báo cáo, biểu đồ và kiểm chứng độc lập](docs/reports/mechanism_zdt46_report.md): 6 endpoint thiên về bản đầy đủ, 4 thiên về biến thể và 18 chưa phát hiện khác biệt sau Holm chung 28 endpoint. Mỗi can thiệp thay một thành phần trong bản đầy đủ:

| Can thiệp | ZDT4 (IGD/HV) | ZDT6 (IGD/HV) |
|---|---|---|
| Tắt OBL | Bản đầy đủ tốt hơn | NS |
| Chỉ dùng SBX | Bản đầy đủ tốt hơn | Bản đầy đủ tốt hơn |
| Cố định mean F/CR | **Biến thể tốt hơn** | NS |
| Chỉ dùng DE | NS | **Biến thể tốt hơn** |
| Cố định pDE, lân cận toàn cục, tắt restart | NS | NS |

DE là thành phần cần thiết, nhưng các cơ chế thích nghi chưa cho thấy lợi ích. Restart không hoàn tất lần nào trên ZDT4 (0/30 seed) và chỉ 6 lần trong 5/30 seed trên ZDT6, nên chưa đánh giá được tác dụng. Lợi ích của OBL trên ZDT4 chủ yếu do nghiệm tối ưu ở tâm miền (xem [giới hạn](#ưu-thế-phụ-thuộc-vị-trí-nghiệm-tối-ưu)). Báo cáo nêu rõ giới hạn provenance.

- [OADE bản thống nhất và bản nghiên cứu](docs/protocols/oade_implementations.md)
- [Ablation restart](docs/protocols/restart_comparison.md)
- [Bơm đa dạng định kỳ](docs/protocols/diversity_injection.md)
- [Thích nghi xác suất toán tử](docs/protocols/probability_ablation.md)
- [Sửa baseline và giả định tái dựng](docs/protocols/baseline_paper_corrections.md)
- [Danh mục thí nghiệm](docs/protocols/experiment_registry.md)
- [Mục lục tài liệu](docs/index.md)

## Trạng thái nghiên cứu

| Hạng mục | Trạng thái |
|---|---|
| Cài đặt thuật toán, pipeline, kiểm toán dữ liệu | Hoàn tất |
| So sánh sáu thuật toán trên ZDT (900 lượt) | Hoàn tất, đã audit |
| Ablation cơ chế (480 lượt) và OFAT tham số (2.100 lượt) | Hoàn tất, chỉ trên ZDT4/ZDT6 |
| Kiểm tra thiên lệch vị trí nghiệm tối ưu (3.720 lượt) | Hoàn tất; chưa audit bằng đường tính riêng |
| DTLZ1–7 với đủ năm baseline | Đã lưu DTLZ1 với M = 2, 3 cho 30 seed. Đợt sáu thuật toán đã ngừng. [Giao thức DTLZ](docs/protocols/dtlz_six_fixed_oade.md) |
| DTLZ1–7 với GDE3 và NSDE | Hoàn tất 1.260 lượt (1259 hợp lệ), M = 2, 3, 5, 20 seed, 20.000 FE. [Kết quả tổng hợp](docs/reports/dtlz1_7_oade_gde3_nsde.md) |
| WFG, bài dịch chuyển với đủ baseline | Chưa chạy với bộ thuật toán hiện tại |
| Baseline có điều chỉnh tham số (GDE3/NSDE đang dùng F=0,5, CR=0,5 cố định), MOEA/D-DE | Chưa có |
| Bản thảo và tổng quan tài liệu | Chưa viết; [manuscript](docs/manuscript/manuscript.md) hiện chỉ là tóm tắt bằng chứng |
