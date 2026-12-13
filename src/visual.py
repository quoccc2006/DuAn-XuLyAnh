"""
visual.py - Anh so sanh truc quan cac phuong meth (truoc/sau).

Usage:
    python src/visual.py                 # luu results/figures/visual_grid.png
    python src/visual.py --idx 3 25 60
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import sys

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import cv2

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from core import to_lab, to_bgr, u8, to_L255  # noqa: E402
import algorithms as A  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "results")
FIG = os.path.join(OUT, "figures")

REF = {
    "CLAHE": [0.1948, 0.1273, 6.4399, 0.0647],
    "AGCWD": [0.2259, 0.2085, 6.8703, 0.0793],
    "SDD":   [0.2425, 0.1192, 6.5764, 0.0240],
    "RRM":   [0.2724, 0.0922, 6.2910, 0.0207],
    "AWF":   [0.3317, 0.1963, 7.2184, 0.1052],
}


def load_params():
    p = os.path.join(OUT, "tune_final.json")
    if not os.path.exists(p):
        return {}
    return json.load(open(p, encoding="utf-8")).get("params", {})


def build_methods(params):
    p = dict(A.DEFAULT_LAG)
    p.update({k: v for k, v in params.items() if k in p})
    if "pct" in p:
        p["lo"], p["hi"] = p["pct"][0], p["pct"][1]
    return {
        "Input": lambda b: b.copy(),
        "CLAHE": A.m_clahe_L,
        "AGCWD": A.m_agcwd,
        "RRM": A.m_rrm,
        "LAG-Fusion": lambda b: A.m_lagfusion(
            b, clip=p["clip"], grid=p["grid"], gmix=p["gmix"], gamma=p["gamma"],
            us=p["us"], sig=p["sig"], lo=p["lo"], hi=p["hi"], tgt=p["tgt"], chroma=p["chroma"]),
    }


def gt_path(low_file):
    b = os.path.basename(low_file)
    return os.path.join(ROOT, "data", "High", "normal" + b[3:] if b.startswith("low") else b)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--idx", nargs="*", type=int, default=[3, 25, 60, 88])
    ap.add_argument("--name", default="visual_grid.png")
    args = ap.parse_args()
    os.makedirs(FIG, exist_ok=True)

    files = sorted(glob.glob(os.path.join(ROOT, "data", "Low", "*.png")))
    picks = [files[i] for i in args.idx if i < len(files)]
    methods = build_methods(load_params())
    labels = list(methods) + ["GT"]

    fig, axes = plt.subplots(len(picks), len(labels), figsize=(3.2 * len(labels), 2.4 * len(picks)))
    axes = np.atleast_2d(axes)
    for r, f in enumerate(picks):
        im = cv2.imread(f)
        gt = cv2.imread(gt_path(f))
        outs = [fn(im) for fn in methods.values()] + [gt]
        for c, (o, lb) in enumerate(zip(outs, labels)):
            ax = axes[r, c]
            ax.imshow(cv2.cvtColor(o, cv2.COLOR_BGR2RGB))
            ax.set_xticks([]); ax.set_yticks([])
            if r == 0:
                ax.set_title(lb, fontweight="bold")
            if c == 0:
                ax.set_ylabel(os.path.basename(f), fontsize=7)
    fig.suptitle("So sanh truc quan: Input / CLAHE / AGCWD / RRM / LAG-Fusion (proposed) / GT",
                 fontsize=13)
    fig.tight_layout()
    path = os.path.join(FIG, args.name)
    fig.savefig(path, dpi=130)
    print("Da luu", path)


if __name__ == "__main__":
    main()
