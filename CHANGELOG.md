# Lịch sử cập nhật OADE-NSGA-II

## 0.2.0 · 02/12/2026

### Từ thử nghiệm đến mã nguồn chính

1. Thử nghiệm đầu tiên chuyển sắp xếp không trội sang Rust. Trên ZDT1, 30 thế hệ, thời gian toàn bộ solver giảm 12,9%.
2. Bổ sung hàm Rust xác định con lai DE/SBX thành công trên tập cha và con trước khi loại trùng. Hai hàm Rust giảm 28,8–35,3% thời gian trên ZDT1/4/6 ở 30 thế hệ. [Số liệu theo lượt](src/research/rust_sort/comparison.json)
3. Tái sử dụng giá trị trung gian trong SBX và rút gọn bước lấy mẫu Cauchy của DE. Bản nghiên cứu giảm 40,6–52,4% thời gian so với bản gốc trên năm bài ZDT ở 100 thế hệ. [Báo cáo nghiên cứu](src/research/rust_sort/report.vi.md)
4. Tích hợp hai hàm Rust và hai thay đổi sinh con vào `src/oade_nsga2`. Lớp `OADE_NSGAII` và runner `local_oade` dùng bản mới. Các kernel xử lý ma trận float64 liên tục. Trường hợp thiếu DLL hoặc dữ liệu ngoài kiểu hỗ trợ dùng phép tính Python/NumPy. Bước rút gọn lấy mẫu Cauchy áp dụng cho SciPy 1.18.1 đã đối chứng; các phiên bản khác dùng bộ lấy mẫu SciPy thông thường.

### Đối chứng sau tích hợp

So với mã Python tại commit `7bd7f46682be1cf870ff4eacaa8f7d663cc07270` và bản nghiên cứu, mỗi phiên bản chạy 5 bài × 6 seed (42–47), quần thể 100, 100 thế hệ. Sáu seed luân phiên đủ sáu thứ tự chạy ba phiên bản. Bảng ghi trung vị thời gian chạy solver, đơn vị giây, đã trừ thời gian callback kiểm tra. Máy đo dùng Windows x64, Python 3.14.7, NumPy 2.5.4, SciPy 1.18.1 và pymoo 0.6.2.

| Bài | Python gốc | Nghiên cứu | Bản chính 0.2.0 | Giảm so với gốc |
|---|---:|---:|---:|---:|
| ZDT1 | 1.4840 | 0.8073 | 0.8744 | 41.1% |
| ZDT2 | 1.4750 | 0.7762 | 0.8506 | 42.3% |
| ZDT3 | 1.2909 | 0.7208 | 0.7468 | 42.1% |
| ZDT4 | 1.5938 | 0.7757 | 0.7769 | 51.3% |
| ZDT6 | 1.4335 | 0.7557 | 0.7906 | 44.9% |

Cả 3.000 mốc bài–seed–thế hệ khớp hash của X, F, hạng Pareto và crowding distance theo thứ tự cá thể. Số lượt đánh giá và các tham số prob_de, mean_F, mean_CR cũng khớp. Sai khác tuyệt đối lớn nhất của IGD và HV cuối kỳ bằng 0 trên 30 nhóm cùng seed. Đây là kết quả trong cấu hình và môi trường đã đo. [Dữ liệu 90 lượt chạy](src/research/rust_sort/release_comparison.json)

### Build và chạy lại

Từ thư mục gốc, dùng PowerShell với toolchain Rust stable x86_64-pc-windows-msvc. DLL được build tại máy và tự nạp khi khởi động tiến trình Python mới. Khi cài từ gói Python, chạy build_native.ps1 trong thư mục gói oade_nsga2 đã cài.

~~~powershell
.\src\oade_nsga2\build_native.ps1
$env:PYTHONPATH = 'src'
.\.venv\Scripts\python.exe -c "from oade_nsga2 import _native; print(_native.library)"
~~~

Để tái lập đối chứng trong checkout có commit gốc, build thêm DLL nghiên cứu và chạy:

~~~powershell
.\src\research\rust_sort\build.ps1
.\.venv\Scripts\python.exe src/research/rust_sort/compare.py --release
~~~
