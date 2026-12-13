"""
metrics.py - 4 chi so danh gia chat luong anh (khong can anh tham chieu).

Dinh nghia da Kiem chung khop voi bang "Input" cua thay giao vien tren slide
Cuoc thi XLA (100 anh test LOL-v2-real):
    Input: MLI 0,0500+-0,0314 | CI 0,0443+-0,0286 | E 4,5533+-0,7764 | AG 0,0129+-0,0067

Cach tinh (tren kenh L cua khong gian CIELAB, L in [0,100]):
  MLI = mean(L) / 100                       (Mean Luminance Intensity)
  CI  = std(L)  / 100                       (Contrast Index)
  E   = -sum p log2 p, histogram 256 bin tren L quy doi ve 0..255 (lam tron)
  AG  = mean( sqrt(Gx^2 + Gy^2) ) / 255     (Average Gradient), Gx,Gy = sai phan truoc,
        tinh tren L quy doi sang thang [0,255] (float), roi moi chia 255.

Ghi chu: hang so chuan hoa cua CI va AG rat quan trong - sai mot lan thi bang so
sanh voi bang chuan cua thay se lech.
"""
import numpy as np
import cv2
from skimage import color

__all__ = ["to_lab_L", "mli", "ci", "entropy", "avg_gradient", "compute_metrics", "METRIC_NAMES"]

METRIC_NAMES = ("MLI", "CI", "E", "AG")


def to_lab_L(bgr: np.ndarray) -> np.ndarray:
    """BGR uint8 -> kenh L cua CIELAB (float64, khoang 0..100)."""
    rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB).astype(np.float64) / 255.0
    return color.rgb2lab(rgb)[:, :, 0]


def mli(L: np.ndarray) -> float:
    return float(L.mean() / 100.0)


def ci(L: np.ndarray) -> float:
    return float(L.std() / 100.0)


def entropy(L: np.ndarray) -> float:
    v = np.round(L / 100.0 * 255.0).astype(np.uint8).ravel()
    h = np.bincount(v, minlength=256).astype(np.float64)
    p = h[h > 0] / h.sum()
    return float(-(p * np.log2(p)).sum())


def avg_gradient(L: np.ndarray) -> float:
    """Do lon gradient trung binh (sai phan truoc theo phuong x va y).

    Gradient duoc tinh tren L quy doi sang thang [0,255], ket qua chia 255.
    """
    L255 = L / 100.0 * 255.0
    gx = np.zeros_like(L255)
    gy = np.zeros_like(L255)
    gx[:, :-1] = L255[:, 1:] - L255[:, :-1]
    gy[:-1, :] = L255[1:, :] - L255[:-1, :]
    return float(np.hypot(gx, gy).mean() / 255.0)


def compute_metrics(bgr: np.ndarray) -> dict:
    L = to_lab_L(bgr)
    return {"MLI": mli(L), "CI": ci(L), "E": entropy(L), "AG": avg_gradient(L)}
