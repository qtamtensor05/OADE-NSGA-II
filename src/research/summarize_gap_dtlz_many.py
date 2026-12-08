"""Verify the factorial run set, summarize IGD/HV and test paired differences."""
import csv
from collections import Counter
from itertools import product
from pathlib import Path

import numpy as np
from scipy.stats import wilcoxon

ROOT = Path(__file__).parent
METHODS = ("OADE", "GDE3", "NSDE", "GapSearch")
NAMES = [f"dtlz{i}" for i in range(1, 8)]


def analyze():
    with (ROOT / "gap_dtlz_many.csv").open() as src:
        rows = list(csv.DictReader(src))
    indexed = {(int(r["objectives"]), r["problem"], int(r["seed"]), r["method"]): r for r in rows}
    seeds = range(301, 331)
    assert len(rows) == len(indexed) == 1680 and set(indexed) == set(product((3, 5), NAMES, seeds, METHODS))
    assert all(100 <= int(r["evaluations"]) <= 20000 for r in rows)
    comparisons = []
    lines = ["# GapSearch trên DTLZ1–7 với 3 và 5 mục tiêu", "",
             "Bốn thuật toán dùng cùng quần thể uniform 100 cá thể theo seed 301–330 và trần 20.000 lượt đánh giá. Số biến bằng M + k − 1, với k = 5 cho DTLZ1, 20 cho DTLZ7 và 10 cho các bài còn lại. OADE chạy qua runner chính thức. GDE3 và NSDE dùng cấu hình của repo. IGD dùng front tham chiếu DTLZ của repo. Điểm tham chiếu HV bằng cực đại từng mục tiêu trên front tham chiếu cộng 0,1.", "",
             "Biến thể giữ 16 nghiệm thăm dò một biến và 24 nghiệm chuyển tọa độ từ neo. Để sinh tối đa 18 nghiệm nội suy, thuật toán chuẩn hóa từng mục tiêu theo miền giá trị của front hạng 1, nối mỗi nghiệm với ba láng giềng gần nhất rồi loại cạnh trùng. Thuật toán ưu tiên trung điểm trong không gian mục tiêu xa các nghiệm hiện có và xa các trung điểm đã chọn. Con thực tế là trung điểm của hai cha trong không gian biến quyết định, được đánh giá như các con khác. Cấu hình dùng chung cho mọi bài và cả hai số mục tiêu.", "",
             "Bảng trình bày trung bình cộng trên các lượt hợp lệ của từng thuật toán. Kiểm định Wilcoxon hai phía dùng các seed hợp lệ ở cả hai bên. Hiệu chỉnh Holm chung cho 84 phép so sánh, với α = 0,05."]
    invalid = [r for r in rows if r["status"] != "ok"]
    lines += ["", f"Đã chạy đủ 1.680 lượt, {len(rows)-len(invalid)} lượt hợp lệ."]
    if invalid:
        lines += ["", "Các lượt bị loại (M, bài, seed, thuật toán, lý do):",
                  "", *["- " + ", ".join(r[k] for k in ("objectives","problem","seed","method","status")) for r in invalid]]
    for m in (3, 5):
        for metric in ("igd", "hv"):
            lines += ["", f"## {m} mục tiêu · {metric.upper()} " + ("↓" if metric == "igd" else "↑"), "",
                      "| Bài | OADE | GDE3 | NSDE | GapSearch |", "|---|---:|---:|---:|---:|"]
            for name in NAMES:
                vals = []
                for method in METHODS:
                    block = [indexed[m, name, s, method] for s in seeds]
                    a = [float(r[metric]) for r in block if r["status"] == "ok"]
                    assert a and np.isfinite(a).all()
                    vals.append(np.mean(a))
                best = (min if metric == "igd" else max)(vals)
                lines.append("| "+name.upper()+" | "+" | ".join(f"**{v:.7g}**" if v == best else f"{v:.7g}" for v in vals)+" |")
                for base in METHODS[:-1]:
                    pairs = [(indexed[m,name,s,"GapSearch"], indexed[m,name,s,base]) for s in seeds]
                    d = np.array([float(a[metric])-float(b[metric]) for a,b in pairs if a["status"] == b["status"] == "ok"])
                    better = -d if metric == "igd" else d
                    p = wilcoxon(d).pvalue if np.any(d) else 1.
                    comparisons.append(dict(M=m,problem=name,metric=metric,baseline=base,n=len(d),
                                            wins=sum(better>0),ties=sum(d==0),median_gain=np.median(better),p=p))
    pvals = np.array([r["p"] for r in comparisons])
    order = np.argsort(pvals)
    for i,p in zip(order,np.minimum(1,np.maximum.accumulate(pvals[order]*np.arange(len(order),0,-1)))):
        comparisons[i]["p_holm"] = p
        gain = comparisons[i]["median_gain"]
        comparisons[i]["result"] = ("better" if gain>0 else "worse" if gain<0 else "undirected") if p<.05 else "inconclusive"
    with (ROOT / "gap_dtlz_many_paired.csv").open("w",newline="") as out:
        writer=csv.DictWriter(out,fieldnames=list(comparisons[0]))
        writer.writeheader()
        writer.writerows(comparisons)
    lines += ["","## So sánh ghép cặp","","| M | Chỉ tiêu | Đối chứng | GapSearch tốt hơn | Chưa phân định | GapSearch kém hơn |",
              "|---:|---|---|---:|---:|---:|"]
    for m,k,b in product((3,5),("igd","hv"),METHODS[:-1]):
        counts=Counter(r["result"] for r in comparisons if (r["M"],r["metric"],r["baseline"])==(m,k,b))
        lines.append(f"| {m} | {k.upper()} | {b} | {counts['better']} | {counts['inconclusive']+counts['undirected']} | {counts['worse']} |")
    lines += ["","[Dữ liệu theo seed](gap_dtlz_many.csv) · [Các phép kiểm định](gap_dtlz_many_paired.csv) · [Mã nghiên cứu](gap_dtlz_many.py)"]
    (ROOT/"gap_dtlz_many_report.md").write_text("\n".join(lines)+"\n",encoding="utf-8")


if __name__ == "__main__":
    analyze()
