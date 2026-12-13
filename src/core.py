"""
core.py - Lop co ban dung chung cho ca bo do va cac thuat toan.

Tach rieng phan "metric" (tinh tren kenh L cua CIELAB) va phan "thuat toan"
(deu dung mot ham chuyen doi mau chung) de bao dam ket qua danh gia va ket qua
toi uu hoa tham so luon nhat quan.
"""
from __future__ import annotations

import numpy as np
import cv2
from skimage import color

METRIC_NAMES = ("MLI", "CI", "E", "AG")

# --- bang chuan cua thay giao vien (slide Cuoc thi XLA, Bang 1) ---------------
REF = {
    "CLAHE": [0.1948, 0.1273, 6.4399, 0.0647],
    "AGCWD": [0.2259, 0.2085, 6.8703, 0.0793],
    "SDD":   [0.2425, 0.1192, 6.5764, 0.0240],
    "RRM":   [0.2724, 0.0922, 6.2910, 0.0207],
    "AWF":   [0.3317, 0.1963, 7.2184, 0.1052],
}
REF_Z = {"CLAHE": -0.5687, "AGCWD": 0.4826, "SDD": -0.5666, "RRM": -0.7952, "AWF": 1.4479}
REF_M = np.array(list(REF.values()))
MU_A, SD_A = REF_M.mean(axis=0), REF_M.std(axis=0)
BASE5 = np.array([v for k, v in REF.items() if k != "AWF"])


# =========================== CHUYEN DOI MAU ================================
def to_lab(bgr: np.ndarray) -> np.ndarray:
    """BGR uint8 -> LAB float64 (L in [0,100])."""
    bgr = np.ascontiguousarray(np.clip(bgr, 0, 255).astype(np.uint8))
    rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB).astype(np.float64) / 255.0
    return color.rgb2lab(rgb)


def to_bgr(lab: np.ndarray) -> np.ndarray:
    """LAB float64 -> BGR uint8."""
    rgb = color.lab2rgb(lab)
    return np.ascontiguousarray(np.clip(rgb * 255.0 + 0.5, 0, 255).astype(np.uint8)[:, :, ::-1])


def u8(x):
    return np.clip(x, 0, 255).astype(np.uint8)


def to_L255(L: np.ndarray) -> np.ndarray:
    """Kenh L (0..100) -> thang 0..255 (float, khong lam tron)."""
    return L / 100.0 * 255.0


# ================================ METRIC ====================================
def metrics_from_L(L: np.ndarray) -> tuple:
    """4 chi so tren kenh L (0..100). Khop bang chuan cua thay."""
    L255 = to_L255(L)
    gx = np.zeros_like(L255)
    gy = np.zeros_like(L255)
    gx[:, :-1] = L255[:, 1:] - L255[:, :-1]
    gy[:-1, :] = L255[1:, :] - L255[:-1, :]
    v = np.round(L255).astype(np.uint8).ravel()
    h = np.bincount(v, minlength=256).astype(np.float64)
    p = h[h > 0] / h.sum()
    return (float(L.mean() / 100.0),
            float(L.std() / 100.0),
            float(-(p * np.log2(p)).sum()),
            float(np.hypot(gx, gy).mean() / 255.0))


def compute_metrics(bgr: np.ndarray) -> dict:
    L = to_lab(bgr)[:, :, 0]
    return dict(zip(METRIC_NAMES, metrics_from_L(L)))


# =============================== Z-SCORE ====================================
def zbar_A(v) -> float:
    """Chuan hoa tren bang chuan cua THAY (5 pp: CLAHE, AGCWD, SDD, RRM, AWF).

    Luu y: threshold AWF = +1.4479 chi co nghia TRONG cung quan the nay.
    """
    return float(np.mean((np.asarray(v, float) - MU_A) / SD_A))


def zbar_B(v) -> float:
    """Chuan hoa tren bo 5: 4 baseline cua thay + phuong phap de xuat (KHONG co AWF).

    Dung de xep hang noi bo nhom (PROPOSED co vuot 4 baseline khong).
    KHONG so truc tiep voi +1.4479 cua AWF vi quan the chuan hoa khac nhau.
    """
    tab = np.vstack([BASE5, np.asarray(v, float)])
    sd = tab.std(axis=0)
    sd = np.where(sd > 0, sd, 1.0)
    return float(np.mean((tab[-1] - tab.mean(axis=0)) / sd))


def zbar_C(v) -> float:
    """Chuan hoa tren DU 6 phuong phap: 5 pp cua thay (co AWF) + phuong phap de xuat.

    Day la quan the DUY NHAT so sanh duoc truc tiep voi zbar cua AWF,
    vi AWF va PROPOSED cung nam trong mot quan the.
    """
    tab = np.vstack([REF_M, np.asarray(v, float)])
    sd = tab.std(axis=0)
    sd = np.where(sd > 0, sd, 1.0)
    return float(np.mean((tab[-1] - tab.mean(axis=0)) / sd))
