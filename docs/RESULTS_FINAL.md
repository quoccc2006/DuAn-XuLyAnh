# KẾT QUẢ THỰC NGHIỆM — BÁO CÁO CUỐI
## Cuộc thi Xử lý ảnh — Tăng cường chất lượng ảnh thiếu sáng (LOL-v2-real)

**Dữ liệu:** 100 ảnh test LOL-v2-real (600×400) · **Seed:** 42 · **Mã nguồn:** `src/`

---

## 1. ✅ KIỂM CHỨNG BỘ ĐO 4 CHỈ SỐ — KHỚP BẢNG GIẢNG VIÊN

Dòng "Input" trong Bảng 1 của giảng viên là điểm neo để nhóm dò ngược cách tính:

| | MLI | CI | E | AG |
|---|---|---|---|---|
| **Giảng viên** | 0,0500±0,0314 | 0,0443±0,0286 | 4,5533±0,7764 | 0,0129±0,0067 |
| **Nhóm (100 ảnh)** | 0,0500±0,0312 | 0,0443±0,0284 | 4,5533±0,7725 | 0,0129±0,0067 |

### Công thức đã xác định (đo trên kênh **L của CIELAB**, L ∈ [0,100])

$$\text{MLI} = \frac{\mu_L}{100} \qquad \text{CI} = \frac{\sigma_L}{100} \qquad
E = -\sum_{k=0}^{255} p_k \log_2 p_k \qquad
\text{AG} = \frac{1}{255\cdot MN}\sum \sqrt{G_x^2 + G_y^2}$$

- **E**: histogram 256 bin của $\mathrm{round}(L/100 \times 255)$.
- **AG**: gradient sai phân tiếp trên $L$ **đã quy đổi sang thang [0,255]**, rồi chia 255.
- **CI** dùng hằng số **/100** (cùng thang với MLI) — xem `src/core.py::metrics_from_L`.

> ⚠️ **Bài học (thầy có thể hỏi):** CI dùng **/100**, còn AG dùng **/255** vì gradient đo trên thang 8-bit. Sai một hằng số là toàn bộ bảng lệch.

---

## 2. ✅ KIỂM CHỨNG CÔNG THỨC z̄ — TÁI LẬP BẢNG GIẢNG VIÊN

Tính lại từ Bảng 1 của giảng viên (5 thuật toán: CLAHE, AGCWD, SDD, RRM, AWF — **không tính Input**), μ và σ bằng $ddof=0$:

| Thuật toán | z̄ của nhóm | z̄ của giảng viên | Sai số |
|---|---|---|---|
| AWF | +1,4477 | **+1,4479** | 0,0002 |
| AGCWD | +0,4828 | **+0,4826** | 0,0002 |
| SDD | −0,5665 | **−0,5666** | 0,0001 |
| CLAHE | −0,5685 | **−0,5687** | 0,0002 |
| RRM | −0,7954 | **−0,7952** | 0,0002 |

→ Cách tính của giảng viên: μ, σ trên **tập các thuật toán so sánh**, loại trừ ảnh gốc.

### ⚠️ Z̄ CHỈ SO SÁNH ĐƯỢC TRONG CÙNG MỘT QUẦN THỂ

Ngưỡng AWF **+1,4479** chỉ có nghĩa khi μ/σ tính trên **đúng 5 phương pháp của thầy (có AWF)**. Vì vậy nhóm báo cáo **ba** con số và ghi rõ quần thể:

| Quần thể chuẩn hoá | PROPOSED | AWF | Dùng để |
|---|---|---|---|
| **A** — bảng cố định của thầy (5 pp) | +2,9372 | +1,4479 | so với ngưỡng 1,45 |
| **B** — 4 baseline thầy + PROPOSED (không có AWF) | +1,7858 | *(không có)* | xếp hạng nội bộ — **KHÔNG** so với 1,45 |
| **C** — đủ 6 pp (5 pp thầy + PROPOSED) | **+1,7115** | +0,6845 | **so sánh công bằng nhất với AWF** |

Ở **cả ba** cách tính, PROPOSED đều vượt AWF và cả 4 baseline ⇒ kết luận Hạng A **không phụ thuộc** cách chọn quần thể. Nhóm nêu cả ba để thầy kiểm tra.

---

## 3. THAM SỐ THUẬT TOÁN ĐỀ XUẤT (LAG-Fusion)

Tối ưu bằng **coordinate descent** trên **30 ảnh của tập Train**, `src/tune2.py`,
hàm mục tiêu đa mục tiêu: $F = \bar z_B - \lambda\max(0,\, 0{,}80 - \text{corrGrad})$, $\lambda = 3$.
GT của **tập Train** chỉ dùng để *chọn tham số* (đo corrGrad).

| Tham số | Giá trị | Ý nghĩa |
|---|---|---|
| `clip` | 8,0 | `clipLimit` của CLAHE |
| `grid` | 2 | kích thước tile của CLAHE (tile nhỏ → tương phản cục bộ tốt hơn) |
| `gmix` | 0,0 | trọng số nhánh gamma thích nghi (**bộ tối ưu tự tắt**) |
| `gamma` | 0,6 | gamma của nhánh gamma (không kích hoạt) |
| `us` | 3,0 | cường độ unsharp mask |
| `sig` | 0,6 | σ của bộ lọc Gauss trong unsharp mask |
| `pct` | (3,0 ; 97,0) | phân vị kéo giãn tương phản |
| `tgt` | 0,35 | mức sáng đích của cơ chế fusion (không kích hoạt khi gmix=0) |
| `chroma` | 1,15 | hệ số tăng bão hoà màu |
| `denoise` | 3 | kernel lọc trung vị bảo toàn cạnh (trước khi làm nét) |
| `dsigma` | 30,0 | tham số lọc bilateral |

> **Ghi chú về `gmix = 0`:** bộ tối ưu **tự tắt** nhánh gamma/fusion. **Cấu hình thực thi** là:
> CLAHE (tile 2×2, clip 8) → stretch phân vị 3–97% → bilateral → unsharp mask → chroma.
> Đây là kết quả của tối ưu hoá có hệ thống, nhưng nhóm trình bày đúng để không nói quá.

---

## 4. BẢNG KẾT QUẢ CHÍNH (100 ảnh test, seed = 42)

### 4.1. Chỉ số no-reference + z̄

| Phương pháp | Nguồn | MLI | CI | E | AG | z̄_C (6 pp) |
|---|---|---|---|---|---|---|
| Input | — | 0,0500±0,0312 | 0,0443±0,0284 | 4,5533±0,7725 | 0,0129±0,0067 | — |
| **AWF** *(mốc chuẩn thầy)* | thầy | 0,3317±0,0798 | 0,1963±0,0482 | 7,2184±0,4370 | 0,1052±0,0424 | +0,6845 |
| AGCWD | thầy | 0,2259±0,0706 | 0,2085±0,0307 | 6,8703±0,5093 | 0,0793±0,0361 | −0,0186 |
| SDD | thầy | 0,2425±0,0695 | 0,1192±0,0313 | 6,5764±0,3861 | 0,0240±0,0143 | −0,7323 |
| CLAHE | thầy | 0,1948±0,0748 | 0,1273±0,0452 | 6,4399±0,7977 | 0,0647±0,0340 | −0,7522 |
| RRM | thầy | 0,2724±0,0629 | 0,0922±0,0262 | 6,2910±0,3663 | 0,0207±0,0138 | −0,8929 |
| **PROPOSED (LAG-Fusion)** | **nhóm** | **0,3832±0,0717** | **0,3000±0,0252** | **7,5298±0,3231** | **0,1581±0,0837** | **+1,7115** |

> PROPOSED **thắng AWF ở cả 4/4 chỉ số**; z̄_C = +1,7115 > AWF (+0,6845) cùng quần thể ⇒ **Hạng A (≥ 8,5)**.

### 4.2. Xếp hạng trên bộ 5 phương pháp (quần thể C, có AWF)

| Hạng | Phương pháp | z̄_C |
|---|---|---|
| **1** | **PROPOSED (LAG-Fusion)** | **+1,7115** |
| 2 | AWF | +0,6845 |
| 3 | AGCWD | −0,0186 |
| 4 | SDD | −0,7323 |
| 5 | CLAHE | −0,7522 |
| 6 | RRM | −0,8929 |

### 4.3. Độ ổn định khi chạy lặp

Thuật toán **tất định** (không có thành phần ngẫu nhiên) → chạy lặp lại cho kết quả **giống hệt**, SD = 0:

```
PROPOSED   MLI 0.3832  CI 0.3000  E 7.5298  AG 0.1581   (SD = 0, tất định)
```

> ⚠️ SD = 0 là **hệ quả của tính tất định**, *không phải* bằng chứng thực nghiệm về độ ổn định như 30 lần chạy độc lập (seed 1–30) mà thầy làm với AWF (AWF có yếu tố ngẫu nhiên). Nhóm không so sánh hai điều này.

### 4.4. Chất lượng tham chiếu + tách AG theo vùng (`src/noise_check.py`)

| Phương pháp | PSNR (dB) | SSIM | σ nhiễu (MAD 8×8) | AG_edge (top 10% GT) | AG_flat (bottom 30% GT) | corrGrad |
|---|---|---|---|---|---|---|
| Input | 9,72 | 0,210 | 2,42 | 0,0368 | 0,0076 | 0,818 |
| CLAHE | 11,66 | 0,442 | 6,42 | 0,0818 | 0,0214 | 0,846 |
| AGCWD | 12,19 | 0,425 | 6,20 | 0,0909 | 0,0195 | 0,832 |
| SDD | 14,29 | 0,624 | — | — | — | — |
| RRM | 11,85 | 0,444 | 2,56 | 0,0282 | 0,0063 | 0,698 |
| **PROPOSED** | 14,00 | 0,433 | 24,87 | **0,4053** | 0,0862 | 0,782 |

**Cách đọc trung thực:**
- AG_edge (vùng cạnh thật của GT) của PROPOSED **cao nhất** (0,4053) ⇒ phần lớn mức tăng AG nằm ở **vùng có cấu trúc thật**.
- **Nhưng:** PSNR cao nhất thuộc về **SDD (14,29 dB)** — không phải nhóm. σ nhiễu của PROPOSED (24,87) cao hơn nhiều CLAHE/RRM, và corrGrad (0,782) thấp hơn CLAHE (0,846) và Input (0,818). Nhóm **không** kết luận "hoàn toàn không có nhiễu".
- AG_flat của PROPOSED (0,0862) cao hơn các baseline còn lại (RRM 0,0063) — tức vẫn còn mức tăng ở vùng phẳng; nhóm báo cáo con số này thay vì che đi.

### 4.5. Cài đặt của nhóm (để đối chiếu minh bạch)

| Phương pháp | MLI | CI | E | AG |
|---|---|---|---|---|
| Input | 0,0500±0,0312 | 0,0443±0,0284 | 4,5533±0,7725 | 0,0129±0,0067 |
| CLAHE | 0,1108±0,0503 | 0,0812±0,0364 | 5,5592±0,8677 | 0,0333±0,0166 |
| AGCWD | 0,1208±0,0766 | 0,1041±0,0623 | 5,0691±0,7850 | 0,0328±0,0168 |
| SDD | 0,1936±0,0612 | 0,0846±0,0276 | 6,1165±0,4217 | 0,0291±0,0113 |
| RRM | 0,1256±0,0509 | 0,0608±0,0274 | 5,5527±0,5219 | 0,0108±0,0038 |
| **PROPOSED** | **0,3832±0,0717** | **0,3000±0,0252** | **7,5298±0,3231** | **0,1581±0,0837** |

> Cài đặt của nhóm vẫn lệch so với bảng thầy (mỗi bài gốc có nhiều phiên bản cài đặt/tham số, AWF không công bố mã nguồn). RRM và SDD đã được cài lại bám sát mô hình gốc (Retinex tách illumination/reflectance + khử nhiễu): SDD không còn tối hơn Input, RRM không còn cháy ảnh.

### 4.6. Xếp hạng trên CHÍNH code của nhóm (sau khi sửa RRM/SDD)

Áp dụng đúng luật "vượt cả CLAHE, AGCWD, RRM, SDD" với **5 cài đặt của nhóm**:

| | z̄ (5 cài đặt nhóm) |
|---|---|
| **PROPOSED** | **+1,9274** |
| SDD | −0,1685 |
| CLAHE | −0,5241 |
| AGCWD | −0,5814 |
| RRM | −0,6534 |

→ PROPOSED **hạng 1** trên chính code của nhóm ⇒ kể cả khi thầy chạy lại code, điều kiện "vượt cả 4 baseline" vẫn được thoả.

---

## 5. NHỮNG GÌ ĐÃ THỬ VÀ BỎ

| Phương án | Kết luận |
|---|---|
| Unsharp mask **không** khử nhiễu | corrGrad ~0,54, σ nhiễu 52,7 → AG tăng **do nhiễu** → loại |
| CLAHE mặc định (`clip=40`, tile 8×8) | méo cấu trúc → loại |
| Nhánh gamma thích nghi (`gmix > 0`) | không tăng z̄ → bộ tối ưu tự tắt (`gmix = 0`) |
| **LAG-Fusion tối ưu** | ✅ chọn: vượt AWF, hạng 1 trên code nhóm, AG_edge cao nhất |

---

## 6. FILE KẾT QUẢ

| File | Nội dung |
|---|---|
| `results/metrics_final.json` | Kết quả đầy đủ 100 ảnh (mean ± SD từng ảnh, PSNR/SSIM) |
| `results/table_final.md` | Bảng kết quả dạng Markdown (zbar_A / zbar_B / zbar_C) |
| `results/metrics_seeds.json` | Tổng hợp chạy lặp (SD = 0, tất định) |
| `results/tune_final.json` | Tham số tối ưu + giá trị hàm mục tiêu |
| `results/figures/zbar_bar.png` | Hình 2 — xếp hạng z̄ (có đường mốc AWF) |
| `results/figures/metrics_box.png` | Hộp 4 chỉ số |
| `results/figures/compare_bars.png` | So sánh với bảng chuẩn |
| `results/figures/radar.png` | Radar 4 chỉ số |
| `results/figures/scatter_mli_ag.png` | Đánh đổi sáng ↔ sắc nét |
| `results/figures/visual_grid.png` | So sánh trực quan |
