# KẾ HOẠCH CHI TIẾT — CUỘC THI XỬ LÝ ẢNH 2026
## Tăng cường chất lượng ảnh thiếu sáng (LOL-v2-real)

> Tài liệu này là bản điều phối chi tiết cho **nhóm 3 người**.
> Mọi mục đều gắn với yêu cầu cụ thể trong đề thi (R1–R7) để đối chiếu khi thầy phản biện.

---

## PHẦN A — NHỮNG GÌ ĐỀ THI YÊU CẦU (checklist đối chiếu)

| Mã | Yêu cầu trong đề thi | Nơi thực hiện | Người chịu trách nhiệm |
|---|---|---|---|
| R1 | Tra cứu khoa học trên ScienceDirect / SpringerLink / IEEE Xplore | `docs/papers_review.md` | **Hải** |
| R2 | Chọn hướng: Retinex · Histogram/Gamma · học sâu · **lai ghép & tối ưu hoá** | Mục 4 báo cáo | **Hải + Quyết** |
| R3 | **Bắt buộc có cải tiến riêng** — không sao chép 100% thuật toán gốc | Mục 4.2–4.3 báo cáo | **Quyết** |
| R4 | Được dùng AI hỗ trợ code, nhưng phải hiểu thuật toán | Toàn bộ báo cáo + phản biện | **Cả 3** |
| R5 | Mỗi thành viên phụ trách một việc cụ thể | Mục 6 báo cáo + Phần C dưới | **Cả 3** |
| R6 | Phải vượt CLAHE, AGCWD, RRM, SDD; vị trí do z̄ quyết định | `results/metrics_final.json` | **Quốc** |
| R7 | Đánh giá bằng 4 chỉ số no-reference MLI, CI, E, AG | `src/core.py` | **Quốc** |

**Điều kiện để đạt Hạng A (≥ 8,5 điểm):** vượt mốc AWF (z̄ > 1,45) **và** vượt cả CLAHE, AGCWD, RRM, SDD.

---

## PHẦN B — NHỮNG GÌ ĐÃ KHỞI SÁNG SẴN (giúp nhóm tiết kiệm thời gian)

| # | Hạng mục | Trạng thái | Ghi chú |
|---|---|---|---|
| B1 | Trích xuất dữ liệu LOL-v2 (689 train + 100 test) | ✅ xong | `src/extract.py` → `data/Low`, `data/High`, `data/Train/*` |
| B2 | Bộ đo 4 chỉ số khớp **tuyệt đối** bảng thầy | ✅ xong | `src/core.py` → `src/metrics.py` |
| B3 | Tái lập công thức z̄ của thầy (sai số ≤ 0,0002) | ✅ xong | `src/core.py::zbar_A` |
| B4 | Cài đặt 4 baseline + MSRCR | ✅ xong | `src/algorithms.py` |
| B5 | Thuật toán đề xuất LAG-Fusion (7 bước) | ✅ xong | `src/algorithms.py::m_lagfusion` |
| B6 | Bộ đo bổ trợ PSNR/SSIM | ✅ xong | `src/quality.py` |
| B7 | Hệ đo + xếp hạng + xuất bảng | ✅ xong | `src/evaluate.py` |
| B8 | Tối ưu hoá tham số trên tập Train (tọa độ, đa mục tiêu) | ✅ xong | `src/tune.py`, `src/tune2.py` |
| B9 | Sinh biểu đồ (z̄, hộp chỉ số, radar) | ✅ xong | `src/figures.py` |
| B10 | Ảnh so sánh trực quan | ✅ xong | `src/visual.py` |
| B11 | Kiểm tra nhiễu vs chi tiết thật (phản biện) | ✅ xong | `src/noise_check.py` |
| B12 | **Viết bài báo 3 bài báo** | ⬜ **Hải** | `docs/papers_review.md` |
| B13 | **Kiểm chứng tất định**: chạy lặp `seeds.py` → SD = 0 (thuật toán không có thành phần ngẫu nhiên). Không so với 30 seed của thầy (AWF có yếu tố ngẫu nhiên) | ✅ xong | `results/metrics_seeds.json` (SD = 0 — thuật toán tất định) |
| B14 | **Đọc & hiểu code thuật toán, chuẩn bị phản biện** | ⬜ **Quyết** | `docs/algorithm_detail.md` |
| B15 | **Chạy lại toàn bộ, kiểm tra tái lập** | ⬜ **Cả 3** | `docs/REVIEW_VA_KE_HOACH_SUA.md` (kế hoạch) |

---

## PHẦN C — AI LÀM THUẬT TOÁN NÀO (BẢN CHỐT · ĐỌC LÀ HIỂU)

> **Quốc · Quyết · Hải** — mỗi người có **1 thuật toán chủ trì + 1 bài báo + 1 phần nội dung + 1 file code + 1 câu phản biện**, cộng thêm **1 lần giải thích chéo code của người khác**. Khi thầy hỏi chỉ có 1 người chủ trì trả lời, 2 người kia bổ sung.

### 1. Câu trả lời ngắn gọn: người nào làm thuật toán nào

| Người | Thuật toán chịu trách nhiệm | Tên hàm trong code | Việc chính |
|---|---|---|---|
| **Hải** | **CLAHE + AGCWD** (cân bằng histogram / gamma) | `m_clahe_L` (`algorithms.py:91`), `m_agcwd` (`algorithms.py:106`) + bộ đo `core.py` | Lý thuyết 4 chỉ số, z̄, tra cứu Zuiderveld 1994 + Huang 2013, slide 5–11 |
| **Quyết** | **LAG-Fusion — thuật toán đề xuất của nhóm** (CLAHE → stretch → bilateral → unsharp → chroma) | `m_lagfusion` (`algorithms.py:197–242`), `ablation.py` | Viết/sửa code, tối ưu tham số, giải thích từng dòng, slide 12–20 + 26b |
| **Quốc** | **RRM + SDD** (Retinex) — *phần nhẹ nhất* | `m_rrm` (`algorithms.py:132`), `m_sdd` (`algorithms.py:152`); `evaluate.py`, `noise_check.py` | Chạy đánh giá, đọc bảng `results/table_final.md`, biểu đồ, chống nhiễu, slide 21–28 |

> **AWF** không có code riêng — nhóm dùng **bảng chuẩn của thầy** (`core.py:16–24`) làm mốc. **MSRCR** có trong `registry()` nhưng không đưa vào bảng z̄ (đề chỉ quy định 4 baseline + AWF).

### 2. Ma trận đầy đủ

| | **Hải** | **Quyết** | **Quốc** |
|---|---|---|---|
| Thuật toán chủ trì | CLAHE + AGCWD | **LAG-Fusion** (đề xuất) | RRM + SDD |
| Bài báo tra cứu | Zuiderveld 1994 + Huang 2013 | Yang 2021 (LOL-v2) + slide Bài 2 | Li 2018 + Hao 2020 |
| Nội dung chính | Lý thuyết 4 chỉ số + z̄ | Pipeline + ablation + giải thích code | Bảng kết quả + figures + chống nhiễu |
| File code chủ trì | `src/core.py` (metrics + z̄) | `src/algorithms.py::m_lagfusion` + `src/ablation.py` | `src/evaluate.py` + `src/noise_check.py` |
| Câu phản biện chính | "z̄ tính sao? quần thể nào so được với 1,4479?" | "gmix=0 thì fusion còn không? cải tiến riêng ở bước nào?" | "AG cao có phải nhiễu? corrGrad 0,723?" |
| Giải thích chéo | 1 dòng trong `m_lagfusion` | 1 dòng trong `metrics_from_L` | 1 dòng trong `m_rrm`/`m_sdd` |
| Phần trình bày | Slide 1–11 (~8 phút) | Slide 12–20, 26b (~9 phút) | Slide 21–28 (~8 phút) |

### 3. Việc chung (có người chịu trách nhiệm chính)

| Việc | Chính | Hỗ trợ |
|---|---|---|
| Chạy lại pipeline, kiểm tra tái lập | **Quốc** | Hải, Quyết đối chiếu |
| Luyện phản biện chéo | Cả 3 | Mỗi người hỏi người khác |
| Slide & đồng bộ nội dung | **Hải** | Quyết (thuật toán), Quốc (số liệu) |
| Đóng gói, nộp, in báo cáo | **Quyết** | Cả 3 kiểm tra |

### 4. Lịch luyện 3 buổi (mỗi buổi ~40 phút)

1. **Đọc chéo code:** mỗi người phản biện 1 dòng code của người kia (mở `src/algorithms.py` + `src/core.py`, chỉ tay đọc to).
2. **Nối tiếp thuyết trình:** Hải 8 phút → Quyết 9 phút → Quốc 8 phút, không nhìn tài liệu.
3. **Phản biện chéo:** Hải hỏi Quyết, Quyết hỏi Quốc, Quốc hỏi Hải — mỗi người trả lời cả câu của mình lẫn câu người khác.

---

## PHẦN D — TIẾN ĐỘ (5 tuần)

| Tuần | Hải | Quyết | Quốc | Cả nhóm | Cổng kiểm tra |
|---|---|---|---|---|---|
| **1** | 1.1, 1.2 (3 bài báo) | 2.1 (đọc code) | 3.1 (chạy đánh giá) | Họp kick-off, chốt hướng lai ghép | ⬜ R1 có 3 bài báo thật |
| **2** | 1.3, 1.4 (lý thuyết) | 2.2, 2.3 (đặc tả + fusion) | 3.2 (kiểm chứng tất định) | Review chéo, chốt bảng số liệu | ⬜ Bảng số liệu ổn định |
| **3** | 1.5 (ý tưởng) | 2.4, 2.5 (tối ưu) | 3.3, 3.4 (đối chiếu) | Chốt tham số cuối | ⬜ z̄ > 1,45 |
| **4** | 1.6 (slide lý thuyết) | 2.6, 2.7 (sơ đồ + slide) | 3.5 (biểu đồ) | Viết báo cáo | ⬜ Slide 1 lần |
| **5** | Rà soát lý thuyết | Rà soát thuật toán | Rà soát số liệu + 3.6 | **Nộp + luyện phản biện** | ⬜ Checklist đầy đủ |

---

## PHẦN E — CHECKLIST BÀI NỘP

**Nội dung bắt buộc**
- [ ] Mỗi thành viên có ≥ 1 phần rõ ràng trong báo cáo *(R5)*
- [ ] Trích dẫn **≥ 3 bài báo thật** từ IEEE / ScienceDirect / Springer *(R1)*
- [ ] Nêu rõ hướng nghiên cứu & lý do chọn *(R2)*
- [ ] Mô tả **cải tiến** so với bản gốc, có so sánh song song *(R3)*
- [ ] Bảng 4 chỉ số + z̄ + xếp hạng, **có cột của giảng viên để đối chiếu**
- [ ] Biểu đồ z̄ (Hình 2) + ảnh so sánh trực quan
- [ ] Chạy lặp (tất định → SD = 0), báo cáo trung thực
- [ ] **z̄_C = +1,7124 > AWF (+0,6836) cùng quần thể** và thắng cả 4 baseline ở cả 4 chỉ số *(R6)*
- [x] **LAG-Fusion hạng 1 khi xếp hạng trên code nhóm (+1,9275)** sau khi cài lại RRM/SDD bám mô hình gốc
- [ ] Thảo luận điểm yếu + phòng vệ phản biện
- [ ] Slide trình bày + tài liệu tự vấn đáp

**Tài liệu kỹ thuật**
- [ ] `README.md` — mô tả cách chạy
- [ ] `requirements.txt`
- [ ] `src/` — mã nguồn có docstring tiếng Việt
- [ ] `results/` — JSON + hình
- [ ] `docs/` — báo cáo, slide script, đối chiếu

---

## PHẦN F — NHỮNG PHÁT HIỂN QUAN TRỌNG ĐÃ CÓ (dùng để trả lời phản biện)

| # | Phát hiện | Giá trị |
|---|---|---|
| F1 | Bộ đo 4 chỉ số của giảng viên = kênh **L của CIELAB**, với **CI = σ_L/100** và **AG tính trên L quy đổi [0,255] rồi /255** | Khớp bảng "Input" của thầy **tuyệt đối** (0,0500 / 0,0443 / 4,5533 / 0,0129) |
| F2 | Công thức z̄ của thầy: μ, σ tính trên **tập 5 thuật toán so sánh, không tính Input**, phân phối chuẩn | Tái lập khớp: AWF +1,4477 vs +1,4479; AGCWD +0,4828 vs +0,4826; SDD −0,5665 vs −0,5666; CLAHE −0,5685 vs −0,5687; RRM −0,7954 vs −0,7952 |
| F3 | **Điểm yếu chung của mọi baseline: AG rất thấp** (SDD 0,0240, RRM 0,0207) | Chính là khoảng trống mà LAG-Fusion nhắm tới bằng unsharp mask |
| F4 | `clipLimit` của CLAHE tăng 2 → 32 làm AG nhảy 0,0093 → 0,13+ | Hiệu chỉnh tham số đơn giản đã là cải tiến đáng kể |
| F5 | Unsharp mask trên ảnh nhiễu làm **AG tăng do nhiễu** (σ nhiễu 52,7; corrGrad với GT chỉ 0,540) | Cùng cảnh báo ở slide Bài 2 ("nhiễu làm G tăng 35%") → nhóm thêm bước **lọc bảo toàn cạnh** trước khi làm nét |
| F6 | Bảng chuẩn của thầy **không tái lập tuyệt đối** khi cài lại từ bài báo gốc (sai 10–35%) | Vì AWF không công bố mã nguồn và mỗi bài gốc có nhiều phiên bản → nhóm dùng **bảng của giảng viên làm tham chiếu xếp hạng** (đúng đề thi) và báo cáo thêm cột của nhóm để minh bạch |
| F7 | Tối ưu tham số trên **30 ảnh mẫu** của tập Train (689 ảnh có sẵn), **không dùng GT trong thuật toán**, test chỉ dùng để báo cáo | Tránh rò rỉ dữ liệu — trả lời trực tiếp câu hỏi phản biện |
| F8 | **BUG đã phát hiện & sửa trong quá trình làm**: tham số `denoise`, `dsigma`, `pct` bị mất khi truyền từ file JSON vào hàm xử lý → đánh giá cuối khác với thuật toán thật | Nhóm đã sửa và **tái tối ưu lại toàn bộ** (`src/tune2.py` → `src/evaluate.py` dùng chung `make_proposed`) → kết quả cuối z̄_C = **+1,7124**, AG_edge cao nhất, hạng 1 trên code nhóm (+1,9275) |
| F9 | Nhóm tự kiểm tra bằng `src/noise_check.py`: AG tách vùng cạnh/phẳng của GT | PROPOSED có **AG_edge cao nhất** (0,4053) ⇒ phần lớn mức tăng AG ở vùng cạnh. Nhưng AG_flat (0,0862) vẫn cao hơn baseline (RRM 0,0063) và corrGrad (0,782) thấp hơn Input/CLAHE — báo cáo trung thực |
| F11 | **RRM/SDD đã được cài lại bám mô hình gốc** (Retinex tách illumination/reflectance + khử nhiễu) | Trước: RRM quá sáng (MLI 0,55), SDD tối hơn Input. Sau: SDD MLI 0,19, RRM MLI 0,13 → **LAG-Fusion hạng 1 trên chính code nhóm** (+1,9275) |
| F10 | **Quần thể chuẩn hoá z̄**: ngưỡng AWF +1,4479 chỉ có nghĩa trong bảng 5 pp của thầy | PROPOSED: +2,9398 (quần thể A), +1,7861 (B, không có AWF), **+1,7124** (C, 6 pp, AWF = +0,6836) — kết luận Hạng A không đổi ở cả ba |
