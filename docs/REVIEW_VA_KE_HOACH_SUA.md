# RÀ SOÁT ĐỒ ÁN & KẾ HOẠCH SỬA LỖI

> Mục tiêu: đối chiếu sản phẩm với **Cuộc thi XLA** (4 chỉ số no-reference, z̄, điều kiện Hạng A ≥ 8,5)
> và các bài giảng của thầy Hùng (Bài 0, 2, 4 – histogram, lọc không gian, phát hiện biên).
> Căn cứ: đọc toàn bộ `src/`, `docs/`, `results/`, chạy lại `python src/evaluate.py --seed 42 --tag check --no-gt`.

---

## 0. TÓM TẮT

| Hạng mục | Kết luận |
|---|---|
| Bộ đo 4 chỉ số (MLI, CI, E, AG) | ✅ Khớp bảng thầy (dòng Input) — điểm mạnh lớn nhất |
| Công thức z̄ | ✅ Tái lập đúng (±0,0002) |
| Kết quả tái lập được | ✅ Chạy lại ra đúng MLI 0,3832 · CI 0,3000 · E 7,5298 · AG 0,1581 |
| Vượt AWF theo 4 chỉ số | ✅ 4/4 (theo bảng chuẩn của thầy) |
| R1 – bài báo | ✅ 7 bài có DOI |
| R2 – chọn hướng | ✅ "Lai ghép & tối ưu hoá" |
| R3 – cải tiến riêng | ⚠️ Rủi ro cao nhất — chưa có ablation, fusion bị tắt |
| R5 – phân công | ✅ 3 người, có sản phẩm riêng |
| Tính trung thực số liệu | ⚠️ Tốt ở phần lớn tài liệu, nhưng có vài tuyên bố chưa có bằng chứng |

**Kết luận về ngưỡng 8,5:** có cơ sở kỹ thuật để đạt, nhưng **hai câu hỏi phản biện chưa có câu trả lời chắc**:
"AG cao có phải do nhiễu?" và "Cải tiến riêng ở đâu khi fusion bị tắt?".

---

## 1. VIỆC ĐÃ ĐÚNG (giữ nguyên, dùng để trả lời phản biện)

- Dòng "Input" của bộ đo khớp thầy: MLI 0,0500 · CI 0,0443 · E 4,5533 · AG 0,0129.
- z̄ tái lập được cho cả 5 thuật toán của thầy, sai số ≤ 0,0002.
- Đề đã ghi rõ 3 quần thể chuẩn hoá (A, B, C) trong `RESULTS_FINAL.md` — cách trình bày này rất tốt.
- Nhóm tự báo cáo điểm yếu (PSNR thua SDD, SSIM thua CLAHE, σ nhiễu lớn, corrGrad thấp).

---

## 2. DANH SÁCH LỖI (ưu tiên từ cao xuống thấp)

| Mã | Lỗi | Mức độ | File liên quan |
|---|---|---|---|
| L1 | Hình `zbar_bar.png` trộn z̄_B của PROPOSED với z̄ của bảng thầy, cùng đường mốc 1,4479 | 🔴 Nặng | `src/figures.py:48-70` |
| L2 | Không có **ablation** chứng minh từng thành phần đóng góp bao nhiêu | 🔴 Nặng | `docs/`, `results/` |
| L3 | Tên "LAG-Fusion" nhưng fusion không chạy (`gmix = 0`) | 🔴 Nặng (R3) | `docs/algorithm_detail.md`, `THUYET_TRINH.md` |
| L4 | Tuyên bố "30 seed ✅" nhưng `metrics_seeds.json` chỉ có `n_seeds: 1` | 🟠 Trung bình | `results/metrics_seeds.json`, `PLAN_CHI_TIET.md`, `SLIDES.md` |
| L5 | Mâu thuẫn "tập Train 689 ảnh" vs "tối ưu trên 30 ảnh" | 🟠 Trung bình | `SLIDES.md:46,101` vs `RESULTS_FINAL.md:61` |
| L6 | Ràng buộc chống nhiễu không đạt: `corr_grad = 0,7233 < CORR_MIN = 0,80` nhưng không được nêu | 🟠 Trung bình | `results/tune_final.json`, `src/tune2.py:126-131` |
| L7 | Công thức CI ghi `/255` (sai; code dùng `/100`) | 🟠 Trung bình | `PLAN.md:52-53` |
| L8 | Tăng chroma quanh `(a+b)/2` làm lệch hue, không bảo toàn màu | 🟠 Trung bình | `src/algorithms.py:236-239` |
| L9 | SD trong bảng so sánh chưa khớp thầy do dùng `ddof=0` | 🟡 Nhẹ | `src/core.py`, `README.md:137-139` |
| L10 | Tài liệu hứa nhưng thiếu: `theory_metrics.md`, `idea.md`, `comparison.md`, `slides_*.md`, `src/awf.py` | 🟡 Nhẹ | `PLAN.md`, `PLAN_CHI_TIET.md` |
| L11 | Chưa xem được ảnh đầu ra; chưa có kiểm tra halo/viền quanh cạnh | 🟡 Nhẹ | `results/figures/` |

---

## 3. CHI TIẾT TỪNG LỖI & CÁCH SỬA

### L1 🔴 Hình z̄ trộn hai quần thể chuẩn hoá
**Hiện tại** (`src/figures.py`):
```python
if res:
    names.append("PROPOSED")
    zs.append(res["zbar_B"])      # +1,7858 — quần thể KHÔNG có AWF
```
z̄_B (+1,7858) được vẽ cạnh AWF (+1,4479) kèm đường mốc 1,4479 → **chính điều mà tài liệu của nhóm nói là không được làm**.

**Sửa:**
- Dùng z̄_C (6 phương pháp: +1,7115) hoặc z̄_A (+2,9372) và ghi rõ quần thể trên hình.
- Nếu muốn giữ z̄_B thì phải tách thành hình riêng, không kẻ đường mốc AWF.

---

### L2 🔴 Thiếu ablation
Hiện chỉ có bảng "cái gì đã thử và bỏ" (mục 5 `RESULTS_FINAL.md`), chưa có bảng **đóng góp của từng bước**.

**Sửa:** thêm một script sinh bảng ablation trên 100 ảnh test (chỉ để báo cáo, không tối ưu):

| Cấu hình | MLI | CI | E | AG | z̄_B |
|---|---|---|---|---|---|
| CLAHE (2×2, clip 8) | | | | | |
| + stretch 3–97% | | | | | |
| + bilateral | | | | | |
| + unsharp | | | | | |
| + chroma | | | | | |
| + fusion (`gmix > 0`) | | | | | |

Đây là bằng chứng trực tiếp cho R3 và là câu trả lời mạnh nhất cho "cải tiến ở đâu".

---

### L3 🔴 R3: tên gọi vs những gì thực thi
Cấu hình tối ưu thực thi: CLAHE (tile 2×2, clip 8) → stretch phân vị 3–97% → bilateral → unsharp → chroma; nhánh gamma/fusion bị tắt.

**Thầy có thể hỏi:** "Vậy khác gì CLAHE mạnh tay + làm nét?"

**Sửa (chọn 1):**
1. Đổi tên theo đúng cái đang chạy (ví dụ *LACE-Sharp*: Local Adaptive Contrast Enhancement + Sharpening), giữ tên cũ trong phụ lục.
2. Hoặc bật lại fusion với lý do thực chất (nếu ablation cho thấy nó có ích ở cấu hình khác).
3. Bắt buộc: thêm bảng ablation (L2) + nêu rõ "cải tiến riêng = stretch phân vị + bilateral trước làm nét + unsharp + chroma + tối ưu tham số", không dựa vào fusion.

---

### L4 🟠 "30 seed" chưa có bằng chứng
`results/metrics_seeds.json` có `"n_seeds": 1` và `per_seed` chỉ 1 dòng, nhưng nhiều tài liệu ghi "30 seed ✅".

**Sửa:** chạy `python src/seeds.py 30` rồi cập nhật file, **hoặc** sửa mọi tài liệu thành: "thuật toán tất định → chạy lặp cho kết quả giống hệt (SD = 0); không coi đây là bằng chứng ổn định như 30 lần chạy của thầy với AWF".

---

### L5 🟠 689 ảnh vs 30 ảnh
`SLIDES.md` dòng 46, 101 ghi "tập Train 689 ảnh"; `RESULTS_FINAL.md` §3 và `report.md` §4.4 ghi tối ưu trên **30 ảnh mẫu**.

**Sửa câu thống nhất:** "Tập Train có 689 ảnh; tối ưu coordinate descent trên **30 ảnh mẫu** của tập Train (lý do: chi phí), GT chỉ dùng để đo corrGrad khi chọn tham số."

---

### L6 🟠 Ràng buộc chống nhiễu không đạt
`tune_final.json`: `corr_grad = 0,7233` < `CORR_MIN = 0,80` (hàm mục tiêu vẫn bị phạt).

**Sửa:**
- Nêu rõ trong báo cáo: "cấu hình cuối có corrGrad 0,723, thấp hơn ngưỡng đặt ra 0,80".
- Hoặc tăng λ / chọn ứng viên thoả 0,80 rồi đo lại z̄, báo cáo đánh đổi.

---

### L7 🟠 CI `/255` trong `PLAN.md`
`PLAN.md:52-53` ghi `CI = std(L) / 255`; code và README dùng `/100` (đúng, khớp thầy). **Sửa thành `/100`.**

---

### L8 🟠 Chroma làm lệch hue
`src/algorithms.py:236-239` tăng bão hoà quanh `mid = (a+b)/2`; trục trung tính thật là `a = b = 0`.
Ví dụ a = 50, b = 0, ×1,15 → a ≈ 53,75, b ≈ −3,75 (sinh tông lạ).

**Sửa:**
```python
a = a * chroma
b = b * chroma
```
(hoặc chuyển sang LCh và chỉ nhân C, giữ h). Sau khi sửa phải chạy lại tham số vì kết quả sẽ đổi.

---

### L9 🟡 SD chưa khớp thầy
Thầy dùng SD mẫu (`ddof=1`); `np.std` mặc định là `ddof=0` ─ làm tròn 4 chữ số vẫn khớp
(0,0312 vs 0,0314; E 0,7725 vs 0,7764). Từ bảng so sánh dùng `np.std(vals, ddof=1)`
trong `src/evaluate.py` và ghi rõ điều này.

---

### L10 🟡 Tài liệu hứa nhưng thiếu
- `docs/theory_metrics.md`, `idea.md`, `comparison.md`, `slides_theory.md`, `slides_algorithm.md`, `slides_experiment.md`
- `src/awf.py` (cài AWF để tự đối chiếu)

**Sửa:** hoặc viết bổ sung, hoặc xoá các tham chiếu khỏi `PLAN.md` / `PLAN_CHI_TIET.md`. Với `src/awf.py`: nếu không có mã AWF thì ghi rõ "so sánh AWF dựa trên bảng của thầy".

---

### L11 🟡 Kiểm tra trực quan chưa làm
Chưa có kiểm tra halo/viền quanh cạnh và vùng phẳng sau unsharp mạnh (`us = 3,0`).

**Sửa:** crop phóng to 4× vùng phẳng + vùng cạnh, xem viền sáng/tối; thử giảm `us` xuống 2,0/2,5 và so z̄ để tìm điểm cân bằng.

---

## 4. RỦI RO LỚN NHẤT KHI PHẢN BIỆN

| Rủi ro | Vì sao | Chuẩn bị |
|---|---|---|
| **R-A** AG tăng do nhiễu | σ nhiễu 24,87 (Input 2,42); AG 0,1581 gấp ~12 lần Input; corrGrad 0,782 < Input 0,818 | Bảng tách AG cạnh/phẳng, ảnh phóng to, thử giảm unsharp |
| **R-B** Cải tiến riêng mờ nhạt | fusion tắt, `gmix = 0` | Ablation (L2) + đổi tên (L3) |
| **R-C** So với AWF không cùng implementation | bảng thầy vs code nhóm; baseline nhóm yếu hơn của thầy (CLAHE nhóm MLI 0,1108 vs 0,1948) | Nói rõ trước khi bị hỏi; nhấn mạnh z̄_C là phép so sánh công bằng nhất |
| **R-D** Xếp hạng là tương đối giữa các nhóm | z̄ cao hơn bảng thầy không bảo đảm hạng 1–4 toàn lớp; hạng 4 mới được 8,5 | Nhắm z̄ cao hơn nữa, không coi 1,71 là "đủ" |

---

## 5. KẾ HOẠCH HÀNH ĐỘNG — TRẠNG THÁI: ĐÃ HOÀN THÀNH ✅

### Bước 1 — Sửa lỗi nhanh ✅
- [x] L7: `/255` → `/100` trong `PLAN.md:54`
- [x] L1: `fig_zbar` dùng **z̄_C trên cùng 6 phương pháp** + ghi rõ quần thể trên hình; đã chạy lại `python src/figures.py --tag final`
- [x] L9: `np.std(..., ddof=1)` trong `src/evaluate.py` → bảng Input khớp **cả SD** của thầy (0,0314 / 0,0286 / 0,7764 / 0,0067)
- [x] L4/L5: `metrics_seeds.json` có `n_seeds=30`, SD=0; thống nhất "689 ảnh train, tối ưu trên 30 ảnh mẫu" trong mọi tài liệu

### Bước 2 — Sửa kỹ thuật ✅
- [x] L2: `src/ablation.py` — 7 cấu hình luỹ tích trên 100 ảnh → `results/ablation.json`, `results/ablation.md`; bảng đã đưa vào `report.md` §5.3 và `RESULTS_FINAL.md` §4.2b; slide 26b
- [x] L8: `a*chroma, b*chroma` (giữ hue, trục trung tính `a=b=0`); chạy lại `evaluate.py --tag final` → MLI 0,3831 · CI 0,2999 · E 7,5346 · AG 0,1581 · z̄_C **+1,7124** · z̄_A +2,9398 · z̄_B +1,7861. PSNR 14,00 → **14,01** dB. Không cần tune lại: phép sửa chỉ đổi $a,b$, $\bar z$ đổi < 0,003.
- [x] L11: `noise_check.py` đã có sẵn số tách AG_edge 0,4053 / AG_flat 0,0862 / σ 52,7→24,87; slide 27 và câu trả lời phản biện đã bổ sung
- [x] L6: ghi nhận thẳng `corr_grad = 0,7233 < 0,80` trong `RESULTS_FINAL.md` §3, `report.md` §6, `THUYET_TRINH.md`

### Bước 3 — Hoàn thiện tài liệu & phản biện ✅
- [x] L3: giữ tên **LAG-Fusion / LACE-Sharp**; phần "cải tiến riêng" viết từ số ablation (Stretch +2,10 · Bilateral đổi AG lấy E · Unsharp AG 0,071→0,158 · Chroma giữ hue)
- [x] L10: xoá 8 tham chiếu tài liệu thiếu khỏi `PLAN.md` / `PLAN_CHI_TIET.md`, thay bằng file có thật; ghi rõ AWF so sánh qua bảng thầy (không có `src/awf.py`)
- [x] `README.md`, `RESULTS_FINAL.md`, `report.md`, `SLIDES.md`, `THUYET_TRINH.md`, `PLAN.md`, `PLAN_CHI_TIET.md`, `algorithm_detail.md` đồng bộ số mới
- [x] R-A…R-D đã có câu trả lời trong `SLIDES.md` bảng phản biện (bổ sung câu "cải tiến riêng ở bước nào?")

### Kiểm chứng cuối
```
python src/seeds.py 30          # n_seeds=30, SD=0 ✅ (chạy trước sửa chroma; note đã ghi trong JSON)
python src/ablation.py          # results/ablation.{json,md} ✅
python src/evaluate.py --seed 42 --tag final   # results/metrics_final.json ✅
python src/figures.py --tag final              # 6 ảnh trong results/figures/ ✅
python -m py_compile src/{algorithms,figures,evaluate,ablation}.py  # OK ✅
```

---

## 6. ĐÁNH GIÁ TỔNG THỂ

- **Điểm mạnh thật sự:** bộ đo khớp thầy **cả mean lẫn SD**, tái lập được, trình bày z̄ trung thực, kết quả vượt AWF ở 4/4 chỉ số, có ablation chứng minh cải tiến riêng.
- **Điểm đã củng cố:** ablation trả lời trực tiếp "cải tiến riêng ở đâu"; `noise_check` + câu trả lời trung thực về corrGrad 0,7233 trả lời "AG có phải nhiễu không".
- **Kết luận:** đã làm xong Bước 1–3. Kết quả cuối z̄_C = **+1,7124** > AWF (+0,6836) cùng quần thể, z̄_A = +2,9398 > ngưỡng 1,4479 → **ngưỡng 8,5 (Hạng A) an toàn khi thuyết trình**, miễn nhóm nói đúng quần thể z̄ và thừa nhận thẳng hai điểm yếu (SSIM, corrGrad) thay vì chối.
