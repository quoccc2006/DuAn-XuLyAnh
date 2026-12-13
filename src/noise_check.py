"""
noise_check.py - Kiem tra xem AG cao cua PROPOSED co do la nhieu bi khuc pha hay khong.

Dung 3 uoc luong:
  1. Do lai phan nhieu (sigma) trong vung phieu dong bang bang uoc luong Median Absolute Deviation
     tren kenh L, so sanh giua Input / cac baseline / PROPOSED.
  2. Do tuong quan gradient giua anh dau ra va GT.
  3. TACH AG theo vung: dung gradient cua GT de chia pixel thanh
        - vung CANH  (gradient GT cao, top 10%)  -> AG_edge
        - vung PHANG (gradient GT thap, bottom 30%) -> AG_flat
     Neu AG tang nam o vung canh va khong tang o vung phang thi do la chi tiet that;
     neu AG tang nam o vung phang thi do la nhieu bi khuech dai.
"""
from __future__ import annotations

import glob
import json
import os
import sys
import warnings

import numpy as np
import cv2

warnings.filterwarnings("ignore")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from core import to_lab, to_L255, metrics_from_L  # noqa: E402
import algorithms as A  # noqa: E402
from quality import psnr, ssim  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "results")
FILES = sorted(glob.glob(os.path.join(ROOT, "data", "Low", "*.png")))


def load_params():
    p = os.path.join(OUT, "tune_final.json")
    if not os.path.exists(p):
        return {}
    return json.load(open(p, encoding="utf-8")).get("params", {})


def noise_sigma(L):
    """uoc luong nhieu bang MAD cua phan du trong 8x8 block (phuong phap Immerkaer)."""
    L255 = to_L255(L)
    h, w = L255.shape
    bh, bw = h // 8 * 8, w // 8 * 8
    blocks = L255[:bh, :bw].reshape(bh // 8, 8, bw // 8, 8).transpose(0, 2, 1, 3)
    sigma = 1.4826 * np.median(np.abs(blocks - np.median(blocks, axis=(2, 3), keepdims=True)),
                              axis=(2, 3))
    return float(np.mean(sigma))


def grad_corr(a, b):
    def g(im):
        x = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float64)
        gx = cv2.Sobel(x, cv2.CV_64F, 1, 0, ksize=3)
        gy = cv2.Sobel(x, cv2.CV_64F, 0, 1, ksize=3)
        return np.hypot(gx, gy).ravel()
    a, b = g(a), g(b)
    if a.std() < 1e-9 or b.std() < 1e-9:
        return 0.0
    return float(np.corrcoef(a, b)[0, 1])


def ag_split(out, gt):
    """AG tach theo vung canh / vung phang, mask lay tu gradient cua GT."""
    L = to_L255(to_lab(out)[:, :, 0])
    gx = np.zeros_like(L)
    gy = np.zeros_like(L)
    gx[:, :-1] = L[:, 1:] - L[:, :-1]
    gy[:-1, :] = L[1:, :] - L[:-1, :]
    ag_map = np.hypot(gx, gy) / 255.0

    g = cv2.cvtColor(gt, cv2.COLOR_BGR2GRAY).astype(np.float64)
    gg = np.hypot(cv2.Sobel(g, cv2.CV_64F, 1, 0, ksize=3),
                  cv2.Sobel(g, cv2.CV_64F, 0, 1, ksize=3))
    hi = np.percentile(gg, 90)
    lo = np.percentile(gg, 30)
    edge = ag_map[gg >= hi].mean() if (gg >= hi).any() else 0.0
    flat = ag_map[gg <= lo].mean() if (gg <= lo).any() else 0.0
    return float(edge), float(flat)


def main():
    import evaluate as E
    prop_fn, p = E.make_proposed(load_params())
    print("Tham so PROPOSED:", p, "\n")

    methods = {
        "Input": lambda b: b.copy(),
        "CLAHE": A.m_clahe_L,
        "AGCWD": A.m_agcwd,
        "RRM": A.m_rrm,
        "PROPOSED": prop_fn,
    }
    print(f"{'PP':10s} {'sigma nhieu':>12s} {'AG':>8s} {'AG_edge':>8s} {'AG_flat':>8s} "
          f"{'PSNR':>7s} {'SSIM':>7s} {'corrGrad':>9s}")
    for name, fn in methods.items():
        sig, ag, ae, af, ps, ss, cg = [], [], [], [], [], [], []
        for f in FILES:
            im = cv2.imread(f)
            out = fn(im)
            L = to_lab(out)[:, :, 0]
            sig.append(noise_sigma(L))
            ag.append(metrics_from_L(L)[3])
            gt = cv2.imread(os.path.join(ROOT, "data", "High",
                                         "normal" + os.path.basename(f)[3:]))
            if gt is not None:
                e, fl = ag_split(out, gt)
                ae.append(e)
                af.append(fl)
                ps.append(psnr(out, gt))
                ss.append(ssim(out, gt))
                cg.append(grad_corr(out, gt))
        print(f"{name:10s} {np.mean(sig):12.3f} {np.mean(ag):8.4f} {np.mean(ae):8.4f} "
              f"{np.mean(af):8.4f} {np.mean(ps):7.2f} {np.mean(ss):7.3f} {np.mean(cg):9.3f}")


if __name__ == "__main__":
    main()
