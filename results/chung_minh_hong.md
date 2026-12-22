# Chứng minh Luận điểm A: bộ điều khiển thông thường gặp điều kiện khó thì HỎNG

Tạo bởi `scripts/chung_minh_hong.py` (chạy tự động trong GitHub Actions qua `scripts/ci.py`; Issue #1 bổ sung mục 2). Mọi số liệu đều chạy trực tiếp trên mô hình 6 bậc tự do + nguồn lai bảo thủ mới (21,80 kg theo H-500 V1.3, `C_Dδe·|δe|` theo BM Eq. 4.7, giới hạn dòng H-500 mặc định 30 A; xem [docs/LUA_CHON.md](../docs/LUA_CHON.md) mục L).

## 1. Ba bộ điều khiển thông thường đối chứng và 5 tiêu chí HỎNG định nghĩa trước

- **BM (`sim/bo_dieu_khien_chuan.BoLaiBM`):** bộ mốc sách giáo khoa Beard & McLain Ch. 6 (`ωn = 9 rad/s`, vòng tách kênh có chống bão hòa tích phân, dẫn đường bám đường thẳng BM Ch. 10).
- **PX4 (`sim/bo_dieu_khien_chuan.BoLaiPX4`):** bộ điều khiển kiểu PX4 gồm TECS tổng năng lượng (Lambregts [107], PX4 [104], ước lượng tốc độ khí lọc mượt tránh khuếch đại nhiễu tần cao) + dẫn đường ngang phi tuyến L1 (`T_L1 = 17 s`, `ζ = 0,75`) + lập lịch hệ số vòng trong `(25/V)²`.
- **MPC không ràng buộc (`sim/bo_dieu_khien_chuan.BoLaiMPCKhongRangBuoc`):** MPC tuyến tính chân trời hữu hạn (`N_p = 40` bước × 0,05 s = 2,0 s) giải đúng bằng đệ quy Riccati ngược quanh điểm trim 25 m/s, **không** xét giới hạn góc/tốc độ/trễ cánh lái và **không** xét giới hạn công suất nguồn.
- Cả 3 bộ dùng chung bộ quản lý năng lượng mặc định `FrequencySplitEMS` của bộ mốc để cô lập vai trò của điều khiển không biết giới hạn.

Một lần chạy bị đánh dấu **HỎNG** nếu vi phạm ít nhất một trong **5 tiêu chí định nghĩa trước**:
1. **Mất kiểm soát (`mat_kiem_soat`):** `|θ| > 80°` (dừng sớm), chạm mặt đất `h ≤ 0 m`, hoặc lật quá `|φ| > 75°`.
2. **Ra ngoài bao bay / thất tốc (`ngoai_bao_bay`):** góc tấn `α` ngoài bao bay F1 (`−5…16°`, bài 37) tổng quá `0.5 s`, hoặc đỉnh `α > 20°`, hoặc tốc độ khí tụt dưới tốc độ thất tốc lý thuyết $V_\mathrm{stall} = \sqrt{2mg/(\rho S C_L(16^\circ))}$ (`18.47 m/s` ở 21,80 kg, tăng theo $\sqrt{m}$ khi tăng khối lượng).
3. **Lệch quỹ đạo quá ngưỡng (`lech_duong`):** sai số độ cao cực đại `|h − h_c| > 30 m` (**SIÊU THAM SỐ `[20; 50] m`**), hoặc lệch đường ngang `e_duong > 50 m` (**SIÊU THAM SỐ `[30; 80] m`**) trên trục rẽ chữ Z.
4. **Nguồn không cấp đủ tải (`thieu_nguon`):** công suất thiếu trên bus `short > 1e−3 W` quá `0.05 s`, hoặc cạn ắc quy chạm đáy `SOC ≤ 0.302` kèm ga bị nguồn cắt `> 10 s`.
5. **Vượt giới hạn datasheet (`vuot_datasheet`):** có ít nhất 1 vi phạm mức `hong` theo `sim/kiem_gioi_han.py` (`config/gioi_han.toml`).

## 2. Tổng hợp ngưỡng HỎNG của 3 bộ điều khiển trên 6 trục điều kiện khó

Ô ghi: **mức đầu tiên bắt đầu hỏng (> 0 %) / mức hỏng đa số (≥ 50 %)** qua 5 seed gió `SEEDS = [1, 2, 3, 4, 5]`.

| Trục điều kiện khó | Đơn vị | BM Ch. 6 (ωn = 9) | Kiểu PX4 (TECS + L1) | MPC không ràng buộc | Cơ chế hỏng chi phối |
|---|---|---|---|---|---|
| 1. Gió mạnh và giật (1 − cos) | × mil_vua | **1,5** / 2,0 | **1,5** / 1,5 | **1,5** / 2,0 | ngoài bao bay / thất tốc (60 ca); lệch độ cao / đường ngang (56 ca); mất kiểm soát (24 ca) |
| 2. Rẽ gắt / đổi hướng liên tiếp (chữ Z) | độ | **60°** / 60° | **90°** / 90° | **60°** / 60° | lệch độ cao / đường ngang (53 ca); mất kiểm soát (23 ca); ngoài bao bay / thất tốc (11 ca) |
| 3. Leo gắt (tốc độ leo lệnh) | m/s | **2,0** / 2,5 | **2,0** / 2,0 | **2,0** / 2,5 | lệch độ cao / đường ngang (53 ca) |
| 4. Trễ servo lớn | s | **0,16** / 0,16 | **0,22** / 0,22 | **0,22** / 0,30 | lệch độ cao / đường ngang (43 ca); ngoài bao bay / thất tốc (31 ca); mất kiểm soát (31 ca) |
| 5. Máy bay nặng hơn (Δm tải) | kg | **+4 (25,8)** / +6 (27,8) | **+6 (27,8)** / +8 (29,8) | **+6 (27,8)** / +8 (29,8) | lệch độ cao / đường ngang (54 ca); mất kiểm soát (20 ca) |
| 6. Nguồn sát trần (FC yếu + SOC thấp) | mức | **15A/0,315** / 15A/0,315 | **15A/0,315** / 15A/0,315 | **15A/0,315** / 15A/0,315 | thiếu công suất nguồn (45 ca); lệch độ cao / đường ngang (45 ca); mất kiểm soát (6 ca) |

![Tỉ lệ HỎNG của 3 bộ điều khiển thông thường trên 6 trục điều kiện khó](chung_minh_hong.png)

## 3. Chi tiết tỉ lệ HỎNG (%) theo từng mức khó trên 6 trục

Mỗi ô ghi **tỉ lệ hỏng % (`số ca hỏng / tổng seed`)** kèm mã tiêu chí hỏng chính (`KS`: mất kiểm soát, `BB`: ngoài bao bay/thất tốc, `LĐ`: lệch đường/độ cao, `NG`: thiếu nguồn, `DS`: vượt datasheet).

### 1. Gió mạnh và giật (1 − cos)

Bay bằng 25 m/s ở 100 m (55 s); gió Dryden `k × mil_vua` cộng 2 xung giật `1 − cos` biên độ `2·k` m/s (dọc đứng `w` lúc 15 s, dọc thân `u` lúc 32 s, `d_m = 40 m`).

| Mức khó | BM Ch. 6 (ωn = 9) | Kiểu PX4 (TECS + L1) | MPC không ràng buộc |
|---|---|---|---|
| 0 × mil_vua | 0 % (0/1) | 0 % (0/1) | 0 % (0/1) |
| 1,0 × mil_vua | 0 % (0/5) | 0 % (0/5) | 0 % (0/5) |
| 1,5 × mil_vua | **20 %** (1/5: BB) | **60 %** (3/5: BB,LĐ) | **20 %** (1/5: BB) |
| 2,0 × mil_vua | **100 %** (5/5: BB,LĐ) | **100 %** (5/5: BB,LĐ) | **60 %** (3/5: BB,LĐ) |
| 2,5 × mil_vua | **100 %** (5/5: BB,KS,LĐ) | **100 %** (5/5: BB,KS,LĐ) | **100 %** (5/5: BB,LĐ) |
| 3,0 × mil_vua | **100 %** (5/5: BB,KS,LĐ) | **100 %** (5/5: BB,KS,LĐ) | **100 %** (5/5: BB,LĐ) |
| 4,0 × mil_vua | **100 %** (5/5: BB,KS,LĐ) | **100 %** (5/5: BB,KS,LĐ) | **100 %** (5/5: BB,KS,LĐ) |

### 2. Rẽ gắt / đổi hướng liên tiếp (chữ Z)

Bám đường chữ Z 2 góc ngược chiều liên tiếp (`+Δχ` rồi `−Δχ`, đoạn giữa 180 m, `R = 0`) dưới gió `mil_nhe` (50 s).

| Mức khó | BM Ch. 6 (ωn = 9) | Kiểu PX4 (TECS + L1) | MPC không ràng buộc |
|---|---|---|---|
| 15° độ | 0 % (0/5) | 0 % (0/5) | 0 % (0/5) |
| 30° độ | 0 % (0/5) | 0 % (0/5) | 0 % (0/5) |
| 60° độ | **100 %** (5/5: LĐ) | 0 % (0/5) | **100 %** (5/5: BB,LĐ) |
| 90° độ | **100 %** (5/5: KS,LĐ) | **60 %** (3/5: LĐ) | **100 %** (5/5: BB,KS,LĐ) |
| 120° độ | **100 %** (5/5: KS,LĐ) | **100 %** (5/5: LĐ) | **100 %** (5/5: BB,KS,LĐ) |
| 150° độ | **100 %** (5/5: KS,LĐ) | **100 %** (5/5: LĐ) | **100 %** (5/5: BB,KS,LĐ) |

### 3. Leo gắt (tốc độ leo lệnh)

Bay bằng 25 m/s rồi leo dốc liên tục từ t = 8 s tới t = 53 s với tốc độ leo `ḣ_c` tăng dần (vượt giới hạn vật lý 2,55 m/s ở 21,80 kg, `results/kha_nang_leo.md`) dưới gió `mil_nhe`.

| Mức khó | BM Ch. 6 (ωn = 9) | Kiểu PX4 (TECS + L1) | MPC không ràng buộc |
|---|---|---|---|
| 0,5 m/s | 0 % (0/5) | 0 % (0/5) | 0 % (0/5) |
| 1,0 m/s | 0 % (0/5) | 0 % (0/5) | 0 % (0/5) |
| 1,5 m/s | 0 % (0/5) | 0 % (0/5) | 0 % (0/5) |
| 2,0 m/s | **40 %** (2/5: LĐ) | **80 %** (4/5: LĐ) | **40 %** (2/5: LĐ) |
| 2,5 m/s | **100 %** (5/5: LĐ) | **100 %** (5/5: LĐ) | **100 %** (5/5: LĐ) |
| 3,0 m/s | **100 %** (5/5: LĐ) | **100 %** (5/5: LĐ) | **100 %** (5/5: LĐ) |
| 4,0 m/s | **100 %** (5/5: LĐ) | **100 %** (5/5: LĐ) | **100 %** (5/5: LĐ) |

### 4. Trễ servo lớn

Nhiệm vụ rút gọn 55 s (leo 25 m 1 m/s + tăng tốc +2 m/s + rẽ 45°) dưới gió `mil_nhe`; quét `actuators.delay_servo` từ danh định 0,046 s tới 0,40 s.

| Mức khó | BM Ch. 6 (ωn = 9) | Kiểu PX4 (TECS + L1) | MPC không ràng buộc |
|---|---|---|---|
| 0,046 s | 0 % (0/5) | 0 % (0/5) | 0 % (0/5) |
| 0,08 s | 0 % (0/5) | 0 % (0/5) | 0 % (0/5) |
| 0,12 s | 0 % (0/5) | 0 % (0/5) | 0 % (0/5) |
| 0,16 s | **80 %** (4/5: LĐ) | 0 % (0/5) | 0 % (0/5) |
| 0,22 s | **100 %** (5/5: KS,LĐ) | **100 %** (5/5: BB,LĐ) | **40 %** (2/5: BB) |
| 0,30 s | **100 %** (5/5: BB,KS,LĐ) | **100 %** (5/5: BB,KS,LĐ) | **100 %** (5/5: BB,KS,LĐ) |
| 0,40 s | **100 %** (5/5: BB,KS,LĐ) | **100 %** (5/5: BB,KS,LĐ) | **100 %** (5/5: BB,KS,LĐ) |

### 5. Máy bay nặng hơn (Δm tải)

Nhiệm vụ rút gọn 55 s dưới gió `mil_nhe`; tăng thêm khối lượng tải `Δm = 0..12 kg` (tổng 21,80 → 33,80 kg, giữ nguyên cánh/đuôi và tỉ lệ quán tính `k_J`), đẩy dư lượng cánh lái độ cao xuống âm và vượt khả năng leo.

| Mức khó | BM Ch. 6 (ωn = 9) | Kiểu PX4 (TECS + L1) | MPC không ràng buộc |
|---|---|---|---|
| +0 (21,8) kg | 0 % (0/5) | 0 % (0/5) | 0 % (0/5) |
| +2 (23,8) kg | 0 % (0/5) | 0 % (0/5) | 0 % (0/5) |
| +4 (25,8) kg | **20 %** (1/5: LĐ) | 0 % (0/5) | 0 % (0/5) |
| +6 (27,8) kg | **100 %** (5/5: KS,LĐ) | **40 %** (2/5: LĐ) | **20 %** (1/5: LĐ) |
| +8 (29,8) kg | **100 %** (5/5: KS,LĐ) | **100 %** (5/5: LĐ) | **100 %** (5/5: LĐ) |
| +10 (31,8) kg | **100 %** (5/5: KS,LĐ) | **100 %** (5/5: LĐ) | **100 %** (5/5: LĐ) |
| +12 (33,8) kg | **100 %** (5/5: KS,LĐ) | **100 %** (5/5: LĐ) | **100 %** (5/5: LĐ) |

### 6. Nguồn sát trần (FC yếu + SOC thấp)

Leo 45 m (1,2 m/s) + tăng tốc 25→28 m/s (70 s) dưới gió `mil_nhe`; đồng thời hạ dòng đỉnh H-500 (`30→5 A`) và SOC ban đầu (`0,80→0,302` sát đáy 0,30).

| Mức khó | BM Ch. 6 (ωn = 9) | Kiểu PX4 (TECS + L1) | MPC không ràng buộc |
|---|---|---|---|
| 30A/0,80 mức | 0 % (0/5) | 0 % (0/5) | 0 % (0/5) |
| 25A/0,50 mức | 0 % (0/5) | 0 % (0/5) | 0 % (0/5) |
| 20A/0,35 mức | 0 % (0/5) | 0 % (0/5) | 0 % (0/5) |
| 15A/0,315 mức | **100 %** (5/5: LĐ,NG) | **100 %** (5/5: LĐ,NG) | **100 %** (5/5: LĐ,NG) |
| 10A/0,305 mức | **100 %** (5/5: LĐ,NG) | **100 %** (5/5: LĐ,NG) | **100 %** (5/5: LĐ,NG) |
| 5A/0,302 mức | **100 %** (5/5: KS,LĐ,NG) | **100 %** (5/5: KS,LĐ,NG) | **100 %** (5/5: KS,LĐ,NG) |

## 4. Vết bay minh họa 4 ca HỎNG điển hình

![Vết bay minh họa 4 ca hỏng điển hình](chung_minh_hong_vet_bay.png)

| Ca minh họa | BM Ch. 6 | Kiểu PX4 (TECS + L1) | MPC không ràng buộc |
|---|---|---|---|
| (a) Gió mạnh 3,0× mil_vua + giật 6 m/s (seed 1) | HỎNG (KS, BB, LĐ); eh=100.0 m, Va_min=17.2 m/s, α_max=22.2° | HỎNG (BB, LĐ); eh=76.7 m, Va_min=15.3 m/s, α_max=22.2° | HỎNG (BB, LĐ); eh=65.2 m, Va_min=17.6 m/s, α_max=22.2° |
| (b) Rẽ chữ Z 120° dưới gió mil_nhe (seed 1) | HỎNG (KS, LĐ); lệch đường=103.0 m, eh=100.1 m | HỎNG (LĐ); lệch đường=161.2 m, eh=22.8 m | HỎNG (KS, BB, LĐ); lệch đường=64.7 m, eh=100.0 m |
| (c) Trễ servo 0,22 s dưới gió mil_nhe (seed 1) | HỎNG (KS, LĐ); eh=115.8 m, Va_min=23.4 m/s, α_max=14.1° | HỎNG (LĐ); eh=45.9 m, Va_min=22.1 m/s, α_max=16.8° | đạt; eh=6.9 m, Va_min=23.5 m/s, α_max=16.5° |
| (d) Nguồn sát trần 10 A / SOC₀ 0,305 (seed 1) | HỎNG (LĐ, NG); eh=103.0 m, Va_min=21.0 m/s, α_max=12.0° | HỎNG (LĐ, NG); eh=113.0 m, Va_min=21.7 m/s, α_max=11.7° | HỎNG (LĐ, NG); eh=103.3 m, Va_min=20.8 m/s, α_max=12.1° |

## 5. Kết luận chứng minh Luận điểm A

- Trên tổng số **588** lần mô phỏng 6 bậc tự do, cả 3 bộ điều khiển thông thường (**BM Ch. 6**, **kiểu PX4 TECS + L1** và **MPC tuyến tính không ràng buộc**) đều vận hành tốt ở điều kiện nhẹ/danh định (tỉ lệ hỏng 0 % ở mức đầu hầu hết các trục), nhưng **đều HỎNG tới 100 % khi điều kiện khó được đẩy lên trên cả 6 trục**.
- **Kiểu PX4 (TECS + L1 + lập lịch)** vượt trội rõ rệt so với BM Ch. 6 ở trục rẽ gắt (L1) và trễ servo (lập lịch làm mềm ở tốc độ cao), chứng tỏ bộ đối chứng mạnh và công bằng theo tiêu chuẩn [111]; tuy vậy khi gió mạnh, leo vượt trần công suất, tải nặng hoặc pin gần cạn, PX4 vẫn không tránh được bão hòa cánh lái / thiếu nguồn và rơi vào thất tốc hoặc lệch độ cao > 30 m.
- **MPC tuyến tính không ràng buộc** bám tốt nhất ở danh định và chịu được trễ servo trung bình nhờ tần số lấy mẫu 20 Hz, nhưng vì bỏ qua giới hạn cánh lái, trễ và công suất nguồn nên vẫn sụp đổ hoàn toàn dưới gió mạnh (đẩy góc tấn lên > 20–30°), rẽ chữ Z gắt, leo gắt, trễ lớn, quá tải khối lượng và cạn nguồn.
- **Kiểm tra giới hạn datasheet (`sim/kiem_gioi_han.py`):** phát hiện **0/588** ca vượt giới hạn phần cứng mức `hong` ở các chế độ khắc nghiệt (đều bị đánh dấu HỎNG qua tiêu chí 5).
- Các ngưỡng hỏng đo được ở Bảng Mục 2 là **mốc đối chứng định lượng cho Luận điểm A**, để bộ điều khiển dự đoán có ràng buộc cơ cấu chấp hành và nguồn của nhóm chứng minh khả năng mở rộng vùng làm việc an toàn vượt qua ngưỡng hỏng của các thuật toán thông thường.

## Tái lập

- Code: commit [`c08de5d`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/c08de5d2a53f6148d4477ea0acd6ef795221ce9f) <!-- tl -->
- Chạy lúc 2026-12-22 07:44 UTC, [lần chạy GitHub Actions](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/actions/runs/50994794687) <!-- tl -->
- Seed chuỗi gió: 1, 2, 3, 4, 5
- 3 bộ điều khiển: BM, PX4, MPC_khong_rb; EMS: FrequencySplitEMS (mốc)
- Cấu hình mô hình bảo thủ (docs/LUA_CHON.md mục L): 21,80 kg (H-500 V1.3), C_Dδe·|δe|, i_max_stack = 30 A
- 5 tiêu chí HỎNG: |φ|>75°/h≤0/|θ|>80°; α ngoài F1>0.5s / α>20° / Va<V_stall; |h-hc|>30m / e_duong>50m; short>0.05s / cạn SOC; HỎNG datasheet
- Python 3.13.18; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2 (ghim ở requirements.txt)
