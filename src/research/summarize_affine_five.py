"""Analyze all seed blocks; report mean metrics and paired affine effects."""
import csv
from collections import Counter, defaultdict
from itertools import product

import numpy as np
from scipy.stats import wilcoxon

from .affine_five import ROOT, METHODS, DIMENSIONS, TRANSFORMS, SEEDS


def read(file):
    with (ROOT/file).open() as f:
        return list(csv.DictReader(f))


def write(file, rows):
    with (ROOT/file).open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def analyze():
    rows = read("affine_five_runs.csv")
    index = {(r["problem"],int(r["seed"]),r["scenario"],r["method"]): r for r in rows}
    assert len(rows) == len(index) == 2100 and set(index) == set(product(DIMENSIONS,SEEDS,TRANSFORMS,METHODS))
    assert all(100 <= int(r["evaluations"]) <= 20000 for r in rows)
    historical = [(r,"OADE") for r in read("gap_dtlz_many.csv") if r["method"]=="OADE" and r["objectives"]=="5"]
    historical += [(r,"GapSearch") for r in read("gap_coverage_confirm.csv")]
    assert len(historical)==420
    for r,m in historical:
        match = index[r["problem"],int(r["seed"]),"identity",m]
        assert all(match[k]==r[k] for k in ("status","evaluations","igd","hv")), (r,match)
    tests, summaries = [], []
    def test(family, name, scenario, metric, method, lists):
        mat=np.array(lists)
        mat=mat[:,np.isfinite(mat).all(axis=0)]
        # Positive = worse for the first method/condition, for either metric.
        delta=(mat[0]-mat[1]) if len(mat)==2 else ((mat[0]-mat[1])-(mat[2]-mat[3]))
        if metric=="hv":
            delta=-delta
        # Suppress round-off at the precision used to verify transformed objective values.
        delta[np.abs(delta)<=1e-12]=0.
        tests.append(dict(family=family,problem=name,scenario=scenario,metric=metric,method=method,n=len(delta),
                          better=int((delta<0).sum()),ties=int((delta==0).sum()),worse=int((delta>0).sum()),
                          mean_loss=delta.mean(),median_loss=np.median(delta),
                          p=wilcoxon(delta).pvalue if np.any(delta) else 1.))
    def values(name,scenario,method,metric):
        return np.array([float(index[name,s,scenario,method][metric] or "nan") for s in SEEDS])
    for name,scenario,metric in product(DIMENSIONS,TRANSFORMS,("igd","hv")):
        a,b=[values(name,scenario,m,metric) for m in METHODS]
        test("between",name,scenario,metric,"GapSearch minus OADE",[b,a])
        a0,b0=[values(name,"identity",m,metric) for m in METHODS]
        if scenario!="identity":
            test("interaction",name,scenario,metric,"GapSearch change minus OADE change",[b,b0,a,a0])
        for m,v,v0 in zip(METHODS,(a,b),(a0,b0)):
            if scenario!="identity":
                test("within",name,scenario,metric,m,[v,v0])
            summaries.append(dict(problem=name,scenario=scenario,method=m,metric=metric,
                                  n=int(np.isfinite(v).sum()),mean=np.nanmean(v),median=np.nanmedian(v),
                                  mean_change_from_identity=np.nanmean(v-v0)))
    for family in ("between","interaction","within"):
        group=[r for r in tests if r["family"]==family]
        p=np.array([r["p"] for r in group])
        order=np.argsort(p)
        for i,adj in zip(order,np.minimum(1,np.maximum.accumulate(p[order]*np.arange(len(p),0,-1)))):
            group[i]["p_holm"]=adj
    write("affine_five_summary.csv", summaries)
    write("affine_five_paired.csv", tests)
    lines=["# Độ nhạy với tịnh tiến và đổi thang đo trên DTLZ1–7, năm mục tiêu","",
           "Dùng runner chính thức của OADE gốc và OADE-GapSearch. Mỗi bài dùng 30 seed 301–330, quần thể uniform 100 cá thể giống nhau theo seed, trần 20.000 lượt đánh giá. Số biến tương ứng DTLZ1–7 là 9, 14, 14, 14, 14, 14 và 24.",
           "", "Thuật toán nhận f′ = a ⊙ f + b. Tất cả hệ số nhân đều dương nên quan hệ trội Pareto được bảo toàn. IGD và HV được chấm sau tối ưu trong hệ tọa độ gốc, cùng front tham chiếu và điểm tham chiếu HV của repo. Kiểm tra lại f′ từ X cuối cho từng lượt. Việc chấm điểm nằm ngoài ngân sách tìm kiếm.",
           "", "| Kịch bản | a | b |","|---|---|---|",
           "| identity | 1 | 0 |","| shift | 1 | (−2, −1, 0, 1, 2) |","| uniform | 10 | 0 |",
           "| scale | (0,1; 0,5; 1; 2; 10) | 0 |","| combined | (0,1; 0,5; 1; 2; 10) | (−2, −1, 0, 1, 2) |",
           "", f"Đủ 2.100 lượt, {sum(r['status']=='ok' for r in rows)} hợp lệ. Cả 420 lượt identity tái lập dữ liệu đã lưu về IGD, HV, số đánh giá và trạng thái. Số lượt đánh giá thực dùng từ {min(int(r['evaluations']) for r in rows)} đến 20.000.",
           "", "## Chất lượng trung bình khi đổi hệ tọa độ", "", "Mỗi ô là IGD ↓ / HV ↑. Mỗi hàng dùng cùng seed trên cả năm cột.", "",
           "| Bài | Thuật toán | identity | shift | uniform | scale | combined |","|---|---|---:|---:|---:|---:|---:|"]
    for name,m in product(DIMENSIONS,METHODS):
        cells=[f"{np.nanmean(values(name,sc,m,'igd')):.6g} / {np.nanmean(values(name,sc,m,'hv')):.6g}" for sc in TRANSFORMS]
        lines.append("| "+name.upper()+" | "+m+" | "+" | ".join(cells)+" |")
    lines+=["","## So sánh ghép cặp","","Ba họ kiểm định Wilcoxon hai phía, hiệu chỉnh Holm riêng ở mức 0,05. Within (112 phép) so mỗi thuật toán với chính nó ở identity. Between (70 phép) so GapSearch với OADE trong cùng kịch bản. Interaction (56 phép) so thay đổi theo seed của GapSearch với thay đổi của OADE. Trong CSV, mean_loss dương luôn biểu thị suy giảm. Chênh lệch tuyệt đối ≤ 10⁻¹² được xem là hòa. Hướng trong bảng dưới dựa vào trung vị của chênh lệch ghép cặp.",
            "", "| Kịch bản | OADE suy giảm /14 | GapSearch suy giảm /14 | GapSearch nhạy hơn /14 | GapSearch tốt hơn OADE /14 |","|---|---:|---:|---:|---:|"]
    def count(sc,family,sign,method=None):
        return sum(r['scenario']==sc and r['family']==family and (method is None or r['method']==method) and r['p_holm']<.05 and sign*r['median_loss']>0 for r in tests)
    for sc in list(TRANSFORMS)[1:]:
        lines.append(f"| {sc} | {count(sc,'within',1,'OADE')} | {count(sc,'within',1,'GapSearch')} | {count(sc,'interaction',1)} | {count(sc,'between',-1)} |")
    bad=[r for r in rows if r["status"]!="ok"]
    if bad:
        lines+=["","Các lượt bị loại:","",*[f"- {r['problem']}, {r['scenario']}, {r['method']}, seed {r['seed']}: {r['status']}" for r in bad]]
    lines+=["","[Dữ liệu từng seed](affine_five_runs.csv) · [Trung bình và trung vị](affine_five_summary.csv) · [Kiểm định và cỡ chênh lệch](affine_five_paired.csv) · [Mã chạy](affine_five.py)"]
    (ROOT/"affine_five_report.md").write_text("\n".join(lines)+"\n",encoding="utf-8")


if __name__=="__main__":
    analyze()
