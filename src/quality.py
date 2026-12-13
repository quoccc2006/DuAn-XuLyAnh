"""
quality.py - Bo do chat luong THAM CHIEU (full-reference) bo sung: PSNR, SSIM.

Khong phai tieu chi chinh cua cuoc thi (thi dung no-reference) nhung:
  - dung de kiem chung giua bang chuan cua giao vien va bang cua nhom
  - la "van an" khi bi phan bien rang thuat toan chi toi uu cho 4 chi so no-reference
    ma khong quan tam denh hinh thuc that cua anh.
"""
from __future__ import annotations

import numpy as np
import cv2


def psnr(bgr1: np.ndarray, bgr2: np.ndarray) -> float:
    a = bgr1.astype(np.float64)
    b = bgr2.astype(np.float64)
    mse = float(np.mean((a - b) ** 2))
    if mse <= 1e-12:
        return 100.0
    return float(10.0 * np.log10(255.0 ** 2 / mse))


def _ssim_single(x: np.ndarray, y: np.ndarray, C1=6.5025, C2=58.5225) -> float:
    """SSIM theo cach tinh cua Wang et al. 2004 (gaussian window 11x11, sigma=1.5)."""
    x = x.astype(np.float64)
    y = y.astype(np.float64)
    C1, C2 = C1, C2
    kernel = cv2.getGaussianKernel(11, 1.5)
    window = np.outer(kernel, kernel.transpose())

    mu_x = cv2.filter2D(x, -1, window)[5:-5, 5:-5]
    mu_y = cv2.filter2D(y, -1, window)[5:-5, 5:-5]
    mu_x_sq, mu_y_sq, mu_xy = mu_x ** 2, mu_y ** 2, mu_x * mu_y

    sigma_x = cv2.filter2D(x ** 2, -1, window)[5:-5, 5:-5] - mu_x_sq
    sigma_y = cv2.filter2D(y ** 2, -1, window)[5:-5, 5:-5] - mu_y_sq
    sigma_xy = cv2.filter2D(x * y, -1, window)[5:-5, 5:-5] - mu_xy

    SSIM_n = (2 * mu_xy + C1) * (2 * sigma_xy + C2)
    SSIM_d = (mu_x_sq + mu_y_sq + C1) * (sigma_x + sigma_y + C2)
    return float(np.mean(SSIM_n / SSIM_d))


def ssim(bgr1: np.ndarray, bgr2: np.ndarray) -> float:
    """SSIM trung binh tren 3 kenhh (mau RGB -> dung Y de phong anh bi thay doi)."""
    y1 = cv2.cvtColor(bgr1, cv2.COLOR_BGR2GRAY).astype(np.float64)
    y2 = cv2.cvtColor(bgr2, cv2.COLOR_BGR2GRAY).astype(np.float64)
    return _ssim_single(y1, y2)


def lpips_like(bgr1: np.ndarray, bgr2: np.ndarray) -> float:
    """So tuong quan Pearson giua gradient hai anh (chi danh) - phat hien anh 'sai'."""
    def g(im):
        g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float64)
        gx = cv2.Sobel(g, cv2.CV_64F, 1, 0, ksize=3)
        gy = cv2.Sobel(g, cv2.CV_64F, 0, 1, ksize=3)
        return np.hypot(gx, gy)
    a, b = g(bgr1).ravel(), g(bgr2).ravel()
    if a.std() < 1e-9 or b.std() < 1e-9:
        return 0.0
    return float(np.corrcoef(a, b)[0, 1])
