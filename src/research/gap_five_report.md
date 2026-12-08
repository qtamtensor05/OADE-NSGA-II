# GapSearch năm mục tiêu trên DTLZ1–7

Cấu hình dùng quần thể 100, cùng khởi tạo uniform theo seed và trần 20.000 lượt đánh giá. Bước đánh giá lại nghiệm và tính IGD/HV dùng giao thức DTLZ của repo. Các trung bình dưới đây dùng lượt có trạng thái ok.

## Chọn cấu hình trên DTLZ6

Ở seed chẩn đoán 509, biến thể chuyển tọa độ tìm được neo có 10 biến cuối bằng 0 và chuẩn L2 bằng 1. Tuy vậy, trung vị chuẩn L2 của quần thể cuối vẫn là 6,65. Quan sát này dẫn đến thử thay đổi bước chọn cá thể sống sót.

Khi các nghiệm thăm dò một biến làm dạng vector mục tiêu thay đổi nhưng chuẩn L1 hoặc L2 gần như cố định, biến thể ghi nhận chiều đó. Chuẩn có nhiều chiều thỏa điều kiện nhất được dùng để ưu tiên các nghiệm gần bán kính tốt nhất của tập cha–con. Ít nhất 100 nghiệm vẫn đi tiếp vào chọn lọc Pareto/crowding. Neo được cải thiện theo cả hai chuẩn; một nửa vị trí chuyển tọa độ lấy mẫu mới trên các biến chưa học. Cơ chế này phụ thuộc vào gốc tọa độ và thang đo mục tiêu.

| Cấu hình | IGD DTLZ6, seed 501–512 ↓ | HV ↑ |
|---|---:|---:|
| OADE | 0.2086731 | 0.01147021 |
| old | 0.7559376 | 0.007000385 |
| radial | 0.2040957 | 0.01126418 |
| diverse | 0.2165151 | 0.01119794 |
| shell | 0.006225213 | 0.01534111 |
| relaxed | 0.006225213 | 0.01534111 |

Hai mức dung sai bán kính 0,2% (shell) và 3% (relaxed) cho cùng giá trị trung bình trên 12 seed thử. Chọn mức 3% để cho phép độ phân tán lớn hơn, rồi cố định cấu hình trước khi chạy bộ 301–330 và bộ DTLZ6 riêng 601–630.

Trên 301–330, chạy mới 210 lượt cho biến thể và đối chiếu với 840 lượt đã lưu ở cùng cấu hình. Tổng số hợp lệ là 1050/1050.

## IGD trung bình, seed 301–330

| Bài | OADE gốc | GDE3 | NSDE | GapSearch 5M cũ | Biến thể mới |
|---|---:|---:|---:|---:|---:|
| DTLZ1 | 3.037358 | 40.58122 | 34.68182 | 0.6835908 | **0.08618333** |
| DTLZ2 | 0.4166571 | 0.7553974 | 0.7416569 | 0.2593209 | **0.2488466** |
| DTLZ3 | 64.9378 | 435.5422 | 443.132 | 4.065849 | **0.266243** |
| DTLZ4 | 0.3669837 | 0.6278871 | 0.6422008 | 0.3169209 | **0.243886** |
| DTLZ5 | 0.08572504 | 0.3358866 | 0.3077403 | 0.07388681 | **0.006723278** |
| DTLZ6 | 0.1994313 | 8.206306 | 8.175235 | 0.3103245 | **0.006218993** |
| DTLZ7 | 0.3879544 | 0.6590614 | 0.6659713 | **0.3749297** | 0.3759444 |

## HV trung bình, seed 301–330

| Bài | OADE gốc | GDE3 | NSDE | GapSearch 5M cũ | Biến thể mới |
|---|---:|---:|---:|---:|---:|
| DTLZ1 | 0.002720051 | 0 | 0 | 0.0135225 | **0.07502357** |
| DTLZ2 | 0.4708724 | 0.04182129 | 0.04857443 | 1.100636 | **1.115098** |
| DTLZ3 | 0 | 0 | 0 | 0.05236032 | **1.047323** |
| DTLZ4 | 0.6666692 | 0.1267444 | 0.1226923 | 0.9368985 | **1.153141** |
| DTLZ5 | 0.01243589 | 0.002091131 | 0.001799371 | 0.01232545 | **0.01530718** |
| DTLZ6 | 0.01167174 | 0 | 0 | 0.01040506 | **0.01533835** |
| DTLZ7 | **1.207963** | 0.271233 | 0.2592645 | 1.164181 | 1.136529 |

## DTLZ6 trên 30 seed mới 601–630

| Thuật toán | IGD trung bình ↓ | HV trung bình ↑ |
|---|---:|---:|
| OADE | 0.208415 | 0.01144183 |
| old | 0.2776563 | 0.01077545 |
| relaxed | 0.006049625 | 0.01533795 |

Kiểm định Wilcoxon ghép cặp hai phía. Hiệu chỉnh Holm riêng cho 56 so sánh trên bộ DTLZ1–7 và 4 so sánh trên bộ DTLZ6 độc lập. [Kết quả ghép cặp](gap_five_comparisons.csv) · [Kết quả 210 lượt chạy mới](gap_five_confirm.csv) · [Đối chứng đã lưu](gap_dtlz_many.csv) · [Kết quả DTLZ6 độc lập](gap_five_holdout.csv)

## Quyết định tích hợp

Đề xuất giữ biến thể năm mục tiêu trong research trước khi chọn làm mặc định. Trên DTLZ1–6, biến thể thắng OADE gốc ở từng seed cho cả IGD và HV. Trên DTLZ7, IGD tốt lên nhưng HV kém OADE ở 24/30 seed (p Holm = 0,000495). Cần kiểm tra độ phủ từng vùng Pareto trên DTLZ7 và độ nhạy với tịnh tiến, đổi đơn vị mục tiêu.
