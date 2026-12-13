"""
tune2.py - Toi uu tham so LAG-Fusion tren TAP TRAIN voi ham muc tieu DA MUC TIEU.

Ly do can toi uu lai: phien ban 1 dat zbar_B = +1.87 nhung AG tang do KHU NHIEU
(sigma nhieu 52.7, tuong quan gradient voi GT chi 0.540) - dang "danh lua" bang chu
so AG, dung nhu canh bao cua giao vien o Bai 2 ("nhieu lam G tang 35%").

Ham muc tieu moi:
    F = zbar_B  -  lamda * max(0, corr_grad_min - corrGrad) * 100
Trong do corrGrad = tuong quan Pearson giua gradient anh dau ra va gradient anh GT.
- Train: dung TAP TRAIN (co GT san de tinh corrGrad) - hop le vi GT cua TRAIN
  duoc dung de CHON THAM SO, khong dung trong thuat toan xu ly anh.
- Test: chi bao cao, khong dung de toi uu.
"""
from __future__ import annotations

import glob
import json
import os
import sys
import time
import warnings

import numpy as np
import cv2

warnings.filterwarnings("ignore")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from core import to_lab, to_bgr, u8, to_L255, metrics_from_L, zbar_A, zbar_B, METRIC_NAMES  # noqa

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "results")


def grad_mag(im):
    x = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float64)
    gx = cv2.Sobel(x, cv2.CV_64F, 1, 0, ksize=3)
    gy = cv2.Sobel(x, cv2.CV_64F, 0, 1, ksize=3)
    return np.hypot(gx, gy)


def grad_corr(im_out, gt):
    a = grad_mag(im_out).ravel()
    b = grad_mag(gt).ravel()
    if a.std() < 1e-9 or b.std() < 1e-9:
        return 0.0
    return float(np.corrcoef(a, b)[0, 1])


def lag_L(L, clip, grid, gmix, gamma, us, sig, lo, hi, tgt, denoise, dsigma):
    x = np.clip(L, 0, 100.0) / 100.0
    v = u8(x * 255)
    c = cv2.createCLAHE(clipLimit=clip, tileGridSize=(grid, grid))
    Lc = c.apply(v).astype(np.float64) / 255.0
    if gmix > 0:
        N = 256
        hist = np.bincount(v.ravel(), minlength=N).astype(np.float64)
        pdf = hist / hist.sum()
        w = pdf / (pdf + 1.0)
        w /= w.sum()
        cdf_w = np.clip(np.cumsum(w), 1e-9, 1.0)
        idx = np.arange(N, dtype=np.float64)
        den = np.log((N - idx) / N)
        den[0] = -1e-9
        g = np.log(1.0 / cdf_w) / den
        g = np.clip(np.nan_to_num(g, nan=1.0, posinf=1.0, neginf=1.0), 0.2, 5.0)
        lut = ((idx / (N - 1)) ** (1.0 / g)) * (N - 1)
        Lg = np.power(np.clip(lut[v] / 255.0, 0.0, 1.0), gamma)
        mu = cv2.GaussianBlur(x, (0, 0), 30.0)
        w_dark = np.clip((tgt - mu) / 0.35, 0.0, 1.0) * gmix
        Lc = w_dark * Lg + (1.0 - w_dark) * Lc
    a_, b_ = np.percentile(Lc, [lo, hi])
    if b_ - a_ > 1e-6:
        Lc = np.clip((Lc - a_) / (b_ - a_), 0, 1)
    if denoise and denoise >= 3:
        Lc255 = u8(Lc * 255)
        if dsigma > 0:
            Lc255 = cv2.bilateralFilter(Lc255, 5, float(dsigma), 3)
        else:
            Lc255 = cv2.medianBlur(Lc255, int(denoise))
        Lc = Lc255.astype(np.float64) / 255.0
    Lf = Lc * 100.0
    blur = cv2.GaussianBlur(Lf, (0, 0), sig)
    return np.clip(Lf + us * (Lf - blur), 0, 100)


def apply_params(lab, p):
    L = lab[:, :, 0]
    Lf = lag_L(L, p["clip"], p["grid"], p["gmix"], p["gamma"], p["us"], p["sig"],
               p["pct"][0], p["pct"][1], p["tgt"], p.get("denoise", 0), p.get("dsigma", 0.0))
    lab = lab.copy()
    lab[:, :, 0] = Lf
    c = p.get("chroma", 1.15)
    if c != 1.0:
        mid = (lab[:, :, 1] + lab[:, :, 2]) / 2.0
        lab[:, :, 1] = mid + (lab[:, :, 1] - mid) * c
        lab[:, :, 2] = mid + (lab[:, :, 2] - mid) * c
    return to_bgr(lab)


def evaluate(items, p):
    """items: list (lab, gt_bgr). Tra (metrics_mean, zbar_B, corrGrad_mean)."""
    mets, cgs = [], []
    for lab, gt in items:
        out = apply_params(lab, p)
        mets.append(metrics_from_L(to_lab(out)[:, :, 0]))
        cgs.append(grad_corr(out, gt))
    mv = np.array(mets).mean(axis=0)
    return mv, zbar_B(mv), float(np.mean(cgs))


SPACE = {
    "clip": [4.0, 6.0, 8.0, 12.0, 16.0, 24.0, 32.0, 48.0, 64.0],
    "grid": [2, 3, 4, 6, 8, 12, 16],
    "gmix": [0.0, 0.2, 0.4, 0.6],
    "gamma": [0.4, 0.5, 0.6, 0.7, 0.8],
    "us": [0.0, 1.0, 1.5, 2.0, 2.5, 3.0, 4.0, 5.0, 6.0],
    "sig": [0.4, 0.6, 0.8, 1.0, 1.5, 2.0],
    "pct": [(0.0, 100.0), (0.5, 99.5), (1.0, 99.0), (2.0, 98.0), (3.0, 97.0)],
    "tgt": [0.20, 0.25, 0.30, 0.35, 0.40, 0.45],
    "denoise": [0, 3, 5, 7],
    "dsigma": [0.0, 10.0, 15.0, 20.0, 30.0, 40.0, 60.0],
}
ORDER = ["dsigma", "denoise", "us", "sig", "clip", "pct", "gmix", "gamma", "grid", "tgt"]
CORR_MIN = 0.80
LAMBDA = 3.0


def objective(mv, zB, cg):
    pen = LAMBDA * max(0.0, CORR_MIN - cg)
    return zB - pen


def main():
    n_train = int(sys.argv[1]) if len(sys.argv) > 1 else 25
    passes = int(sys.argv[2]) if len(sys.argv) > 2 else 4
    files = sorted(glob.glob(os.path.join(ROOT, "data", "Train", "Low", "*.png")))[:n_train]
    print(f"Toi uu tren {len(files)} anh TAP TRAIN (co GT de kiem chu chat luong)...", flush=True)
    items = []
    for f in files:
        lab = to_lab(cv2.imread(f))
        gt = cv2.imread(os.path.join(ROOT, "data", "Train", "High",
                                    "normal" + os.path.basename(f)[3:]))
        items.append((lab, gt))

    p = {"clip": 32.0, "grid": 8, "gmix": 0.0, "gamma": 0.6, "us": 1.5, "sig": 0.8,
         "pct": (1.0, 99.0), "tgt": 0.35, "chroma": 1.15, "denoise": 0, "dsigma": 0.0}
    mv, zB, cg = evaluate(items, p)
    best = (objective(mv, zB, cg), mv, zB, cg)
    print(f"init  F={best[0]:+.4f} zB={zB:+.4f} corr={cg:.3f}  {p}", flush=True)

    t0 = time.time()
    for it in range(passes):
        improved = False
        for key in ORDER:
            cur, curm, curz, curc = best
            bestp = dict(p)
            for cand in SPACE[key]:
                p2 = dict(p)
                p2[key] = cand
                m2, z2, c2 = evaluate(items, p2)
                o2 = objective(m2, z2, c2)
                if o2 > cur + 1e-6:
                    cur, curm, curz, curc, bestp = o2, m2, z2, c2, p2
            if cur > best[0] + 1e-6:
                p, best, improved = bestp, (cur, curm, curz, curc), True
                print(f"  pass{it} {key:8s} -> F={cur:+.4f} zB={curz:+.4f} corr={curc:.3f}  {p}",
                      flush=True)
        if not improved:
            break

    print(f"\nHet sau {time.time()-t0:.0f}s")
    print("BEST params:", p)
    print("  metrics:", {m: round(float(best[1][i]), 4) for i, m in enumerate(METRIC_NAMES)})
    print(f"  zbar_B = {best[2]:+.4f}   corrGrad = {best[3]:.3f}   zbar_A = {zbar_A(best[1]):+.4f}")
    os.makedirs(OUT, exist_ok=True)
    json.dump({"params": {k: (list(x) if isinstance(x, tuple) else x) for k, x in p.items()},
               "metrics": {m: float(best[1][i]) for i, m in enumerate(METRIC_NAMES)},
               "zbar_A": zbar_A(best[1]), "zbar_B": best[2], "corr_grad": best[3],
               "n_train": len(items)}, open(os.path.join(OUT, "tune_final.json"), "w",
                                            encoding="utf-8"), indent=2)
    print("Da luu results/tune_final.json")


if __name__ == "__main__":
    main()
