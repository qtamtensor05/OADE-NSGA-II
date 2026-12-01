# Tăng tốc OADE-NSGA-II trên năm bài toán ZDT liên tục

Bản thử nghiệm kết hợp hai hàm Rust (sắp xếp Pareto và xác định con lai thành công) với hai thay đổi ở bước sinh con. SBX tái sử dụng chỉ số gene, độ rộng và tích trung gian. DE lấy một mẫu đều rồi áp dụng cùng hàm phân vị Cauchy mà SciPy 1.18.1 sử dụng. Thứ tự rút số ngẫu nhiên được giữ nguyên. Phần lấy mẫu dùng API nội bộ của SciPy nên cần chạy lại đối chứng khi đổi phiên bản thư viện.

## Thiết kế

Chạy toàn bộ OADE cố định qua 100 thế hệ với 100 cá thể, seed 42–47 và kích thước mặc định của pymoo cho mỗi bài. Với mỗi bài, sáu seed tương ứng sáu hoán vị của thứ tự chạy ba phiên bản, tổng cộng 90 lượt. Thời gian đo từ khi vào đến khi ra khỏi solver.run, trừ thời gian callback kiểm tra. Thời gian dựng DLL, nạp thư viện và tính IGD, HV sau khi chạy nằm ngoài phép đo. Môi trường Windows 11 x64, Python 3.14.7, NumPy 2.5.4, SciPy 1.18.1, pymoo 0.6.2.

## Kết quả

Thời gian tính bằng giây, lấy trung vị của sáu seed. Tỷ lệ giảm tính từ trung vị thời gian. IGD và HV là trung vị cuối kỳ, dùng Pareto front tham chiếu của pymoo cho IGD và điểm (1.1, 1.1) cho HV.

| Bài | Gốc | Rust trước | Bản mới | Giảm so với gốc | IGD | HV |
|---|---:|---:|---:|---:|---:|---:|
| ZDT1 | 1.4773 | 1.1217 | 0.8729 | 40.9% | 0.004390 | 0.870987 |
| ZDT2 | 1.4875 | 0.9788 | 0.7304 | 50.9% | 0.004741 | 0.537476 |
| ZDT3 | 1.4509 | 1.1246 | 0.8625 | 40.6% | 0.005030 | 1.328761 |
| ZDT4 | 1.6308 | 0.9216 | 0.7759 | 52.4% | 0.763237 | 0.068128 |
| ZDT6 | 1.4185 | 0.9392 | 0.7767 | 45.2% | 0.004110 | 0.501650 |

Ở cả 3.000 mốc bài–seed–thế hệ, ba phiên bản cho cùng SHA-256 của X, F, rank và crowding distance theo thứ tự cá thể. Số lượt đánh giá tích lũy và ba tham số thích nghi cũng bằng nhau. IGD và HV cuối kỳ khớp chính xác ở cả 30 nhóm đối chứng. Điều này xác nhận khả năng tái lập trên năm bài, sáu seed và môi trường đã đo. Số liệu tốc độ bao gồm cả hai thay đổi mới ở bước sinh con và chưa tách riêng đóng góp của từng thay đổi.

## Chạy lại từ thư mục gốc bằng PowerShell

~~~powershell
.\src\research\rust_sort\build.ps1
$env:PYTHONPATH = 'src'
.\.venv\Scripts\python.exe src\research\rust_sort\compare.py --full
~~~

Dữ liệu từng lượt được ghi trong [full_comparison.json](full_comparison.json).
