"""Produce a verified paired analysis of the serial ZDT1–3 benchmark."""
import csv
from itertools import product
from pathlib import Path

import numpy as np
from scipy.stats import wilcoxon

ROOT = Path(__file__).parent
PROBLEMS = ("zdt1", "zdt2", "zdt3")
METHODS = ("NSGA2", "OADE", "gap")
NAMES = {"NSGA2": "NSGA-II", "OADE": "OADE", "gap": "GapSearch"}


def analyze():
    with (ROOT / "gap_zdt123.csv").open() as stream:
        rows = list(csv.DictReader(stream))
    keys = {(r["problem"], int(r["seed"]), r["method"]) for r in rows}
    assert len(rows) == len(keys) == 270 and keys == set(product(PROBLEMS, range(301, 331), METHODS))
    lines = ["# GapSearch trên ZDT1, ZDT2 và ZDT3", "",
             "Mỗi thuật toán dùng quần thể 100 và trần 20.000 lượt đánh giá. Các cặp dùng cùng seed 301–330 và cùng quần thể ban đầu. Các lượt chạy tuần tự, luân phiên đủ sáu thứ tự thuật toán, với OMP, MKL và OpenBLAS giới hạn một luồng. Thời gian là giây chạy solver trên máy này, không gồm tính IGD, HV và kiểm tra lại nghiệm.",
             "", "IGD dùng 1.000 điểm Pareto giải tích của pymoo, ZDT3 gồm 200 điểm trên mỗi đoạn. HV dùng điểm tham chiếu (1,1; 1,1). Benchmark kiểm tra từng front cuối và đánh giá lại nghiệm đầu ra.", "",
             "| Bài | Thuật toán | IGD trung bình ↓ | HV trung bình ↑ | Giây trung vị ↓ | Giây trung bình | FE thực dùng |",
             "|---|---|---:|---:|---:|---:|---:|"]
    comparisons = []
    for problem in PROBLEMS:
        metrics = {}
        for method in METHODS:
            block = sorted((r for r in rows if r["problem"] == problem and r["method"] == method), key=lambda r: int(r["seed"]))
            values = np.asarray([[float(r[k]) for k in ("igd", "hv", "seconds")] for r in block])
            fe = np.asarray([int(r["evaluations"]) for r in block])
            assert np.isfinite(values).all() and (values > 0).all() and (fe <= 20000).all()
            metrics[method] = values
            igd, hv, seconds = values.mean(axis=0)
            lines.append(f"| {problem.upper()} | {NAMES[method]} | {igd:.7f} | {hv:.7f} | {np.median(values[:,2]):.3f} | {seconds:.3f} | {fe.min()}–{fe.max()} |")
        for control in METHODS[:2]:
            delta = metrics["gap"] - metrics[control]
            for j, metric in enumerate(("IGD", "HV", "Giây")):
                d = delta[:,j]
                wins = np.count_nonzero(d > 0 if metric == "HV" else d < 0)
                p = wilcoxon(d).pvalue if np.any(d) else 1.
                comparisons.append((problem.upper(), NAMES[control], metric, wins, d.mean(), p))
    pvals = np.array([item[-1] for item in comparisons])
    order = np.argsort(pvals)
    corrected = np.empty_like(pvals)
    corrected[order] = np.minimum(1, np.maximum.accumulate(pvals[order] * np.arange(len(order), 0, -1)))
    lines += ["", "Chênh lệch tính bằng GapSearch trừ đối chứng theo từng seed. Kiểm định Wilcoxon hai phía, hiệu chỉnh Holm chung cho 18 phép so sánh. Cột thắng đếm số seed GapSearch có chỉ số tốt hơn.", "",
              "| Bài | Đối chứng | Chỉ số | Thắng / 30 | Chênh lệch trung bình | p Holm |",
              "|---|---|---|---:|---:|---:|"]
    for (problem, control, metric, wins, mean, _), adj in zip(comparisons, corrected):
        lines.append(f"| {problem} | {control} | {metric} | {wins} | {mean:+.7f} | {adj:.4g} |")
    (ROOT / "gap_zdt123_report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    analyze()
