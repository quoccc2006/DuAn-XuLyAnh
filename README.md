# Tăng cường chất lượng ảnh thiếu sáng — Cuộc thi Xử lý ảnh 2026

**Học phần:** Xử lý ảnh số — Trường Đại học Thủy Lợi
**Giảng viên hướng dẫn:** TS. Đinh Phú Hùng — Khoa Công nghệ thông tin
**Dữ liệu:** LOL-v2-real (Yang et al., IEEE TIP 2021) — 100 ảnh test, 600×400

---

## Kết quả nhanh

| Phương pháp | MLI | CI | E | AG | z̄ |
|---|---|---|---|---|---|
| AWF *(mốc chuẩn giảng viên)* | 0,3317 | 0,1963 | 7,2184 | 0,1052 | +1,4479 |
| **LAG-Fusion (đề xuất)** | **0,3831** | **0,2999** | **7,5346** | **0,1581** | **+2,9398** |

→ Thắng AWF ở **cả 4/4 chỉ số**.

**z̄ phải đọc theo đúng quần thể chuẩn hoá** (xem `docs/RESULTS_FINAL.md` §2):

| Quần thể chuẩn hoá | PROPOSED | AWF |
|---|---|---|
| Bảng cố định của thầy (5 pp) — `z̄_A` | +2,9398 | +1,4479 |
| 4 baseline của thầy + PROPOSED (không có AWF) — `z̄_B` | +1,7861 | *(không có trong quần thể)* |
| Đủ 6 phương pháp (5 pp thầy + PROPOSED) — `z̄_C` | **+1,7124** | +0,6836 |

→ Chỉ hàng đầu và hàng cuối so sánh được với AWF; hàng giữa chỉ dùng để xếp hạng nội bộ.

**Lưu ý minh bạch:** khi xếp hạng trên *chính code của nhóm* cho 5 phương pháp (sau khi cài lại RRM/SDD bám mô hình gốc), LAG-Fusion **đứng hạng 1** (+1,9275) trước SDD (−0,17), CLAHE (−0,52), AGCWD (−0,58), RRM (−0,65). Xếp hạng của cuộc thi dùng bảng chuẩn của thầy; nhóm báo cáo thêm con số này (`docs/RESULTS_FINAL.md` §4.6).

→ PSNR: cao nhất thuộc về SDD (14,29 dB); LAG-Fusion 14,01 dB.

---

## Cài đặt

```bash
pip install -r requirements.txt
python src/extract.py     # trich xuat du lieu tu LOL-v2.zip
```

---

## Chạy lại toàn bộ

```bash
# 1. Toi uu tham so tren TAP TRAIN (khong dung GT, khong dung tap test)
python src/tune.py 30 5          # toi uu don muc tieu: zbar
python src/tune2.py 25 4         # toi uu da muc tieu: zbar + corrGrad  <-- KHUYEN

# 2. Danh gia day du tren 100 anh test
python src/evaluate.py --seed 42 --tag final

# 3. Kiem chung tinh chat tat dinh (chay lap SD = 0)
python src/seeds.py 30

# 4. Sinh bieu do
python src/figures.py --tag final

# 5. Anh so sanh truc quan
python src/visual.py --idx 3 25 60 88

# 6. Kiem tra nhiieu vs chi tiet that (phan bien)
python src/noise_check.py
```

---

## Cấu trúc

```
XLA_LOL2026/
├── data/
│   ├── Low/            100 anh test (Input)
│   ├── High/           100 anh test (GT)
│   └── Train/          689 anh train (Low + High) - dung de toi uu tham so
├── src/
│   ├── core.py         chuyen doi mau, 4 chi so, z-score, bang chuan cua thay
│   ├── metrics.py      wrapper cho 4 chi so (tuong thich)
│   ├── algorithms.py   CLAHE, AGCWD, MSRCR, RRM, SDD + LAG-Fusion (de xuat)
│   ├── quality.py      PSNR / SSIM (do chat luong tham chieu)
│   ├── extract.py      trich xuat du lieu tu zip
│   ├── tune.py         toi uu tham so (coordinate descent)
│   ├── tune2.py        toi uu da muc tieu (zbar + corrGrad)
│   ├── evaluate.py     danh gia + xep hang + bang markdown
│   ├── seeds.py        kiem chung tat dinh (chay lap, tong hop mean +- SD)
│   ├── figures.py      sinh bieu do
│   ├── visual.py       sinh anh so sanh truc quan
│   └── noise_check.py  kiem tra nhieu vs chi tiet that
├── docs/
│   ├── report.md            bao cao
│   ├── RESULTS_FINAL.md     ket qua thuc nghiem day du
│   ├── PLAN_CHI_TIET.md     ke hoach chi tiet + chia cong viec 3 nguoi
│   ├── SLIDES.md            script thuyet trinh + chuan bi phan bien
│   └── papers_review.md     (N1) tom tat 3 bai bao
└── results/
    ├── metrics_final.json
    ├── metrics_seeds.json
    ├── tune_final.json
    ├── table_final.md
    └── figures/*.png
```

---

## Thuật toán đề xuất — LAG-Fusion

**L**ocal **A**daptive **G**amma + **F**usion, trên kênh $L$ của CIELAB:

1. CIELAB: tách $L$, $a$, $b$
2. CLAHE cục bộ trên $L$ (`clipLimit = 8`, `tileGridSize = 2×2`)
3. Nhánh gamma thích nghi kiểu AGCWD (vùng tối) + fusion theo độ sáng cục bộ $\mu$ — *bộ tối ưu tự tắt: `gmix = 0`, nên ở bản tối ưu hai bước này KHÔNG chạy* (xem `docs/RESULTS_FINAL.md` §5)
4. Kéo giãn tương phản theo **phân vị** (3% – 97%)
5. **Lọc bảo toàn cạnh** (bilateral, $\sigma_s{=}30$) — loại nhiễu trước khi làm nét
6. **Unsharp mask**: $L_f = L_f + k\,(L_f - \mathrm{Gauss}(L_f, \sigma))$, $k{=}3$, $\sigma{=}0{,}6$
7. Tăng cường bão hoà chroma quanh trục $a=b$ (×1,15)

> **Cấu hình tối ưu thực thi:** CLAHE (tile 2×2, clip 8) → stretch 3–97% → bilateral → unsharp → chroma.
> Nhánh gamma/fusion vẫn có trong mã nguồn nhưng `gmix = 0` tắt nó.

**Tối ưu tham số:** coordinate descent trên 30 ảnh của tập Train, hàm mục tiêu $F = \bar z_B - \lambda\max(0, 0{,}80 - \text{corrGrad})$.
GT của **tập Train** được dùng để *chọn tham số* (đo corrGrad) — không dùng trong thuật toán xử lý ảnh, không dùng 100 ảnh test.

---

## Bốn chỉ số no-reference (khớp tuyệt đối bảng giảng viên)

Với $L \in [0,100]$ (kênh sáng CIELAB):

$$\text{MLI} = \frac{\mu_L}{100} \qquad
\text{CI} = \frac{\sigma_L}{100} \qquad
E = -\sum_{k=0}^{255} p_k \log_2 p_k \qquad
\text{AG} = \frac{1}{255\cdot MN}\sum \sqrt{G_x^2 + G_y^2}$$

Kiểm chứng trên dòng "Input" (100 ảnh):

| | MLI | CI | E | AG |
|---|---|---|---|---|
| Giảng viên | 0,0500±0,0314 | 0,0443±0,0286 | 4,5533±0,7764 | 0,0129±0,0067 |
| Nhóm | 0,0500±0,0314 | 0,0443±0,0286 | 4,5533±0,7764 | 0,0129±0,0067 |

---

## Phân công 3 thành viên

| Người | Phụ trách | Yêu cầu đề thi đáp ứng |
|---|---|---|
| **N1** | Khảo sát bài báo & cơ sở lý thuyết | R1 (tra cứu), R2 (chọn hướng) |
| **N2** | Cài đặt thuật toán & thiết kế cải tiến | R3 (cải tiến riêng) |
| **N3** | Đo chỉ số, thực nghiệm & báo cáo | R6, R7 (đánh giá, xếp hạng) |

Chi tiết: `docs/PLAN_CHI_TIET.md`
