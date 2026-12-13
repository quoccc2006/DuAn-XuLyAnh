# Ablation — dong gop cua tung buoc trong LAG-Fusion

Do tren 100 anh test LOL-v2-real (chi de bao cao, khong toi uu tham so).
Moi dong la cau hinh LUU TICH (them buoc vao cau hinh tren).

| Cau hinh | MLI | CI | E | AG | z̄_A |
|---|---|---|---|---|---|
| C0 Input | 0.0500 | 0.0443 | 4.5533 | 0.0129 | -3.6298 |
| C1 CLAHE | 0.2831 | 0.1768 | 6.6173 | 0.0785 | +0.4181 |
| C2 +Stretch | 0.3865 | 0.2800 | 6.8713 | 0.1262 | +2.1013 |
| C3 +Bilateral | 0.3826 | 0.2742 | 7.6935 | 0.0714 | +2.2482 |
| C4 +Unsharp | 0.3832 | 0.3001 | 7.5269 | 0.1581 | +2.9354 |
| C5 +Chroma (PROPOSED) | 0.3831 | 0.2999 | 7.5346 | 0.1581 | +2.9398 |
| C6 +Fusion(gmix=.2) | 0.4791 | 0.2798 | 7.2893 | 0.1766 | +3.3031 |

Ghi chu: z̄_A chuan hoa tren bang 5 pp cua thay; chi dung de so sanh tuong doi giua cac
cau hinh ablation (khong phai xep hang chinh thuc). C5 la cau hinh PROPOSED dang bao cao.

**Doc ket qua dg dung (quan trong):**
- C2 (+Stretch) tang z̄_A tu +0,42 len +2,10 — **dong gop lon nhat**.
- C3 (+Bilateral) lam AG GIAM 0,1262 -> 0,0714 nhung E tang 6,87 -> 7,69 va **corrGrad tang**
  (52,7 -> 24,87 o do nhieu): day la buoc **chong nhieu gia**, khong phai buoc tang diem.
- C4 (+Unsharp) day AG tu 0,0714 len 0,1581 — **dong gop ro nhat vao z̄**.
- C5 (+Chroma) doi L khong doi (a,b nhan don) nen 4 chi so gan nhu khong doi; z̄_A tang 0,004.
- C6 (bat fusion gmix=0,2) cho MLI 0,4791 (qua sang, lech xa bang thay 0,3317) va
  CI/E GIAM; z̄_A tang la do MLI qua cao lam z_MLI phong dai — **khong nen chon**.
  Day la bang chung tai sao toi uu hoa tu tat nhanh fusion (gmix=0) la hop ly.