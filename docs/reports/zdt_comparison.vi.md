# Kết quả ZDT

[README](../../README.vi.md) · [DTLZ](dtlz_comparison.vi.md) · [English](zdt_comparison.md)

OADE-GapSearch dẫn đầu cả năm bài về IGD và HV trung bình. Trên ZDT4, IGD đạt 4.16e-3 so với 1.42e-2 của OADE gốc và 2.40e-2 của NSGA-II. Trên ZDT6, IGD cũng giảm từ 3.92e-3 của OADE gốc xuống 3.44e-3.

## Thiết lập đánh giá

30 seed ghép cặp (301–330), quần thể N = 100 khởi tạo uniform giống nhau giữa các thuật toán theo từng seed, trần 20.000 lượt đánh giá gồm cả OBL và restart. Bảng trình bày trung bình cộng và in đậm kết quả tốt nhất theo giá trị trước làm tròn. Hai mục tiêu. Số biến D = 30 cho ZDT1–3 và 10 cho ZDT4/6. IGD dùng 1.000 điểm tham chiếu (200 điểm mỗi đoạn trên ZDT3). HV dùng điểm tham chiếu (1.1, 1.1).

| Thuật toán | Tham số đã dùng |
|---|---|
| [OADE](../../config/algorithms/oade_nsga2.yaml) | Xác suất DE ban đầu 0,5, năm láng giềng, trung bình F/CR ban đầu 0,65/0,5. SBX có xác suất 0,9, ηc = ηm = 20, xác suất đột biến mỗi biến 1/(D ln N). OBL mỗi 10 thế hệ kể từ chỉ số 0, tỷ lệ nhảy 0,2. Restart thích nghi sau 20 thế hệ trì trệ, dung sai 1e-4, ngưỡng đa dạng 0,02, tỷ lệ giữ cá thể ưu tú 0,8. |
| [OADE-GapSearch](../../config/algorithms/oade_gapsearch.yaml) | Kế thừa tham số OADE. Mỗi thế hệ dành 16 vị trí thăm dò một biến, 24 vị trí chuyển tọa độ, tối đa 18 vị trí nội suy trung điểm và các vị trí còn lại cho DE/SBX. |
| [NSGA-II](../../config/algorithms/nsga2.yaml) | pymoo 0.6.2 · SBX p = 0.9, ηc = 15, p(variable) = 0.5 · PM p = 0.9, ηm = 20, p(variable) = 1/D. |

[Cơ chế OADE và OADE-GapSearch](../protocols/oade_implementations.md) · [Nguồn và bài báo của các đối chứng](../protocols/baselines.md)

## IGD và HV trung bình

Các bảng trình bày giá trị trung bình trên 30 seed ghép cặp (301–330), quần thể 100 và trần 20.000 lượt đánh giá mỗi lần chạy. OADE-GapSearch tái lập chính xác IGD, HV và số lượt đánh giá của cả 150 lượt chạy GapSearch đã lưu. [ZDT1–3](../../src/research/gap_zdt123.csv) · [ZDT4, ZDT6](../../src/research/coordinate_confirm.csv)

**IGD ↓**

| Bài toán | NSGA-II | OADE gốc | OADE-GapSearch |
|---|---:|---:|---:|
| ZDT1 | 5.17e-3 | 4.54e-3 | **4.23e-3** |
| ZDT2 | 5.31e-3 | 4.81e-3 | **4.66e-3** |
| ZDT3 | 5.55e-3 | 5.38e-3 | **5.00e-3** |
| ZDT4 | 2.40e-2 | 1.42e-2 | **4.16e-3** |
| ZDT6 | 1.57e-2 | 3.92e-3 | **3.44e-3** |

**HV ↑**

| Bài toán | NSGA-II | OADE gốc | OADE-GapSearch |
|---|---:|---:|---:|
| ZDT1 | 0.8681924 | 0.8708826 | **0.8712954** |
| ZDT2 | 0.5342883 | 0.5376612 | **0.5380459** |
| ZDT3 | 1.3256677 | 1.3288226 | **1.3290390** |
| ZDT4 | 0.8404367 | 0.8529244 | **0.8712879** |
| ZDT6 | 0.4832952 | 0.5026359 | **0.5040961** |
