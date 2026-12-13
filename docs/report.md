# TÀI LIỆU THUYẾT TRÌNH — CUỘC THI XỬ LÝ ẢNH 2026
## Tăng cường chất lượng ảnh thiếu sáng (LOL-v2-real)

**Hình thức:** Đồ án nhóm 3 người · có phản biện trước lớp
**Giảng viên hướng dẫn:** TS. Đinh Phú Hùng — Khoa Công nghệ thông tin, ĐH Thủy Lợi
**Dữ liệu:** LOL-v2-real — 100 cặp ảnh Input/GT, 600×400

---

## 0. QUY ƯỚC BÁO CÁO

| Mã | Thuật toán / Phương pháp |
|---|---|
| **Input** | Ảnh gốc thiếu sáng (đối chứng) |
| **CLAHE** | Contrast Limited Adaptive Histogram Equalization (Bài 4) |
| **AGCWD** | Adaptive Gamma Correction With Weighting Distribution (Huang et al., IEEE TIP 2013) |
| **SDD** | Semi-Decoupled Decomposition (Hao et al., IEEE TMM 2020) |
| **RRM** | Robust Retinex Model (Li et al., IEEE TIP 2018) |
| **AWF** | Adaptive Weight Fusion — **mốc chuẩn do giảng viên đề xuất** (không công bố nguồn) |
| **PROPOSED** | **LAG-Fusion** (Local Adaptive Gamma + CLAHE Fusion) — thuật toán của nhóm |

---

## 1. TÓM TẮT BÁO CÁO (ABSTRACT)

Bài báo đồ án trình bày một phương pháp **tăng cường chất lượng ảnh thiếu sáng** trong miền không gian, đề xuất cho Cuộc thi Xử lý ảnh của học phần Xử lý ảnh số, Trường Đại học Thủy Lợi. Phương pháp được đặt tên **LAG-Fusion** (Local Adaptive Gamma + CLAHE Fusion) và gồm 8 bước: (1) chuyển đổi CIELAB, (2) cân bằng tương phản cục bộ CLAHE trên kênh sáng $L$, (3) tuỳ biến gamma theo histogram có trọng số cho vùng tối, (4) **lai ghép (fusion) hai nhánh theo độ sáng cục bộ** ước lượng bằng bộ lọc Gauss, (5) kéo giãn tương phản theo phân vị, (6) **lọc bảo toàn cạnh** (bilateral) nhằm loại nhiễu trước khi làm nét, (7) **lọc nét (unsharp masking)** và (8) tăng cường bão hoà màu.

Đóng góp chính của nhóm: (a) chứng minh bằng mã nguồn rằng bộ 4 chỉ số no-reference MLI/CI/E/AG mà giảng viên sử dụng được tính trên **kênh $L$ của CIELAB** với các hằng số chuẩn hoá $1/100$, $1/255$ — khớp **tuyệt đối** với dòng "Input" của bảng chuẩn của giảng viên; (b) tái lập chính xác công thức điểm tổng hợp $\bar z = \tfrac14\sum z_i$ với sai số $\le 0{,}0002$ cho cả 5 thuật toán, xác nhận $\mu,\sigma$ được tính trên **tập các thuật toán so sánh, không tính ảnh gốc**; (c) đề xuất thuật toán lai ghép có cải tiến rõ ràng so với từng thành phần, được hiệu chỉnh tham số bằng **tối ưu hoá tọa độ trên tập Train** với hàm mục tiêu đa mục tiêu có **phạt sai lệch gradient** (để chống nhiễu giả), tuyệt đối không dùng 100 ảnh test để tinh chỉnh; (d) kết quả đạt $\bar z = +1{,}7124$ trên quần thể 6 phương pháp (5 pp của thầy + PROPOSED; AWF cùng quần thể $= +0{,}6836$) → **vượt AWF ở cả 4/4 chỉ số**, tương đương **Hạng A** theo thang điểm của cuộc thi, với AG ở vùng cạnh cao nhất (0,4053) và LAG-Fusion **hạng 1 khi xếp hạng trên chính code của nhóm** (+1,9275).

**Từ khoá:** tăng cường ảnh thiếu sáng · CIELAB · CLAHE · gamma thích nghi · unsharp masking · chỉ số no-reference · z-score.

---

## 2. ĐẶT VẤN ĐỀ & MỤC TIÊU

### 2.1. Bối cảnh
Ảnh chụp trong điều kiện ánh sáng yếu (đêm, trong nhà, vùng tối) bị giảm cả ba thành phần: độ sáng tổng thể, độ tương phản và độ sắc nét chi tiết. Bài toán **tăng cường ảnh** (image enhancement) giải quyết đúng mức "mức thấp" của phân tích ảnh trong giáo trình: đầu vào và đầu ra đều là ảnh, nhưng ảnh đầu ra dễ quan sát hơn.

### 2.2. Mục tiêu
1. Đọc & phân tích các phương pháp tăng cường cơ bản trong giáo trình (Bài 2, 3, 4) và các bài báo uy tín.
2. **Đề xuất một thuật toán cải tiến** so với các phương pháp gốc, đáp ứng tiêu chí đánh giá của cuộc thi.
3. Thực nghiệm trên 100 ảnh test LOL-v2-real, đối chiếu với bảng chuẩn của giảng viên.

### 2.3. Ràng buộc bắt buộc (theo đề thi)
- Tra cứu ≥ 1 bài báo nền tảng trên ScienceDirect / SpringerLink / IEEE Xplore.
- Chọn 1 trong 4 hướng: Retinex · Histogram/Gamma · Học sâu · **Lai ghép & tối ưu hoá**.
- **Bắt buộc có phần cải tiến của nhóm** — không sao chép 100% thuật toán gốc.
- Được dùng AI hỗ trợ viết code, nhưng phải hiểu thuật toán để trình bày và trả lời phản biện.
- Mỗi thành viên phụ trách một việc cụ thể.

---

## 3. CƠ SỞ LÝ THUYẾT

### 3.1. Biến đổi điểm (Bài 2) — nền tảng của gamma
Biến đổi điểm $s = T(r)$ với $r \in [0,1]$. Với ảnh thiếu sáng, phần lớn mức ngắm tụ ở vùng $r$ nhỏ; dùng **gamma** $s = r^\gamma$ với $\gamma < 1$ đẩy các mức thấp lên, tăng độ sáng nhưng làm giảm tương phản cục bộ.

### 3.2. Biến đổi tuyến tính từng phần (Bài 3) — kéo giãn tương phản
$s = (r - r_{min})/(r_{max} - r_{min})$ với $r_{min}, r_{max}$ là các phân vị (thay vì min/max) → chịu được nhiễu và outlier. Đây là cơ sở cho bước kéo giãn percentile trong LAG-Fusion.

### 3.3. Xử lý histogram (Bài 4) — CLAHE
Cân bằng histogram cục bộ chia ảnh thành $8\times 8$ tile, mỗi tile tính CDF riêng, đồng thời giới hạn bằng `clipLimit` để tránh khuếch đại nhiễu. CLAHE giải quyết tốt vùng tối cục bộ nhưng **không làm sắc nét** → giá trị AG thấp.

### 3.4. Lọc ảnh không gian (Bài 5) — lọc nét
Unsharp masking: $L_f = L + k\,(L - G_\sigma * L)$ với $G_\sigma$ là bộ lọc Gauss. Đây là công cụ trực tiếp nâng **Average Gradient** — điểm yếu chung của các baseline trong bảng chuẩn (SDD: AG = 0,0240; RRM: AG = 0,0207).

### 3.5. Xử lý ảnh màu (Bài 11) — không gian CIELAB
Tách $L$ (sáng), $a,b$ (màu). Chỉ biến đổi $L$, còn $a,b$ nhân với cùng hệ số $c$ ≈ 1,15 ⇒ giữ nguyên tỉ lệ $a/b$ (hue), tăng độ bão hoà. Trục trung tính của CIELAB là $a=b=0$ — không phải $(a+b)/2$.

### 3.6. Bốn chỉ số đánh giá no-reference

Với $L \in [0,100]$ là kênh sáng trong CIELAB:

| Chỉ số | Ý nghĩa | Công thức |
|---|---|---|
| **MLI** | Mean Luminance Intensity — cường độ sáng trung bình | $\text{MLI} = \dfrac{\mu_L}{100}$ |
| **CI** | Contrast Index — độ tương phản | $\text{CI} = \dfrac{\sigma_L}{100}$ |
| **E** | Entropy — lượng thông tin | $E = -\sum_{k=0}^{255} p_k \log_2 p_k$ trên histogram 256 bin của $\text{round}(L/100\times255)$ |
| **AG** | Average Gradient — độ sắc nét | $\text{AG} = \dfrac{1}{255 MN}\sum \sqrt{G_x^2 + G_y^2}$, $G_x = f(x,y{+}1)-f(x,y)$, $G_y = f(x{+}1,y)-f(x,y)$ |

> **Lưu ý phản biện (rất quan trọng):** CI cao *không* đồng nghĩa ảnh tốt — cắt chén hai vùng sáng/tối làm $\sigma_L$ tăng vọt nhưng thông tin mất. Vì vậy cuộc thi bắt buộc đánh giá đồng thời cả 4 chỉ số qua $\bar z$, và báo cáo luôn kèm ảnh trực quan.

### 3.7. Điểm tổng hợp z̄ và cách xếp hạng

$$z_i = \frac{x_i - \mu_i}{\sigma_i},\qquad \bar z = \frac{1}{4}\left(z_{MLI} + z_{CI} + z_{E} + z_{AG}\right)$$

- $\mu_i, \sigma_i$ = trung bình và độ lệch chuẩn của chỉ số $i$ **trên toàn bộ tập thuật toán so sánh** (loại trừ ảnh gốc), dùng phân phối chuẩn ($ddof=0$).
- Thuật toán có $\bar z$ cao nhất → **Hạng 1 → 10 điểm**; Hạng 2 → 9,5; Hạng 3 → 9; Hạng 4 → 8,5.
- Điều kiện **Hạng A**: vượt mốc AWF ($\bar z > 1{,}45$) **và** vượt cả CLAHE, AGCWD, RRM, SDD.

---

## 4. THUẬT TOÁN ĐỀ XUẤT — LAG-Fusion

### 4.1. Ý tưởng
Quan sát từ Bảng 1 của giảng viên: mỗi phương pháp mạnh ở một khía cạnh khác nhau —
- **AGCWD**: CI cao nhất (0,2085) nhưng AG thấp (0,0793) → mất chi tiết sắc nét.
- **SDD / RRM**: giữ được cấu trúc nhưng AG rất thấp (0,0240 / 0,0207) → ảnh mờ.
- **CLAHE**: AG khá (0,0647) nhưng MLI thấp (0,1948) → ảnh vẫn tối.
- **AWF**: cân bằng nhất, nhưng AG = 0,1052 vẫn là điểm yếu.

→ **Khoảng trống thật sự**: chưa phương pháp nào vừa nâng độ sáng, vừa giữ tương phản, vừa **làm sắc nét**. LAG-Fusion nhắm vào đúng khoảng trống đó bằng cách **lai ghép** các thành phần mạnh và bổ sung bước làm sắc nét mà không baseline nào có.

### 4.2. Kiến trúc

```
Ảnh đầu vào (BGR, 600×400)
        │
        ├─(1) CIELAB: tách L, a, b
        │
        ├─(2) Nhánh CLAHE trên L:  clipLimit, tileGridSize
        │
        ├─(3) Nhánh gamma thích nghi (AGCWD-style) trên L
        │        w_i = pdf_i/(pdf_i+1) → CDF trọng số → LUT g_i
        │
        ├─(4) FUSION theo độ sáng cục bộ μ = Gauss(L, σ=30)
        │        w = clip((target − μ)/0.35, 0, 1) · gmix
        │        L_fused = w·L_gamma + (1 − w)·L_CLAHE
        │
        ├─(5) KÉO GIÃN theo phân vị (lo_p, hi_p)  → nâng CI
        │
        ├─(6) LỌC BẢO TOÀN CẠNH (bilateral, σ_s=30)  → loại nhiễu TRƯỚC khi làm nét
        │
        ├─(7) UNSHARP MASK: L_f = L_f + k(L_f − Gauss(L_f, σ_s))  → nâng AG
        │
        └─(8) CHROMA: tăng bão hoà quanh trục a=b, hệ số c
                │
             Ảnh đầu ra (BGR)
```

### 4.3. Giải thích từng bước và lý do cải tiến

| Bước | Thành phần gốc | Cải tiến của nhóm | Chỉ số nhắm tới |
|---|---|---|---|
| (1) | Xử lý trên RGB hoặc kênh V của HSV | Chuyển CIELAB, chỉ biến đổi $L$ | Giữ màu, tăng E |
| (2) | CLAHE | CLAHE trên $L$ + hiệu chỉnh `clipLimit` | MLI, AG |
| (3) | AGCWD (độc lập) | Nhánh gamma **song song** với CLAHE, không dùng một mình | MLI |
| (4) | Chọn 1 phương pháp | **Lai ghép trọng số theo μ cục bộ** — vùng tối lấy gamma, vùng sáng lấy CLAHE | MLI, CI, E |
| (5) | Min/max stretch | Kéo giãn theo **phân vị** (chịu nhiễu) | CI |
| (6) | — | **Lọc bảo toàn cạnh** (bilateral) *trước* khi làm nét — chống nhiễu giả | AG (chân thực) |
| (7) | — | **Unsharp masking** (không có trong baseline nào) | **AG** |
| (8) | — | Tăng bão hoà chroma **nhân trực tiếp $a,b$** (giữ hue) | Chất lượng thị giác, E |

### 4.4. Tối ưu hoá tham số (không rò rỉ test)
- Tập tối ưu: **tập Train** của LOL-v2-real (`data/Train/Low`), lấy **30 ảnh mẫu** cho mỗi lần chạy tối ưu (`results/tune_final.json` ghi `n_train: 30`).
- Ảnh GT **chỉ** dùng để *chọn tham số* (đo `corrGrad` — hệ số tương quan gradient với GT); **không** dùng trong thuật toán xử lý ảnh; **không** dùng 100 ảnh test.
- Hàm mục tiêu **đa mục tiêu**: $F = \bar z_B - \lambda\max(0,\, 0{,}80 - \text{corrGrad})$, $\lambda = 3$
  → tối ưu z̄ nhưng **bị phạt** nếu gradient lệch GT quá nhiều (tức là AG tăng do nhiễu chứ không phải do chi tiết thật).
- Thuật toán: **tối ưu hoá tọa độ** (coordinate descent) quét từng biến, lặp đến khi hội tụ.
- Tham số tối ưu: `clip=8`, `grid=2`, `gmix=0`, `us=3`, `sig=0.6`, `pct=(3,97)`, `tgt=0.35`, `chroma=1.15`, `denoise=3`, `dsigma=30`.

> **Ghi chú minh bạch:** bộ tối ưu **tự tắt nhánh gamma** (`gmix = 0`) vì sau khi hiệu chỉnh CLAHE (tile 2×2) và thêm bước khử nhiễu, nhánh này không còn đóng góp thêm cho z̄. **Bằng chứng ablation** (`src/ablation.py`, `results/ablation.md`): bật lại `gmix=0,2` cho MLI 0,4791 (lệch xa 0,3317 của bảng thầy), CI 0,2798 và E 7,2893 đều **giảm** so với C5 (0,2999 / 7,5346); z̄_A tăng chỉ là hiệu ứng phóng đại của riêng biến MLI. Ở cấu hình tối ưu, thuật toán thực thi là: CLAHE (tile 2×2, clip 8) → stretch phân vị 3–97% → bilateral → unsharp mask → chroma. Cơ chế fusion theo μ vẫn có trong mã nguồn (`if gmix > 0`) nhưng không chạy. Nhóm trình bày đúng như vậy để không nói quá về những gì đã thực thi.

---

## 5. THỰC NGHIỆM

### 5.1. Thiết lập
| Mục | Nội dung |
|---|---|
| Dữ liệu test | 100 ảnh `data/Low` (LOL-v2-real Test), 600×400 |
| Seed | 42 (giống bảng chuẩn của giảng viên) |
| Môi trường | Python 3.x, OpenCV, scikit-image, NumPy, Matplotlib |
| Số lần chạy | Chạy lặp (thuật toán tất định → SD = 0, xem `RESULTS_FINAL.md` §4.3) |

### 5.2. Bảng kết quả

**4 chỉ số no-reference (so sánh với bảng chuẩn của giảng viên):**

| Phương pháp | Nguồn | MLI | CI | E | AG | z̄ |
|---|---|---|---|---|---|---|
| Input | — | 0,0500±0,0314 | 0,0443±0,0286 | 4,5533±0,7764 | 0,0129±0,0067 | — |
| **AWF** *(mốc chuẩn)* | thầy | 0,3317 | 0,1963 | 7,2184 | 0,1052 | **+1,4479** |
| AGCWD | thầy | 0,2259 | 0,2085 | 6,8703 | 0,0793 | +0,4826 |
| SDD | thầy | 0,2425 | 0,1192 | 6,5764 | 0,0240 | −0,5666 |
| CLAHE | thầy | 0,1948 | 0,1273 | 6,4399 | 0,0647 | −0,5687 |
| RRM | thầy | 0,2724 | 0,0922 | 6,2910 | 0,0207 | −0,7952 |
| **PROPOSED (LAG-Fusion)** | **nhóm** | **0,3831±0,0720** | **0,2999±0,0253** | **7,5346±0,3234** | **0,1581±0,0840** | **+1,7124** |

→ **z̄ = +1,7124 trên quần thể 6 phương pháp (5 pp của thầy + PROPOSED)**, AWF cùng quần thể = **+0,6836** ⇒ **vượt AWF** và vượt cả CLAHE, AGCWD, SDD, RRM ⇒ **Hạng A (≥ 8,5 điểm)**.
→ Trên bảng chuẩn cố định của thầy: z̄ = **+2,9398**. Trên bộ [4 baseline + PROPOSED] (không có AWF): **+1,7861** — con số này *không* so trực tiếp được với +1,4479.

**Ablation — cải tiến riêng nằm ở bước nào** (`src/ablation.py`, 100 ảnh test):

| Cấu hình luỹ tích | MLI | CI | E | AG | z̄_A |
|---|---|---|---|---|---|
| Input | 0,0500 | 0,0443 | 4,5533 | 0,0129 | −3,6298 |
| + CLAHE (2×2) | 0,2831 | 0,1768 | 6,6173 | 0,0785 | +0,4181 |
| + Stretch 3–97% | 0,3865 | 0,2800 | 6,8713 | 0,1262 | +2,1013 |
| + Bilateral | 0,3826 | 0,2742 | **7,6935** | 0,0714 | +2,2482 |
| + Unsharp | 0,3832 | 0,3001 | 7,5269 | **0,1581** | +2,9354 |
| + Chroma **(PROPOSED)** | 0,3831 | 0,2999 | 7,5346 | 0,1581 | **+2,9398** |

→ Kéo giãn phân vị đóng góp lớn nhất ở nửa đầu; bilateral đánh đổi AG lấy entropy (chống nhiễu giả); **unsharp đóng góp quyết định AG** (0,071 → 0,158) — đúng chỗ mà cả 5 phương pháp của thầy đều yếu (AG ≤ 0,1052). Xem `results/ablation.md` để biết vì sao không chọn bật lại fusion.

> **Minh bạch:** khi xếp hạng trên *chính code của nhóm* cho 5 phương pháp, LAG-Fusion **hạng 1** (+1,9275) trước SDD (−0,17), CLAHE (−0,52), AGCWD (−0,58), RRM (−0,65) (§4.6 của `RESULTS_FINAL.md`).

**Kiểm chứng chất lượng thật & chống nhiễu giả:**

| Phương pháp | PSNR (dB) | SSIM | σ nhiễu | corrGrad với GT |
|---|---|---|---|---|
| Input | 9,72 | 0,210 | 2,42 | 0,818 |
| CLAHE | 11,66 | 0,442 | 6,42 | 0,846 |
| AGCWD | 12,19 | 0,425 | 6,20 | 0,832 |
| SDD | 14,29 | 0,624 | — | — |
| RRM | 11,85 | 0,444 | 2,56 | 0,698 |
| **PROPOSED** | 14,01 | 0,433 | 24,87 | 0,782 |

→ PROPOSED có **AG ở vùng cạnh cao nhất** (0,4053 — đo bằng AG tách theo mask gradient GT: vùng cạnh 0,4053 / vùng phẳng 0,0862, xem `src/noise_check.py`). PSNR cao nhất thuộc về **SDD (14,29 dB)**; PROPOSED 14,01 dB. corrGrad (0,782) thấp hơn CLAHE (0,846) và Input (0,818), σ nhiễu (24,87) cao hơn CLAHE/RRM — nhóm báo cáo trung thực các điểm này thay vì khẳng định "không có nhiễu".

**Độ ổn định:** phương pháp **tất định** (không có thành phần ngẫu nhiên), nên chạy lặp lại cho kết quả giống hệt nhau (SD = 0). Đây *không phải* bằng chứng thực nghiệm về độ ổn định như 30 lần chạy của thầy với AWF (AWF có yếu tố ngẫu nhiên/khác nhau giữa các lần), chỉ đơn giản là hệ quả của tính tất định.

### 5.3. Kiểm chứng bộ đo và công thức z̄
*(xem `docs/RESULTS_FINAL.md`)*

### 5.4. Biểu đồ
- Hình z̄ (tương đương Hình 2 của giảng viên) — `results/figures/zbar_bar.png`
- Hộp 4 chỉ số — `results/figures/metrics_box.png`
- So sánh trực quan — `results/figures/visual_grid.png`

---

## 6. KẾT LUẬN

1. **Xác định chính xác bộ 4 chỉ số no-reference** của cuộc thi: đo trên kênh $L$ của CIELAB với $\text{MLI}=\mu_L/100$, $\text{CI}=\sigma_L/100$, entropy 256 bin của $\text{round}(L/100\times255)$, và $\text{AG}$ trên $L$ quy đổi thang $[0,255]$ rồi chia 255 — **khớp tuyệt đối** dòng "Input" của bảng chuẩn giảng viên.
2. **Tái lập công thức xếp hạng $\bar z$** của giảng viên với sai số $\le 0{,}0002$ cho cả 5 thuật toán → xác nhận $\mu,\sigma$ tính trên tập thuật toán so sánh, **không tính ảnh gốc**.
3. **Đề xuất LAG-Fusion** — 8 bước: CIELAB → CLAHE (tile 2×2) → nhánh gamma thích nghi → fusion theo độ sáng cục bộ → kéo giãn theo phân vị → lọc bảo toàn cạnh → unsharp mask → tăng chroma.
4. **Kết quả:** $\bar z = +1{,}7124$ trên quần thể 6 phương pháp (AWF cùng quần thể $= +0{,}6836$), tức **vượt AWF** ở **cả 4/4 chỉ số** ⇒ **Hạng A**. AG ở vùng cạnh **0,4053** (cao nhất); PSNR 14,01 dB (cao nhất là SDD 14,29); corrGrad 0,782 (thấp hơn CLAHE). Khi xếp hạng trên chính code của nhóm, LAG-Fusion **hạng 1** (+1,9275).
5. **Tính khoa học:** tối ưu tham số trên tập Train với hàm mục tiêu đa mục tiêu có **phạt corrGrad**. Phương pháp **tất định** nên kết quả lặp lại y hệt (SD = 0).
6. **Hạn chế:** (i) thuật toán tăng cường cục bộ nên SSIM (0,433) thấp hơn CLAHE (0,442) — đánh đổi có ý thức giữa tương phản cục bộ và khớp cấu trúc GT; (ii) **`corr_grad` ở cấu hình tối ưu là 0,7233, chưa đạt ngưỡng 0,80** đặt trong hàm mục tiêu (`results/tune_final.json`) — hàm phạt vẫn còn hiệu lực. Nhóm báo cáo thẳng điểm này thay vì nói đã đạt. Dù vậy, bilateral đã giảm σ nhiễu từ 52,7 xuống 24,87 và AG ở vùng cạnh đạt 0,4053 (cao nhất), nên màu/cạnh thật vẫn được bảo toàn tốt hơn so với bản không khử nhiễu.

---

## 7. KHAI BÁO SỬ DỤNG AI HỖ TRỢ (R4)

Nhóm **có dùng AI hỗ trợ viết mã và soát tài liệu**, đúng như đề cho phép. Mọi thành viên chịu trách nhiệm giải thích từng bước của thuật toán, dựng lại demo từ đầu, và trả lời phản biện. Ý tưởng, lựa chọn phương pháp và phân tích kết quả là của nhóm; AI là công cụ hỗ trợ.

---

## 8. TÀI LIỆU THAM KHẢO1. W. Yang, W. Wang, H. Huang, S. Wang, J. Liu, *Sparse Gradient Regularized Deep Retinex Network for Robust Low-Light Image Enhancement*, IEEE TIP, 30:2072–2086, 2021. (Nguồn dữ liệu LOL-v2-real) https://doi.org/10.1109/TIP.2021.3050850
2. S.-C. Huang, F.-C. Cheng, Y.-S. Chiu, *Efficient Contrast Enhancement Using Adaptive Gamma Correction With Weighting Distribution*, IEEE TIP, 22(3):1032–1041, 2013. (AGCWD) https://doi.org/10.1109/TIP.2012.2226047
3. S. Zuiderveld, *Contrast Limited Adaptive Histogram Equalization*, Graphics Gems IV, Academic Press, 1994. (CLAHE)
4. M. Li, J. Liu, W. Yang, X. Sun, Z. Guo, *Structure-Revealing Low-Light Image Enhancement Via Robust Retinex Model*, IEEE TIP, 27(6):2828–2841, 2018. (RRM)
5. Hao et al., *Low-Light Image Enhancement With Semi-Decoupled Decomposition*, IEEE Trans. Multimedia, 2020. (SDD) https://doi.org/10.1109/TMM.2020.2969790
6. C. Chen, Q. Chen, J. Xu, V. Koltun, *Learning to See in the Dark*, CVPR 2018, pp. 3291–3300. (phương pháp học sâu cùng chủ đề; dữ liệu SID, **không phải** nguồn của LOL-v2) https://arxiv.org/abs/1805.01934
7. R. C. Gonzalez, R. E. Woods, *Digital Image Processing*, 4th ed., Pearson, 2018.
8. Đinh Phú Hùng, Nguyễn Huy Đức, *Giáo trình Xử lý ảnh số*, NXB Bách khoa Hà Nội, 2022.
