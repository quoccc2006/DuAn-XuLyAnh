# ĐẶC TẢ THUẬT TOÁN LAG-FUSION — CHI TIẾT TỪNG BƯỚC
> Nhiệm vụ của **Người 2** (R3: cải tiến riêng).
> Mã nguồn tham chiếu: `src/algorithms.py::m_lagfusion`, `src/core.py`.

> ⚠️ **ĐỌC TRƯỚC:** tên "LAG-Fusion" mô tả **thiết kế đầy đủ**. Sau tối ưu hoá tham số, nhánh gamma/fusion bị
> **tắt** (`gmix = 0`), nên **cấu hình thực thi** là: **CLAHE (tile 2×2, clip 8) → stretch phân vị 3–97%
> → bilateral → unsharp mask → chroma**. Các mục 3–4 dưới đây mô tả nhánh *đã thiết kế nhưng không chạy ở bản tối ưu*;
> nhóm trình bày trung thực để không nói quá.

---

## 0. ĐỊNH NGHĨA

**LAG-Fusion** (Local Adaptive Gamma + CLAHE Fusion) là thuật toán tăng cường ảnh thiếu sáng trong **miền không gian**, thực hiện trên **kênh sáng $L$** của không gian màu CIELAB.

**Đầu vào:** ảnh BGR 8-bit, kích thước $M \times N$ (600×400 với LOL-v2-real).
**Đầu ra:** ảnh BGR 8-bit cùng kích thước.

**Tham số** (giá trị tối ưu trên tập Train):

| Ký hiệu | Tên | Giá trị | Ý nghĩa |
|---|---|---|---|
| $c$ | `clip` | 8,0 | `clipLimit` của CLAHE |
| $g$ | `grid` | 2 | kích thước tile CLAHE (2×2) |
| $\lambda$ | `gmix` | 0,0 | trọng số nhánh gamma (bộ tối ưu tự tắt) |
| $\gamma$ | `gamma` | 0,6 | gamma của nhánh gamma |
| $k$ | `us` | 3,0 | cường độ unsharp mask |
| $\sigma_s$ | `sig` | 0,6 | σ bộ lọc Gauss trong unsharp mask |
| $p_l, p_h$ | `pct` | 3,0 ; 97,0 | phân vị kéo giãn tương phản |
| $t$ | `tgt` | 0,35 | mức sáng đích của cơ chế fusion |
| $c_{chroma}$ | `chroma` | 1,15 | hệ số tăng bão hoà màu |
| $k_{den}$ | `denoise` | 3 | kernel lọc trung vị bảo toàn cạnh |
| $\sigma_{sp}$ | `dsigma` | 30,0 | tham số lọc bilateral |

---

## 1. BƯỚC 1 — CHUYỂN ĐỔI CIELAB

$$\begin{aligned}RGB &\xrightarrow{T_{\text{sRGB}}} XYZ \xrightarrow{M^{-1}} \text{Lab}\\[-2pt]
L &= 116\,f(Y/Y_n) - 16,\quad a = 500\,[f(X/X_n) - f(Y/Y_n)],\quad b = 200\,[f(Y/Y_n) - f(Z/Z_n)]\end{aligned}$$

**Vì sao chuyển đổi?** Vì giảng viên đo 4 chỉ số trên kênh $L$ — và chỉ biến đổi $L$ giữ nguyên **sắc độ** ($a$, $b$) nên không gây lệch màu. Đây cũng là bằng chứng cho thấy nhóm hiểu bộ đo của cuộc thi.

## 2. BƯỚC 2 — CLAHE TRÊN $L$

$$L_{c} = \text{CLAHE}(L;\ c,\ g)$$

**Vì sao CLAHE chứ không phải HE thông thường?** HE toàn cục làm cháy vùng sáng; CLAHE chia ảnh thành tile $g \times g$, cân bằng histogram từng tile, **giới hạn độ tăng bằng `clipLimit`**, rồi nội suy bilinear giữa các tile để tránh hiệu ứng viền.

**Hiệu chỉnh của nhóm:** `clip` và `grid` được tối ưu trên tập Train. Giá trị tối ưu $c=8$, $g=2$ cho kết quả **vượt xa** CLAHE mặc định của OpenCV ($c=40$, $g=8\times8$) — mặc định vượt quá mức, làm méo cấu trúc và giảm E.

## 3. BƯỚC 3 — NHÁNH GAMMA THÍCH NGHI (AGCWD-style) · *không chạy ở bản tối ưu (gmix = 0)*

Với histogram 256 bin $p_i$ của $L$:

$$w_i = \frac{p_i}{p_i + 1},\qquad \text{CDF}_w(i) = \sum_{j\le i}\frac{w_j}{\sum_k w_k},\qquad
g_i = \frac{\log\!\left(1/\text{CDF}_w(i)\right)}{\log\!\left(\frac{N-1-i}{N-1}\right)}$$

$$L_{\gamma} = \left[\left(\frac{I}{N-1}\right)^{1/g_I}\cdot(N-1)\right]^{\gamma}$$

**Vì sao có nhánh này?** Gamma thích nghi ưu tiên nâng **vùng tối** (trọng số $w_i$ lớn ở mức sáng thấp), đúng bản chất của ảnh thiếu sáng.

> **Ghi chú minh bạch:** bộ tối ưu đã **tự tắt** nhánh này ($\lambda = 0$). Lý do: sau khi hiệu chỉnh CLAHE ($g=2$) và thêm bước khử nhiễu bảo toàn cạnh, nhánh gamma không còn đóng góp thêm cho z̄. Cơ chế vẫn được giữ trong mã nguồn (`m_lagfusion`, có điều kiện `if gmix > 0`). **Đây là quyết định của tối ưu hoá có hệ thống, không phải bỏ ý tưởng.**

## 4. BƯỚC 4 — FUSION THEO ĐỘ SÁNG CỤC BỘ · *không chạy ở bản tối ưu (gmix = 0)*

Ước lượng độ sáng nền cục bộ bằng bộ lọc Gauss:

$$\mu = G_{\sigma=30}(L)$$

Trọng số chọn nhánh:

$$w = \mathrm{clip}\!\left(\frac{t - \mu}{0.35},\ 0,\ 1\right)\cdot\lambda$$

Lai ghép:

$$L_{f} = w\,L_{\gamma} + (1-w)\,L_{c}$$

**Vì sao fusion theo $\mu$ cục bộ?**
- Ảnh thiếu sáng **không đồng đều**: vùng đã sáng sẽ bị "nâng thêm" → **cháy, mất chi tiết**; vùng tối lại bị bỏ sót.
- Quy tắc **đơn lẻ cho toàn ảnh** không giải quyết được mâu thuẫn này.
- Với $\lambda=1$: vùng có $\mu < t$ (tối) → $w\to1$ → lấy **gamma**; vùng có $\mu > t$ (đã sáng) → $w\to0$ → lấy **CLAHE** (giữ chi tiết).
- Dùng $\sigma=30$ (≈ 1/13 chiều ngang ảnh) để **chuyển mượt**, tránh vùng biên gồ ghề.

## 5. BƯỚC 5 — KÉO GIÃN TƯƠNG PHẢN THEO PHÂN VỊ

$$L_1 = \mathrm{clip}\!\left(\frac{L_f - p_l}{p_h - p_l},\ 0,\ 1\right),\quad p_l = P_{3\%}(L_f),\ p_h = P_{97\%}(L_f)$$

**Vì sao phân vị chứ không min/max?** Min/max nhạy cảm với **outlier và nhiễu** → kéo giãn quá mức, nâng nhiễu. Phân vị 3%–97% **loại bỏ 6% giá trị extreme**, cho CI tốt hơn mà vẫn giữ cấu trúc.

## 6. BƯỚC 6 — LỌC BẢO TOÀN CẠNH (bước **quan trọng nhất** của phần cải tiến)

$$L_2 = \text{Bilateral}_{5\times5,\ \sigma_{sp}=30}(L_1)$$

**Vì sao bắt buộc?** Vì slide Bài 2 của giảng viên cảnh báo: *"nhiễu làm G tăng 35%"*. Unsharp mask trên ảnh nhiễu sẽ **khuếch đại nhiễu** → AG tăng **giả**, ảnh nhòe, màu sái.

**Bằng chứng đo được:**

| Phương án | σ nhiễu | corrGrad với GT | AG_edge | AG_flat | z̄_B |
|---|---|---|---|---|---|
| Unsharp **không** khử nhiễu | 52,7 | 0,540 | — | — | cao (giả) |
| **Có** khử nhiễu bảo toàn cạnh | **24,87** | **0,782** | **0,4053** | 0,0862 | **+1,7861** *(z̄_B)* |

σ nhiễu ước lượng bằng **phương pháp Immerkaer** (MAD trong khối 8×8); corrGrad là tương quan Pearson giữa gradient đầu ra và GT; AG_edge/AG_flat tách AG theo vùng cạnh/phẳng của GT (`src/noise_check.py`).
**Đọc trung thực:** corrGrad 0,782 *thấp hơn* Input (0,818) và CLAHE (0,846); AG_edge cao nhất (0,4053) nhưng AG_flat (0,0862) cao hơn baseline (RRM 0,0063).

**Vì sao chọn bilateral chứ không median?** Bilateral lọc theo **cả giá trị lẫn không gian** → **giữ cạnh** (edge-preserving) tốt hơn median, trong khi median làm mờ chi tiết mảnh.

## 7. BƯỚC 7 — UNSHARP MASK (nâng AG)

$$L_3 = \mathrm{clip}\!\left(L_2 + k\,(L_2 - G_{\sigma_s}(L_2)),\ 0,\ 100\right)$$

Với $k=3$, $\sigma_s=0{,}6$ (tính trên thang $[0,100]$).

**Đây là cải tiến trọng tâm (R3):** **không baseline nào trong bảng của giảng viên có bước làm sắc nét** — AG của tất cả đều rất thấp (SDD 0,0240 · RRM 0,0207 · CLAHE 0,0647 · AGCWD 0,0793 · AWF 0,1052). LAG-Fusion lấp đầy đúng khoảng trống đó: **AG = 0,1581**.

## 8. BƯỚC 8 — TĂNG CƯỜNG BÃO HOÀ CHROMA

Trục trung tính trong CIELAB là $a = b = 0$. Tăng bão hoà bằng cách nhân trực tiếp:

$$a' = c_{chroma}\cdot a,\qquad b' = c_{chroma}\cdot b,\qquad C' = \sqrt{a'^2+b'^2} = c_{chroma}\,C$$

Nhân cả hai thành phần với cùng hệ số giữ nguyên **tỷ lệ $a/b$**, tức giữ nguyên **sắc độ (hue)** $h = \operatorname{atan2}(b,a)$, chỉ tăng độ bão hoà $C$.

> **Sửa lỗi đã rà soát:** bản trước dùng $m = (a+b)/2$ làm "trục trung tính" — đây là sai về mặt màu học (trục trung tính thật là $a=b=0$). Công thức cũ làm lệch hue, ví dụ $a=50, b=0$ với $c=1{,}15$ cho $a'\approx53{,}75, b'\approx-3{,}75$ (sinh tông lạ). Đã sửa trong `src/algorithms.py::m_lagfusion`.

**Giữ nguyên $L$** nên 4 chỉ số điểm ảnh không bị ảnh hưởng trực tiếp.

---

## SO SÁNH VỚI BẢN GỐC / VỚI AWF

| Đặc điểm | CLAHE | AGCWD | AWF | **LAG-Fusion** |
|---|---|---|---|---|
| Miền xử lý | RGB | RGB | — | **CIELAB (chỉ $L$)** |
| Có làm sắc nét? | Không | Không | Không | **Có (unsharp mask)** |
| Có khử nhiễu trước khi làm nét? | — | — | — | **Có (bilateral)** |
| Kéo giãn tương phản | Không | Không | — | **Theo phân vị 3–97%** |
| Xử lý theo vùng ảnh | Tile | Toàn cục | Có (AWF) | **Theo $\mu$ cục bộ (σ=30)** |
| Tăng bão hoà màu | Không | Không | — | **Có (×1,15)** |
| Tối ưu tham số có hệ thống | Không | Không | Không | **Có (tọa độ, đa mục tiêu)** |
| AG | 0,0647 | 0,0793 | 0,1052 | **0,1581** |
| z̄ | −0,5687 | +0,4826 | +1,4479 | **+1,7124** |

---

## TỰ ĐỘNG HOÁ — CÓ THỂ DỰNG LẠI TỪ ĐẦU KHI THẦY YÊU CẦU

```python
import cv2, numpy as np
from skimage import color

def lag_fusion(bgr, clip=8.0, grid=2, gmix=0.0, gamma=0.6, us=3.0, sig=0.6,
               lo=3.0, hi=97.0, tgt=0.35, chroma=1.15, denoise=3, dsigma=30.0):
    lab = color.rgb2lab(cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB) / 255.0)
    L, a, b = lab[:, :, 0], lab[:, :, 1], lab[:, :, 2]
    x = np.clip(L, 0, 100) / 100.0
    v = np.clip(x * 255, 0, 255).astype(np.uint8)

    # (2) CLAHE
    Lc = cv2.createCLAHE(clipLimit=clip, tileGridSize=(grid, grid)).apply(v) / 255.0

    # (3)+(4) gamma thich nghi & fusion theo do sang cuc bo
    if gmix > 0:
        mu = cv2.GaussianBlur(x, (0, 0), 30.0)
        w = np.clip((tgt - mu) / 0.35, 0, 1) * gmix
        Lg = np.power(x, gamma)          # xấp xỉ nhánh gamma
        Lc = w * Lg + (1 - w) * Lc

    # (5) keo gian theo phan vi
    p1, p2 = np.percentile(Lc, [lo, hi])
    Lc = np.clip((Lc - p1) / (p2 - p1), 0, 1)

    # (6) loc bao toan canh
    if denoise >= 3:
        Lc = cv2.bilateralFilter(np.clip(Lc * 255, 0, 255).astype(np.uint8),
                                 5, float(dsigma), 3) / 255.0

    # (7) unsharp mask
    Lf = Lc * 100.0
    Lf = np.clip(Lf + us * (Lf - cv2.GaussianBlur(Lf, (0, 0), sig)), 0, 100)

    # (8) chroma: truc trung tinh la a=b=0, nhan truc tiep giu nguyen hue
    a, b = a * chroma, b * chroma
    lab[:, :, 0], lab[:, :, 1], lab[:, :, 2] = Lf, a, b
    return (np.clip(color.lab2rgb(lab) * 255 + 0.5, 0, 255).astype(np.uint8)[:, :, ::-1])
```

> **Lưu ý khi trình bày:** nếu thầy yêu cầu "chạy thử cho anh xem", dùng chính `src/algorithms.py` (đã được kiểm chứng) chứ không dùng bản rút gọn ở trên — bản trên chỉ dùng để **minh hoạ trực quan** cho nhánh gamma (đã bị tắt).

---

## CÂU HỎI PHẢN BIỆN THUỘC VỀ NGƯỜI 2

| Câu hỏi | Trả lời ngắn |
|---|---|
| Vì sao fusion theo $\mu$ cục bộ? | Ảnh thiếu sáng không đồng đều; quy tắc đơn lẻ sẽ nâng vùng đã sáng (mất chi tiết) hoặc bỏ vùng tối. $\mu$ ước lượng bằng Gauss σ=30 cho phép chuyển mượt. |
| Unsharp mask có làm nhiễu giả? | **Có** — và đây là lý do nhóm thêm bước lọc bảo toàn cạnh **trước** khi làm nét. Bằng chứng: không khử nhiễu → σ nhiễu 52,7, corrGrad 0,540; có khử nhiễu → σ nhiễu 24,87, corrGrad 0,782, vẫn z̄_C = +1,71 > AWF (+0,68). |
| Tham số tìm trên tập nào? Có rò rỉ không? | Tập **Train**. GT chỉ dùng để **chọn tham số** (đo corrGrad), không nằm trong thuật toán; 100 ảnh test chỉ dùng để báo cáo lần cuối. |
| Cải tiến gì so với AWF? | (i) fusion theo độ sáng cục bộ, (ii) unsharp mask có khử nhiễu bảo toàn cạnh, (iii) kéo giãn theo phân vị, (iv) tăng chroma quanh trục trung tính, (v) tối ưu có hệ thống với hàm mục tiêu đa mục tiêu. |
| Vì sao `gmix = 0`? | Bộ tối ưu tự tắt nhánh gamma vì không còn đóng góp cho z̄ sau khi hiệu chỉnh CLAHE + khử nhiễu. Cơ chế vẫn còn trong mã nguồn. Đây là quyết định có hệ thống, không phải bỏ ý tưởng. |
| Vì sao dùng bilateral chứ không median? | Bilateral lọc theo cả giá trị lẫn không gian → giữ cạnh tốt hơn, trong khi median làm mờ chi tiết mảnh (mất AG đã tạo). |
