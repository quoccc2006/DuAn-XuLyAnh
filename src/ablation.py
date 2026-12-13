"""
ablation.py - Bang chứng cải tiến riêng: đo đóng góp của TỪNG bước trong LAG-Fusion.

Chạy trên 100 ảnh test ( chỉ để BÁO CÁO — không tối ưu tham số, không dùng GT ),
so sánh 7 cấu hình lũy tích:

  C0 Input
  C1 CLAHE (tile 2x2, clip 8)
  C2 + kéo giãn phân vị 3-97%
  C3 + lọc bilateral bảo toàn cạnh
  C4 + unsharp mask (k=3, sigma=0.6)      <-- cấu hình tối ưu thực thi
  C5 + tăng chroma (x1.15)                <-- PROPOSED chính thức
  C6 + fusion gamma (gmix=0.2)            <-- thử bật lại nhánh bị tắt

Mục đích: trả lời câu phản biện "cải tiến riêng ở đâu?" bằng số liệu, và cho thấy
liệu có nên bật lại fusion hay không.

Usage:  python src/ablation.py
Output: results/ablation.json, results/ablation.md
"""
from __future__ import annotations

import glob
import json
import os
import sys

import cv2
import numpy as np

warnings_on = False
if not warnings_on:
    import warnings
    warnings.filterwarnings("ignore")

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from core import (METRIC_NAMES, compute_metrics, to_lab, to_bgr, u8,  # noqa: E402
                  zbar_A, zbar_B, zbar_C)
import algorithms as A  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "results")
FILES = sorted(glob.glob(os.path.join(ROOT, "data", "Low", "*.png")))

# Tham số tối ưu thực thi (results/tune_final.json); fusion thử với gmix = 0.2
P = dict(clip=8.0, grid=2, gmix=0.0, gamma=0.6, us=3.0, sig=0.6,
         lo=3.0, hi=97.0, tgt=0.35, chroma=1.15, denoise=3, dsigma=30.0)


def stages(params=P):
    """Tra ve dict ten -> ham xu ly (Lũy tích từ Input den day du)."""
    def stage(no_stretch=False, denoise=False, unsharp=False, chroma=False, gmix=0.0):
        def fn(bgr):
            L, a, b = A.bgr_to_lab(bgr)
            x = np.clip(L, 0, 100.0) / 100.0
            v = u8(x * 255)
            c = cv2.createCLAHE(clipLimit=params["clip"],
                                tileGridSize=(params["grid"], params["grid"]))
            Lc = c.apply(v).astype(np.float64) / 255.0

            if gmix > 0:
                lut = A.agcwd_lut(v, 1.0)
                Lg = np.power(np.clip(lut[v], 0.0, 1.0), params["gamma"])
                mu = cv2.GaussianBlur(x, (0, 0), 30.0)
                w = np.clip((params["tgt"] - mu) / 0.35, 0.0, 1.0) * gmix
                Lc = w * Lg + (1.0 - w) * Lc

            if not no_stretch:
                lo, hi = np.percentile(Lc, [params["lo"], params["hi"]])
                if hi - lo > 1e-6:
                    Lc = np.clip((Lc - lo) / (hi - lo), 0, 1)

            if denoise:
                Lc = cv2.bilateralFilter(u8(Lc * 255), 5,
                                         float(params["dsigma"]), 3).astype(np.float64) / 255.0

            Lf = Lc * 100.0
            if unsharp:
                Lf = np.clip(A.unsharp_L(Lf, params["us"], params["sig"]), 0, 100)

            if chroma:
                a = a * params["chroma"]
                b = b * params["chroma"]
            return A.lab_to_bgr(Lf, a, b)
        return fn

    return {
        "C0 Input":            A.m_input,
        "C1 CLAHE":            stage(no_stretch=True),
        "C2 +Stretch":         stage(),
        "C3 +Bilateral":       stage(denoise=True),
        "C4 +Unsharp":         stage(denoise=True, unsharp=True),
        "C5 +Chroma (PROPOSED)": stage(denoise=True, unsharp=True, chroma=True),
        "C6 +Fusion(gmix=.2)": stage(denoise=True, unsharp=True, chroma=True, gmix=0.2),
    }


def main():
    print(f"Ablation tren {len(FILES)} anh test (chi bao cao, khong toi uu)\n")
    st = stages()
    summary = {}
    for name, fn in st.items():
        acc = {m: [] for m in METRIC_NAMES}
        for f in FILES:
            mm = compute_metrics(fn(cv2.imread(f)))
            for m in METRIC_NAMES:
                acc[m].append(mm[m])
        summary[name] = {m: {"mean": float(np.mean(acc[m])),
                             "std": float(np.std(acc[m], ddof=1))}
                         for m in METRIC_NAMES}
        v = [summary[name][m]["mean"] for m in METRIC_NAMES]
        print(f"  {name:22s} " + "  ".join(
            f"{m} {summary[name][m]['mean']:.4f}" for m in METRIC_NAMES)
            + f"   zB {zbar_B(v):+.4f}")

    # z̄_B của từng cấu hình trên [4 baseline của thầy + cấu hình đó]
    from core import BASE5
    zb = {n: zbar_B([summary[n][m]["mean"] for m in METRIC_NAMES]) for n in summary}
    za = {n: zbar_A([summary[n][m]["mean"] for m in METRIC_NAMES]) for n in summary}

    os.makedirs(OUT, exist_ok=True)
    json.dump({"params": P, "n_images": len(FILES), "summary": summary,
               "zbar_A": za, "zbar_B": zb},
              open(os.path.join(OUT, "ablation.json"), "w", encoding="utf-8"),
              indent=2, ensure_ascii=False)

    md = ["# Ablation — dong gop cua tung buoc trong LAG-Fusion", "",
          f"Do tren {len(FILES)} anh test LOL-v2-real (chi de bao cao, khong toi uu tham so).",
          "Moi dong la cau hinh LUU TICH (them buoc vao cau hinh tren).", "",
          "| Cau hinh | MLI | CI | E | AG | z̄_A |", "|---|---|---|---|---|---|"]
    for n in summary:
        s = summary[n]
        md.append(f"| {n} | " + " | ".join(f"{s[m]['mean']:.4f}" for m in METRIC_NAMES)
                  + f" | {za[n]:+.4f} |")
    md += ["", "Ghi chu: z̄_A chuan hoa tren bang 5 pp cua thay; chi dung de so sanh tuong doi giua cac",
           "cau hinh ablation (khong phai xep hang chinh thuc). C5 la cau hinh PROPOSED dang bao cao.",
           "C6 kiem tra viec bat lai nhanh fusion da bi toi uu tat (gmix = 0)."]
    open(os.path.join(OUT, "ablation.md"), "w", encoding="utf-8").write("\n".join(md))
    print("\nDa luu results/ablation.json va results/ablation.md")


if __name__ == "__main__":
    main()
