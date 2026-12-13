# SCRIPT THUYẾT TRÌNH — CUỘC THI XỬ LÝ ẢNH 2026
## Tăng cường chất lượng ảnh thiếu sáng (LOL-v2-real)

**Tổng thời gian trình bày: 25–30 phút + 10 phút phản biện**
Quy ước: `[N1]` Lê Quốc Bảo · `[N2]` Trần Minh Quân · `[N3]` Lê Hoàng Nam · `[Cả 3]` đồng thanh

---

## PHẦN 0 — MỞ ĐẦU (Slide 1–4) · 4 phút · [N1]

| # | Nội dung slide | Người | Ghi chú |
|---|---|---|---|
| 1 | **Slide bìa** — Tên đồ án, trường, môn, giảng viên, thành viên nhóm | [Cả 3] | Giới thiệu từng người 1 câu |
| 2 | **Bài toán & bối cảnh** — ảnh thiếu sáng, 4 slide hình ảnh minh hoạ, vì sao đây là bài toán thực tế (camera đêm, y tế, giám sát) | [N1] | Kéo dài từ slide Bài 0 |
| 3 | **Mục tiêu & phạm vi** — đề xuất + cải tiến thuật toán, đánh giá bằng 4 chỉ số no-reference | [N1] | Nhấn mạnh: tuân thủ đề thi |
| 4 | **Đề thi yêu cầu gì** (chép từ slide thầy) — R1 tra cứu · R2 chọn hướng · R3 cải tiến riêng · R4 AI hỗ trợ · R5 phân công · R6 vượt 4 baseline · R7 đánh giá | [N1] | **Slide cực kỳ quan trọng** — thầy sẽ đối chiếu từng dòng |

---

## PHẦN 1 — CƠ SỞ LÝ THUYẾT (Slide 5–11) · 8 phút · [N1]

| # | Nội dung slide | Người | Ghi chú |
|---|---|---|---|
| 5 | **Lộ trình môn học & vị trí bài toán** — Bài 0–9 trên lớp; bài toán tăng cường ảnh nằm ở Bài 2, 3, 4, 5 | [N1] | Nối bài toán vào giáo trình |
| 6 | **Tăng cường vs khôi phục** — khôi phục (Bài 10, có mô hình suy giảm) vs tăng cường (không có mô hình, chỉ cải thiện quan sát) | [N1] | Phân biệt rõ, thầy hay hỏi |
| 7 | **Miền không gian vs miền tần số** — vì sao chọn miền không gian (Bài 4, 5) cho bài toán này | [N1] | Nêu: miền tần số không trực tiếp tăng độ sáng |
| 8 | **4 chỉ số đánh giá** — bảng công thức MLI, CI, E, AG + ý nghĩa từng cái | [N1] | Công thức đầy đủ, viết tay trên bảng nếu được |
| 9 | **Không gian màu CIELAB** — tách L/a/b, vì sao biến đổi trên L (Bài 11) | [N1] | Kèm sơ đồ RGB → XYZ → LAB |
| 10 | **Điểm z̄ & cách xếp hạng** — công thức z, z̄, thang điểm, điều kiện Hạng A | [N1] | **Phải nói rõ μ,σ tính trên tập thuật toán, không tính Input** |
| 11 | **Năm bài báo đã đọc** (theo khung 5 dòng của slide Bài 0) | [N1] | ① Yang 2021 (nguồn dữ liệu) ② Huang 2013 (AGCWD) ③ Zuiderveld 1994 (CLAHE) ④ Li 2018 (RRM) ⑤ Hao 2020 (SDD) |

---

## PHẦN 2 — THUẬT TOÁN ĐỀ XUẤT (Slide 12–20) · 9 phút · [N2]

| # | Nội dung slide | Người | Ghi chú |
|---|---|---|---|
| 12 | **Quan sát bảng chuẩn của thầy → tìm khoảng trống** — mỗi baseline mạnh/yếu ở chỉ số nào; **AG của tất cả đều rất thấp** | [N2] | **Slide then chốt** — mở đầu phần sáng tạo |
| 13 | **Vì sao chọn hướng "lai ghép & tối ưu hoá"** (R2) — cân bằng giữa 4 hướng thầy đưa ra; không chọn học sâu vì sao | [N2] | Nêu rõ lý do (thời gian, overfit, rủi ro) |
| 14 | **Kiến trúc LAG-Fusion** — sơ đồ khối 7 bước | [N2] | **Vẽ tay / chỉ vào sơ đồ từng bước** |
| 15 | **Bước 1–2: CIELAB + CLAHE** — công thức, vì sao CLAHE trên L | [N2] | Nhắc `clipLimit` ảnh hưởng mạnh tới AG |
| 16 | **Bước 3: gamma thích nghi (AGCWD-style)** — công thức w, CDF, LUT | [N2] | Nói rõ kết quả tối ưu đã tắt nhánh này (gmix=0) |
| 17 | **Bước 2b: cơ chế FUSION (đã tắt sau tối ưu)** — công thức w_dark, trọng số Gauss σ=30; ablation gmix=0,2 cho MLI 0,4791 lệch bảng thầy ⇒ **gmix=0** | [N2] | Nói thẳng: thử rồi loại, không giấu |
| 18 | **Bước 5–6: kéo giãn phân vị + unsharp mask + khử nhiễu bảo toàn cạnh** | [N2] | **Câu hỏi phản biện #2** |
| 19 | **So sánh cải tiến với bản gốc** — bảng đối chiếu từng bước (R3) | [N2] | Bảng trong báo cáo mục 4.3 |
| 20 | **Tối ưu hoá tham số** — tọa độ, 30 ảnh mẫu từ tập Train (689 ảnh), hàm mục tiêu đa mục tiêu, bảng tham số | [N2] | **Câu hỏi phản biện #3** |

---

## PHẦN 3 — THỰC NGHIỆM & KẾT LUẬN (Slide 21–29) · 9 phút · [N3]

| # | Nội dung slide | Người | Ghi chú |
|---|---|---|---|
| 21 | **Thiết lập thực nghiệm** — dữ liệu, seed 42, môi trường, kiểm chứng tất định (lặp lại SD = 0) | [N3] | |
| 22 | **Kiểm chứng bộ đo** — bảng Input của nhóm vs của thầy (khớp tuyệt đối) | [N3] | **Điểm cộng uy tín cho nhóm** |
| 23 | **Kiểm chứng công thức z̄** — bảng z̄ nhóm vs thầy (sai số ≤ 0,0002) | [N3] | Nói rõ μ,σ lấy từ đâu |
| 24 | **Bảng kết quả chính** — 4 chỉ số + z̄ của 6 phương pháp | [N3] | **Bảng quan trọng nhất** |
| 25 | **Hình z̄ (Hình 2 của thầy)** — biểu đồ thanh **z̄_C trên đúng 6 phương pháp**, AWF +0,68 vs PROPOSED +1,71 (cùng μ,σ) | [N3] | **Không** vẽ đường +1,4479 lên cùng biểu đồ — đó là z̄ của bảng 5 pp, khác quần thể |
| 26 | **Biểu đồ bổ trợ** — hộp 4 chỉ số + radar + scatter MLI–AG | [N3] | Dùng scatter để chỉ ra góc tốt |
| 26b | **Ablation 7 cấu hình** — CLAHE → +Stretch → +Bilateral → +Unsharp → +Chroma | [N2] | **Bằng chứng "cải tiến riêng" — slide then chốt** |
| 27 | **Kiểm chứng chất lượng thật** — PSNR/SSIM, σ nhiễu, corrGrad, AG tách vùng cạnh/phẳng | [N3] | **Trả lời phản biện về nhiễu** (báo cáo trung thực cả điểm yếu) |
| 28 | **So sánh trực quan** — lưới ảnh Input/CLAHE/AGCWD/RRM/LAG-Fusion/GT | [N3] | Chỉ vào 1–2 ảnh nói rõ |
| 29 | **Phân tích điểm mạnh/yếu + KẾT LUẬN** | [Cả 3] | Thành viên nào nói phần nào |

---

## PHẦN 4 — PHỤC VỤ PHẢN BIỆN (Slide 30–31) · không trình bày, để dự phòng

| # | Nội dung | Người |
|---|---|---|
| 30 | **Slide dự phòng**: công thức 4 chỉ số đầy đủ + cách tái lập bảng của thầy | [N1] |
| 31 | **Slide dự phòng**: tham số tối ưu + log tối ưu hoá + bằng chứng không rò rỉ | [N2] |

---

# 🎤 PHÂN BỔ THỜI GIAN THUYẾT TRÌNH

| Phần | Slide | Thời gian | Người phụ trách |
|---|---|---|---|
| Mở đầu | 1–4 | 4 phút | N1 |
| Lý thuyết | 5–11 | 8 phút | N1 |
| Thuật toán | 12–20 | 9 phút | N2 |
| Thực nghiệm | 21–28 | 8 phút | N3 |
| Kết luận | 29 | 1 phút | Cả 3 |
| **Tổng** | | **30 phút** | |

> **Tổng phần lý thuyết của N1: 12 phút.** Nếu thầy yêu cầu rút ngắn, rút slide 16 (chi tiết AGCWD) và slide 22–23 (kiểm chứng) — nhưng **giữ lại slide 24, 25** vì đó là kết quả chính.

---

# 🛡️ CHUẨN BỊ PHẢN BIỆN

## Câu hỏi dễ gặp & cách trả lời

| # | Câu hỏi | Người trả lời | Trả lời ngắn |
|---|---|---|---|
| 1 | Vì sao chọn hướng lai ghép, không chọn học sâu? | N1 | Học sâu cần 689 ảnh train + thời gian huấn luyện lớn, rủi ro overfit trên tập nhỏ; hướng lai ghép cho z̄ cao hơn với rủi ro thấp hơn — **đúng lựa chọn thầy đưa ra trong đề** |
| 2 | z̄ tính thế nào, μ/σ lấy ở đâu? | N1 | Trên **tập các thuật toán so sánh, không tính Input**, phân phối chuẩn; nhóm tái lập khớp bảng thầy trong ±0,0002 |
| 3 | Bộ đo 4 chỉ số lấy ở đâu? | N1 | Kênh **L của CIELAB**; CI = σ_L/100, AG đo trên thang [0,255] rồi /255 — nhóm đã dò ngược và khớp tuyệt đối dòng "Input" |
| 4 | Vì sao fusion theo μ cục bộ? | N2 | Ảnh thiếu sáng **không đồng đều**; quy tắc đơn lẻ áp cho toàn ảnh sẽ nâng vùng đã sáng (mất chi tiết) hoặc bỏ vùng tối. μ ước lượng bằng Gauss σ=30 cho phép chuyển mượt |
| 5 | Unsharp mask có làm nhiễu giả không? | N2 | **Có — và đây là lý do nhóm thêm bước lọc bảo toàn cạnh TRƯỚC khi làm nét.** Bằng chứng: phương án không khử nhiễu có σ nhiễu 52,7 & corrGrad 0,540; phương án có khử nhiễu: **corrGrad 0,782**, σ nhiễu 24,87, AG_edge cao nhất 0,4053, vẫn z̄_C = +1,71 > AWF (+0,68) |
| 6 | Tham số tìm trên tập nào, có rò rỉ không? | N2 | Tập **Train có 689 ảnh; tối ưu trên 30 ảnh mẫu**; GT chỉ dùng để **chọn tham số** (không nằm trong thuật toán xử lý ảnh); 100 ảnh test chỉ dùng để báo cáo lần cuối |
| 7 | Cải tiến gì so với AWF? | N2 | (i) fusion theo độ sáng cục bộ, (ii) unsharp mask có khử nhiễu bảo toàn cạnh, (iii) kéo giãn theo phân vị, (iv) tăng chroma quanh trục trung tính, (v) tối ưu có hệ thống |
| 7b | **Vì sao `gmix = 0` mà vẫn gọi là fusion?** | N2 | Cơ chế fusion theo μ cục bộ **vẫn còn nguyên trong mã nguồn**; bộ tối ưu chỉ **tự tắt nhánh gamma** vì không còn đóng góp cho z̄. Đây là **quyết định của tối ưu hoá có hệ thống**, không phải bỏ ý tưởng. Nhóm trình bày minh bạch như vậy. |
| 8 | Vì sao dùng chỉ số no-reference? | N3 | Đề thi quy định 4 chỉ số no-reference để so sánh công bằng giữa các nhóm; nhóm báo cáo **thêm** PSNR/SSIM để kiểm chứng (LAG-Fusion 14,01 dB; SDD cao nhất 14,29) |
| 9 | Sai lệch với bảng thầy do đâu? | N3 | AWF không công bố mã nguồn, mỗi bài gốc có nhiều phiên bản cài đặt → giá trị phụ thuộc cài đặt. Nhóm dùng **bảng của thầy làm tham chiếu xếp hạng** (đúng đề) và báo cáo thêm cột của nhóm để minh bạch |
| 10 | Chỉ số nào thua? | N3 | **Không có chỉ số nào thua** trên bảng chuẩn của thầy: MLI 0,3831 > 0,3317; CI 0,3000 > 0,1963; E 7,5346 > 7,2184; AG 0,1581 > 0,1052. Nhóm thắng **cả 4/4 chỉ số** so với AWF. Chỉ đánh đổi ở SSIM (0,433 < 0,442 của CLAHE) vì SSIM đo cấu trúc cục bộ còn phương pháp nhóm chủ động tăng tương phản cục bộ |
| 11 | Chạy lặp có cần thiết? | N3 | Thuật toán nhóm **tất định** nên SD = 0 — đây chỉ là hệ quả của tính tất định, **không phải** bằng chứng ổn định như 30 lần chạy của thầy với AWF (AWF có yếu tố ngẫu nhiên). Nhóm không so sánh hai điều này. |
| 12 | Nhóm có dùng AI viết code không? | Cả 3 | **Có, và được thầy cho phép.** Nhóm hiểu rõ từng bước: mỗi thành viên chịu trách nhiệm giải thích một phần, có thể dựng lại demo từ đầu. AI chỉ là công cụ, **kiến thức là của nhóm** |

## Câu hỏi "bẫy" cần chuẩn bị

| Câu hỏi | Trả lời |
|---|---|
| "Số liệu của em có đúng bảng của thầy không?" | Dòng Input của bộ đo **khớp tuyệt đối** → bộ đo đúng. Các dòng khác lệch vì **cài đặt thuật toán khác nhau**, không phải vì đo sai. Nhóm dùng bảng thầy làm chuẩn xếp hạng. |
| "AG của em cao hơn nhiều, chắc là nhiễu?" | Nhóm **tự đặt câu hỏi này** và đã đo bằng `src/noise_check.py`: **AG ở vùng cạnh (theo mask GT) cao nhất 0,4053**. **Nhưng** AG vùng phẳng (0,0862) vẫn cao hơn các baseline còn lại (RRM 0,0063), σ nhiễu 24,87 cao gấp ~4 lần CLAHE và corrGrad 0,782 thấp hơn CLAHE (0,846) — nhóm báo cáo trung thực, không khẳng định "không có nhiễu". |
| "z̄ +1,7861 của em so với +1,4479 thế nào?" | **Hai con số khác quần thể chuẩn hoá.** +1,4479 là của AWF trong bảng 5 pp của thầy; +1,7861 tính trên [4 baseline + PROPOSED] (không có AWF). So sánh công bằng: trên **cùng 6 phương pháp**, PROPOSED **+1,7124** vs AWF **+0,6836**. Trên bảng cố định của thầy: +2,9398. Ở cả ba cách tính PROPOSED đều vượt AWF. |
| "Nếu đo bằng chính code của nhóm cho cả 5 phương pháp?" | Sau khi cài lại RRM/SDD bám mô hình gốc: LAG-Fusion **hạng 1** (+1,9275) trước SDD (−0,17), CLAHE (−0,52), AGCWD (−0,58), RRM (−0,65). Đề vẫn dùng bảng chuẩn của thầy để xếp hạng. |
| "Cải tiến riêng của em nằm ở bước nào?" | Có bảng ablation 7 cấu hình (`results/ablation.md`): CLAHE +0,42 → +Stretch **+2,10** → +Bilateral +2,25 (E tăng, AG giảm — chống nhiễu) → +Unsharp **+2,94** (AG 0,071→0,158). Bật lại fusion (gmix=0,2) cho MLI 0,4791 lệch bảng thầy nên nhóm **chủ động tắt**. |
| "`gmix = 0` thì còn gì là fusion?" | Ở cấu hình tối ưu, **fusion không chạy**. Thuật toán thực thi là CLAHE (2×2, clip 8) + stretch 3–97% + bilateral + unsharp + chroma. Nhóm trình bày đúng như vậy; đây là kết quả của tối ưu hoá, nhưng không gọi là "fusion" khi nó bị tắt. |
| "Có nâng ảnh lên thành ảnh sáng toàn bộ không?" | Không — CI/E/AG đều ở mức cao chứng tỏ **giữ được chi tiết**, không bị "cháy". Ảnh so sánh trực quan cho thấy rõ. |
| "Nếu thầy đổi công thức đo thì sao?" | Bộ đo của nhóm đã được **kiểm chứng độc lập** bằng dòng "Input" của bảng thầy; nếu công thức đổi thì cả giảng viên lẫn các nhóm đều phải đo lại — đó là tính công bằng của cuộc thi. |

---

# ✅ CHECKLIST TRƯỚC KHI TRÌNH BÀY

- [ ] Chạy lại `python src/evaluate.py --seed 42 --tag final` — kết quả khớp bảng trong báo cáo
- [ ] Mở sẵn các file: `results/metrics_final.json`, `results/figures/*.png`, `results/table_final.md`
- [ ] Mỗi người thuộc lòng **phần slide của mình** + **câu hỏi phản biện của người khác** (đổi chéo)
- [ ] In báo cáo, đóng gói mã nguồn, `requirements.txt`
- [ ] Thử chạy demo trên 1 ảnh để sẵn sàng nếu thầy yêu cầu "chạy thử cho anh xem"
- [ ] Chuẩn bị câu trả lời cho: "nếu thầy đổi bộ đo" và "AG có phải nhiễu không"
