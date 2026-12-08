# OADE-NSGA-II và OADE-GapSearch

## OADE-NSGA-II gốc

Bản chốt nằm trong [oade_nsga2](../../src/oade_nsga2/). Lớp `OADE_NSGAII` dùng DE/SBX cho mọi số mục tiêu. Chọn [cấu hình OADE_NSGAII](../../config/algorithms/oade_nsga2.yaml) với runner `local_oade` để tái lập đối chứng.

Trong mỗi thế hệ, bản gốc chọn DE hoặc SBX cho từng nghiệm con. DE dùng lân cận năm cá thể. Xác suất chọn DE được điều chỉnh theo tỷ lệ thành công của từng toán tử, còn F và CR học từ các con DE không bị trội trong tập cha–con trước khi loại trùng. OBL định kỳ và restart thích nghi cùng dùng ngân sách đánh giá. Sau khi loại trùng, thuật toán chọn quần thể kế tiếp theo hạng Pareto và khoảng cách chen chúc. [Vòng lặp OADE gốc](../../src/oade_nsga2/algorithm.py) · [Tham số cố định](../../src/oade_nsga2/configuration.py)

## OADE-GapSearch

Bản nâng cấp kế thừa OADE gốc, bổ sung sinh con bằng GapSearch cho hai, ba và năm mục tiêu. Lớp `OADEGapSearch` nằm trong [oade_nsga2_gapsearch](../../src/oade_nsga2_gapsearch/). Chọn [cấu hình OADE_GapSearch](../../config/algorithms/oade_gapsearch.yaml) với runner `local_oade_gapsearch` để ghi nhận thuật toán riêng trong benchmark.

| Thành phần | Cơ chế cố định |
|:---|:---|
| Khởi tạo | Uniform theo seed, như benchmark 7 thuật toán cũ |
| Sinh nghiệm con | Hai, ba và năm mục tiêu dùng GapSearch và dành các vị trí còn lại cho DE/SBX. Với số mục tiêu khác, DE/SBX đảm nhiệm toàn bộ các vị trí trước bước OBL định kỳ. Xác suất DE ban đầu là 0,5. |
| Cập nhật xác suất | **Success-rate** chuẩn hóa theo số trial từng toán tử |
| F/CR | Thích nghi; giá trị đầu 0,65 / 0,5 |
| Thành công của offspring | Không bị trội trong pool cha–con **trước loại trùng**; không dựa vào rank thiếu/stale |
| Neighborhood | 5 láng giềng |
| OBL định kỳ | Mỗi 10 thế hệ, gồm index 0; jump rate 0,2 |
| Restart | Chỉ adaptive; patience 20, tolerance $10^{-4}$, diversity threshold 0,02 |
| Adaptive restart kernel | Giữ ít nhất 80% elite, sinh OBL/Gauss, cập nhật F/CR nhẹ |
| Chọn lọc | Pareto/crowding và loại trùng mục tiêu như bản đã sửa |
| Ngân sách | Mọi objective calls tính vào cap; không bù ngân sách cho OBL/restart |

Các giá trị cơ chế được ghi ở [`configuration.py`](../../src/oade_nsga2/configuration.py). YAML không nhận override; runner từ chối `params` khác rỗng để tránh âm thầm biến bản chính thành một cấu hình nghiên cứu khác. Nếu benchmark truyền quần thể đầu, nó phải khớp uniform theo seed.

Seed, số thế hệ/ngân sách, kích thước quần thể và bài toán là điều khiển **lượt chạy**, không phải các option chọn cơ chế. Benchmark ZDT chuẩn vẫn là population 100, cap 20.000, 30 seed 42–71 trên 5 bài. Các lượt nhỏ chỉ dùng để kiểm tra kỹ thuật.

```python
from oade_nsga2 import ProblemWrapper
from oade_nsga2_gapsearch import OADEGapSearch

solver = OADEGapSearch(ProblemWrapper(problem), pop_size=100, n_gen=200, seed=42)
front = solver.run()
```

Ví dụ này chạy theo số thế hệ; để so sánh ở cap objective cố định, dùng pipeline benchmark và runner `local_oade_gapsearch`.

### Lưu đồ OADE-GapSearch

Số mục tiêu của bài toán xác định cách sinh con trong suốt lượt chạy. Với hai, ba hoặc năm mục tiêu, GapSearch hoạt động ở mỗi thế hệ. Các nhánh dùng chung cơ chế kiểm tra trì trệ, OBL định kỳ và chọn lọc. [Vòng lặp OADE](../../src/oade_nsga2/algorithm.py) · [Các bước GapSearch](../../src/oade_nsga2_gapsearch/algorithm.py)

```mermaid
flowchart TD
    init(["Khởi tạo uniform theo seed, đánh giá và xếp hạng quần thể"]) --> setup{"Số mục tiêu?"}
    setup -->|2, 3 hoặc 5| anchor["Chọn cá thể đầu làm neo, đặt tập biến đã học rỗng và xáo thứ tự biến một lần"]
    setup -->|Số khác| loop
    anchor --> loop{"Còn thế hệ cần chạy?"}
    loop -->|Không| result(["Trả về giá trị mục tiêu của quần thể cuối"])
    loop -->|Có| stalled{"Đủ 20 thế hệ trì trệ và đa dạng đã suy giảm?"}
    stalled -->|Có| restart["Giữ ít nhất 80% cá thể ưu tú, sinh lại phần còn lại bằng OBL hoặc nhiễu Gauss"]
    restart --> mode
    stalled -->|Không| mode{"Số mục tiêu?"}
    mode -->|2, 3 hoặc 5| poll["GapSearch · Chọn biến kế tiếp theo thứ tự tuần hoàn. Tạo 16 nghiệm thăm dò bằng cách chỉ đổi biến đó ở nghiệm neo"]
    poll --> transfer["Tạo 24 nghiệm từ cha chọn ngẫu nhiên. Chép các tọa độ đã học từ neo sang từng nghiệm"]
    transfer --> dimensions{"Cách chọn cặp nghiệm hạng 1?"}
    dimensions -->|Hai mục tiêu| adjacent["Sắp theo mục tiêu thứ nhất, lấy tối đa 18 cặp kề nhau có khoảng cách chuẩn hóa lớn nhất"]
    dimensions -->|3 hoặc 5 mục tiêu| nearest["Chuẩn hóa từng mục tiêu, nối mỗi nghiệm với tối đa ba láng giềng gần nhất và loại cạnh trùng"]
    nearest --> sparse["Chọn tối đa 18 cạnh có trung điểm xa cả front và các trung điểm đã chọn"]
    adjacent --> interpolate["Sinh con tại trung điểm của hai cha trong không gian biến quyết định"]
    sparse --> interpolate
    interpolate --> fill["Dùng DE/SBX cho các vị trí còn lại"]
    mode -->|Số khác| standard["OADE · Chọn DE hoặc SBX theo xác suất DE cho từng vị trí sinh con"]
    fill -->|2 hoặc 3| periodic
    fill -->|5| repair["Lấy mẫu lại các biến chưa học ở một nửa vị trí chuyển. Sửa tọa độ tác động riêng khi chưa phát hiện chuẩn bất biến"]
    repair --> periodic
    standard --> periodic{"Chỉ số thế hệ là 0, 10, 20, …?"}
    periodic -->|Có| obl["Sinh, đánh giá và bổ sung nghiệm đối lập"]
    periodic -->|Không| evaluate
    obl --> evaluate["Đánh giá các nghiệm con chưa có giá trị mục tiêu"]
    evaluate --> check{"Số mục tiêu?"}
    check -->|2 hoặc 3| improve{"Khi duyệt các nghiệm thăm dò, có nghiệm trội hơn neo tạm thời?"}
    improve -->|Có| update["Nhận neo mới sau lượt duyệt và đánh dấu biến vừa thăm dò là đã học"]
    improve -->|Không| pool
    update --> pool
    check -->|5| norms["Cập nhật neo theo L1 và L2. Ghi nhận chuẩn bất biến và tọa độ tác động riêng"]
    norms --> pool
    check -->|Số khác| pool["Gộp cha và con, lưu tập gốc để xét thành công của DE/SBX"]
    pool --> dedup["Loại trùng và bổ sung nếu thiếu"]
    dedup -->|5 mục tiêu| gate{"Có chuẩn bất biến?"}
    gate -->|Có| radial["Ưu tiên ứng viên gần bán kính tốt nhất, giữ ít nhất N ứng viên"]
    gate -->|Không| isolated{"Có tọa độ tác động riêng và front hạng 1 vượt N?"}
    isolated -->|Có| hv["Giữ cực trị và chọn tiếp theo mức tăng HV ước lượng trên 512 hướng Sobol"]
    isolated -->|Không| select
    hv --> select
    radial --> select
    dedup -->|Số khác| select["Chọn lọc theo hạng Pareto và khoảng cách chen chúc"]
    select --> adapt["Dùng tập gốc để cập nhật xác suất DE và trung bình F, CR. Ghi lịch sử thế hệ"]
    adapt --> loop
```

**Sinh con với quần thể 100.** Trong 16 nghiệm thăm dò, 8 giá trị của biến được lấy mẫu trải trên toàn miền, 6 giá trị ở quanh neo và 2 giá trị ở hai biên. Với hai mục tiêu, GapSearch sắp các nghiệm hạng 1 theo mục tiêu thứ nhất, chuẩn hóa chênh lệch theo khoảng biến thiên của từng mục tiêu rồi xếp các cặp kề nhau theo khoảng cách Euclid. Với ba hoặc năm mục tiêu, thuật toán xét các cạnh láng giềng trong không gian mục tiêu chuẩn hóa. Mỗi lần chọn cạnh có trung điểm cách xa nhất tập gồm front hiện tại và các trung điểm đã chọn. Khi khoảng cách lớn nhất còn lại không quá 10⁻¹², bước chọn cạnh dừng. Nếu có đủ 18 cặp, 42 vị trí còn lại dùng DE/SBX. OBL bổ sung nghiệm ngoài 100 vị trí này. Mọi lượt đánh giá, kể cả khi restart, đều tính vào ngân sách chung.

**Cập nhật neo khi có hai hoặc ba mục tiêu.** Sau khi đánh giá, thuật toán bắt đầu với neo hiện tại và duyệt riêng các nghiệm thăm dò. Một nghiệm thay neo tạm thời khi mọi giá trị mục tiêu đều nhỏ hơn hoặc bằng giá trị ở neo tạm thời và ít nhất một giá trị nhỏ hơn. Nếu neo đã đổi sau lượt duyệt, thuật toán lưu neo mới và đánh dấu biến vừa xét. Bước chuyển tọa độ bắt đầu dùng thông tin này từ thế hệ kế tiếp. Cả ba nhóm con GapSearch đều tham gia chọn lọc; việc học xác suất DE/SBX và tham số F, CR sử dụng các nghiệm có nhãn toán tử tương ứng.

**Nhánh năm mục tiêu.** Bước thăm dò cập nhật neo khi một ứng viên cải thiện đồng thời hai chuẩn L1 và L2 so với neo cũ. Nếu các hướng mục tiêu biến đổi nhưng một chuẩn gần như bất biến khi thăm dò, bước chọn lọc giữ các ứng viên trong khoảng 3% của bán kính tốt nhất và mở rộng đủ N ứng viên nếu cần. Khi chưa phát hiện chuẩn bất biến, tọa độ chỉ ảnh hưởng một mục tiêu có thể được sửa ở khoảng ba phần tư vị trí con ngoài nhóm thăm dò. Nếu front hạng 1 còn vượt N, thuật toán giữ cực trị từng mục tiêu rồi chọn theo độ tăng HV trên 512 hướng trong không gian mục tiêu chuẩn hóa. Bước tính chuẩn phụ thuộc gốc tọa độ và đơn vị mục tiêu. [Mã nhánh năm mục tiêu](../../src/oade_nsga2_gapsearch/five_objectives.py)

## Bản nghiên cứu — giữ các tùy chọn và instrumentation

Mã nguồn cũ đã chuyển vào [`src/research/oade_nsga2/`](../../src/research/oade_nsga2/), import bằng `research.oade_nsga2`. Runner: `local_oade_research`.

| Nội dung | Vị trí |
|:---|:---|
| Baseline có thể điều chỉnh | [`config/research/oade_nsga2.yaml`](../../config/research/oade_nsga2.yaml) |
| Classic research | [`config/research/oade_classic.yaml`](../../config/research/oade_classic.yaml) |
| Các ablation | [`config/ablations/`](../../config/ablations/) |
| Restart, OBL định kỳ, probability, sensitivity | Các lệnh research hiện tại, đã đổi import/runner sang bản research |

Bản nghiên cứu giữ classic/adaptive/no-restart, khởi tạo uniform, bật/tắt OBL và các adaptation; cùng telemetry restart, diversity, initialization và probability. **Không khôi phục generated-share hoặc lỗi cũ.**

## Các bản sửa lỗi được giữ lại

- Cập nhật F/CR theo quan hệ Pareto trên pool đã đánh giá trước loại trùng; không bỏ DE trial tốt chỉ vì `rank=None`, không dùng rank stale để tính thành công.
- Tỷ lệ thành công DE/SBX được chuẩn hóa theo số trial; giữ xác suất khi thiếu toán tử hoặc cả hai tỷ lệ bằng 0; giới hạn xác suất 0,2–0,8.
- Objective accounting và xử lý batch vượt cap vẫn giữ nguyên.
- Khởi tạo uniform có seed tường minh; RNG riêng có thể được dùng khi gọi initializer trực tiếp.
- Retry ghi checkpoint khi Windows chặn thay file vẫn nằm trong pipeline research.

Kiểm thử đối chiếu bản chính với research cùng cấu hình yêu cầu X/F, n_eval và convergence khớp hoàn toàn trên các run nhỏ; có hồi quy riêng cho lỗi duplicate/stale rank và chuẩn hóa success-rate.

## Phạm vi của các kết quả đã lưu

Việc tách package **không chạy lại benchmark** và không đổi nhãn kết quả lịch sử. Bộ benchmark cũ với 6 đối chứng vẫn thuộc phiên bản đã đo; các ablation mới cũng giữ nguyên JSON, manifest và đường dẫn bộ kết quả. Source hashes trong manifest cũ mô tả layout/mã tại thời điểm chạy, không được sửa để giả vờ bộ dữ liệu được sinh từ package mới.

Do đường dẫn source/runner đã thay đổi, không resume các execution cũ bằng mã mới. Các lượt chạy mới phải dùng thư mục mới. Không tự tái sử dụng block đối chứng lịch sử thiếu chứng nhận source/environment chỉ vì cùng seed.
