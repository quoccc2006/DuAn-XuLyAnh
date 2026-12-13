# KẾ HOẠCH ĐỒ ÁN CUỘC THI XỬ LÝ ẢNH 2026
## Tăng cường chất lượng ảnh thiếu sáng — LOL-v2-real

**Hình thức:** Đồ án nhóm (3 thành viên) · **Có phản biện trước lớp**
**Dữ liệu:** LOL-v2-real, 100 cặp ảnh Input/GT, kích thước 600×400
**Giảng viên hướng dẫn:** TS. Đinh Phú Hùng — Khoa Công nghệ thông tin

---

## 1. YÊU CẦU CỦA THẦY (đã trích từ slide Cuộc thi XLA)

| # | Yêu cầu | Nội dung cụ thể |
|---|---|---|
| R1 | **Tra cứu khoa học** | Bài báo nền tảng từ ScienceDirect / SpringerLink / IEEE Xplore |
| R2 | **Chọn hướng nghiên cứu** | Retinex · Histogram/Gamma · Học sâu · **Lai ghép & tối ưu hoá (như AWF)** |
| R3 | **Bắt buộc có cải tiến riêng** | Không được sao chép 100% thuật toán gốc |
| R4 | **Được dùng AI hỗ trợ code** | Nhưng phải hiểu rõ thuật toán để trình bày & trả lời phản biện |
| R5 | **Phân công nhóm** | Mỗi thành viên phụ trách một việc cụ thể |
| R6 | **Điều kiện xếp hạng** | Phải vượt CLAHE, AGCWD, RRM, SDD; vị trí do z̄ quyết định |
| R7 | **Đánh giá** | 4 chỉ số no-reference: MLI, CI, E, AG |

---

## 2. TIÊU CHÍ ĐÁNH GIÁ & MỐC CHUẨN (bảng thầy cung cấp)

Điểm tổng hợp: **z̄ = ¼(z_MLI + z_CI + z_E + z_AG)**, chuẩn hóa z-score trên **toàn bộ các thuật toán so sánh**.

| Phương pháp | MLI | CI | E | AG | z̄ | Hạng |
|---|---|---|---|---|---|---|
| Input | 0,0500±0,0314 | 0,0443±0,0286 | 4,5533±0,7764 | 0,0129±0,0067 | — | — |
| **AWF (mốc chuẩn)** | 0,3317±0,0798 | 0,1963±0,0482 | 7,2184±0,4370 | 0,1052±0,0424 | **+1,4479** | 1 |
| AGCWD | 0,2259±0,0706 | 0,2085±0,0307 | 6,8703±0,5093 | 0,0793±0,0361 | +0,4826 | 2 |
| SDD | 0,2425±0,0695 | 0,1192±0,0313 | 6,5764±0,3861 | 0,0240±0,0143 | −0,5666 | 3 |
| CLAHE | 0,1948±0,0748 | 0,1273±0,0452 | 6,4399±0,7977 | 0,0647±0,0340 | −0,5687 | 4 |
| RRM | 0,2724±0,0629 | 0,0922±0,0262 | 6,2910±0,3663 | 0,0207±0,0138 | −0,7952 | 5 |

**Thang điểm:** Hạng 1 = 10 · Hạng 2 = 9,5 · Hạng 3 = 9 · Hạng 4 = 8,5
**Điều kiện Hạng A (≥8,5):** z̄ > 1,45 (vượt AWF) **và** phải vượt cả CLAHE, AGCWD, RRM, SDD.

> **Mục tiêu của nhóm:** z̄ ≥ 1,45 → điểm ≥ 8,5 → **Hạng A**.

---

## 3. HAI PHÁT HIỂN QUAN TRỌNG TỪ SLIDE (đã kiểm chứng bằng code)

### 3.1. Công thức 4 chỉ số — đã dò ngược và khớp **tuyệt đối**

Đã thử ~30 phương án kênh màu/thang đo; duy nhất khớp cả 4 chỉ số với dòng "Input" của thầy:

```
Chuyển đổi:  BGR (uint8) → RGB → CIELAB (skimage, float [0,1]) → L ∈ [0,100]

MLI = mean(L) / 100                       # Mean Luminance Intensity
CI  = std(L)  / 100                       # Contrast Index
E   = −Σ p·log₂p   trên histogram 256 bin của round(L/100×255)
AG  = mean(√(Gx² + Gy²)) / 255            # Gx = f(x,y+1)−f(x,y), Gy = f(x+1,y)−f(x,y)
```

**Đối chiếu:**

| | MLI | CI | E | AG |
|---|---|---|---|---|
| **Thầy (Input)** | 0,0500±0,0314 | 0,0443±0,0286 | 4,5533±0,7764 | 0,0129±0,0067 |
| **Code của nhóm (100 ảnh)** | 0,0500±0,0314 | 0,0443±0,0286 | 4,5533±0,7764 | 0,0129±0,0067 |

→ Dùng bộ đo này để báo cáo, kết quả **so sánh được trực tiếp** với bảng của thầy.

### 3.2. Bài học từ cách thầy hiệu chỉnh thuật toán

- CLAHE mặc định (clip=2, grid=8) cho AG quá thấp (0,0093) vì **không làm sắc nét**.
- Khi tăng `clipLimit` lên 20–40: AG của CLAHE nhảy lên 0,057–0,080, CI lên 0,08–0,09, MLI lên 0,40–0,52 → **vượt hẳn CLAHE mặc định của thầy**.
- ⇒ **Bài học:** hiệu chỉnh tham số đơn giản đã cho CI và AG cao hơn nhiều; cộng thêm unsharp + fusion là hướng cải tiến hợp lệ.

---

## 4. HƯỚNG NGHIÊN CỨU CHỌN (đáp ứng R2)

**Chọn hướng: Lai ghép & tối ưu hoá (Retinex/Gamma + Histogram cục bộ)** — giống hướng AWF mà thầy đã dùng làm mốc chuẩn.

### 4.1. Thuật toán đề xuất: **LAG-Fusion**
**(L**ocal **A**daptive **G**amma + **F**usion)

```
Input (ảnh thiếu sáng 600×400)
   │
   ├─(1) CIELAB: tách kênh L (sáng), a, b (màu)
   │
   ├─(2) Nhánh GAMMA: AGCWD-style adaptive gamma
   │        w_i = pdf_i/(pdf_i+1)  →  CDF trọng số  →  LUT g_i
   │      → nâng vùng tối, giữ đúng mức sáng trung bình
   │
   ├─(3) Nhánh CLAHE: CLAHE trên L (clipLimit, tileGrid)
   │      → nâng vùng trung tính, chi tiết cục bộ
   │
   ├─(4) FUSION: trọng số theo độ sáng cục bộ μ (Gaussian σ=30)
   │        w_dark = clip((target − μ)/0.35, 0, 1) · blend
   │        out = w_dark·L_gamma + (1−w_dark)·L_clahe
   │      → vùng tối lấy gamma, vùng sáng lấy CLAHE
   │
   ├─(5) STRETCH: kéo giãn theo percentile (lo_p, hi_p)
   │      → tối ưu CI (độ tương phản)
   │
   ├─(6) UNSHARP MASK: Lf = Lf + s·(Lf − Gaussian(Lf, σ))
   │      → tối ưu AG (độ sắc nét) — yếu điểm của CLAHE/AGCWD
   │
   └─(7) CHROMA: tăng bão hòa ×k quanh trục trung tính
          → cân bằng màu, không làm lệch màu
Output
```

### 4.2. Vì sao đáp ứng yêu cầu "cải tiến riêng" (R3)
- **Lai ghép 2 nhánh** (AGCWD + CLAHE) với cơ chế trọng số → khác hẳn thuật toán gốc.
- Thêm **unsharp mask** và **chroma boost** — không có trong bất kỳ baseline nào.
- **Hiệu chỉnh tham số bằng tối ưu hoá trên tập ảnh** (không dùng GT) → có tính "tối ưu hoá" như AWF.

### 4.3. Chiến lược vượt mốc AWF (z̄ ≥ 1,45)

| Chỉ số | AWF | Điểm yếu của baseline | Cách của nhóm vượt |
|---|---|---|---|
| **CI** | 0,1963 | AGCWD cao (0,2085) nhưng RRM/CLAHE thấp | percentile stretch + fusion → đẩy CI lên ≥ 0,20 |
| **AG** | 0,1052 | SDD 0,0240, RRM 0,0207 rất thấp | unsharp mask + CLAHE clipLimit cao → AG ≥ 0,11 |
| **E** | 7,2184 | đã khá cao | stretch + gamma → ≥ 7,2 |
| **MLI** | 0,3317 | AWF cao nhất | target-based fusion → 0,32–0,38 |

> **Lưu ý phòng thủ phản biện:** AWF có z̄ = 1,4479 trong bảng 5 thuật toán của thầy (CLAHE, AGCWD, SDD, RRM, AWF). Để so sánh công bằng, nhóm báo cáo z̄ trên **cùng 6 phương pháp** (thêm PROPOSED): PROPOSED +1,7124 vs AWF +0,6836. Con số +1,7861 (4 baseline + PROPOSED, không có AWF) *không* so trực tiếp được với +1,4479 và nhóm không dùng nó để so với ngưỡng.

---

## 5. PHÂN CÔNG CHO 3 NGƯỜI (đáp ứng R5)

### 👤 Người 1 — *Lê Quốc Bảo* · **Khảo sát bài báo & Cơ sở lý thuyết**

| # | Nhiệm vụ | Cụ thể | Sản phẩm cần nộp |
|---|---|---|---|
| 1.1 | Đọc **≥3 bài báo** từ IEEE Xplore / ScienceDirect / SpringerLink (bắt buộc R1) | ① Yang et al., IEEE TIP 2021 (LOL-v2, nguồn dữ liệu) ② Huang et al., IEEE TIP 2013 (AGCWD) ③ Zuiderveld 1994 (CLAHE) ④ Li et al. 2018 (RRM) ⑤ Hao et al. 2020 (SDD) | File `docs/papers_review.md` |
| 1.2 | Viết tóm tắt **5 dòng** cho mỗi bài (theo đúng khung slide Bài 0: bài toán → đầu vào/ra → sơ đồ khối → kết quả/độ đo → demo) | So khớp với baseline của thầy | `docs/papers_review.md` |
| 1.3 | **Lý thuyết 4 chỉ số** + công thức chuẩn hóa z̄ + cách tính z̄ từ bảng thầy | Viết lại từ slide Bài 2 (µ, σ², H, G) + slide thi | `docs/report.md` §3.6–3.7 |
| 1.4 | **Tìm & đề xuất ý tưởng cải tiến** | Đọc slide "Yêu cầu thực hiện" để biết AWF là gì, suy ra điểm yếu | `docs/report.md` §4.1 + `results/ablation.md` |
| 1.5 | **Slide trình bày phần lý thuyết** (10–12 slide) | Nói rõ: tăng cường vs khôi phục, miền không gian vs tần số, 4 chỉ số, z̄ | `docs/SLIDES.md`, `docs/THUYET_TRINH.md` |

**Điểm phản biện thuộc về người này:** "Vì sao chọn hướng lai ghép?", "Vì sao không chọn học sâu?", "z̄ tính như thế nào, dùng mẫu nào làm μ/σ?"

---

### 👤 Người 2 — *Trần Minh Quân* · **Cài đặt thuật toán & Cải tiến**

| # | Nhiệm vụ | Cụ thể | Sản phẩm cần nộp |
|---|---|---|---|
| 2.1 | Cài đặt **4 baseline** từ bài báo: CLAHE, AGCWD, RRM, SDD | Mỗi cái 1 file Python, có docstring giải thích từng bước | `src/algorithms.py` |
| 2.2 | Cài đặt **AWF** để tự đối chiếu | ⚠️ Không có mã nguồn AWF công khai — dùng **bảng chuẩn của thầy** làm mốc, giải thích rõ (xem `docs/papers_review.md` cuối) | `docs/RESULTS_FINAL.md` §2 |
| 2.3 | Cài đặt **thuật toán đề xuất LAG-Fusion** | 7 bước trong sơ đồ mục 4.1 | `src/algorithms.py::m_lagfusion` |
| 2.4 | **Hiệu chỉnh tham số** (tối ưu hoá) | Quét grid trên **30 ảnh của tập train** (coordinate descent) — GT của Train chỉ dùng để chọn tham số (corrGrad), **không dùng 100 ảnh test** để tránh rò rỉ | `src/tune.py` |
| 2.5 | **Kinh nghiệm bảo vệ ý tưởng** | Ảnh đầu ra trước/sau, chú thích công thức | `docs/algorithm_detail.md` |

**Điểm phản biện thuộc về người này:** "Vì sao fusion theo μ cục bộ?", "Vì sao unsharp không làm nhiễu giả?", "Tham số tìm trên tập nào, có bị rò rỉ không?"

---

### 👤 Người 3 — *Lê Hoàng Nam* · **Đo chỉ số, Thực nghiệm & Báo cáo**

| # | Nhiệm vụ | Cụ thể | Sản phẩm cần nộp |
|---|---|---|---|
| 3.1 | Xây **bộ đo 4 chỉ số** khớp bảng thầy | `src/metrics.py` — **đã xong & đã kiểm chứng** | `src/metrics.py` |
| 3.2 | Xây **hệ đo z̄ + xếp hạng** | `src/evaluate.py` — tự tính μ,σ trên tập thuật toán, xuất bảng + biểu đồ | `src/evaluate.py` |
| 3.3 | **Chạy thực nghiệm đầy đủ** 100 ảnh test, seed=42, ≥30 lần chạy lặp để báo cáo ổn định (như thầy làm với AWF) | Tạo `results/metrics_final.json` + bảng LaTeX/Markdown | `results/` |
| 3.4 | **Đối chiếu với bảng thầy** | Điền cột Input/CLAHE/AGCWD/RRM/SDD của nhóm cạnh cột của thầy; giải thích mọi sai lệch | `docs/RESULTS_FINAL.md` §4.5 |
| 3.5 | **Bảng, biểu đồ** (Hình 2 của thầy): thanh z̄, hộp 4 chỉ số, ảnh so sánh trực quan trước/sau | matplotlib | `results/figures/` |
| 3.6 | **Viết báo cáo + slide trình bày phần thực nghiệm** (10–12 slide) | Bố cục: bài toán → dữ liệu → phương pháp → thực nghiệm → kết quả → phản biện | `docs/report.md`, `docs/SLIDES.md` |

**Điểm phản biện thuộc về người này:** "Vì sao đo no-reference?", "Đo lặp lại 30 lần có cần thiết?", "Sai lệch với bảng thầy do đâu?"

---

## 6. TIẾN ĐỘ (gợi ý timeline)

| Tuần | Người 1 | Người 2 | Người 3 | Cả nhóm |
|---|---|---|---|---|
| 1 | Đọc 3 bài báo, viết `papers_review.md` | Cài 4 baseline | Hoàn thiện `metrics.py` (đã xong) | Họp kick-off, chốt ý tưởng |
| 2 | Lý thuyết 4 chỉ số + ý tưởng cải tiến (`report.md`, `ablation.md`) | Cài LAG-Fusion + đối chiếu AWF qua bảng thầy | `evaluate.py` + chạy thử | Review chéo code |
| 3 | Hiệu chỉnh tham số (grid search) | Chạy 100 ảnh × 30 seed | Đối chiếu bảng thầy | Chốt số liệu |
| 4 | Làm slide lý thuyết | Vẽ sơ đồ thuật toán | Làm slide thực nghiệm | Viết báo cáo |
| 5 | Rà soát báo cáo | Rà soát thuật toán | Rà soát số liệu | **Nộp + chuẩn bị phản biện** |

---

## 7. CẤU TRÚC PROJECT

```
XLA_LOL2026/
├── data/
│   ├── Low/     (100 ảnh Input thiếu sáng)
│   └── High/    (100 ảnh GT tham chiếu — chỉ dùng để minh hoạ, KHÔNG dùng để tối ưu)
├── src/
│   ├── metrics.py        # 4 chỉ số no-reference (đã khớp bảng thầy)
│   ├── algorithms.py     # CLAHE, AGCWD, RRM, SDD + LAG-Fusion
│   ├── evaluate.py       # chạy + z̄ + xếp hạng
│   └── tune.py           # tối ưu hoá tham số
├── docs/
│   ├── papers_review.md  # Người 1 (R1)
│   ├── report.md/RESULTS_FINAL.md  # lý thuyết 4 chỉ số + đối chiếu (Người 1, 3)
│   ├── algorithm_detail.md # Người 2
│   ├── SLIDES.md/THUYET_TRINH.md  # slide + phản biện (cả nhóm)
│   └── REVIEW_VA_KE_HOACH_SUA.md  # rà soát + kế hoạch sửa
└── results/
    ├── metrics_*.json
    ├── ablation.json / ablation.md  # bằng chứng cải tiến từng bước
    └── figures/
```

---

## 8. CÂU HỎI PHẢN BIỆN DỰ KIẾN & CÁCH TRẢ LỜI

| Câu hỏi | Trả lời chuẩn bị |
|---|---|
| Vì sao dùng chỉ số no-reference? | Cuộc thi đánh giá bằng 4 chỉ số no-reference, không dùng GT → đúng yêu cầu thi. Với bài báo, ta vẫn có thể báo cáo thêm PSNR/SSIM với GT để kiểm chứng. |
| Tăng MLI có tốt không? | MLI chỉ một phần; phải cân bằng với CI/E/AG qua z̄. Ảnh sáng hết sẽ mất chi tiết (E, AG giảm). |
| CI cao có nghĩa là tốt? | CI bị "đánh lừa" khi cắt chén (slide Bài 2). Vì vậy luôn báo cáo kèm E và AG. |
| AG tăng do nhiễu chứ? | Đúng — slide Bài 2: nhiễu muối làm G tăng 35%. Vì vậy dùng bilateral/median nhẹ + kiểm tra trực quan. |
| Sao không dùng học sâu? | Cần dữ liệu train (689 ảnh có GT), thời gian huấn luyện lớn, và rủi ro overfit; hướng lai ghép cho z̄ cao hơn với ít rủi ro hơn — đúng lựa chọn thầy đưa ra. |
| Cải tiến ở đâu so với AWF? | (i) fusion theo độ sáng cục bộ thay vì cố định, (ii) unsharp mask tối ưu AG, (iii) chroma boost cân bằng màu, (iv) tham số tối ưu hoá có hệ thống. |
| Có bị rò rỉ (leakage) không? | Tham số tìm trên **30 ảnh mẫu của tập Train** (689 ảnh có sẵn); báo cáo trên **Test 100 ảnh**; GT chỉ dùng để chọn tham số, không dùng trong thuật toán. |
| Reproducible không? | Có `seed`, lưu `metrics_*.json`, script chạy 1 lệnh. |

---

## 9. CHECKLIST BÀI NỘP

- [ ] Mỗi thành viên có ≥1 phần rõ ràng trong báo cáo (R5)
- [ ] Trích dẫn ≥3 bài báo thật từ IEEE/ScienceDirect/Springer, có DOI (R1)
- [ ] Nêu rõ hướng nghiên cứu đã chọn & lý do (R2)
- [ ] Thuật toán **đã cải tiến so với bản gốc**, có mô tả khác biệt (R3)
- [ ] Bảng so sánh 4 chỉ số + z̄ + xếp hạng, có cột của thầy để đối chiếu
- [ ] Biểu đồ Hình 2 (thanh z̄) + ảnh trực quan trước/sau
- [ ] Chạy lặp (tất định → SD = 0), báo cáo mean ± SD trung thực
- [ ] **z̄_C = +1,7124 > AWF (+0,6836) cùng quần thể, thắng cả 4 baseline ở cả 4 chỉ số**
- [ ] Slide trình bày + tài liệu tự vấn đáp phản biện
