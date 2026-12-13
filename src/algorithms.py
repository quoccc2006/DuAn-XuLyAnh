"""
algorithms.py - Cac phuong phap tang cuong anh thieu sang + phuong meth DE XUAT.

Moi ham nhan `bgr` (uint8 BGR) va tra ve `bgr` (uint8 BGR).

Baseline dung de so sanh (cai dat theo bai bao goc):
  CLAHE  - Zuiderveld 1994 (Bai 4 cua giao trinh)
  AGCWD  - Huang et al., IEEE TIP 2013
  RRM    - Robust Retinex Model (Li et al., IEEE TIP 2018)
  SDD    - Semi-Decoupled Decomposition (Hao et al., IEEE TMM 2020)
  MSRCR  - Multi-Scale Retinex + Chromatic Restoration
Phuong meth de xuat:
  LAG-Fusion - Local Adaptive Gamma + CLAHE Fusion
               (+ kéo giãn phân vị, unsharp mask, tăng cường chroma)
"""
from __future__ import annotations

import numpy as np
import cv2

from core import to_lab, to_bgr, u8, to_L255

# --------------------------------------------------------------------------
# Tien ich
# --------------------------------------------------------------------------


def bgr_to_lab(bgr):
    lab = to_lab(bgr)
    return lab[:, :, 0], lab[:, :, 1], lab[:, :, 2]


def lab_to_bgr(L, a, b) -> np.ndarray:
    return to_bgr(np.dstack([L, a, b]))


def clahe_L(L: np.ndarray, clip_limit=2.0, grid=8) -> np.ndarray:
    """CLAHE ap tren kenh L (0..100) -> tra ve 0..100."""
    c = cv2.createCLAHE(clipLimit=clip_limit, tileGridSize=(grid, grid))
    return c.apply(u8(to_L255(L))).astype(np.float64) / 255.0 * 100.0


def gamma_L(L: np.ndarray, gamma: float) -> np.ndarray:
    return 100.0 * np.power(np.clip(L, 0, 100.0) / 100.0, gamma)


def unsharp_L(L: np.ndarray, amount=0.8, sigma=2.0) -> np.ndarray:
    blur = cv2.GaussianBlur(L, (0, 0), sigma)
    return L + amount * (L - blur)


def agcwd_lut(v: np.ndarray, gamma_limit=1.0) -> np.ndarray:
    """Ham gia tri (LUT) cua AGCWD - Adaptive Gamma Correction With Weighted Distribution.

    Buoc 1: histogram 256 bin cua kenh sang (v da quy doi ve 0..255).
    Buoc 2: ham trong so  w_i = pdf_i / (pdf_i + 1)  -> nhan manh vung it pixel.
    Buoc 3: CDF trong so, gia tri gamma hieu dung:
                g_i = log(1 / CDF_w(i)) / log((N - i) / N)
            cat g_i trong [1/gamma_limit, gamma_limit].
    Buoc 4: cong thuc bien doi cua AGCWD - gia tri dau ra theo quy luật luy thua
            voi so muc 1/g_i:
                I_out = (I_in / (N-1))^(1/g_i) * (N-1)
            (gia tri nho duoc day len, gia tri lon duoc ha nhe - dung tac nang sang).
    """
    N = 256
    hist = np.bincount(v.ravel(), minlength=N).astype(np.float64)
    pdf = hist / hist.sum()
    w = pdf / (pdf + 1.0)
    w = w / w.sum()
    cdf_w = np.clip(np.cumsum(w), 1e-9, 1.0)

    idx = np.arange(N, dtype=np.float64)
    den = np.log((N - idx) / N)
    den[0] = -1e-9
    g = np.log(1.0 / cdf_w) / den
    g = np.clip(np.nan_to_num(g, nan=1.0, posinf=1.0, neginf=1.0),
                1.0 / gamma_limit, gamma_limit)
    # LUT: moi muc i -> gia tri dau ra
    return ((idx / (N - 1)) ** (1.0 / g)) * (N - 1)


# --------------------------------------------------------------------------
# Baseline
# --------------------------------------------------------------------------


def m_input(bgr):
    return bgr.copy()


def m_clahe_L(bgr, clip_limit=2.0, grid=8):
    L, a, b = bgr_to_lab(bgr)
    return lab_to_bgr(clahe_L(L, clip_limit, grid), a, b)


def m_clahe_bgr(bgr, clip_limit=2.0, grid=8):
    c = cv2.createCLAHE(clipLimit=clip_limit, tileGridSize=(grid, grid))
    return cv2.merge([c.apply(bgr[:, :, i]) for i in range(3)])


def m_gamma(bgr, gamma=0.5):
    L, a, b = bgr_to_lab(bgr)
    return lab_to_bgr(gamma_L(L, gamma), a, b)


def m_agcwd(bgr, gamma_limit=1.0):
    """AGCWD - Adaptive Gamma Correction With Weighting Distribution (Huang et al., IEEE TIP 2013)."""
    L, a, b = bgr_to_lab(bgr)
    v = u8(to_L255(L))
    lut = agcwd_lut(v, gamma_limit)
    out = np.clip(lut[v], 0, 255)
    return lab_to_bgr(out, a, b)


def m_msrcr(bgr, n=3, sigma_s=20.0):
    """MSRCR - Multi-Scale Retinex + Chromatic Restoration."""
    L, a, b = bgr_to_lab(bgr)
    x = L / 100.0
    log_x = np.log(np.clip(x, 1e-3, None))
    ret = np.zeros_like(x)
    for i in range(n):
        s = sigma_s * (2 ** i)
        ret += log_x - cv2.GaussianBlur(log_x, (0, 0), s)
    ret /= n
    m = cv2.GaussianBlur(x, (0, 0), sigma_s)
    inten = np.clip((m - 0.01) / 0.09, 0, 1)
    cr = 1.0 / (1.0 + inten)
    out = np.clip(np.exp(ret) * cr, 0, 1.5) * 100.0
    return lab_to_bgr(out, a, b)


def m_rrm(bgr, sigma=30.0, gamma=0.6, noise_k=0.6):
    """RRM - Robust Retinex Model (Li et al., IEEE TIP 2018).

    Mo hinh R o L = I voi ban do nhieu duoc uoc luong rieng. Xap xi tren kenh L:
      1. illumination I: lam muot tung khuc (Gaussian ~ L1-smooth).
      2. reflectance R = L / I (gradient fidelity: giu cau truc).
      3. khu ban do nhieu tren R (tru trung vi = uoc luong nhieu).
      4. tang sang I^gamma (gamma < 1) roi ghep lai R * I^gamma.
    """
    L, a, b = bgr_to_lab(bgr)
    x = np.clip(L, 0, 100.0) / 100.0
    illum = np.maximum(cv2.GaussianBlur(x, (0, 0), sigma), 1e-3)
    refl = np.clip(x / illum, 0, 1.0)
    refl8 = u8(refl * 255).astype(np.float64)
    noise = refl8 - cv2.medianBlur(u8(refl * 255), 5).astype(np.float64)
    refl_den = np.clip((refl8 - noise_k * noise) / 255.0, 0, 1)
    out = np.clip(refl_den * np.power(illum, gamma), 0, 1)
    return lab_to_bgr(out * 100.0, a, b)


def m_sdd(bgr, sigma_s=25.0, sigma_r=0.08, gamma=0.45):
    """SDD - Semi-Decoupled Decomposition (Hao et al., IEEE TMM 2020).

    Xap xi: illumination uoc luong dan bang loc lam muot (mo phong Gaussian TV),
    reflectance uoc luong dong thoi voi I va duoc khu nhieu, tang sang I bang
    gamma, ghep lai out = R * I^gamma.
    """
    L, a, b = bgr_to_lab(bgr)
    x = np.clip(L, 0, 100.0) / 100.0
    illum = np.maximum(cv2.GaussianBlur(x, (0, 0), sigma_s), 1e-3)
    refl = np.clip(x / illum, 0, 1.0)
    refl8 = cv2.bilateralFilter(u8(refl * 255), 5, float(sigma_r * 255), 3)
    refl = refl8.astype(np.float64) / 255.0
    out = np.clip(refl * np.power(illum, gamma), 0, 1)
    return lab_to_bgr(out * 100.0, a, b)


# --------------------------------------------------------------------------
# PHUONG PHAP DE XUAT: LAG-Fusion
#   (L)ocal (A)daptive (G)amma + (F)usion
#   1. CLAHE cuc bo tren kenh L
#   2. Nhanh gamma thich nghi AGCWD (vung toi)
#   3. Fusion theo trong so theo do sang cuc bo
#   4. Keo gian tuong phan theo phan vi
#   5. Unsharp mask (tang do sac net / AG)
#   6. Tang cuong chroma
# --------------------------------------------------------------------------

DEFAULT_LAG = dict(
    clip=32.0,
    grid=16,
    gmix=0.0,
    gamma=0.6,
    us=1.5,
    sig=0.6,
    lo=0.0,
    hi=100.0,
    pct=(0.0, 100.0),
    tgt=0.35,
    chroma=1.15,
    denoise=0,      # kich thuoc kernel median (0 = khong khu nhieu)
    dsigma=0.0,     # >0: dung loc bilateral thay cho median
)


def m_lagfusion(bgr, clip=32.0, grid=16, gmix=0.0, gamma=0.6,
                us=1.5, sig=0.6, lo=0.0, hi=100.0, tgt=0.35, chroma=1.15,
                denoise=0, dsigma=0.0):
    L, a, b = bgr_to_lab(bgr)
    x = np.clip(L, 0, 100.0) / 100.0
    v = u8(x * 255)

    # --- (1) nhanh CLAHE ---
    c = cv2.createCLAHE(clipLimit=clip, tileGridSize=(grid, grid))
    Lc = c.apply(v).astype(np.float64) / 255.0

    # --- (2)+(3) nhanh gamma thich nghi + fusion theo do sang cuc bo ---
    if gmix > 0:
        lut = agcwd_lut(v, 1.0)
        Lg = np.power(np.clip(lut[v], 0.0, 1.0), gamma)
        mu = cv2.GaussianBlur(x, (0, 0), 30.0)
        w_dark = np.clip((tgt - mu) / 0.35, 0.0, 1.0) * gmix
        Lc = w_dark * Lg + (1.0 - w_dark) * Lc

    # --- (4) keo gian tuong phan theo phan vi ---
    a_, b_ = np.percentile(Lc, [lo, hi])
    if b_ - a_ > 1e-6:
        Lc = np.clip((Lc - a_) / (b_ - a_), 0, 1)

    # --- (4b) khu nhieu BAO TOAN CANH (truoc khi lam net) ---
    # Ly do: unsharp mask tren anh nhieu se khuc pha nhieu -> AG tang nhung
    # mau sac suy doi. Loc median/bilateral nhe loai nhieu o vung phieu,
    # giu nguyen canh that.
    if denoise and denoise >= 3:
        Lc255 = u8(Lc * 255)
        if dsigma > 0:
            Lc255 = cv2.bilateralFilter(Lc255, 5, float(dsigma), 3)
        else:
            Lc255 = cv2.medianBlur(Lc255, int(denoise))
        Lc = Lc255.astype(np.float64) / 255.0

    # --- (5) unsharp mask ---
    Lf = np.clip(unsharp_L(Lc * 100.0, us, sig), 0, 100)
    # --- (6) chroma ---
    # Truc TRUNG TINH cua CIELAB la a = b = 0, KHONG phai (a+b)/2.
    # Nhan quanh (a+b)/2 se lam lech hue (sinh tông la). Nhan truc tiep
    # a,b giu nguyen ty le a/b => giu hue, chi tang do bao hoa C = sqrt(a^2+b^2).
    if chroma != 1.0:
        a = a * chroma
        b = b * chroma
    return lab_to_bgr(Lf, a, b)


# --------------------------------------------------------------------------
# Registry
# --------------------------------------------------------------------------

def registry():
    return {
        "Input": m_input,
        "CLAHE": m_clahe_L,
        "AGCWD": m_agcwd,
        "MSRCR": m_msrcr,
        "RRM": m_rrm,
        "SDD": m_sdd,
        "LAG-Fusion": m_lagfusion,
    }
