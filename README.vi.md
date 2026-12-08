# OADE-NSGA-II

[English](README.md) | **Tiếng Việt**

OADE-NSGA-II là thuật toán tối ưu đa mục tiêu kết hợp tiến hóa vi phân và lai ghép nhị phân mô phỏng với cơ chế chọn lọc của NSGA-II. Dự án có bản Python và tùy chọn tăng tốc bằng Rust.

## Kết quả thực nghiệm

Mỗi lần chạy có ngân sách 20.000 lượt đánh giá hàm mục tiêu. IGD đo khoảng cách từ mặt Pareto tham chiếu đến tập nghiệm và càng thấp càng tốt. HV đo siêu thể tích mà tập nghiệm chi phối và càng cao càng tốt.

| Bộ bài toán | Kết quả |
|---|---|
| [ZDT](docs/reports/zdt_comparison.vi.md) · 2 mục tiêu | OADE-GapSearch đạt IGD trung bình thấp nhất và HV trung bình cao nhất trên cả năm bài đã thử khi so với NSGA-II và OADE gốc. |
| [DTLZ1–7](docs/reports/dtlz_comparison.vi.md) · 2 mục tiêu | OADE-GapSearch đạt IGD trung bình thấp nhất trên cả bảy bài và HV trung bình cao nhất trên sáu bài. NSDE dẫn đầu về HV trung bình trên DTLZ4. |
| [DTLZ1–7](docs/reports/dtlz_comparison.vi.md) · 3 mục tiêu | GapSearch đạt HV trung bình cao nhất trên cả bảy bài. So với OADE gốc, kiểm định ghép cặp nghiêng về GapSearch trên sáu bài về HV và bốn bài về IGD. |
| [DTLZ1–7](docs/reports/dtlz_comparison.vi.md) · 5 mục tiêu | Trong hệ tọa độ mục tiêu gốc, OADE-GapSearch đạt IGD trung bình thấp nhất và HV trung bình cao nhất trong bốn thuật toán trên cả bảy bài. |

Khi tịnh tiến mục tiêu, nhánh năm mục tiêu suy giảm có ý nghĩa ở 12/14 cặp bài toán–chỉ số. Khi đổi thang riêng từng mục tiêu, con số này là 8/14.

## Thuật toán

- [OADE-NSGA-II](docs/protocols/oade_implementations.md#oade-nsga-ii-gốc) · [OADE-GapSearch](docs/protocols/oade_implementations.md#oade-gapsearch)
- [Các thuật toán đối chứng, bản triển khai và bài báo](docs/protocols/baselines.md)

Khi sử dụng lại nội dung dự án, cần xin phép trước bằng văn bản và trích dẫn phiên bản đã dùng. Xem [điều khoản và mẫu trích dẫn](LICENSE).
