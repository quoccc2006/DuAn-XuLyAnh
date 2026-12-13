# TÓM TẮT BÀI BÁO — Nhiệm vụ R1 của đề thi

> Khung 5 dòng theo đúng slide Bài 0 của giảng viên:
> **(i)** Bài toán · **(ii)** Đầu vào / Đầu ra · **(iii)** Sơ đồ khối · **(iv)** Kết quả & độ đo · **(v)** Demo
>
> Nhiệm vụ của **Người 1**. Nguồn tra cứu: IEEE Xplore · ScienceDirect · SpringerLink.

---

## ① W. Yang, W. Wang, H. Huang, S. Wang, J. Liu, *Sparse Gradient Regularized Deep Retinex Network for Robust Low-Light Image Enhancement* — IEEE Transactions on Image Processing, 30:2072–2086, 2021 · https://doi.org/10.1109/TIP.2021.3050850

**(i) Bài toán.** Phục hồi ảnh thiếu sáng dựa trên mô hình Retinex, dùng mạng học sâu tách lớp chiếu sáng/phản xạ với ràng buộc theo tín hiệu, chống khuếch đại nhiễu và lệch màu.

**(ii) Đầu vào / Đầu ra.**
- Đầu vào: ảnh RGB thiếu sáng.
- Đầu ra: ảnh tăng cường (illumination đã kéo giãn + reflectance đã khử nhiễu).
- Đây là bài **giới thiệu bộ dữ liệu LOL-v2** (real + synthetic) mà cuộc thi dùng.

**(iii) Sơ đồ khối.** SGM-Net (tách cấu trúc) → tách illumination/reflectance → Enhance-Net (kéo giãn illumination) + Restore-Net (khử nhiễu reflectance).

**(iv) Kết quả & độ đo.** Đánh giá bằng PSNR, SSIM, cùng các độ đo tri giác trên bộ LOL và LOL-v2 (689 cặp train / 100 cặp test, 600×400).

**(v) Demo.** Mã nguồn và dữ liệu: `github.com/flyywh/CVPR-2020-Semi-Low-Light`.

> **Liên quan tới nhóm:** đây là **nguồn gốc của bộ dữ liệu** LOL-v2-real mà cuộc thi sử dụng.

---

## ② S.-C. Huang, F.-C. Cheng, Y.-S. Chiu, *Efficient Contrast Enhancement Using Adaptive Gamma Correction With Weighting Distribution* — IEEE Transactions on Image Processing, 22(3):1032–1041, 2013 · https://doi.org/10.1109/TIP.2012.2226047

**(i) Bài toán.** Cải thiện ảnh thiếu sáng bằng **biến đổi gamma thích nghi** (AGCWD), khắc phục hạn chế của gamma cố định và cân bằng histogram toàn cục.

**(ii) Đầu vào / Đầu ra.**
- Đầu vào: ảnh (bài gốc dùng kênh sáng; nhóm dùng trên kênh $L$ của CIELAB).
- Đầu ra: ảnh đã hiệu chỉnh độ sáng, giữ cấu trúc cục bộ.

**(iii) Sơ đồ khối.**
```
Ảnh vào → histogram pdf → trọng số w_i = pdf_i/(pdf_i+1)
        → CDF trọng số → hàm gamma g_i → LUT → áp dụng cho ảnh
```

**(iv) Kết quả & độ đo.** Đánh giá bằng chất lượng thị giác và các chỉ số tương phản/độ sáng; vượt các phương pháp gamma cố định và HE.

**(v) Demo.** Bài báo IEEE Xplore (không có repo chính thức; nhóm tự cài đặt).

> **Liên quan tới nhóm:** AGCWD là **một trong 4 baseline** của thầy; nhóm dùng làm nhánh gamma trong LAG-Fusion (đã bị tối ưu tắt, `gmix=0`). Lưu ý: bài gốc có nhiều biến thể công thức mapping → cài đặt khác nhau cho giá trị khác nhau.

---

## ③ S. Zuiderveld, *Contrast Limited Adaptive Histogram Equalization* — Graphics Gems IV, Academic Press, 1994

**(i) Bài toán.** Khắc phục hiện tượng **cháy ảnh** khi cân bằng histogram cục bộ trên ảnh có vùng tập trung mức sáng nhỏ.

**(ii) Đầu vào / Đầu ra.** Ảnh 8-bit → ảnh 8-bit đã cân bằng tương phản cục bộ, **có giới hạn độ tăng**.

**(iii) Sơ đồ khối.**
```
Ảnh → chia tile (tileGridSize) → cân bằng histogram từng tile
     → giới hạn bằng clipLimit → nội suy (bilinear) giữa các tile
```

**(iv) Kết quả & độ đo.** So sánh trực quan + độ đồng nhất, độ tương phản, trung bình cường độ.

**(v) Demo.** Triển khai trong **OpenCV** (`cv2.createCLAHE`) và **ImageMagick** (`-clahe`).

> **Liên quan tới nhóm:** CLAHE là **thành phần cốt lõi** của LAG-Fusion; nhóm hiệu chỉnh `clipLimit=8`, `tileGridSize=2×2`.

---

## ④ M. Li, J. Liu, W. Yang, X. Sun, Z. Guo, *Structure-Revealing Low-Light Image Enhancement Via Robust Retinex Model* — IEEE Transactions on Image Processing, 27(6):2828–2841, 2018

**(i) Bài toán.** Tăng cường ảnh thiếu sáng **có nhiễu** bằng mô hình Retinex bền vững (thêm bản đồ nhiễu).

**(ii) Đầu vào / Đầu ra.** Ảnh thiếu sáng nhiễu → ảnh tăng cường đã khử nhiễu.

**(iii) Sơ đồ khối.** Tối ưu: $\arg\min\, \|R\circ L - I\|^2 + \beta\|\nabla L\|_1 + \omega\|\nabla R - G\|^2$.

**(iv) Kết quả & độ đo.** Đánh giá trên PSNR, SSIM, LOE và độ đo tri giác.

**(v) Demo.** Bài báo (không có repo chính thức).

> **Liên quan tới nhóm:** đây là **RRM** — một trong 4 baseline của thầy. Cài đặt của nhóm lệch so với bảng thầy (xem `docs/RESULTS_FINAL.md` §4.5–4.6).

---

## ⑤ Hao et al., *Low-Light Image Enhancement With Semi-Decoupled Decomposition* — IEEE Transactions on Multimedia, 2020 · https://doi.org/10.1109/TMM.2020.2969790

**(i) Bài toán.** Tăng cường ảnh thiếu sáng bằng tách Retinex **bán tách rời** (semi-decoupled).

**(ii) Đầu vào / Đầu ra.** Ảnh thiếu sáng → ảnh tăng cường.

**(iii) Sơ đồ khối.** Illumination ước lượng dần bằng mô hình Gaussian Total Variation; reflectance ước lượng đồng thời, khử nhiễu.

**(iv) Kết quả & độ đo.** Đánh giá trên nhiều bộ công khai bằng các độ đo khách quan + chủ quan.

**(v) Demo.** `github.com/hanxuhfut/Code`.

> **Liên quan tới nhóm:** đây là **SDD** — một trong 4 baseline của thầy.

---

## ⑥ (Bổ sung) C. Chen, Q. Chen, J. Xu, V. Koltun, *Learning to See in the Dark*, CVPR 2018 · https://arxiv.org/abs/1805.01934

**(i) Bài toán.** Phục hồi ảnh thiếu sáng từ raw bằng mạng FCN đầu-cuối.

**(ii) Đầu vào / Đầu ra.** Ảnh raw short-exposure → ảnh sáng.

**(iii) Sơ đồ khối.** Raw Bayer → đóng gói kênh → mạng U-Net → ảnh sáng.

**(iv) Kết quả & độ đo.** PSNR/SSIM trên bộ SID (See-in-the-Dark).

**(v) Demo.** `github.com/cchen156/Learning-to-See-in-the-Dark` (TensorFlow).

> **Liên quan tới nhóm:** phương pháp học sâu cùng chủ đề mà nhóm tham khảo. **Không phải nguồn của LOL-v2** (bộ SID khác LOL-v2).

---

## ⑦ (Bổ sung) R. C. Gonzalez & R. E. Woods, *Digital Image Processing*, 4th ed., Pearson, 2018

Cơ sở lý thuyết cho biến đổi điểm, histogram, lọc không gian và các công thức MLI/CI/E/AG của đề thi.

---

## Tổng hợp: bảng so sánh 5 bài báo

| # | Bài báo | Năm | Nguồn | Phương pháp | Độ đo | Vai trò với nhóm |
|---|---|---|---|---|---|---|
| ① | Yang et al., *Sparse Gradient Regularized Deep Retinex* | 2021 | IEEE TIP | Retinex học sâu | PSNR, SSIM | **Nguồn dữ liệu** LOL-v2-real |
| ② | Huang et al., *Efficient Contrast Enhancement... AGCWD* | 2013 | IEEE TIP | Gamma thích nghi | Contrast, sáng | **Baseline AGCWD** + nhánh gamma |
| ③ | Zuiderveld, *CLAHE* | 1994 | Graphics Gems IV | Cân bằng histogram giới hạn | Uniformity, Contrast | **Baseline CLAHE** + thành phần cốt lõi |
| ④ | Li et al., *Robust Retinex Model* | 2018 | IEEE TIP | Retinex bền vững | PSNR, SSIM, LOE | **Baseline RRM** |
| ⑤ | Hao et al., *Semi-Decoupled Decomposition* | 2020 | IEEE TMM | Retinex bán tách rời | Obj + subj | **Baseline SDD** |
| ⑥ | Chen et al., *Learning to See in the Dark* | 2018 | CVPR | CNN (U-Net) | PSNR, SSIM | Phương pháp học sâu tham khảo (bộ SID) |
| ⑦ | Gonzalez & Woods | 2018 | Pearson | Giáo trình | Công thức gốc | **Công thức gốc** 4 chỉ số |

*(AWF là mốc chuẩn của giảng viên nhưng không công bố bài báo/mã nguồn công khai.)*

---

## Checklist R1 cho nhóm

- [x] ≥ 3 bài báo từ IEEE / ScienceDirect / Springer ✔ (đã có 7)
- [x] Tóm tắt theo đúng khung 5 dòng của slide Bài 0 ✔
- [x] Nêu rõ **mối liên hệ** giữa từng bài báo và phương pháp của nhóm ✔
- [x] Ghi nhận **giới hạn** (AWF không có mã nguồn; AGCWD nhiều phiên bản) ✔
- [x] Chèn link DOI / URL chính thức vào báo cáo mục Tài liệu tham khảo ✔
- [ ] Mỗi thành viên **thuộc lòng** phần trình bày về bài báo của mình
