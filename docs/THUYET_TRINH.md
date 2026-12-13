# THUYẾT TRÌNH NHÓM — Cuộc thi Xử lý ảnh 2026
## Tăng cường chất lượng ảnh thiếu sáng trên LOL-v2-real

**Học phần:** Xử lý ảnh số · **GVHD:** TS. Đinh Phú Hùng · **Trường:** Đại học Thủy Lợi
**Dữ liệu:** LOL-v2-real (Yang et al., IEEE TIP 2021) — 100 ảnh test, 600×400

---

## 1. NHÓM ĐÃ LÀM GÌ (tóm tắt 30 giây)

1. **Dò ngược bộ đo của thầy**: xác định 4 chỉ số MLI/CI/E/AG được đo trên kênh **L của CIELAB** → khớp dòng "Input" của bảng chuẩn (0,0500 / 0,0443 / 4,5533 / 0,0129).
2. **Tái lập công thức z̄** của thầy (sai số ≤ 0,0002) → biết chính xác ngưỡng cần vượt.
3. **Đề xuất thuật toán LAG-Fusion** (CLAHE trên L + kéo giãn phân vị + lọc bảo toàn cạnh + unsharp mask + tăng chroma).
4. **Tối ưu tham số** trên tập Train (không dùng 100 ảnh test), có phạt corrGrad để chống nhiễu giả.
5. **Đo kết quả** 100 ảnh test và so với bảng chuẩn của thầy.

---

## 2. THUẬT TOÁN DÙNG LÀM GÌ

### LAG-Fusion (đề xuất của nhóm) — trên kênh $L$ của CIELAB

```
Ảnh thiếu sáng (BGR)
  │
  ├─(1) CIELAB: tách L (sáng), a, b (màu)
  ├─(2) CLAHE trên L   (clipLimit = 8, tile 2×2)
  ├─(3) Kéo giãn tương phản theo phân vị 3% – 97%
  ├─(4) Lọc bảo toàn cạnh (bilateral, σ = 30)   ← khử nhiễu TRƯỚC khi làm nét
  ├─(5) Unsharp mask: L + k(L − Gauss(L))       (k = 3, σ = 0,6)
  └─(6) Tăng bão hoà chroma quanh trục a = b (×1,15)
```

> **Thành thật khi phản biện:** thiết kế ban đầu có thêm nhánh gamma thích nghi (AGCWD) và fusion
> theo độ sáng cục bộ μ. Sau tối ưu hoá, bộ tối ưu **tắt** nhánh này (`gmix = 0`), nên ở bản tối ưu
> **fusion không chạy**. Nhóm trình bày đúng như vậy thay vì nói quá.

### Vì sao chọn hướng này (R2)
- Hướng thầy gợi ý: **lai ghép & tối ưu hoá** (như AWF).
- Không chọn học sâu: cần 689 ảnh train + GT, thời gian huấn luyện lớn, rủi ro overfit.

### Cải tiến riêng so với bản gốc (R3)
| Thành phần | Baseline gốc | Của nhóm |
|---|---|---|
| Miền xử lý | RGB/HSV | **chỉ kênh L của CIELAB** |
| Tương phản | CLAHE mặc định | **CLAHE tile 2×2 + kéo giãn phân vị 3–97%** |
| Làm nét | không có | **unsharp mask có khử nhiễu trước** |
| Màu | không có | **tăng chroma quanh trục trung tính** |
| Tham số | mặc định | **tối ưu coordinate descent** |

---

## 3. CÁC BƯỚC THUYẾT TRÌNH (phân công 3 người · 30 phút)

| Phần | Nội dung | Người | Thời gian |
|---|---|---|---|
| 1–4 | Mở đầu: bài toán, mục tiêu, yêu cầu đề thi | N1 | 4 phút |
| 5–11 | Lý thuyết: 4 chỉ số, z̄, CIELAB, 5 bài báo | N1 | 8 phút |
| 12–20 | Thuật toán LAG-Fusion: từng bước + tối ưu hoá | N2 | 9 phút |
| 21–28 | Thực nghiệm: bảng kết quả, biểu đồ, ảnh so sánh | N3 | 8 phút |
| 29 | Kết luận + điểm mạnh/yếu | Cả 3 | 1 phút |

**Thứ tự nói cho từng phần:**
1. **Đặt vấn đề**: ảnh thiếu sáng mất cả độ sáng, tương phản và chi tiết.
2. **Đo như thế nào**: 4 chỉ số no-reference + z̄ (μ, σ tính trên tập thuật toán so sánh, **không tính Input**).
3. **Làm gì**: sơ đồ LAG-Fusion ở trên, chỉ tay vào từng bước.
4. **Tham số tìm ở đâu**: tập Train, GT chỉ dùng để chọn tham số (corrGrad), **không dùng 100 ảnh test**.
5. **Kết quả**: bảng dưới đây.
6. **Kết luận**: thắng AWF ở 4/4 chỉ số; điểm yếu trung thực (SSIM, corrGrad, nhiễu).

---

## 4. KẾT QUẢ (100 ảnh test, seed 42)

| Phương pháp | MLI | CI | E | AG | z̄ (6 pp) |
|---|---|---|---|---|---|
| Input | 0,0500 | 0,0443 | 4,5533 | 0,0129 | — |
| AWF *(mốc chuẩn thầy)* | 0,3317 | 0,1963 | 7,2184 | 0,1052 | +0,6836 |
| AGCWD | 0,2259 | 0,2085 | 6,8703 | 0,0793 | −0,0186 |
| SDD | 0,2425 | 0,1192 | 6,5764 | 0,0240 | −0,7323 |
| CLAHE | 0,1948 | 0,1273 | 6,4399 | 0,0647 | −0,7522 |
| RRM | 0,2724 | 0,0922 | 6,2910 | 0,0207 | −0,8929 |
| **LAG-Fusion (nhóm)** | **0,3831** | **0,2999** | **7,5346** | **0,1581** | **+1,7124** |

**Đọc z̄ cho đúng** (điểm quan trọng nhất khi phản biện):
- +1,4479 là z̄ của AWF trong bảng 5 phương pháp của thầy.
- Trên **cùng 6 phương pháp** (thêm LAG-Fusion): nhóm **+1,7124** vs AWF **+0,6836** → so sánh công bằng nhất.
- Trên bảng cố định của thầy: nhóm +2,9398.
- Con số +1,7861 (4 baseline + nhóm, **không có AWF**) chỉ để xếp hạng nội bộ, **không so trực tiếp** với +1,4479.

**Chất lượng tham chiếu:** AG vùng cạnh **0,4053** (cao nhất), PSNR 14,01 dB (SDD cao nhất 14,29).
**Điểm yếu trung thực:** corrGrad 0,782 (thấp hơn CLAHE 0,846), σ nhiễu 24,87 (cao hơn CLAHE), SSIM 0,433 (thấp hơn CLAHE 0,442). Tham số tối ưu có `corr_grad = 0,7233` trên 30 ảnh train — **chưa đạt 0,80** như ngưỡng đặt ra; nếu thầy hỏi, trả lời thẳng: *"Đây là hạn chế của việc ưu tiên z̄"* rồi chỉ sang bước bilateral (σ 52,7 → 24,87) và AG vùng cạnh 0,4053 làm bằng chứng đã kiểm soát nhiễu.

---

## 5. ẢNH SO SÁNH TRỰC QUAN (LOL-v2)

![So sánh trực quan Input / CLAHE / AGCWD / RRM / LAG-Fusion / GT](../results/figures/visual_grid.png)

*Hàng trên → dưới: Input → CLAHE → AGCWD → RRM → LAG-Fusion → GT. Ảnh index 3, 25, 60, 88.*

Các biểu đồ khác trong `results/figures/`: `zbar_bar.png` (Hình 2 của thầy), `metrics_box.png`, `radar.png`, `scatter_mli_ag.png`.

---

## 6. CÂU HỎI PHẢN BIỆN & TRẢ LỜI NGẮN

| Câu hỏi | Trả lời |
|---|---|
| Vì sao no-reference? | Đề quy định 4 chỉ số no-reference; nhóm báo cáo thêm PSNR/SSIM để kiểm chứng. |
| z̄ tính thế nào? | $z_i = (x_i-\mu_i)/\sigma_i$, μ/σ trên tập thuật toán so sánh (không tính Input), $\bar z = \frac14\sum z_i$. |
| +1,7861 so với +1,4479 được không? | **Không** — khác quần thể. So công bằng: +1,7124 vs AWF +0,6836 trên cùng 6 phương pháp. |
| Tham số có rò rỉ test không? | Không: tối ưu trên tập Train; GT của Train chỉ để chọn tham số; test chỉ để báo cáo. |
| AG cao có phải nhiễu? | Đo tách vùng: AG vùng cạnh cao nhất (0,4053). Nhưng vùng phẳng vẫn cao hơn baseline và corrGrad thấp hơn CLAHE — nhóm không khẳng định "không nhiễu". |
| `gmix = 0` thì còn fusion không? | Ở bản tối ưu, fusion **không chạy**; thuật toán thực thi là CLAHE + stretch + bilateral + unsharp + chroma. |
| Nếu đo bằng code của nhóm cho cả 5 pp? | Sau khi cài lại RRM/SDD bám mô hình gốc: LAG-Fusion **hạng 1** (+1,9275), kế tiếp SDD −0,17, CLAHE −0,52, AGCWD −0,58, RRM −0,65. |
| Nhóm có dùng AI không? | Có, được thầy cho phép; nhóm hiểu từng bước và tự trình bày/phản biện. |

---

## 7. CHECKLIST TRƯỚC KHI TRÌNH BÀY

- [ ] Chạy lại `python src/evaluate.py --seed 42 --tag final` → khớp bảng §4
- [ ] Mở sẵn `results/table_final.md` và `results/figures/*.png`
- [ ] Mỗi người thuộc phần mình + trả lời chéo câu hỏi của người khác
- [ ] Thử demo 1 ảnh: `python src/visual.py --idx 3`
