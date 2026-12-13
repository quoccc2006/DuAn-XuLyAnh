"""
figures.py - Sinh bo bieu do cho bao cao tu results/metrics_<tag>.json

  1. zbar_bar.png      - thanh xep hang zbar (tuong duong Hinh 2 cua thay)
  2. metrics_box.png   - hop 4 chi so tren 100 anh
  3. compare_bars.png  - gia tri trung binh 4 chi so (bang chuan thay vs nhom)
  4. radar.png         - radar chuan hoa 4 chi so
  5. tradeoff.png      - phan bo 4 chi so + diem phan biet

Usage:
    python src/figures.py --tag final
"""
from __future__ import annotations

import argparse
import json
import os
import sys

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "results")
FIG = os.path.join(OUT, "figures")

METRICS = ["MLI", "CI", "E", "AG"]
VI = ["#d62728", "#1f77b4", "#2ca02c", "#ff7f0e"]

# Bang chuan cua thay (slide Cuoc thi XLA)
REF = {
    "RRM":   {"MLI": 0.2724, "CI": 0.0922, "E": 6.2910, "AG": 0.0207, "z": -0.7952},
    "SDD":   {"MLI": 0.2425, "CI": 0.1192, "E": 6.5764, "AG": 0.0240, "z": -0.5666},
    "CLAHE": {"MLI": 0.1948, "CI": 0.1273, "E": 6.4399, "AG": 0.0647, "z": -0.5687},
    "AGCWD": {"MLI": 0.2259, "CI": 0.2085, "E": 6.8703, "AG": 0.0793, "z": 0.4826},
    "AWF":   {"MLI": 0.3317, "CI": 0.1963, "E": 7.2184, "AG": 0.1052, "z": 1.4479},
}
ORDER = ["RRM", "SDD", "CLAHE", "AGCWD", "AWF"]
REF_M = np.array([[REF[n][m] for m in METRICS] for n in ORDER])  # dung ORDER, khong phai REF.values()
AWF_Z = 1.4479


def fig_zbar(res, path):
    """Thanh xep hang zbar tren BO 6 phuong phap (5 pp cua thay + PROPOSED).

    QUAN TRONG: AWF va PROPOSED phai nam trong CUNG mot quan the chuan hoa.
    Dung zbar_C (ddof=0) cho MOI phuong phap; khong tron zbar_B (+1,7858,
    quan the khong co AWF) voi zbar cua bang thay (+1,4479).
    """
    names = list(ORDER)
    # zbar_C cua tung pp cua thay, tinh tren bo 6 (khong phai zbar bang thay)
    _tab6 = np.vstack([REF_M, np.asarray([res["summary"]["PROPOSED"][m]["mean"]
                                          for m in METRICS], float)]) if res else REF_M
    _mu6, _sd6 = _tab6.mean(axis=0), _tab6.std(axis=0)
    _sd6 = np.where(_sd6 > 0, _sd6, 1.0)
    zs_all = {n: float(np.mean((REF_M[i] - _mu6) / _sd6)) for i, n in enumerate(ORDER)}
    zs = [zs_all[n] for n in names]
    cols = ["#b0b0b0"] * 5
    cols[names.index("AWF")] = "#ff7f0e"
    awf_c = zs_all["AWF"]
    if res:
        names.append("PROPOSED")
        zs.append(res["zbar_C"])          # zbar_C — CUNG quan the voi AWF
        cols.append("#2ca02c")
    idx = np.argsort(zs)
    names = [names[i] for i in idx]
    zs = [zs[i] for i in idx]
    cols = [cols[i] for i in idx]

    fig, ax = plt.subplots(figsize=(8.6, 4.5))
    bars = ax.barh(names, zs, color=cols)
    for b, v in zip(bars, zs):
        ax.text(v + (0.05 if v >= 0 else -0.05), b.get_y() + b.get_height() / 2,
                f"{v:+.2f}", va="center", ha="left" if v >= 0 else "right",
                fontsize=11, fontweight="bold" if v == max(zs) else "normal")
    ax.axvline(0, color="k", lw=0.8)
    ax.axvline(awf_c, color="#ff7f0e", ls="--", lw=1.4,
               label=f"AWF (z̄_C = {awf_c:+.2f}) — cùng quần thể")
    ax.set_xlabel("Điểm z̄ tổng hợp (4 chỉ số)")
    ax.set_title("Xếp hạng theo điểm z̄_C — 6 phương pháp (5 pp của thầy + PROPOSED)\n"
                 "μ, σ tính trên CÙNG 6 phương pháp; không trộn z̄_bảng thầy với z̄_B",
                 fontsize=10.5)
    ax.legend(loc="lower right", fontsize=9)
    ax.grid(axis="x", alpha=0.3)
    fig.tight_layout()
    fig.savefig(path, dpi=170)
    plt.close(fig)


def fig_metrics(res, path):
    per = res["per_image"]
    algos = [a for a in ["CLAHE", "AGCWD", "SDD", "RRM", "PROPOSED"] if a in per]
    fig, axes = plt.subplots(1, 4, figsize=(16, 3.9))
    for ax, m in zip(axes, METRICS):
        data = [[row[m] for row in per[a]] for a in algos]
        bp = ax.boxplot(data, tick_labels=algos, showmeans=True, patch_artist=True)
        for patch, c in zip(bp["boxes"], VI):
            patch.set_facecolor(c)
            patch.set_alpha(0.55)
        ax.set_title(m, fontweight="bold")
        ax.tick_params(axis="x", rotation=30, labelsize=8)
        ax.grid(axis="y", alpha=0.3)
    fig.suptitle("Phân bố 4 chỉ số no-reference trên 100 ảnh test (LOL-v2-real)")
    fig.tight_layout()
    fig.savefig(path, dpi=170)
    plt.close(fig)


def fig_table_bar(res, path):
    names = list(ORDER)
    data = {m: [REF[n][m] for n in names] for m in METRICS}
    if res:
        s = res["summary"]["PROPOSED"]
        names.append("PROPOSED")
        for m in METRICS:
            data[m].append(s[m]["mean"])
    fig, axes = plt.subplots(1, 4, figsize=(16, 3.9))
    for ax, m, c in zip(axes, METRICS, VI):
        ax.bar(names, data[m], color=c, alpha=0.85)
        ax.set_title(m, fontweight="bold")
        ax.tick_params(axis="x", rotation=40, labelsize=7)
        ax.grid(axis="y", alpha=0.3)
    fig.suptitle("Giá trị trung bình 4 chỉ số — PROPOSED so với bảng chuẩn của giảng viên")
    fig.tight_layout()
    fig.savefig(path, dpi=170)
    plt.close(fig)


def fig_radar(res, path):
    s = res["summary"]
    algos = [a for a in ["CLAHE", "AGCWD", "SDD", "RRM", "PROPOSED"] if a in s]
    vals = {a: [s[a][m]["mean"] for m in METRICS] for a in algos}
    arr = np.array(list(vals.values()))
    mx, mn = arr.max(axis=0), arr.min(axis=0)
    rng = np.where(mx - mn > 0, mx - mn, 1)
    N = len(METRICS)
    ang = np.linspace(0, 2 * np.pi, N, endpoint=False).tolist()
    ang += ang[:1]
    fig = plt.figure(figsize=(6.6, 6.6))
    ax = fig.add_subplot(111, polar=True)
    for a in algos:
        v = [(x - mn[i]) / rng[i] for i, x in enumerate(vals[a])]
        v += v[:1]
        ax.plot(ang, v, linewidth=2, label=a)
        ax.fill(ang, v, alpha=0.10)
    ax.set_xticks(ang[:-1])
    ax.set_xticklabels(METRICS, fontweight="bold")
    ax.set_ylim(0, 1.05)
    ax.set_title("So sánh 4 chỉ số (đã chuẩn hoá min–max)", y=1.10)
    ax.legend(loc="upper right", bbox_to_anchor=(1.32, 1.12), fontsize=9)
    fig.tight_layout()
    fig.savefig(path, dpi=170)
    plt.close(fig)


def fig_scatter(res, path):
    """Scatter MLI vs AG: cho thay PROPOSED vua sang vua net."""
    fig, ax = plt.subplots(figsize=(7, 5.4))
    for n in ORDER:
        ax.scatter(REF[n]["MLI"], REF[n]["AG"], s=110, color="#b0b0b0",
                   edgecolor="#ff7f0e" if n == "AWF" else "none",
                   linewidth=2, zorder=3)
        ax.annotate(n, (REF[n]["MLI"], REF[n]["AG"]), fontsize=9,
                    textcoords="offset points", xytext=(7, 6))
    if res:
        s = res["summary"]["PROPOSED"]
        ax.scatter(s["MLI"]["mean"], s["AG"]["mean"], s=180, marker="*",
                   color="#2ca02c", edgecolor="k", linewidth=0.8, zorder=4)
        ax.annotate("PROPOSED", (s["MLI"]["mean"], s["AG"]["mean"]),
                    fontsize=10, fontweight="bold",
                    textcoords="offset points", xytext=(9, -14))
    ax.set_xlabel("MLI — cường độ sáng trung bình")
    ax.set_ylabel("AG — độ sắc nét")
    ax.set_title("Đánh đổi sáng ↔ sắc nét\n(PROPOSED nằm ở góc tốt: sáng VÀ nét)", fontsize=11)
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(path, dpi=170)
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", default="final")
    args = ap.parse_args()
    os.makedirs(FIG, exist_ok=True)
    p = os.path.join(OUT, f"metrics_{args.tag}.json")
    res = json.load(open(p, encoding="utf-8")) if os.path.exists(p) else None
    if res is None:
        print("Khong tim thay", p)
        return

    fig_zbar(res, os.path.join(FIG, "zbar_bar.png"))
    fig_metrics(res, os.path.join(FIG, "metrics_box.png"))
    fig_table_bar(res, os.path.join(FIG, "compare_bars.png"))
    fig_radar(res, os.path.join(FIG, "radar.png"))
    fig_scatter(res, os.path.join(FIG, "scatter_mli_ag.png"))
    print("Da sinh bieu do trong", FIG)
    for f in sorted(os.listdir(FIG)):
        print("  ", f)


if __name__ == "__main__":
    main()
