"""
evaluate.py - DANH GIA CUOI CUNG tren 100 anh test LOL-v2-real.

Tinh 4 chi so no-reference (MLI, CI, E, AG) cho:
  Input + 4 baseline (cai dat cua nhom) + PROPOSED (LAG-Fusion)
Tinh diem tong hop zbar theo 3 cach (PHAI ghi ro quan the khi bao cao):
  (A) chuan hoa tren BANG CHUAN CUA GIAO VIEN (CLAHE, AGCWD, SDD, RRM, AWF)
      -> zbar_A. Chi trong quan the nay +1.4479 moi co nghia.
  (B) chuan hoa tren BO 5 GOM 4 baseline cua thay + PROPOSED (KHONG co AWF)
      -> zbar_B. Dung de xep hang noi bo; KHONG so truc tiep voi +1.4479.
  (C) chuan hoa tren DU 6 phuong phap (5 pp cua thay + PROPOSED)
      -> zbar_C. AWF va PROPOSED cung mot quan the -> so sanh cong bang nhat.
Ngoai ra: PSNR / SSIM voi anh GT (chi de kiem chung chat luong that).

Usage:
    python src/evaluate.py --seed 42 --tag final
    python src/evaluate.py --seed 42 --tag s7 --seeds 1-30
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import sys
import warnings

import numpy as np
import cv2

warnings.filterwarnings("ignore")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from core import (compute_metrics, metrics_from_L, to_lab, METRIC_NAMES,  # noqa: E402
                  REF, REF_Z, REF_M, zbar_A, zbar_B, zbar_C)
import algorithms as A  # noqa: E402
from quality import psnr, ssim  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_LOW = os.path.join(ROOT, "data", "Low")
DATA_HIGH = os.path.join(ROOT, "data", "High")
OUT = os.path.join(ROOT, "results")

BASE5 = np.array([v for k, v in REF.items() if k != "AWF"])
BASE5_NAMES = ["CLAHE", "AGCWD", "SDD", "RRM"]


def gt_name(low_file: str) -> str:
    """'low00690.png' -> 'normal00690.png' (ten anh GT trong LOL-v2-real)."""
    b = os.path.basename(low_file)
    return "normal" + b[3:] if b.startswith("low") else b


def make_proposed(params):
    """Tra ve ham xu ly dung tham so toi uu tren tap TRAIN."""
    p = dict(A.DEFAULT_LAG)
    p.update({k: v for k, v in (params or {}).items() if k in p})
    if "pct" in p:
        p["lo"], p["hi"] = p["pct"][0], p["pct"][1]
    if "pct" in (params or {}):
        # 'pct' co the den tu JSON voi dang list -> chuan hoa ve tuple
        p["pct"] = tuple(p["pct"])
        p["lo"], p["hi"] = p["pct"][0], p["pct"][1]

    def fn(bgr):
        return A.m_lagfusion(
            bgr, clip=p["clip"], grid=p["grid"], gmix=p["gmix"], gamma=p["gamma"],
            us=p["us"], sig=p["sig"], lo=p["lo"], hi=p["hi"], tgt=p["tgt"],
            chroma=p["chroma"], denoise=p.get("denoise", 0),
            dsigma=p.get("dsigma", 0.0))
    return fn, p


def zbar_group(proposed_vec, ref_vecs):
    """zbar cua PROPOSED khi chuan hoa tren bo gom 4 baseline + PROPOSED."""
    tab = np.vstack([np.asarray(ref_vecs, float), np.asarray(proposed_vec, float)])
    mu, sd = tab.mean(axis=0), tab.std(axis=0)
    sd = np.where(sd > 0, sd, 1.0)
    z = {n: float(np.mean((tab[i] - mu) / sd)) for i, n in enumerate(BASE5_NAMES + ["PROPOSED"])}
    return z


def run_seed(seed: int, params=None, with_gt=True) -> dict:
    """Danh gia day du 100 anh test voi 1 seed. Tra ve dict tong hop."""
    np.random.seed(seed)
    cv2.setRNGSeed(seed)

    pp = os.path.join(OUT, "tune_final.json")
    if params is None:
        params = json.load(open(pp, encoding="utf-8")).get("params", {}) \
            if os.path.exists(pp) else {}
    prop_fn, used = make_proposed(params)

    methods = {
        "Input": lambda b: b.copy(),
        "CLAHE": A.m_clahe_L,
        "AGCWD": A.m_agcwd,
        "SDD": A.m_sdd,
        "RRM": A.m_rrm,
        "PROPOSED": prop_fn,
    }
    files = sorted(glob.glob(os.path.join(DATA_LOW, "*.png")))

    summary, fr = {}, {}
    for name, fn in methods.items():
        vals = {m: [] for m in METRIC_NAMES}
        ps, ss = [], []
        for f in files:
            im = cv2.imread(f)
            out = fn(im)
            mm = compute_metrics(out)
            for m in METRIC_NAMES:
                vals[m].append(mm[m])
            if with_gt:
                gt = cv2.imread(os.path.join(DATA_HIGH, gt_name(f)))
                if gt is not None and gt.shape == out.shape:
                    ps.append(psnr(out, gt))
                    ss.append(ssim(out, gt))
        summary[name] = {m: {"mean": float(np.mean(vals[m])), "std": float(np.std(vals[m], ddof=1))}
                         for m in METRIC_NAMES}
        if ps:
            fr[name] = {"PSNR": float(np.mean(ps)), "SSIM": float(np.mean(ss))}

    pv = [summary["PROPOSED"][m]["mean"] for m in METRIC_NAMES]
    return {"seed": seed, "summary": summary, "full_reference": fr,
            "params": used, "zbar_A": zbar_A(pv), "zbar_B": zbar_B(pv),
            "zbar_C": zbar_C(pv), "zbar_B_all": zbar_group(pv, BASE5)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--tag", default="final")
    ap.add_argument("--params", default="", help="file json tham so (mac dinh results/tune_final.json)")
    ap.add_argument("--no-gt", action="store_true", help="bo qua PSNR/SSIM")
    args = ap.parse_args()

    np.random.seed(args.seed)
    cv2.setRNGSeed(args.seed)

    pp = args.params or os.path.join(OUT, "tune_final.json")
    params = {}
    if os.path.exists(pp):
        params = json.load(open(pp, encoding="utf-8")).get("params", {})
    prop_fn, used = make_proposed(params)
    print(f"Tham so PROPOSED: {used}\n")

    methods = {
        "Input": lambda b: b.copy(),
        "CLAHE": A.m_clahe_L,
        "AGCWD": A.m_agcwd,
        "SDD": A.m_sdd,
        "RRM": A.m_rrm,
        "PROPOSED": prop_fn,
    }

    files = sorted(glob.glob(os.path.join(DATA_LOW, "*.png")))
    print(f"Danh gia tren {len(files)} anh test (seed={args.seed})\n")

    summary, per_image, fr = {}, {}, {}
    for name, fn in methods.items():
        vals = {m: [] for m in METRIC_NAMES}
        ps, ss = [], []
        rows = []
        for f in files:
            im = cv2.imread(f)
            out = fn(im)
            mm = compute_metrics(out)
            for m in METRIC_NAMES:
                vals[m].append(mm[m])
            rows.append({"file": os.path.basename(f), **mm})
            if not args.no_gt:
                gt = cv2.imread(os.path.join(DATA_HIGH, gt_name(f)))
                if gt is not None and gt.shape == out.shape:
                    ps.append(psnr(out, gt))
                    ss.append(ssim(out, gt))
        summary[name] = {m: {"mean": float(np.mean(vals[m])), "std": float(np.std(vals[m], ddof=1))}
                         for m in METRIC_NAMES}
        per_image[name] = rows
        if ps:
            fr[name] = {"PSNR": float(np.mean(ps)), "SSIM": float(np.mean(ss))}
        print(f"  {name:10s} " + "  ".join(
            f"{m} {summary[name][m]['mean']:.4f}+-{summary[name][m]['std']:.4f}" for m in METRIC_NAMES)
            + (f"   PSNR {fr[name]['PSNR']:.2f} SSIM {fr[name]['SSIM']:.3f}" if name in fr else ""))

    # ---------------- diem tong hop -------------------------------------
    pv = np.array([summary["PROPOSED"][m]["mean"] for m in METRIC_NAMES])
    zA = zbar_A(pv)
    zB = zbar_B(pv)
    zC = zbar_C(pv)
    zb_all = zbar_group(pv, BASE5)
    # zbar_C cua TUNG phuong phap tren quan the 6 pp (de dien bang markdown)
    _tab = np.vstack([REF_M, pv])
    _mu, _sd = _tab.mean(axis=0), _tab.std(axis=0)
    _sd = np.where(_sd > 0, _sd, 1.0)
    zC_all = {n: float(np.mean((_tab[i] - _mu) / _sd))
              for i, n in enumerate(list(REF.keys()) + ["PROPOSED"])}

    print("\n=== Diem tong hop zbar ===")
    print(f"  AWF (moc chuan cua giao vien)          : {REF_Z['AWF']:+.4f}")
    print(f"  PROPOSED  zbar_A (bang chuan thay)     : {zA:+.4f}")
    print(f"  PROPOSED  zbar_B (4 baseline + PROPOSED): {zB:+.4f}   <- KHONG co AWF")
    print(f"  PROPOSED  zbar_C (6 pp: thay + PROPOSED): {zC:+.4f}   <- SO SANH DUOC voi AWF")
    print("  zbar cua tung pp tren bo 5 pp (khong co AWF):")
    for k, v in zb_all.items():
        print(f"      {k:10s} {v:+.4f}")

    res = {"seed": args.seed, "n_images": len(files), "params": used,
           "summary": summary, "per_image": per_image, "full_reference": fr,
           "zbar_A": zA, "zbar_B": zB, "zbar_C": zC, "zbar_B_all": zb_all,
           "ref_teacher": REF, "ref_teacher_z": REF_Z}
    os.makedirs(OUT, exist_ok=True)
    fp = os.path.join(OUT, f"metrics_{args.tag}.json")
    json.dump(res, open(fp, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
    print("Da luu:", fp)

    # ---------------- bang markdown ------------------------------------
    md = [f"# Ket qua danh gia - 100 anh test LOL-v2-real (seed={args.seed})", "",
          "## A. Chi so no-reference (4 chi so cua cuoc thi)", "",
          "> Cot zbar_A: chuan hoa tren BANG CUA THAY (co AWF) -> so sanh duoc voi +1.4479.",
          "> Cot zbar_B: chuan hoa tren [4 baseline + PROPOSED] (KHONG co AWF) -> chi de",
          "> xep hang noi bo, KHONG so truc tiep voi +1.4479.",
          "> Cot zbar_C: chuan hoa tren 6 pp (5 pp cua thay + PROPOSED) -> AWF va PROPOSED",
          "> cung mot quan the, day la phep so sanh cong bang nhat.", "",
          "| Phuong phap | MLI | CI | E | AG | zbar_A | zbar_B | zbar_C |", "|---|---|---|---|---|---|---|---|"]
    rows_md = [("PROPOSED (LAG-Fusion)", "PROPOSED", zA, zB, zC),
               ("AWF (moc chuan thay)", None, REF_Z["AWF"], "—", zC_all["AWF"]),
               ("AGCWD (thay)", None, REF_Z["AGCWD"], "—", zC_all["AGCWD"]),
               ("SDD (thay)", None, REF_Z["SDD"], "—", zC_all["SDD"]),
               ("CLAHE (thay)", None, REF_Z["CLAHE"], "—", zC_all["CLAHE"]),
               ("RRM (thay)", None, REF_Z["RRM"], "—", zC_all["RRM"])]
    for label, key, za, zb, zc in rows_md:
        if key is None:
            name = label.split(" (")[0]
            vals = REF[name]
            md.append(f"| {label} | " + " | ".join(f"{v:.4f}" for v in vals) +
                      f" | {za:+.4f} | {zb} | {zc:+.4f} |")
        else:
            s = summary[key]
            md.append(f"| **{label}** | " + " | ".join(
                f"{s[m]['mean']:.4f}±{s[m]['std']:.4f}" for m in METRIC_NAMES) +
                f" | {za:+.4f} | {zb:+.4f} | {zc:+.4f} |")
    md += ["", "## B. Cai dat cua nhom (de doi chieu)", "",
           "| Phuong phap | MLI | CI | E | AG |", "|---|---|---|---|---|"]
    for name in ["Input", "CLAHE", "AGCWD", "SDD", "RRM"]:
        s = summary[name]
        md.append(f"| {name} | " + " | ".join(
            f"{s[m]['mean']:.4f}±{s[m]['std']:.4f}" for m in METRIC_NAMES) + " |")
    if fr:
        md += ["", "## C. Do chat luong tham chieu (tham kho)", "",
               "| Phuong phap | PSNR (dB) | SSIM |", "|---|---|---|"]
        for name, v in fr.items():
            md.append(f"| {name} | {v['PSNR']:.2f} | {v['SSIM']:.3f} |")
    fp2 = os.path.join(OUT, f"table_{args.tag}.md")
    open(fp2, "w", encoding="utf-8").write("\n".join(md))
    print("Da luu:", fp2)


if __name__ == "__main__":
    main()
