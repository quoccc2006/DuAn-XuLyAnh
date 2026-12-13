"""
tune.py - Toi uu tham so LAG-Fusion tren TAP TRAIN (khong dung GT, khong dung tap test).

Muc tieu: zbar_B - chuan hoa tren bo 5 phuong phap GIONG HET bo cua giao vien
(CLAHE, AGCWD, RRM, SDD cua thay + PROPOSED). Cach nay cho phep so sanh truc tiep
zbar cua PROPOSED voi AWF (zbar = +1.4479) cua giao vien.

Vi mu, sd cua bo tham chieu la CONSTANT, ham muc tieu tuong duong toi uu TUYEN TINH
trong 4 chi so -> khong co thuong hien giua cac chi so.

Usage:  python src/tune.py [n_train] [n_pass]
Output: results/tune_final.json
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
from core import (to_lab, to_bgr, u8, to_L255, metrics_from_L,  # noqa: E402
                  zbar_A, zbar_B, REF, METRIC_NAMES)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "results")


# --------------------------- thuat toan de xuat ----------------------------
def lag_L(L, clip, grid, gmix, gamma, us, sig, lo, hi, tgt):
    """Bien doi kenh L cua LAG-Fusion. Tra ve L moi (0..100)."""
    x = np.clip(L, 0, 100.0) / 100.0
    v = u8(x * 255)

    # (1) CLAHE cuc bo
    c = cv2.createCLAHE(clipLimit=clip, tileGridSize=(grid, grid))
    Lc = c.apply(v).astype(np.float64) / 255.0

    # (2) nhanh gamma thich nghi (AGCWD-style) + (3) fusion theo do sang cuc bo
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

    # (4) keo gian tuong phan theo phan vi
    a_, b_ = np.percentile(Lc, [lo, hi])
    if b_ - a_ > 1e-6:
        Lc = np.clip((Lc - a_) / (b_ - a_), 0, 1)

    # (5) unsharp mask -> tang AG
    Lf = Lc * 100.0
    blur = cv2.GaussianBlur(Lf, (0, 0), sig)
    return np.clip(Lf + us * (Lf - blur), 0, 100)


def evaluate(Ls, p):
    vals = []
    for L in Ls:
        Lf = lag_L(L, p["clip"], p["grid"], p["gmix"], p["gamma"], p["us"],
                   p["sig"], p["pct"][0], p["pct"][1], p["tgt"])
        vals.append(metrics_from_L(Lf))
    return np.array(vals).mean(axis=0)


SPACE = {
    "clip": [4.0, 8.0, 16.0, 24.0, 32.0, 48.0, 64.0, 96.0, 128.0],
    "grid": [4, 6, 8, 12, 16, 24],
    "gmix": [0.0, 0.2, 0.4, 0.6, 0.8, 1.0],
    "gamma": [0.4, 0.5, 0.6, 0.7, 0.8, 0.9],
    "us": [0.0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 4.0, 5.0, 6.0, 8.0, 10.0],
    "sig": [0.4, 0.6, 0.8, 1.0, 1.5, 2.0, 3.0],
    "pct": [(0.0, 100.0), (0.5, 99.5), (1.0, 99.0), (2.0, 98.0), (3.0, 97.0), (5.0, 95.0)],
    "tgt": [0.20, 0.25, 0.30, 0.35, 0.40, 0.45, 0.50],
}
ORDER = ["clip", "us", "sig", "pct", "gmix", "gamma", "grid", "tgt"]


def main():
    n_train = int(sys.argv[1]) if len(sys.argv) > 1 else 30
    passes = int(sys.argv[2]) if len(sys.argv) > 2 else 4
    files = sorted(glob.glob(os.path.join(ROOT, "data", "Train", "Low", "*.png")))[:n_train]
    print(f"Toi uu tren {len(files)} anh TAP TRAIN (khong GT, khong tap test)...", flush=True)
    Ls = [to_lab(cv2.imread(f))[:, :, 0] for f in files]

    p = {"clip": 32.0, "grid": 8, "gmix": 0.0, "gamma": 0.6,
         "us": 3.0, "sig": 0.8, "pct": (1.0, 99.0), "tgt": 0.35}
    v = evaluate(Ls, p)
    best = (zbar_B(v), v)
    print(f"init  zB={best[0]:+.4f}  {p}", flush=True)

    t0 = time.time()
    for it in range(passes):
        improved = False
        for key in ORDER:
            cur, curv = best[0], best[1]
            bestp = dict(p)
            for cand in SPACE[key]:
                p2 = dict(p)
                p2[key] = cand
                v2 = evaluate(Ls, p2)
                z2 = zbar_B(v2)
                if z2 > cur + 1e-6:
                    cur, curv, bestp = z2, v2, p2
            if cur > best[0] + 1e-6:
                p, best, improved = bestp, (cur, curv), True
                print(f"  pass{it} {key:6s} -> zB={cur:+.4f}  {p}", flush=True)
        if not improved:
            break

    print(f"\nHet sau {time.time()-t0:.0f}s")
    print("BEST params:", p)
    print("  metrics:", {m: round(float(best[1][i]), 4) for i, m in enumerate(METRIC_NAMES)})
    print(f"  zbar_B = {best[0]:+.4f}   zbar_A = {zbar_A(best[1]):+.4f}")
    os.makedirs(OUT, exist_ok=True)
    json.dump({"params": {k: (list(x) if isinstance(x, tuple) else x) for k, x in p.items()},
               "metrics": {m: float(best[1][i]) for i, m in enumerate(METRIC_NAMES)},
               "zbar_A": zbar_A(best[1]), "zbar_B": best[0], "n_train": len(Ls)},
              open(os.path.join(OUT, "tune_final.json"), "w", encoding="utf-8"), indent=2)
    print("Da luu results/tune_final.json")


if __name__ == "__main__":
    main()
