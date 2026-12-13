# Ket qua danh gia - 100 anh test LOL-v2-real (seed=42)

## A. Chi so no-reference (4 chi so cua cuoc thi)

> Cot zbar_A: chuan hoa tren BANG CUA THAY (co AWF) -> so sanh duoc voi +1.4479.
> Cot zbar_B: chuan hoa tren [4 baseline + PROPOSED] (KHONG co AWF) -> chi de
> xep hang noi bo, KHONG so truc tiep voi +1.4479.
> Cot zbar_C: chuan hoa tren 6 pp (5 pp cua thay + PROPOSED) -> AWF va PROPOSED
> cung mot quan the, day la phep so sanh cong bang nhat.

| Phuong phap | MLI | CI | E | AG | zbar_A | zbar_B | zbar_C |
|---|---|---|---|---|---|---|---|
| **PROPOSED (LAG-Fusion)** | 0.3832±0.0717 | 0.3000±0.0252 | 7.5298±0.3231 | 0.1581±0.0837 | +2.9372 | +1.7858 | +1.7115 |
| AWF (moc chuan thay) | 0.3317 | 0.1963 | 7.2184 | 0.1052 | +1.4479 | — | +0.6845 |
| AGCWD (thay) | 0.2259 | 0.2085 | 6.8703 | 0.0793 | +0.4826 | — | -0.0186 |
| SDD (thay) | 0.2425 | 0.1192 | 6.5764 | 0.0240 | -0.5666 | — | -0.7323 |
| CLAHE (thay) | 0.1948 | 0.1273 | 6.4399 | 0.0647 | -0.5687 | — | -0.7522 |
| RRM (thay) | 0.2724 | 0.0922 | 6.2910 | 0.0207 | -0.7952 | — | -0.8929 |

## B. Cai dat cua nhom (de doi chieu)

| Phuong phap | MLI | CI | E | AG |
|---|---|---|---|---|
| Input | 0.0500±0.0312 | 0.0443±0.0284 | 4.5533±0.7725 | 0.0129±0.0067 |
| CLAHE | 0.1108±0.0503 | 0.0812±0.0364 | 5.5592±0.8677 | 0.0333±0.0166 |
| AGCWD | 0.1208±0.0766 | 0.1041±0.0623 | 5.0691±0.7850 | 0.0328±0.0168 |
| SDD | 0.1936±0.0612 | 0.0846±0.0276 | 6.1165±0.4217 | 0.0291±0.0113 |
| RRM | 0.1256±0.0509 | 0.0608±0.0274 | 5.5527±0.5219 | 0.0108±0.0038 |

## C. Do chat luong tham chieu (tham kho)

| Phuong phap | PSNR (dB) | SSIM |
|---|---|---|
| Input | 9.72 | 0.210 |
| CLAHE | 11.66 | 0.442 |
| AGCWD | 12.19 | 0.425 |
| SDD | 14.29 | 0.624 |
| RRM | 11.85 | 0.444 |
| PROPOSED | 14.00 | 0.433 |