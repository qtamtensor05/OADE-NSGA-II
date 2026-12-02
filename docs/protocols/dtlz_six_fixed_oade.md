# So sánh sáu thuật toán trên DTLZ

Pipeline dùng cùng sáu solver như nghiên cứu ZDT: OADE-NSGA-II 0.2.0, NSGA-II, D-NSGA-II, CGDE-NSGA-II, GDE3 và NSDE. Mỗi bài DTLZ1–DTLZ7 chạy với 2, 3 và 5 mục tiêu. Mỗi tổ hợp chạy 30 seed ghép cặp (42–71), quần thể 100 và ngân sách 20.000 lượt đánh giá mỗi thuật toán. Tổng cộng 3.780 lượt chạy. Các thuật toán dùng cùng quần thể ban đầu trong từng cặp bài toán–seed. Thời gian từng thuật toán được đo khi các worker chạy đồng thời.

## Chỉ tiêu và kiểm tra

Pipeline ghi IGD, HV, thời gian, số lượt đánh giá thực tế, kích thước front và kết quả kiểm tra nghiệm. Mười mốc theo ngân sách cho phép theo dõi hội tụ. So sánh OADE với từng baseline dùng Wilcoxon ghép cặp theo seed và hiệu chỉnh Holm riêng cho từng chỉ tiêu trên toàn bộ các bài đã chạy. Các p-value hiệu chỉnh ở checkpoint có thể đổi khi bổ sung bài.

DTLZ1–4 dùng hướng Das–Dennis với H=200, 20, 6 tương ứng M=2, 3, 5. DTLZ5/6 dùng 501 điểm trên đường Pareto suy biến với góc thứ nhất biến thiên đều. DTLZ7 dùng lưới tích Descartes trên hai khoảng không bị trội của từng tọa độ đầu tiên, cho 200, 576 và 4.096 điểm tương ứng. Các thuật toán trong một cấu hình dùng cùng tập tham chiếu và cùng điểm tham chiếu HV (giá trị lớn nhất mỗi mục tiêu trên front tham chiếu cộng 0,1). Chỉ so các giá trị IGD/HV trong cùng bài và cùng số mục tiêu.

## Chạy và tiếp tục

Từ thư mục gốc trong PowerShell:

~~~powershell
$env:PYTHONPATH = 'src'
$env:OPENBLAS_NUM_THREADS = '1'
$env:OMP_NUM_THREADS = '1'
$env:MKL_NUM_THREADS = '1'
.\src\oade_nsga2\build_native.ps1
.\.venv\Scripts\python -m research benchmark-dtlz --config config/suites/dtlz_six_fixed_oade.yaml --experiment dtlz_six_fixed_oade_v1
~~~

Mỗi lần chạy mới tạo một thư mục riêng bên dưới results/experiments/dtlz_six_fixed_oade_v1. Theo dõi logs/run.log. Sau mỗi cấu hình bài–M (180 lượt), pipeline lưu dữ liệu gốc trong primary và bảng tổng hợp trong derived. Nếu bị ngắt, chạy lại lệnh benchmark với tùy chọn --resume --out-dir <thư_mục_lần_chạy> thay cho --experiment. Dùng lại cùng mã nguồn, DLL và môi trường của lần chạy để kiểm tra provenance khớp.
