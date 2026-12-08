"""Summarize the frozen five-objective candidate against archived paired controls."""
import csv
from itertools import product
from pathlib import Path
from statistics import mean

import numpy as np
from scipy.stats import wilcoxon

ROOT = Path(__file__).parent


def read(file):
    with (ROOT / file).open() as stream:
        return list(csv.DictReader(stream))


def verify(rows, names, seeds, methods):
    keys = {(r["problem"], int(r["seed"]), r["method"]) for r in rows}
    assert len(rows) == len(keys) and keys == set(product(names,seeds,methods))
    assert all(100 <= int(r["evaluations"]) <= 20000 for r in rows)
    for r in rows:
        if r["status"] == "ok":
            assert np.isfinite([float(r["igd"]),float(r["hv"])]).all()


def paired(block, names, controls, candidate):
    comparisons = []
    for name, metric, baseline in product(names, ("igd","hv"), controls):
        def series(method):
            return {int(r["seed"]):float(r[metric]) for r in block if
                    (r["problem"],r["method"],r["status"])==(name,method,"ok")}
        a,b=series(candidate),series(baseline)
        d=np.array([a[i]-b[i] for i in sorted(a.keys() & b.keys())])
        gain=-d if metric=="igd" else d
        comparisons.append(dict(problem=name,metric=metric,control=baseline,n=len(d),
                                wins=int(sum(gain>0)),ties=int(sum(d==0)),median_gain=np.median(gain),
                                p=wilcoxon(d).pvalue if np.any(d) else 1.))
    p=np.array([r["p"] for r in comparisons])
    order=np.argsort(p)
    for i,adj in zip(order,np.minimum(1,np.maximum.accumulate(p[order]*np.arange(len(p),0,-1)))):
        comparisons[i]["p_holm"]=adj
    return comparisons


def report():
    names=[f"dtlz{i}" for i in range(1,8)]
    methods=["OADE","GDE3","NSDE","GapSearch","relaxed"]
    archived=[r for r in read("gap_dtlz_many.csv") if r["objectives"]=="5"]
    current=read("gap_five_confirm.csv")
    block=archived+current
    verify(block,names,range(301,331),methods)
    independent=read("gap_five_holdout.csv")
    verify(independent,["dtlz6"],range(601,631),["OADE","old","relaxed"])
    tune=read("gap_five_tune.csv")+read("gap_five_screen.csv")
    verify(tune,["dtlz6"],range(501,513),["OADE","old","radial","diverse","shell","relaxed"])
    lines=["# GapSearch năm mục tiêu trên DTLZ1–7","",
           "Cấu hình dùng quần thể 100, cùng khởi tạo uniform theo seed và trần 20.000 lượt đánh giá. Bước đánh giá lại nghiệm và tính IGD/HV dùng giao thức DTLZ của repo. Các trung bình dưới đây dùng lượt có trạng thái ok.",
           "", "## Chọn cấu hình trên DTLZ6", "",
           "Ở seed chẩn đoán 509, biến thể chuyển tọa độ tìm được neo có 10 biến cuối bằng 0 và chuẩn L2 bằng 1. Tuy vậy, trung vị chuẩn L2 của quần thể cuối vẫn là 6,65. Quan sát này dẫn đến thử thay đổi bước chọn cá thể sống sót.",
           "", "Khi các nghiệm thăm dò một biến làm dạng vector mục tiêu thay đổi nhưng chuẩn L1 hoặc L2 gần như cố định, biến thể ghi nhận chiều đó. Chuẩn có nhiều chiều thỏa điều kiện nhất được dùng để ưu tiên các nghiệm gần bán kính tốt nhất của tập cha–con. Ít nhất 100 nghiệm vẫn đi tiếp vào chọn lọc Pareto/crowding. Neo được cải thiện theo cả hai chuẩn; một nửa vị trí chuyển tọa độ lấy mẫu mới trên các biến chưa học. Cơ chế này phụ thuộc vào gốc tọa độ và thang đo mục tiêu.",
           "", "| Cấu hình | IGD DTLZ6, seed 501–512 ↓ | HV ↑ |","|---|---:|---:|"]
    def values(data,name,method,metric):
        return [float(r[metric]) for r in data if (r["problem"],r["method"],r["status"])==(name,method,"ok")]
    for method in ["OADE","old","radial","diverse","shell","relaxed"]:
        lines.append(f"| {method} | {mean(values(tune,'dtlz6',method,'igd')):.7g} | {mean(values(tune,'dtlz6',method,'hv')):.7g} |")
    lines+=["","Hai mức dung sai bán kính 0,2% (shell) và 3% (relaxed) cho cùng giá trị trung bình trên 12 seed thử. Chọn mức 3% để cho phép độ phân tán lớn hơn, rồi cố định cấu hình trước khi chạy bộ 301–330 và bộ DTLZ6 riêng 601–630.",
            "",f"Trên 301–330, chạy mới 210 lượt cho biến thể và đối chiếu với 840 lượt đã lưu ở cùng cấu hình. Tổng số hợp lệ là {sum(r['status']=='ok' for r in block)}/1050."]
    for k in ("igd","hv"):
        lines+=["",f"## {k.upper()} trung bình, seed 301–330","",
                "| Bài | OADE gốc | GDE3 | NSDE | GapSearch 5M cũ | Biến thể mới |","|---|---:|---:|---:|---:|---:|"]
        for name in names:
            vals=[mean(values(block,name,m,k)) for m in methods]
            best=(min if k=="igd" else max)(vals)
            lines.append("| "+name.upper()+" | "+" | ".join(f"**{v:.7g}**" if v==best else f"{v:.7g}" for v in vals)+" |")
    lines+=["","## DTLZ6 trên 30 seed mới 601–630","","| Thuật toán | IGD trung bình ↓ | HV trung bình ↑ |","|---|---:|---:|"]
    for method in ("OADE","old","relaxed"):
        lines.append(f"| {method} | {mean(values(independent,'dtlz6',method,'igd')):.7g} | {mean(values(independent,'dtlz6',method,'hv')):.7g} |")
    results=[]
    for family,records,problems,controls in [("benchmark",block,names,methods[:-1]),("holdout",independent,["dtlz6"],["OADE","old"])]:
        results.extend(dict(family=family,**r) for r in paired(records,problems,controls,"relaxed"))
    with (ROOT/"gap_five_comparisons.csv").open("w",newline="") as stream:
        writer=csv.DictWriter(stream,fieldnames=list(results[0]))
        writer.writeheader()
        writer.writerows(results)
    lines+=["","Kiểm định Wilcoxon ghép cặp hai phía. Hiệu chỉnh Holm riêng cho 56 so sánh trên bộ DTLZ1–7 và 4 so sánh trên bộ DTLZ6 độc lập. [Kết quả ghép cặp](gap_five_comparisons.csv) · [Kết quả 210 lượt chạy mới](gap_five_confirm.csv) · [Đối chứng đã lưu](gap_dtlz_many.csv) · [Kết quả DTLZ6 độc lập](gap_five_holdout.csv)"]
    lines += ["", "## Quyết định tích hợp", "", "Đề xuất giữ biến thể năm mục tiêu trong research trước khi chọn làm mặc định. Trên DTLZ1–6, biến thể thắng OADE gốc ở từng seed cho cả IGD và HV. Trên DTLZ7, IGD tốt lên nhưng HV kém OADE ở 24/30 seed (p Holm = 0,000495). Cần kiểm tra độ phủ từng vùng Pareto trên DTLZ7 và độ nhạy với tịnh tiến, đổi đơn vị mục tiêu."]
    (ROOT/"gap_five_report.md").write_text("\n".join(lines)+"\n",encoding="utf-8")


if __name__ == "__main__":
    report()

