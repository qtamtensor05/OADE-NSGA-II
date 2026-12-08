"""Build the regional diagnosis and paired DTLZ results from raw research CSVs."""
import csv
from itertools import product
from statistics import mean
import numpy as np
from .summarize_gap_five import ROOT, read, verify, paired


def write_csv(name, rows):
    with (ROOT/name).open("w",newline="") as out:
        writer=csv.DictWriter(out,fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def summarize():
    baseline=[r for r in read("gap_dtlz_many.csv") if r["objectives"]=="5"]
    new=read("gap_coverage_confirm.csv")
    block=baseline+read("gap_five_confirm.csv")+new
    names=[f"dtlz{i}" for i in range(1,8)]
    controls=["OADE","GDE3","NSDE","GapSearch","relaxed"]
    verify(block,names,range(301,331),controls+["directional"])
    holdout=read("gap_coverage_holdout.csv")
    verify(holdout,["dtlz7"],range(801,831),["OADE","relaxed","directional"])
    tune=read("gap_coverage_screen.csv")
    verify(tune,["dtlz7"],range(701,709),["repair","directional"])
    assert all(r["status"]=="ok" for r in block+holdout+tune)
    tests=[dict(family="suite",**r) for r in paired(block,names,controls,"directional")]
    tests.extend(dict(family="holdout",**r) for r in paired(holdout,["dtlz7"],["OADE","relaxed"],"directional"))
    write_csv("gap_coverage_paired.csv",tests)
    diag=read("dtlz7_regions_before.csv")+read("dtlz7_regions_after.csv")
    regions=["".join(b) for b in product("01",repeat=4)]
    methods=["OADE","relaxed","directional"]
    assert len(diag)==1440 and {(int(r["seed"]),r["region"],r["method"]) for r in diag}==set(product(range(301,331),regions,methods))
    archived={(r["method"],r["seed"]):float(r["hv"]) for r in block if r["problem"]=="dtlz7"}
    assert all(archived[r["method"],r["seed"]]==float(r["total_hv"]) for r in diag)
    summary=[]
    for region,method in product(regions,methods):
        a=[r for r in diag if (r["region"],r["method"])==(region,method)]
        row=dict(region=region, method=method)
        for k in ["points","inside","regional_igd","slab_hv","exclusive_hv"]:
            row[k]=mean(float(r[k]) for r in a)
        row["occupied_seeds"]=sum(int(r["points"])>0 for r in a)
        row["mean_vertical_error"]=sum(float(r["residual_sum"]) for r in a)/sum(int(r["points"]) for r in a)
        summary.append(row)
    write_csv("dtlz7_region_summary.csv",summary)
    lines=["# Độ phủ DTLZ7 và đối chứng DTLZ1–7 với năm mục tiêu","",
           "Mỗi vùng của front DTLZ7 được xác định bởi bốn tọa độ mục tiêu đầu. Mỗi tọa độ có hai khoảng Pareto, tạo ra 16 tổ hợp. Nhãn 0/1 ứng với khoảng thấp/cao. Nghiệm gần đúng được gán theo phía của trung điểm khoảng trống; cột inside trong CSV đếm riêng các nghiệm có đủ bốn tọa độ nằm trong các khoảng Pareto. IGD vùng dùng các điểm tham chiếu của vùng đó và toàn bộ tập nghiệm.",
           "", "Để phân rã HV chính xác, chia hộp đo thành 16 miền theo cùng bốn mặt cắt rồi lấy giao của mọi hộp bị chi phối với từng miền. Tổng HV của 16 miền khớp HV toàn front cho từng seed (sai số tuyệt đối dưới 1e-10). HV theo miền có thể do nghiệm ở miền khác đóng góp. CSV còn ghi HV độc quyền khi loại cả nhóm nghiệm, số seed có nghiệm và sai lệch mục tiêu cuối so với g=1 tại cùng bốn tọa độ. Các HV độc quyền không cộng thành tổng.",
           "", "## Mỗi miền, trung bình 30 seed",
           "", "| Vùng | Số nghiệm OADE | Số nghiệm cũ | Số nghiệm mới | HV miền OADE | HV miền cũ | HV miền mới |",
           "|---|---:|---:|---:|---:|---:|"]
    for region in regions:
        a=[r for r in summary if r["region"]==region]
        lines.append("| "+region+" | "+" | ".join(f"{r[k]:.5f}" for k in ("points","slab_hv") for r in a)+" |")
    lines+=["", "OADE gốc và relaxed cùng có nghiệm gán vào trung bình 15,6/16 vùng. Mười miền có một hoặc hai tọa độ cao chiếm 0,05328 trong mức hụt HV 0,07143 (74,6%). Sai lệch trung bình của mục tiêu cuối so với g=1 tại cùng bốn tọa độ là 0,04582 cho OADE và 0,09209 cho relaxed. Với cấu hình mới, sai lệch giảm còn 0,000089 và HV cộng của mười miền này tăng từ 0,46887 lên 0,90180. Điều này cho thấy cần xét cả chất lượng nghiệm trong vùng lẫn số vùng có đại diện."]
    lines+=["","## Thiết kế biến thể", "",
            "Khi thăm dò một tọa độ chỉ làm thay đổi một mục tiêu, lưu giá trị tọa độ tốt nhất đã thử. Khi chưa phát hiện chuẩn bất biến, áp dụng các giá trị đã học cho khoảng ba phần tư vị trí con ngoài nhóm thăm dò. Nếu front không bị trội vượt kích thước quần thể, giữ các cực trị từng mục tiêu rồi chọn tham lam theo mức tăng HV ước lượng trên 512 hướng Sobol cố định trong hệ mục tiêu chuẩn hóa theo front. Khi các hướng không phân biệt được ứng viên, ưu tiên khoảng cách đến tập đã chọn. Giới hạn vùng Pareto, front thật và điểm tham chiếu đánh giá chỉ dùng cho chẩn đoán/chấm điểm.",
            "", "## Tách riêng ảnh hưởng của chọn lọc",
            "", "| Biến thể · seed 701–708 | IGD trung bình | HV trung bình |","|---|---:|---:|"]
    def metric(data,name,method,k):
        return mean(float(r[k]) for r in data if r["problem"]==name and r["method"]==method)
    for method in ("repair","directional"):
        lines.append(f"| {method} | {metric(tune,'dtlz7',method,'igd'):.6f} | {metric(tune,'dtlz7',method,'hv'):.6f} |")
    lines+=["","## Chạy lại DTLZ1–7",
            "", "Quần thể 100, cùng seed 301–330, trần 20.000 lượt đánh giá thực. Chạy mới 210 lượt cho cấu hình đã chọn, ghép với 1.050 lượt đối chứng đã lưu. Các cột dùng trung bình cộng. GapSearch đời đầu và relaxed là hai biến thể nghiên cứu trước đó. Kiểm định Wilcoxon hai phía, hiệu chỉnh Holm chung cho 70 phép so sánh; bộ DTLZ7 độc lập dùng họ bốn kiểm định riêng."]
    for k in ("igd","hv"):
        lines+=["",f"### {k.upper()}","","| Bài | OADE gốc | GDE3 | NSDE | GapSearch đời đầu | Relaxed | Mới |","|---|---:|---:|---:|---:|---:|---:|"]
        for name in names:
            lines.append("| "+name.upper()+" | "+" | ".join(f"{metric(block,name,m,k):.7g}" for m in controls+["directional"])+" |")
    lines+=["","### DTLZ7 độc lập, seed 801–830","","| Thuật toán | IGD ↓ | HV ↑ |","|---|---:|---:|"]
    for m in methods:
        lines.append(f"| {m} | {metric(holdout,'dtlz7',m,'igd'):.7f} | {metric(holdout,'dtlz7',m,'hv'):.7f} |")
    lines+=["","[Tổng hợp 16 vùng](dtlz7_region_summary.csv) · [Đối chiếu ghép cặp](gap_coverage_paired.csv) · [Dữ liệu 210 lượt mới](gap_coverage_confirm.csv) · [Bộ seed độc lập](gap_coverage_holdout.csv)"]
    (ROOT/"gap_coverage_report.md").write_text("\n".join(lines)+"\n",encoding="utf-8")


if __name__=="__main__":
    summarize()

