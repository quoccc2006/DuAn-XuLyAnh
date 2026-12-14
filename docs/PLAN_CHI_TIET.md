# KẾ HOẠCH CHI TIẾT — CUỘC THI XỬ LÝ ẢNH 2026
## Tăng cường chất lượng ảnh thiếu sáng (LOL-v2-real)

> Tài liệu này là bản điều phối chi tiết cho **nhóm 3 người**.
> Mọi mục đều gắn với yêu cầu cụ thể trong đề thi (R1–R7) để đối chiếu khi thầy phản biện.

---

## PHẦN A — NHỮNG GÌ ĐỀ THI YÊU CẦU (checklist đối chiếu)

| Mã | Yêu cầu trong đề thi | Nơi thực hiện | Người chịu trách nhiệm |
|---|---|---|---|
| R1 | Tra cứu khoa học trên ScienceDirect / SpringerLink / IEEE Xplore | `docs/papers_review.md` | **N1** |
| R2 | Chọn hướng: Retinex · Histogram/Gamma · học sâu · **lai ghép & tối ưu hoá** | Mục 4 báo cáo | **N1 + N2** |
| R3 | **Bắt buộc có cải tiến riêng** — không sao chép 100% thuật toán gốc | Mục 4.2–4.3 báo cáo | **N2** |
| R4 | Được dùng AI hỗ trợ code, nhưng phải hiểu thuật toán | Toàn bộ báo cáo + phản biện | **Cả 3** |
| R5 | Mỗi thành viên phụ trách một việc cụ thể | Mục 6 báo cáo + Phần C dưới | **Cả 3** |
| R6 | Phải vượt CLAHE, AGCWD, RRM, SDD; vị trí do z̄ quyết định | `results/metrics_final.json` | **N3** |
| R7 | Đánh giá bằng 4 chỉ số no-reference MLI, CI, E, AG | `src/core.py` | **N3** |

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
| B12 | **Viết bài báo 3 bài báo** | ⬜ **N1** | `docs/papers_review.md` |
| B13 | **Kiểm chứng tất định**: chạy lặp `seeds.py` → SD = 0 (thuật toán không có thành phần ngẫu nhiên). Không so với 30 seed của thầy (AWF có yếu tố ngẫu nhiên) | ✅ xong | `results/metrics_seeds.json` (SD = 0 — thuật toán tất định) |
| B14 | **Đọc & hiểu code thuật toán, chuẩn bị phản biện** | ⬜ **N2** | `docs/algorithm_detail.md` |
| B15 | **Chạy lại toàn bộ, kiểm tra tái lập** | ⬜ **Cả 3** | `docs/REVIEW_VA_KE_HOACH_SUA.md` (kế hoạch) |

---

## PHẦN C — CHIA ĐỀU CÔNG VIỆC CHO 3 NGƯỜI

> Nguyên tắc: mỗi người **sở hữu trọn vẹn** một phần, không có phần "chung" mà không ai chịu trách nhiệm.

---

### 👤 NGƯỜI 1 — *Khảo sát bài báo & Cơ sở lý thuyết*
**Trách nhiệm chính: R1 (tra cứu khoa học) + toàn bộ phần lý thuyết**

| # | Việc | Cụ thể | Sản phẩm | Thời lượng |
|---|---|---|---|---|
| 1.1 | Đọc **≥ 3 bài báo** từ IEEE/ScienceDirect/Springer | ① Yang et al., IEEE TIP 2021 (nguồn dữ liệu) ② Huang et al., AGCWD, IEEE TIP 2013 ③ Zuiderveld, CLAHE ④ Li et al., RRM, IEEE TIP 2018 ⑤ Hao et al., SDD, IEEE TMM 2020 | `docs/papers_review.md` | 2 ngày |
| 1.2 | Tóm tắt **5 dòng** mỗi bài theo đúng khung slide Bài 0 | (i) bài toán (ii) đầu vào/ra (iii) sơ đồ khối (iv) kết quả & độ đo (v) demo | `docs/papers_review.md` | 1 ngày |
| 1.3 | Viết lại **lý thuyết 4 chỉ số** từ slide Bài 2 + đề thi | µ, σ², H, G; giải thích vì sao đo trên kênh L CIELAB (có bằng chứng khớp bảng thầy) | `docs/report.md` §3.6 | 1,5 ngày |
| 1.4 | Viết phần **công thức z̄ + cách xếp hạng + thang điểm** | Chứng minh μ,σ tính trên tập thuật toán (không tính Input) | `docs/report.md` §3.7 + `RESULTS_FINAL.md` §2 | 0,5 ngày |
| 1.5 | Đề xuất **ý tưởng cải tiến** (đọc bảng thầy, tìm điểm yếu) | Phân tích: mỗi baseline mạnh ở chỉ số nào, yếu ở chỉ số nào → khoảng trống "làm sắc nét" | `docs/report.md` §4.1 + `results/ablation.md` | 1 ngày |
| 1.6 | Làm **slide phần lý thuyết** (8–10 slide) | Tăng cường vs khôi phục · miền không gian vs tần số · 4 chỉ số · z̄ · điểm yếu baseline | `docs/SLIDES.md` slide 5–11 | 1,5 ngày |

**🎤 Phần trình bày:** Slide 1–10 (mở đầu, lý thuyết, bài báo) — khoảng **8 phút**.

**❓ Câu hỏi phản biện thuộc về N1:**
- *"Vì sao chọn hướng lai ghép mà không chọn học sâu?"* → Cần dữ liệu train 689 ảnh có GT, thời gian huấn luyện lớn, rủi ro overfit, và hướng lai ghép cho z̄ cao hơn với rủi ro thấp hơn — đúng lựa chọn thầy đưa ra trong đề.
- *"z̄ tính thế nào, μ/σ lấy từ đâu?"* → Từ tập 5 thuật toán so sánh (không tính Input), phân phối chuẩn; nhóm đã tái lập khớp bảng thầy trong ±0,0002.
- *"Bài báo bạn đọc có phải hướng của nhóm không?"* → Nhóm chọn hướng lai ghép, dùng AGCWD + CLAHE làm hai thành phần, nên phải đọc cả hai bài gốc.

---

### 👤 NGƯỜI 2 — *Cài đặt thuật toán & Thiết kế cải tiến*
**Trách nhiệm chính: R3 (cải tiến riêng) + toàn bộ phần thuật toán**

| # | Việc | Cụ thể | Sản phẩm | Thời lượng |
|---|---|---|---|---|
| 2.1 | **Đọc hiểu & giải thích từng dòng code thuật toán** | `src/algorithms.py`, `src/core.py` — hiểu rõ từng bước, không chỉ chạy được | `docs/algorithm_detail.md` | 2 ngày |
| 2.2 | Viết **đặc tả thuật toán LAG-Fusion** từng bước 1–7 | Kèm công thức và giải thích vì sao mỗi bước tồn tại | `docs/algorithm_detail.md` | 1,5 ngày |
| 2.3 | Giải thích **cơ chế fusion** | Vì sao trọng số theo μ cục bộ? Vì sao vùng tối lấy gamma, vùng sáng lấy CLAHE? | `docs/algorithm_detail.md` | 1 ngày |
| 2.4 | Chứng minh **bước khử nhiêu bảo toàn cạnh** là cần thiết | Dùng `src/noise_check.py`: AG ↑ do nhiễu ⇒ σ nhieû ↑, corrGrad ↓. Trích dẫn cảnh báo "nhiễu làm G tăng 35%" ở slide Bài 2 | `docs/algorithm_detail.md` | 1 ngày |
| 2.5 | Chạy **tối ưu hoá tham số** trên tập Train | `src/tune.py` (tọa độ), `src/tune2.py` (đa mục tiêu: z̄ + corrGrad) | `results/tune_final.json` | 1 ngày |
| 2.6 | Vẽ **sơ đồ khối thuật toán** | Sơ đồ 7 bước (dùng cho slide + báo cáo) | `docs/algorithm_detail.md` | 0,5 ngày |
| 2.7 | Làm **slide phần thuật toán** (8–10 slide) | Kiến trúc, từng bước, công thức, so sánh với gốc | `docs/SLIDES.md` slide 12–20 + `docs/algorithm_detail.md` | 1,5 ngày |

**🎤 Phần trình bày:** Slide 11–20 (thuật toán) — khoảng **9 phút**.

**❓ Câu hỏi phản biện thuộc về N2:**
- *"Vì sao fusion theo μ cục bộ?"* → Vì ảnh thiếu sáng có độ sáng không đồng đều; phương pháp đơn lẻ áp dụng một quy tắc cho toàn ảnh sẽ nâng vùng đã sáng (mất chi tiết) hoặc bỏ vùng tối. Ước lượng μ bằng Gauss σ=30 cho phép chuyển mượt.
- *"Unsharp mask không làm nhiễu giả sao?"* → Đúng, và đây là lý do nhóm thêm bước lọc bảo toàn cạnh **trước** khi làm nét, đồng thời báo cáo σ nhiễu, corrGrad và AG tách vùng cạnh/phẳng. Kết quả trung thực: AG ở vùng cạnh cao nhất (0,4053) nhưng corrGrad (0,782) thấp hơn CLAHE.
- *"Tham số tìm trên tập nào? Có rò rỉ không?"* → Tập Train có **689 ảnh**; tối ưu coordinate descent trên **30 ảnh mẫu**; GT chỉ dùng để **chọn tham số** trên tập train, không dùng trong thuật toán xử lý ảnh; 100 ảnh test chỉ dùng để báo cáo lần cuối.
- *"Cải tiến của nhóm ở chỗ nào so với AWF?"* → (i) fusion theo độ sáng cục bộ thay vì trọng số cố định, (ii) unsharp mask có bước khử nhiễu bảo toàn cạnh, (iii) kéo giãn theo phân vị thay vì min/max, (iv) tăng cường chroma quanh trục trung tính, (v) tham số tối ưu có hệ thống trên tập train.

---

### 👤 NGƯỜI 3 — *Đo chỉ số, Thực nghiệm & Báo cáo*
**Trách nhiệm chính: R6 + R7 (đo lường, thực nghiệm, báo cáo)**

| # | Việc | Cụ thể | Sản phẩm | Thời lượng |
|---|---|---|---|---|
| 3.1 | Chạy **đánh giá đầy đủ 100 ảnh**, seed=42 | `python src/evaluate.py --seed 42 --tag final` | `results/metrics_final.json` | 0,5 ngày |
| 3.2 | Chạy lặp kiểm chứng tất định (thuật toán không ngẫu nhiên → SD = 0) | `python src/seeds.py 30` | `results/metrics_seeds.json` | 0,5 ngày |
| 3.3 | Lập **bảng so sánh 3 cột**: Input / cài đặt của nhóm / bảng chuẩn của thầy | Giải thích **mọi** sai lệch bằng lý do kỹ thuật | `docs/RESULTS_FINAL.md` §4.5 | 1,5 ngày |
| 3.4 | Kiểm chứng **công thức z̄** từ bảng thầy | Bảng z̄ của nhóm vs của thầy (AWF +1,4477 vs +1,4479 …) | `docs/RESULTS_FINAL.md` §2 | 0,5 ngày |
| 3.5 | Sinh **biểu đồ** (Hình 2 của thầy + hộp chỉ số + radar + so sánh trực quan) | `python src/figures.py`, `python src/visual.py` | `results/figures/*.png` | 1 ngày |
| 3.6 | Viết **báo cáo** (mục 1–6, kết luận, tài liệu tham khảo) | Bám khung báo cáo đã dựng | `docs/report.md` | 2 ngày |
| 3.7 | Làm **slide phần thực nghiệm** (8–10 slide) | Bảng, biểu đồ, ảnh so sánh, phân tích điểm yếu | `docs/SLIDES.md` slide 21–29 | 1,5 ngày |

**🎤 Phần trình bày:** Slide 21–32 (thực nghiệm, kết luận) — khoảng **9 phút**.

**❓ Câu hỏi phản biện thuộc về N3:**
- *"Vì sao dùng chỉ số no-reference?"* → Đề thi quy định 4 chỉ số no-reference để đánh giá công bằng giữa các nhóm (mỗi nhóm một thuật toán, không cùng ảnh GT trong thi). Nhóm vẫn báo cáo thêm PSNR/SSIM với GT ở mục tham khảo để kiểm chứng.
- *"Sai lệch với bảng thầy do đâu?"* → Vì AWF không công bố mã nguồn, mỗi bài báo gốc có nhiều phiên bản cài đặt (ví dụ AGCWD còn 2 công thức mapping), nên giá trị phụ thuộc cài đặt. Nhóm chọn **bảng chuẩn của giảng viên làm tham chiếu xếp hạng** — đúng như đề thi — và báo cáo thêm cột của nhóm để minh bạch.
- *"Chạy 30 seed có cần thiết?"* → Thuật toán của nhóm **tất định** nên lặp lại cho kết quả y hệt (SD = 0). Đây **không phải** bằng chứng ổn định như 30 lần chạy độc lập của thầy với AWF (AWF có yếu tố ngẫu nhiên); nhóm không so sánh hai điều này.
- *"Chỉ số nào nhóm thắng, chỉ số nào thua?"* → Nêu thẳng: thắng rõ ở MLI, E, AG; CI thấp hơn AGCWD — và giải thích đánh đổi này là hợp lý.

---

## PHẦN C — PHÂN CÔNG 3 NGƯỜI (BẢN CHỐT · AI CŨNG TRA CỨU, CŨNG HIỂU CODE)

> Nguyên tắc: **mỗi người có đúng 1 thuật toán chủ trì + 1 bài báo + 1 phần nội dung + 1 file code + 1 câu phản biện**, cộng thêm **1 lần giải thích chéo code của người khác**. Không ai "chỉ làm slide"; nhưng khi thầy hỏi chỉ có **1 người chủ trì trả lời**, hai người kia bổ sung.

| | **N1** | **N2** | **N3** |
|---|---|---|---|
| **Thuật toán chủ trì** | CLAHE + AGCWD (histogram/gamma) | **LAG-Fusion** (unsharp + bilateral + chroma) | RRM + SDD (Retinex) |
| **Tra cứu (bài báo)** | Zuiderveld 1994 + Huang 2013 | Yang 2021 (LOL-v2) + slide Bài 2 | Li 2018 + Hao 2020 |
| **Nội dung chính** | Lý thuyết 4 chỉ số + z̄ (slide 5–11) | Pipeline + ablation + giải thích code (slide 12–20, 26b) | Bảng kết quả + figures + chống nhiễu (slide 21–28) |
| **File code chủ trì** | `src/core.py` (metrics + z̄) | `src/algorithms.py::m_lagfusion` + `src/ablation.py` | `src/evaluate.py` + `src/noise_check.py` |
| **Câu phản biện chính** | "z̄ tính sao? quần thể nào so được với 1,4479?" | "gmix=0 thì fusion còn không? cải tiến riêng ở bước nào?" | "AG cao có phải nhiễu? corrGrad 0,723?" |
| **Giải thích chéo** | 1 dòng trong `m_lagfusion` | 1 dòng trong `metrics_from_L` | 1 dòng trong `m_rrm`/`m_sdd` |

**Phần nhẹ nhất (dành cho người đang rà soát):** N3 — số liệu đã có sẵn trong `results/table_final.md`, `results/ablation.md`, chỉ cần đọc to + chỉ vào biểu đồ.

### Lịch luyện 3 buổi (mỗi buổi ~40 phút)
1. **Đọc chéo code:** mỗi người phản biện 1 dòng code của người kia (mở `src/algorithms.py` + `src/core.py`, chỉ tay đọc to).
2. **Nối tiếp thuyết trình:** N1 8 phút → N2 9 phút → N3 8 phút, không nhìn tài liệu.
3. **Phản biện chéo:** N1 hỏi N2, N2 hỏi N3, N3 hỏi N1 — mỗi người trả lời cả câu của mình lẫn câu người khác.

### 🤝 PHẦN CHUNG (làm cùng nhau, nhưng có người chịu trách nhiệm chính)

| Việc | Người phụ trách | Ghi chú |
|---|---|---|
| Chạy lại toàn bộ pipeline từ đầu, kiểm tra tái lập | **N3** (kiểm) + N1, N2 (đối chiếu) | `docs/REVIEW_VA_KE_HOACH_SUA.md` Bước 1–3 |
| Luyện tập phản biện: mỗi người trả lời câu hỏi của người khác | **Cả 3** | Đổi chéo vai trò |
| Làm slide & đồng bộ nội dung | **N1** (Bài 0, đề thi, lý thuyết) | Duy trì 1 file `docs/SLIDES.md` |
| Đóng gói, nộp, in báo cáo | **N2** (đóng gói) | Kiểm tra đủ file bắt buộc |

---

## PHẦN D — TIẾN ĐỘ (5 tuần)

| Tuần | N1 | N2 | N3 | Cả nhóm | Cổng kiểm tra |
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
