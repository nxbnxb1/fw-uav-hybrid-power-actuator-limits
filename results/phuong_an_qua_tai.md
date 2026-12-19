# BẢN NHÁP — Phương án cho máy bay quá tải và nguồn sát trần (định lượng nhanh)

Tạo bởi `scripts/phuong_an_qua_tai.py` (mọi số dưới đây do script tính). Mô tả phương án, nguồn, ưu nhược và đề xuất: [docs/PHUONG_AN_QUA_TAI.md](../docs/PHUONG_AN_QUA_TAI.md). Bản nháp, chưa được trưởng nhóm duyệt.

## Thiết lập

- Trim bay bằng và **rẽ đều** (góc nghiêng φ cho trước, bay ngang) trên mô hình BM của repo; lực, mô men qua `sim/mav.py`, có dời tâm mô men khi dịch trọng tâm (hàm của PR #5). Không sửa `sim/`, `config/`.
- Tiêu chí điều khiển: rẽ đều φ = 45° (= φ_max bao bay F1; nhiệm vụ chuẩn đạt 44,5° khi rẽ 90°) trim được với |δe|, |δa|, |δr| ≤ 27,5°, α ≤ 16°, θ ≤ 20°. Tiêu chí nguồn: FC một mình đủ cho bay bằng, P_FC,max = 484 W (100 %) hoặc 436 W (90 %, siêu tham số k_FC).
- Kiểm tra quyết định ở 25 m/s (tốc độ đầu nhiệm vụ chuẩn). "Dư lượng" = dư lượng cánh lái độ cao chiều nâng mũi = δmax + δe trim. Trên dải nhiệm vụ chuẩn 25–30 m/s dư lượng nhỏ nhất ở 25 m/s (dư lượng tăng theo tốc độ, PR #5 Bảng 1).
- Ắc quy dùng được (soc 0,8 → 0,3, 3,3 V/cell): 13s2p 98,7 Wh, 13s1p 49,3 Wh. Thời gian H₂ ở 35 A (Faraday, 24 cell): 500 g → 15,8 h; 120 g → 3,8 h.

## Kiểm chéo với PR #5 (20,72 kg, Δx = 0)

| đại lượng | PR #5 (`results/du_luong_canh_lai.md`) | script này |
|---|---|---|
| δe trim bay bằng 25 m/s [°] | −20,15 | −20,15 |
| V_min bay bằng [m/s] | 22,22 | 22,22 |
| V_max FC (484 W) [m/s] | 24,18 | 24,18 |
| V_max ga = 1 [m/s] | 32,08 | 32,08 |

## Bảng 1. So sánh phương án

Cột: W/S tải trọng cánh; SM dự trữ ổn định tĩnh (phần của c, tuyến tính); dư lượng ở 25 m/s khi bay bằng / khi rẽ 45° (âm = không đủ); V_min = tốc độ nhỏ nhất trim được (bay bằng / rẽ 45°); V_max FC = tốc độ bay bằng lớn nhất FC một mình đủ (100 % / 90 %); ga ở 30 m/s (> 1: động cơ BM không đủ). Đạt = rẽ 45° trim được ở 25 m/s **và** FC (100 %) đủ bay bằng 25 m/s.

| mã | phương án | m [kg] | W/S [kg/m²] | SM [c] | dư lượng 25 m/s bằng / rẽ 45° [°] | V_min bằng / rẽ 45° [m/s] | V_max FC 100 % / 90 % [m/s] | FC cần 25 m/s [W] | FC cần 30 m/s [W] | ga 30 m/s | đạt ĐK / FC |
|---|---|---|---|---|---|---|---|---|---|---|---|
| G | Gốc: 20,72 kg, khung và trọng tâm BM | 20,72 | 37,7 | 0,488 | 7,4 / −6,3 | 22,22 / 27,17 | 24,18 / 22,34 | 511 | 727 | 0,94 | không / không |
| a1 | Trọng tâm lùi Δx = +0,1 c (19 mm) | 20,72 | 37,7 | 0,388 | 13,1 / 1,7 | 19,81 / 24,39 | 24,02 / 22,18 | 516 | 735 | 0,94 | có / không |
| a2 | Trọng tâm lùi Δx = +0,2 c (38 mm) | 20,72 | 37,7 | 0,288 | 18,8 / 9,7 | 18,12 / 21,52 | 23,86 / 22,01 | 521 | 742 | 0,94 | có / không |
| a3 | Trọng tâm lùi vừa đủ rẽ 45° ở 25 m/s: Δx = +0,079 c | 20,72 | 37,7 | 0,410 | 11,9 / 0,0 | 20,34 / 25,00 | 24,05 / 22,21 | 515 | 733 | 0,94 | có / không |
| a4 | ΔC_m0 = +0,05 (đổi góc đặt đuôi, xấp xỉ) | 20,72 | 37,7 | 0,488 | 10,4 / −3,2 | 21,29 / 26,04 | 24,10 / 22,27 | 513 | 733 | 0,94 | không / không |
| a5 | ΔC_m0 vừa đủ rẽ 45° ở 25 m/s: +0,102 | 20,72 | 37,7 | 0,488 | 13,6 / 0,0 | 20,44 / 25,00 | 24,02 / 22,20 | 516 | 739 | 0,94 | có / không |
| a6 | Phóng khung, W/S 29,0 kg/m² như bài 131 (k_S = 1,30) | 20,72 | 29,0 | 0,488 | 13,7 / 2,4 | 19,49 / 24,14 | 23,02 / 21,57 | 565 | 852 | 0,97 | có / không |
| a7 | Phóng khung, W/S như Aerosonde BM 11 kg (k_S = 1,88) | 20,72 | 20,0 | 0,488 | 20,4 / 11,2 | 16,19 / 20,63 | 21,00 / 19,85 | 712 | 1136 | 1,02 | có / không |
| b1 | Bình H₂ nhỏ của bài 29 (1,97 kg thay 3,80 kg) | 18,89 | 34,3 | 0,488 | 9,8 / −2,9 | 21,21 / 26,01 | 24,88 / 23,34 | 489 | 711 | 0,94 | không / không |
| b2 | Ắc quy 13s1p (0,91 kg thay 1,82 kg) | 19,81 | 36,0 | 0,488 | 8,6 / −4,6 | 21,72 / 26,60 | 24,55 / 22,89 | 499 | 719 | 0,94 | không / không |
| b3 | b1 + b2 | 17,98 | 32,7 | 0,488 | 11,0 / −1,2 | 20,69 / 25,41 | 25,16 / 23,71 | 479 | 704 | 0,93 | không / có |
| c1 | Hình học bài 29 (S = 1,372 m²) + hệ số BM | 20,72 | 15,1 | 0,488 | 24,0 / 15,9 | < 16 / 18,52 | 19,34 / 18,35 | 893 | 1468 | 1,08 | có / không |
| c2 | Hình học EAV-2 bài 13 (S = 1,92 m²) + hệ số BM | 20,72 | 10,8 | 0,488 | 27,2 / 19,7 | < 16 / 16,57 | 17,35 / 16,51 | 1228 | 2063 | 1,17 | có / không |
| K1 | b3 + ΔC_m0 vừa đủ rẽ 45° ở 25 m/s: +0,019 | 17,98 | 32,7 | 0,488 | 12,2 / 0,0 | 20,36 / 25,00 | 25,13 / 23,68 | 480 | 706 | 0,93 | có / có |
| K2 | b3 + trọng tâm lùi vừa đủ: Δx = +0,017 c | 17,98 | 32,7 | 0,472 | 11,8 / 0,0 | 20,34 / 25,00 | 25,14 / 23,69 | 479 | 705 | 0,93 | có / có |
| K3 | b3 + Δx = +0,1 c | 17,98 | 32,7 | 0,388 | 16,0 / 5,8 | 18,45 / 22,83 | 25,03 / 23,57 | 483 | 711 | 0,94 | có / có |
| K4 | b3 + ΔC_m0 = +0,15 | 17,98 | 32,7 | 0,488 | 20,3 / 8,1 | 18,38 / 22,58 | 24,91 / 23,48 | 488 | 722 | 0,94 | có / không |

Ngưỡng dư lượng bay bằng tương đương tiêu chí rẽ 45°: ở 25 m/s, phương án G cần 13,6° cánh lái độ cao thêm khi rẽ 45° so với bay bằng; tức dư lượng bay bằng phải ≥ khoảng chừng ấy.
Giá trị vừa đủ tìm bằng brentq: ΔC_m0 = 0,102 (20,72 kg), 0,019 (b3); Δx = 0,079 c (20,72 kg), 0,017 c (b3). ΔC_m0 tương đương một độ lệch cánh lái cố định δ0 = ΔC_m0/|C_mδe| (C_mδe = −0,99): 5,9° và 1,1°.

## Bảng 2. Phương án (d): giới hạn dải tốc độ nhiệm vụ

Bay bằng ở từng tốc độ: dư lượng; góc nghiêng lớn nhất mà rẽ đều còn trim được (≤ 45°); FC cần; phần ắc quy phải bù khi FC (484 W) thiếu; thời gian ắc quy chịu được phần đó (13s2p 98,7 Wh cho G; 13s1p 49,3 Wh cho b3, K3; bỏ qua tổn hao trong ắc quy).

| phương án | V_a [m/s] | dư lượng bằng [°] | φ lớn nhất trim được [°] | FC cần [W] | ắc quy bù [W] | ắc quy chịu được [phút] |
|---|---|---|---|---|---|---|
| G | 22,0 | −0,7 | không trim được | 429 | 0 | không cần |
| G | 23,0 | 2,3 | 19,2 | 452 | 0 | không cần |
| G | 24,0 | 5,0 | 28,5 | 479 | 0 | không cần |
| G | 25,0 | 7,4 | 35,0 | 511 | 26 | 227 |
| G | 27,5 | 12,2 | 45,0 | 606 | 122 | 49 |
| G | 30,0 | 15,8 | 45,0 | 727 | 243 | 24 |
| b3 | 22,0 | 4,0 | 25,1 | 389 | 0 | không cần |
| b3 | 23,0 | 6,7 | 32,8 | 415 | 0 | không cần |
| b3 | 24,0 | 9,0 | 38,6 | 445 | 0 | không cần |
| b3 | 25,0 | 11,0 | 43,3 | 479 | 0 | không cần |
| b3 | 27,5 | 15,2 | 45,0 | 579 | 95 | 31 |
| b3 | 30,0 | 18,4 | 45,0 | 704 | 219 | 14 |
| K3 | 22,0 | 10,4 | 41,1 | 392 | 0 | không cần |
| K3 | 23,0 | 12,5 | 45,0 | 419 | 0 | không cần |
| K3 | 24,0 | 14,4 | 45,0 | 449 | 0 | không cần |
| K3 | 25,0 | 16,0 | 45,0 | 483 | 0 | không cần |
| K3 | 27,5 | 19,3 | 45,0 | 585 | 100 | 29 |
| K3 | 30,0 | 21,9 | 45,0 | 711 | 226 | 13 |

## Bảng 3. Quét một tham số (số của hình)

**k_S (S/0,55 m²)**

| k_S (S/0,55 m²) | V_min bằng | V_min rẽ 45° | V_max FC 100 % | V_max FC 90 % | V_max ga = 1 |
|---|---|---|---|---|---|
| 1,000 | 22,22 | 27,17 | 24,18 | 22,34 | 32,08 |
| 1,150 | 20,72 | 25,49 | 23,60 | 22,00 | 31,58 |
| 1,300 | 19,48 | 24,13 | 23,02 | 21,56 | 31,09 |
| 1,500 | 18,14 | 22,68 | 22,27 | 20,95 | 30,47 |
| 1,700 | 17,04 | 21,51 | 21,58 | 20,36 | 29,87 |
| 1,883 | 16,19 | 20,63 | 21,00 | 19,85 | 29,35 |
| 2,200 | < 16 | 19,40 | 20,09 | 19,03 | 28,51 |
| 2,500 | < 16 | 18,50 | 19,33 | 18,34 | 27,78 |
| 3,000 | < 16 | 17,37 | 18,24 | 17,34 | 26,67 |
| 3,490 | < 16 | 16,57 | 17,35 | 16,51 | 25,71 |

**Δx/c**

| Δx/c | V_min bằng | V_min rẽ 45° | V_max FC 100 % | V_max FC 90 % | V_max ga = 1 |
|---|---|---|---|---|---|
| −0,200 | 26,42 | 32,05 | 24,49 | 22,67 | 32,19 |
| −0,100 | 24,40 | 29,70 | 24,33 | 22,50 | 32,14 |
| 0,000 | 22,22 | 27,17 | 24,18 | 22,34 | 32,08 |
| 0,100 | 19,81 | 24,39 | 24,02 | 22,18 | 32,02 |
| 0,200 | 18,12 | 21,52 | 23,86 | 22,01 | 31,97 |
| 0,300 | 18,00 | 21,38 | 23,71 | 21,85 | 31,91 |
| 0,400 | 17,88 | 21,24 | 23,55 | 21,68 | 31,85 |

**ΔC_m0**

| ΔC_m0 | V_min bằng | V_min rẽ 45° | V_max FC 100 % | V_max FC 90 % | V_max ga = 1 |
|---|---|---|---|---|---|
| 0,000 | 22,22 | 27,17 | 24,18 | 22,34 | 32,08 |
| 0,025 | 21,74 | 26,58 | 24,14 | 22,30 | 32,06 |
| 0,050 | 21,29 | 26,04 | 24,10 | 22,27 | 32,03 |
| 0,075 | 20,87 | 25,52 | 24,06 | 22,23 | 32,01 |
| 0,100 | 20,47 | 25,03 | 24,02 | 22,20 | 31,98 |
| 0,125 | 20,09 | 24,57 | 23,98 | 22,16 | 31,96 |
| 0,150 | 19,73 | 24,14 | 23,94 | 22,13 | 31,93 |
| 0,200 | 19,07 | 23,33 | 23,87 | 22,06 | 31,88 |

**khối lượng [kg]**

| khối lượng [kg] | V_min bằng | V_min rẽ 45° | V_max FC 100 % | V_max FC 90 % | V_max ga = 1 |
|---|---|---|---|---|---|
| 16,000 | 19,52 | 24,06 | 25,67 | 24,35 | 32,30 |
| 17,000 | 20,12 | 24,75 | 25,43 | 24,05 | 32,26 |
| 17,980 | 20,70 | 25,41 | 25,16 | 23,71 | 32,22 |
| 19,000 | 21,27 | 26,08 | 24,84 | 23,29 | 32,17 |
| 20,000 | 21,83 | 26,72 | 24,48 | 22,78 | 32,12 |
| 20,720 | 22,22 | 27,17 | 24,17 | 22,34 | 32,08 |

"< 16": trim được ngay ở 16 m/s (đầu lưới); "—": FC không đủ ở tốc độ nào trong 16–36 m/s.

![Phương án](phuong_an_qua_tai.png)

## Giả thiết và giới hạn của phép tính

- Phóng khung (a6, a7, c1, c2): phóng **đồng dạng toàn khung** (cánh, đuôi, thân) theo diện tích, giữ mọi hệ số không thứ nguyên của BM, động cơ và cánh quạt BM, khối lượng 20,72 kg (chưa cộng khối lượng cánh to hơn) — xấp xỉ của nhóm. c1, c2 chỉ lấy diện tích cánh của khung thật, không phải số liệu khí động của khung đó.
- ΔC_m0: xấp xỉ của nhóm cho đổi góc đặt đuôi ngang; bỏ qua thay đổi C_L0 và lực cản cân bằng đi kèm.
- Dịch trọng tâm Δx là siêu tham số như PR #5; SM tuyến tính = 0,488 − Δx/c.
- Lực cản cánh lái theo C_Dδe·δe (BM Eq. 4.25, như repo); PR #5 đã chỉ ra V_max FC nhạy với lựa chọn này.
- Chỉ trim ổn định; gió giật, cơ động chuyển tiếp chưa xét.
