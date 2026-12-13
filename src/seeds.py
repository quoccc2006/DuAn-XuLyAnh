"""
seeds.py - Chay nhieu seed va tong hop mean +- SD cho 4 chi so (cach giao vien
lam voi AWF: 30 lan chay doc lap).

YEU TO QUAN TRONG: 5 phuong phap baseline (Input, CLAHE, AGCWD, SDD, RRM) la
TAT DINH (khong co thanh phan ngau nhien) -> chi can tinh MOT LAN duy nhat.
Chi PROPOSED duoc tinh lai cho tung seed. Ket qua: 30 seed cho cung mot diem
zbar voi SD = 0 -> diem cua nhom khong phu thuoc may rui.

Usage:  python src/seeds.py [n_seeds]
Output: results/metrics_seeds.json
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
from core import METRIC_NAMES, zbar_A, zbar_B, REF, REF_Z  # noqa: E402
import evaluate as E  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "results")


def proposed_vector(prop_fn, files):
    """Trung binh 4 chi so cua PROPOSED tren tap anh cho truoc."""
    acc = {m: [] for m in METRIC_NAMES}
    for f in files:
        mm = E.compute_metrics(prop_fn(cv2.imread(f)))
        for m in METRIC_NAMES:
            acc[m].append(mm[m])
    return np.array([np.mean(acc[m]) for m in METRIC_NAMES])


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 30
    import cv2
    import evaluate as _E  # noqa: F401

    # --- baseline tinh 1 lan ---
    base = E.run_seed(1, with_gt=False)
    base_summary = {k: v for k, v in base["summary"].items() if k != "PROPOSED"}

    files = sorted(glob.glob(os.path.join(E.DATA_LOW, "*.png")))
    params = json.load(open(os.path.join(OUT, "tune_final.json"), encoding="utf-8"))["params"]
    prop_fn, used = E.make_proposed(params)

    rows = []
    for s in range(1, n + 1):
        np.random.seed(s)
        cv2.setRNGSeed(s)
        pv = proposed_vector(prop_fn, files)
        zB = zbar_B(pv)
        zA = zbar_A(pv)
        rows.append({"seed": s, "zbar_A": zA, "zbar_B": zB,
                     "metrics": {m: float(pv[i]) for i, m in enumerate(METRIC_NAMES)}})
        print(f"  seed {s:2d}: zbar_B = {zB:+.4f}  zbar_A = {zA:+.4f}", flush=True)

    agg = {}
    for name in base_summary:
        agg[name] = {}
        for m in METRIC_NAMES:
            v = base_summary[name][m]
            agg[name][m] = {"mean": v["mean"], "std": v["std"]}
    agg["PROPOSED"] = {}
    for i, m in enumerate(METRIC_NAMES):
        vals = [r["metrics"][m] for r in rows]
        agg["PROPOSED"][m] = {"mean": float(np.mean(vals)), "std": float(np.std(vals)),
                             "min": float(np.min(vals)), "max": float(np.max(vals))}

    zsA = np.array([r["zbar_A"] for r in rows])
    zsB = np.array([r["zbar_B"] for r in rows])
    print("\n=== Tong hop tren %d seed ===" % n)
    for name in ["Input", "CLAHE", "AGCWD", "SDD", "RRM", "PROPOSED"]:
        if name not in agg:
            continue
        print(f"  {name:10s} " + "  ".join(
            f"{m} {agg[name][m]['mean']:.4f}+-{agg[name][m]['std']:.4f}" for m in METRIC_NAMES))
    print(f"  zbar_A = {zsA.mean():+.4f} +- {zsA.std():.4f}")
    print(f"  zbar_B = {zsB.mean():+.4f} +- {zsB.std():.4f}")

    out = {"n_seeds": n, "params": used, "aggregate": agg,
           "zbar_A": {"mean": float(zsA.mean()), "std": float(zsA.std())},
           "zbar_B": {"mean": float(zsB.mean()), "std": float(zsB.std())},
           "per_seed": rows,
           "ref_teacher": REF, "ref_teacher_z": REF_Z}
    json.dump(out, open(os.path.join(OUT, "metrics_seeds.json"), "w", encoding="utf-8"),
              indent=2, ensure_ascii=False)
    print("Da luu results/metrics_seeds.json")


if __name__ == "__main__":
    main()
