# Chứng minh Luận điểm A (có đối chứng bỏ giới hạn linh kiện trên bộ A 16,65 kg)

Tạo bởi `scripts/chung_minh_hong.py` (chạy tự động trong GitHub Actions qua `scripts/ci.py`; cập nhật 22/12/2026 theo nhận xét Issue #1 `#7940828900` và chốt vòng dọc LQI `#7941062084`).

## 1. Thiết kế thí nghiệm và quy tắc đối chứng

- **Máy bay và EMS:** dùng **bộ A `16,65 kg`** (`tao_uav("A", khung=11.0)`, IE-SOAR 800 W + `CascadeEMS` bài 44) cho trục 1–5; riêng trục 6 (nguồn sát trần) dùng **bộ B `16,67 kg`** (Aerostak 500 W) bay dài `100 s` + SOC đầu thấp để bộc lộ rõ giới hạn nguồn.
- **Ba bộ điều khiển thông thường dùng vòng dọc LQI đã chốt (`sim/bo_dieu_khien_chuan.py`, `docs/GIU_DO_CAO.md`):**
  1. `BM`: vòng dọc `DocLQI` (LQI + bù khi rẽ `q_r, Δα, Δδe`, chốt `#7941062084`), vòng ngang BM Ch. 6 và dẫn đường đường thẳng + cung tròn BM Ch. 10.
  2. `PX4`: vòng dọc `DocLQI` (thay phần dọc TECS theo `#7941062084`) + dẫn đường ngang L1 [156] + lập lịch góc nghiêng `(25/V)²`.
  3. `MPC_khong_rb`: MPC tuyến tính chân trời hữu hạn (`N_p = 40` × 0,05 s = 2,0 s) có bù khi rẽ, **không** xét giới hạn cánh lái/trễ/nguồn.
- **Đường bay rẽ gắt:** đường chữ Z trơn C¹ gồm 2 cung tròn 90° ngược chiều có bán kính hữu hạn `R ∈ [50; 200] m` (`DuongCungZ`), không dùng góc nhọn `R = 0`.
- **5 tiêu chí HỎNG định nghĩa trước (không loại ca hỏng khỏi thống kê):** (1) mất kiểm soát `|φ| > 75°` / `h ≤ 0` / `|θ| > 80°`; (2) ngoài bao bay `α` ngoài F1 quá `0.5 s` / `α > 20°` / `Va < V_stall`; (3) lệch độ cao `|h − h_c| > 30 m` hoặc lệch đường ngang `> 50 m`; (4) thiếu công suất bus `short > 1e−3 W` quá `0.05 s` hoặc chạm đáy `SOC ≤ 0.302` kèm cắt ga `> 10 s`; (5) vượt giới hạn datasheet mức `hong` (`sim/kiem_gioi_han.py`).
- **Quy tắc đối chứng bắt buộc (`scripts/doi_chung_gioi_han.py`):** mọi ca HỎNG ở bản đủ giới hạn đều được bay lại trên **đúng chuỗi gió đó** nhưng **bỏ hết giới hạn linh kiện** (`δ_max = 80°`, `r_max = 5000 °/s`, `delay_servo = 0 s`, `throttle_slew = 100 /s`, `throttle_max = 2,0`, `gioi_han_nguon = False`, `SOC₀ = 0,80`). Chỉ ca nào **bỏ giới hạn mà hết hỏng** mới được tính là **HỎNG do giới hạn linh kiện**.

## 2. Tổng hợp ngưỡng HỎNG và tỉ lệ đối chứng xác nhận do giới hạn

Mỗi ô ghi: **mức đầu HỎNG (>0 %) / mức hỏng đa số (≥50 %)**; trong ngoặc: **số ca HỎNG do giới hạn / tổng số ca HỎNG** (đối chứng bỏ giới hạn).

| Trục điều kiện khó | Đơn vị | BM ngang + LQI dọc | PX4 L1 + LQI dọc | MPC không ràng buộc | Đối chứng do giới hạn (cả 3 bộ) |
|---|---|---|---|---|---|
| 1. Gió mạnh và giật (1 − cos) | × mil_vua | **2,0** / 2,5 (2/9 do GH) | **2,0** / 3,0 (0/7 do GH) | **2,0** / 2,5 (1/9 do GH) | **3/25** (12 %) |
| 2. Rẽ cung tròn chữ Z liên tiếp (90°) | m | **R=80** / R=50 (0/4 do GH) | **không** / chưa ≥50 % (0/0 do GH) | **không** / chưa ≥50 % (0/0 do GH) | **0/4** (0 %) |
| 3. Leo gắt (tốc độ leo lệnh) | m/s | **5,0** / chưa ≥50 % (1/1 do GH) | **không** / chưa ≥50 % (0/0 do GH) | **không** / chưa ≥50 % (0/0 do GH) | **1/1** (100 %) |
| 4. Trễ servo lớn | s | **0,30** / 0,30 (6/6 do GH) | **0,30** / 0,30 (6/6 do GH) | **0,22** / 0,22 (9/9 do GH) | **21/21** (100 %) |
| 5. Máy bay nặng hơn (Δm tải trên bộ A) | kg | **+12 (28,7)** / +12 (28,7) (3/3 do GH) | **+12 (28,7)** / +12 (28,7) (3/3 do GH) | **+12 (28,7)** / chưa ≥50 % (1/1 do GH) | **7/7** (100 %) |
| 6. Nguồn sát trần (Bộ B 500 W + SOC thấp) | mức | **20A/0,32** / 20A/0,32 (12/12 do GH) | **20A/0,32** / 20A/0,32 (12/12 do GH) | **20A/0,32** / 20A/0,32 (12/12 do GH) | **36/36** (100 %) |

![Tỉ lệ HỎNG và tỉ lệ HỎNG do giới hạn đã đối chứng](chung_minh_hong.png)

## 3. Chi tiết tỉ lệ HỎNG (%) và đối chứng theo từng mức trên 6 trục

Mỗi ô ghi: **tỉ lệ HỎNG % (`hỏng/tổng`: mã lỗi; `do GH: x/hỏng`)**. Nếu `do GH < hỏng`, phần chênh là ca vẫn hỏng kể cả khi bỏ giới hạn (do bộ lái hoặc gió vượt khả năng khí động).

### 1. Gió mạnh và giật (1 − cos)

Bộ A 16,65 kg bay bằng 25 m/s ở 100 m (50 s); gió Dryden `k × mil_vua` cộng 2 xung giật `1 − cos` biên độ `2·k` m/s (trục `w` lúc 14 s, trục `u` lúc 30 s, `d_m = 40 m`).

| Mức khó | BM ngang + LQI dọc | PX4 L1 + LQI dọc | MPC không ràng buộc |
|---|---|---|---|
| 0 | 0 % (0/1) | 0 % (0/1) | 0 % (0/1) |
| 1,0 | 0 % (0/3) | 0 % (0/3) | 0 % (0/3) |
| 2,0 | **33 %** (1/3: BB; do GH 0/1) | **33 %** (1/3: BB; do GH 0/1) | **33 %** (1/3: BB; do GH 0/1) |
| 2,5 | **67 %** (2/3: BB; do GH 1/2) | **33 %** (1/3: BB; do GH 0/1) | **67 %** (2/3: BB; do GH 0/2) |
| 3,0 | **100 %** (3/3: BB; do GH 1/3) | **67 %** (2/3: BB; do GH 0/2) | **100 %** (3/3: BB; do GH 1/3) |
| 4,0 | **100 %** (3/3: BB,KS,LĐ; do GH 0/3) | **100 %** (3/3: BB,KS,LĐ; do GH 0/3) | **100 %** (3/3: BB,LĐ; do GH 0/3) |

### 2. Rẽ cung tròn chữ Z liên tiếp (90°)

Bộ A 16,65 kg bám đường chữ Z trơn C¹ gồm 2 cung tròn 90° ngược chiều có bán kính hữu hạn `R` giảm dần (`200 → 50 m`, đoạn thẳng giữa `180 m`) dưới gió `mil_vua`.

| Mức khó | BM ngang + LQI dọc | PX4 L1 + LQI dọc | MPC không ràng buộc |
|---|---|---|---|
| R=200 | 0 % (0/3) | 0 % (0/3) | 0 % (0/3) |
| R=140 | 0 % (0/3) | 0 % (0/3) | 0 % (0/3) |
| R=100 | 0 % (0/3) | 0 % (0/3) | 0 % (0/3) |
| R=80 | **33 %** (1/3: LĐ; do GH 0/1) | 0 % (0/3) | 0 % (0/3) |
| R=65 | **33 %** (1/3: LĐ; do GH 0/1) | 0 % (0/3) | 0 % (0/3) |
| R=50 | **67 %** (2/3: LĐ; do GH 0/2) | 0 % (0/3) | 0 % (0/3) |

### 3. Leo gắt (tốc độ leo lệnh)

Bộ A 16,65 kg leo dốc liên tục từ t = 6 s tới t = 46 s với `ḣ_c` tăng dần (`1,5 → 5,0 m/s`, vượt giới hạn ga = 1 là `3,95 m/s`) dưới gió `mil_nhe`.

| Mức khó | BM ngang + LQI dọc | PX4 L1 + LQI dọc | MPC không ràng buộc |
|---|---|---|---|
| 1,5 | 0 % (0/3) | 0 % (0/3) | 0 % (0/3) |
| 2,5 | 0 % (0/3) | 0 % (0/3) | 0 % (0/3) |
| 3,0 | 0 % (0/3) | 0 % (0/3) | 0 % (0/3) |
| 3,5 | 0 % (0/3) | 0 % (0/3) | 0 % (0/3) |
| 4,0 | 0 % (0/3) | 0 % (0/3) | 0 % (0/3) |
| 4,5 | 0 % (0/3) | 0 % (0/3) | 0 % (0/3) |
| 5,0 | **33 %** (1/3: LĐ; do GH 1/1) | 0 % (0/3) | 0 % (0/3) |

### 4. Trễ servo lớn

Bộ A 16,65 kg bay nhiệm vụ rút gọn 50 s (leo 30 m ở 1,5 m/s + tăng tốc +2 m/s + rẽ 45°) dưới gió `mil_nhe`; quét `actuators.delay_servo` từ `0,046 s` tới `0,40 s`.

| Mức khó | BM ngang + LQI dọc | PX4 L1 + LQI dọc | MPC không ràng buộc |
|---|---|---|---|
| 0,046 | 0 % (0/3) | 0 % (0/3) | 0 % (0/3) |
| 0,08 | 0 % (0/3) | 0 % (0/3) | 0 % (0/3) |
| 0,12 | 0 % (0/3) | 0 % (0/3) | 0 % (0/3) |
| 0,16 | 0 % (0/3) | 0 % (0/3) | 0 % (0/3) |
| 0,22 | 0 % (0/3) | 0 % (0/3) | **100 %** (3/3: BB,KS; do GH 3/3) |
| 0,30 | **100 %** (3/3: BB,KS; do GH 3/3) | **100 %** (3/3: BB,KS; do GH 3/3) | **100 %** (3/3: BB,KS; do GH 3/3) |
| 0,40 | **100 %** (3/3: BB,KS; do GH 3/3) | **100 %** (3/3: BB,KS,LĐ; do GH 3/3) | **100 %** (3/3: BB,KS; do GH 3/3) |

### 5. Máy bay nặng hơn (Δm tải trên bộ A)

Bộ A 16,65 kg + tải `Δm = 0..12 kg` (tổng `16,65 → 28,65 kg`, cập nhật `k_J` tương ứng), nhiệm vụ rút gọn 50 s dưới gió `mil_nhe`.

| Mức khó | BM ngang + LQI dọc | PX4 L1 + LQI dọc | MPC không ràng buộc |
|---|---|---|---|
| +0 (16,7) | 0 % (0/3) | 0 % (0/3) | 0 % (0/3) |
| +3 (19,7) | 0 % (0/3) | 0 % (0/3) | 0 % (0/3) |
| +6 (22,7) | 0 % (0/3) | 0 % (0/3) | 0 % (0/3) |
| +8 (24,7) | 0 % (0/3) | 0 % (0/3) | 0 % (0/3) |
| +10 (26,7) | 0 % (0/3) | 0 % (0/3) | 0 % (0/3) |
| +12 (28,7) | **100 %** (3/3: LĐ; do GH 3/3) | **100 %** (3/3: LĐ; do GH 3/3) | **33 %** (1/3: LĐ; do GH 1/1) |

### 6. Nguồn sát trần (Bộ B 500 W + SOC thấp)

Bộ B 16,67 kg (Aerostak 500 W) bay dài 100 s (leo 75 m ở 1,5 m/s + hành trình 28 m/s) dưới gió `mil_nhe`; hạ dần dòng tối đa FC và `SOC₀` tới gần đáy `0,30`.

| Mức khó | BM ngang + LQI dọc | PX4 L1 + LQI dọc | MPC không ràng buộc |
|---|---|---|---|
| 35A/0,80 | 0 % (0/3) | 0 % (0/3) | 0 % (0/3) |
| 25A/0,35 | 0 % (0/3) | 0 % (0/3) | 0 % (0/3) |
| 20A/0,32 | **100 %** (3/3: NG; do GH 3/3) | **100 %** (3/3: NG; do GH 3/3) | **100 %** (3/3: NG; do GH 3/3) |
| 15A/0,31 | **100 %** (3/3: LĐ,NG; do GH 3/3) | **100 %** (3/3: LĐ,NG; do GH 3/3) | **100 %** (3/3: LĐ,NG; do GH 3/3) |
| 10A/0,305 | **100 %** (3/3: LĐ,NG; do GH 3/3) | **100 %** (3/3: LĐ,NG; do GH 3/3) | **100 %** (3/3: LĐ,NG; do GH 3/3) |
| 5A/0,302 | **100 %** (3/3: LĐ,NG; do GH 3/3) | **100 %** (3/3: LĐ,NG; do GH 3/3) | **100 %** (3/3: LĐ,NG; do GH 3/3) |

## 4. Vết bay đối chứng 4 ca điển hình (đủ giới hạn vs bỏ giới hạn linh kiện)

![Vết bay đối chứng 4 ca điển hình](chung_minh_hong_vet_bay.png)

| Ca đối chứng (seed 1) | BM ngang + LQI dọc | PX4 L1 + LQI dọc | MPC không ràng buộc |
|---|---|---|---|
| (a) Leo gắt 4,5 m/s (bộ A 16,65 kg) | đủ GH: **đạt** (eh=10.6 m) → bỏ GH: **đạt** (eh=7.7 m) | đủ GH: **đạt** (eh=10.6 m) → bỏ GH: **đạt** (eh=7.7 m) | đủ GH: **đạt** (eh=7.0 m) → bỏ GH: **đạt** (eh=7.7 m) |
| (b) Rẽ cung tròn R = 65 m (bộ A, mil_vua) | đủ GH: **đạt** (lệch 24.8 m) → bỏ GH: **đạt** (22.1 m) | đủ GH: **đạt** (lệch 6.2 m) → bỏ GH: **đạt** (6.5 m) | đủ GH: **đạt** (lệch 38.6 m) → bỏ GH: **đạt** (39.4 m) |
| (c) Trễ servo 0,30 s (bộ A, mil_nhe) | đủ GH: **HỎNG** (eh=4.6 m) → bỏ GH: **đạt** (eh=2.7 m) | đủ GH: **HỎNG** (eh=5.3 m) → bỏ GH: **đạt** (eh=2.7 m) | đủ GH: **HỎNG** (eh=8.0 m) → bỏ GH: **đạt** (eh=3.8 m) |
| (d) Nguồn sát trần Bộ B 10 A / SOC₀ 0,305 | đủ GH: **HỎNG** (eh=66.7 m) → bỏ GH: **đạt** (eh=1.9 m) | đủ GH: **HỎNG** (eh=64.1 m) → bỏ GH: **đạt** (eh=1.9 m) | đủ GH: **HỎNG** (eh=65.9 m) → bỏ GH: **đạt** (eh=2.9 m) |

## 5. Kết luận định lượng (sau đối chứng bỏ giới hạn)

- Trên **336** lượt mô phỏng bản đủ giới hạn trên **bộ A `16,65 kg`** (và bộ B `16,67 kg` ở trục nguồn yếu), có **94** ca HỎNG; khi chạy đối chứng bỏ hết giới hạn linh kiện trên đúng chuỗi gió đó, **68/94** ca (**72.3 %**) chuyển từ HỎNG sang ĐẠT — **chứng minh trực tiếp các ca này hỏng do giới hạn cơ cấu chấp hành / nguồn**, không phải do lỗi thiết kế bộ lái.
- Còn **26/94** ca vẫn HỎNG kể cả khi bỏ giới hạn linh kiện (chủ yếu ở gió quá cực đoan `≥ 3× mil_vua` hoặc cung rẽ rất hẹp `R = 50 m` vượt giới hạn góc nghiêng lệnh 45° / biên độ gió vượt sức giữ góc tấn của bộ lái tuyến tính) — được tách riêng rõ ràng, **không** quy oan cho giới hạn linh kiện.
- **Kiểm tra giới hạn datasheet (`sim/kiem_gioi_han.py`):** 0/336 ca vượt mức `hong` phần cứng.

## Tái lập

- Code: commit [`6cb1774`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/6cb1774456b5fb36c07f96797939a57a66554a6b) <!-- tl -->
- Chạy lúc 2026-12-22 16:11 UTC, [lần chạy GitHub Actions](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/actions/runs/51102466216) <!-- tl -->
- Seed chuỗi gió: 1, 2, 3
- Máy bay: Bộ A 16,65 kg (tao_uav('A', 11.0)) cho trục 1–5; Bộ B 16,67 kg cho trục 6; EMS: CascadeEMS (bài 44)
- 3 bộ điều khiển dùng vòng dọc LQI (#7941062084): BM, PX4, MPC_khong_rb; đường rẽ cung tròn C¹ bán kính R ∈ [50; 200] m
- Đối chứng bỏ giới hạn: mọi ca HỎNG chạy lại cùng seed gió với δ_max=80°, r_max=5000°/s, delay=0, throttle_max=2,0, bỏ giới hạn nguồn
- Python 3.13.18; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2 (ghim ở requirements.txt)
