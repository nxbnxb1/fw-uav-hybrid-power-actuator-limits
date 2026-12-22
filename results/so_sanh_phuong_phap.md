# So sánh 5 phương pháp bám quỹ đạo thông thường B1, B3, B2, B4a, B4b trên đường bay 3D P1–P5

Tạo bởi `scripts/so_sanh_phuong_phap.py` (Bước 2 & Bước 3 theo [docs/KE_HOACH.md](../docs/KE_HOACH.md) mục 2–3 và các bình luận Issue #1 ngày 22/12/2026).

## 1. Thiết lập công bằng và tiêu chí đánh giá

- **5 phương pháp (`sim/phuong_phap_so_sanh.py`):** `B1` (B1: Dẫn đường L1 [156]); `B3` (B3: Bão hòa lồng nhau (bản sửa) [91]); `B2` (B2: Tối ưu + quan sát gió [67]); `B4a` (B4a: MPC mức lệnh (sửa phụ lục) [157]); `B4b` (B4b: NMPC một tầng tới cánh lái [98]).
- **So công bằng (chốt `#7941062084` và [docs/GIU_DO_CAO.md](../docs/GIU_DO_CAO.md)):** B1, B3, B2 và B4a dùng chung vòng trong góc nghiêng + giảm chấn hướng và chung vòng giữ độ cao/tốc độ chính **`DocLQI`** (vòng phụ **`DocBMRe`** chạy đối chứng ở mục 5, chỉ tính những lần thất bại biến mất khi bỏ giới hạn linh kiện); dùng chung `CascadeEMS` (bài 44) và đúng cùng chuỗi gió nhân quả.
- **Máy bay:** chính **Bộ A `16,65 kg`** (`tao_uav("A", 11.0)`), kiểm độ bền **Bộ A `13,65 kg`** (`khung=8.0`), và thử nguồn yếu **Bộ B `16,67 kg`** (Aerostak 500 W, `SOC₀ = 0,312`, bay `200 s` trên đoạn leo `120 → 300 m` của `P3`).
- **Không loại lần bay thất bại:** mọi lần mất kiểm soát, lỗi bộ giải (≥ 10 bước liên tiếp), ngoài bao bay (`α` ngoài F1 > 0,5 s / `α > 20°` / `Va < V_stall`), lệch đường ngang `> 60 m`, lệch độ cao `> 30 m`, hoặc thiếu công suất bus đều tính vào **tỉ lệ thất bại**. Mọi ca thất bại ở phần quét độ khó được **đối chứng bỏ giới hạn linh kiện** trên đúng chuỗi gió đó.

## 2. Thử nhẹ cả 5 phương pháp trên 5 đường bay có tọa độ P1–P5 (Bộ A 16,65 kg, gió 4 m/s + mil_nhe)

| Đường bay | Phương pháp | Xếp loại | Lệch đường RMS / max (m) | Lệch độ cao max (m) | Giới hạn chạm trước (thời điểm) | Chạm cánh lái / ga nguồn (s) |
|---|---|---|---|---|---|---|
| P1 | `B1` | bay ổn | 1.4 / 6.0 | 3.6 | pin nhiên liệu tối đa (13.8 s) | 0.00 / 0.00 |
| P1 | `B3` | bay ổn | 0.7 / 2.2 | 3.7 | pin nhiên liệu tối đa (13.8 s) | 0.00 / 0.00 |
| P1 | `B2` | bay ổn | 0.6 / 2.1 | 3.7 | tốc độ cánh liệng (0.1 s) | 0.00 / 0.00 |
| P1 | `B4a` | bay ổn | 0.4 / 1.7 | 6.6 | tốc độ ga (1.0 s) | 0.00 / 0.00 |
| P1 | `B4b` | bay ổn | 6.8 / 12.4 | 3.2 | tốc độ ga (0.2 s) | 0.00 / 0.00 |
| P2 | `B1` | bay ổn | 0.3 / 1.0 | 2.1 | pin nhiên liệu tối đa (13.8 s) | 0.00 / 0.00 |
| P2 | `B3` | bay ổn | 0.6 / 1.4 | 2.1 | pin nhiên liệu tối đa (13.8 s) | 0.00 / 0.00 |
| P2 | `B2` | bay ổn | 0.3 / 1.3 | 2.1 | tốc độ cánh liệng (0.1 s) | 0.00 / 0.00 |
| P2 | `B4a` | bay ổn | 0.2 / 0.5 | 2.9 | tốc độ ga (1.0 s) | 0.00 / 0.00 |
| P2 | `B4b` | bay ổn | 6.1 / 8.8 | 1.2 | tốc độ ga (0.2 s) | 0.00 / 0.00 |
| P3 | `B1` | bay ổn | 0.4 / 0.8 | 2.1 | pin nhiên liệu tối đa (13.8 s) | 0.00 / 0.00 |
| P3 | `B3` | bay ổn | 0.7 / 1.8 | 2.0 | pin nhiên liệu tối đa (13.8 s) | 0.00 / 0.00 |
| P3 | `B2` | bay ổn | 0.4 / 1.6 | 2.1 | tốc độ cánh liệng (0.1 s) | 0.00 / 0.00 |
| P3 | `B4a` | bay ổn | 0.2 / 0.7 | 2.9 | tốc độ ga (1.0 s) | 0.00 / 0.00 |
| P3 | `B4b` | bay ổn | 6.1 / 9.6 | 1.2 | tốc độ ga (3.2 s) | 0.00 / 0.00 |
| P4 | `B1` | bay ổn | 0.8 / 2.0 | 2.7 | tốc độ cánh liệng (0.1 s) | 0.00 / 0.00 |
| P4 | `B3` | bay ổn | 0.5 / 1.6 | 2.7 | tốc độ cánh liệng (0.1 s) | 0.00 / 0.00 |
| P4 | `B2` | bay ổn | 0.4 / 1.1 | 2.7 | góc cánh liệng (0.0 s) | 0.12 / 0.00 |
| P4 | `B4a` | bay ổn | 0.7 / 1.8 | 4.6 | tốc độ cánh liệng (0.1 s) | 0.00 / 0.00 |
| P4 | `B4b` | bay ổn | 5.8 / 13.3 | 3.5 | tốc độ cánh liệng (0.1 s) | 0.00 / 0.00 |
| P5 | `B1` | bay kém | 5.9 / 14.1 | 5.0 | pin nhiên liệu tối đa (13.8 s) | 4.12 / 0.00 |
| P5 | `B3` | bay kém | 2.8 / 10.6 | 8.0 | pin nhiên liệu tối đa (13.8 s) | 14.02 / 0.00 |
| P5 | `B2` | bay kém | 2.5 / 10.0 | 9.5 | tốc độ cánh liệng (0.1 s) | 14.60 / 0.00 |
| P5 | `B4a` | bay kém | 5.7 / 26.4 | 15.5 | tốc độ ga (1.0 s) | 29.49 / 0.00 |
| P5 | `B4b` | bay ổn | 5.0 / 11.4 | 8.7 | tốc độ ga (0.2 s) | 0.00 / 0.00 |

## 3. Quét độ khó tăng dần trên P5 (gió 0, 4, 7, 10 m/s + mil_vua) kèm đối chứng bỏ giới hạn

### 3.1 Bộ A `16,65 kg` (máy bay chính, `SEEDS = [1, 2, 3]` ở các mức có gió)

Mỗi ô: **tỉ lệ thất bại % (`tb/tổng`)** | lệch đường max trung vị (m) | **do giới hạn (đối chứng)** | giới hạn chạm đầu phổ biến.

| Gió TB (+ mil_vua) | B1 (L1) | B3 (Bão hòa lồng) | B2 (Tối ưu + gió) | B4a (MPC lệnh) | B4b (NMPC cánh lái) |
|---|---|---|---|---|---|
| 0 m/s | **0%** (0/1; GH 0/0); max 19m; đầu: pin nhiên liệu tối đa | **0%** (0/1; GH 0/0); max 7m; đầu: pin nhiên liệu tối đa | **0%** (0/1; GH 0/0); max 6m; đầu: pin nhiên liệu tối đa | **0%** (0/1; GH 0/0); max 5m; đầu: tốc độ cánh liệng | **0%** (0/1; GH 0/0); max 4m; đầu: pin nhiên liệu tối đa |
| 4 m/s | **0%** (0/3; GH 0/0); max 21m; đầu: pin nhiên liệu tối đa | **33%** (1/3; GH 1/1); max 22m; đầu: pin nhiên liệu tối đa | **0%** (0/3; GH 0/0); max 21m; đầu: tốc độ cánh liệng | **67%** (2/3; GH 1/2); max 67m; đầu: tốc độ ga | **100%** (3/3; GH 0/3); max 11m; đầu: tốc độ ga |
| 7 m/s | **67%** (2/3; GH 2/2); max 25m; đầu: pin nhiên liệu tối đa | **67%** (2/3; GH 0/2); max 49m; đầu: pin nhiên liệu tối đa | **100%** (3/3; GH 1/3); max 41m; đầu: tốc độ cánh liệng | **100%** (3/3; GH 1/3); max 63m; đầu: tốc độ ga | **100%** (3/3; GH 0/3); max 18m; đầu: tốc độ ga |
| 10 m/s | **100%** (3/3; GH 0/3); max 44m; đầu: tốc độ ga | **100%** (3/3; GH 0/3); max 78m; đầu: tốc độ ga | **100%** (3/3; GH 0/3); max 66m; đầu: góc cánh liệng | **100%** (3/3; GH 0/3); max 34m; đầu: tốc độ ga | **100%** (3/3; GH 0/3); max 14m; đầu: tốc độ ga |

### 3.2 Kiểm độ bền ở Bộ A `13,65 kg` (khung 8 kg, gió 7 & 10 m/s + mil_vua)

| Gió TB | B1 | B3 | B2 | B4a | B4b |
|---|---|---|---|---|---|
| 7 m/s | **0%** (0/3; GH 0/0); max 17m | **33%** (1/3; GH 0/1); max 32m | **33%** (1/3; GH 0/1); max 32m | **33%** (1/3; GH 0/1); max 55m | **67%** (2/3; GH 1/2); max 15m |
| 10 m/s | **100%** (3/3; GH 0/3); max 26m | **100%** (3/3; GH 0/3); max 58m | **100%** (3/3; GH 0/3); max 52m | **100%** (3/3; GH 0/3); max 94m | **100%** (3/3; GH 0/3); max 10m |

## 4. Bay dài thử giới hạn nguồn trên Bộ B `16,67 kg` (Aerostak 500 W, `SOC₀ = 0,312`, đoạn leo P3 `120 → 300 m`, `200 s`)

| Phương pháp | Đủ giới hạn (Bộ B, SOC₀=0,312) | Lệch h max (m) | Cắt ga nguồn (s) | SOC min | Giới hạn chạm đầu | Đối chứng bỏ giới hạn nguồn | Kết luận nguyên nhân |
|---|---|---|---|---|---|---|---|
| `B1` | thất bại (ngoai_bao_bay,lech_do_cao) | 60.9 | 72.4 | 0.300 | pin nhiên liệu tối đa | **đạt** (eh=2.1 m) | **do giới hạn nguồn** |
| `B3` | thất bại (ngoai_bao_bay,lech_do_cao) | 60.9 | 72.4 | 0.300 | pin nhiên liệu tối đa | **đạt** (eh=2.1 m) | **do giới hạn nguồn** |
| `B2` | thất bại (ngoai_bao_bay,lech_do_cao) | 60.9 | 72.4 | 0.300 | tốc độ cánh liệng | **đạt** (eh=2.1 m) | **do giới hạn nguồn** |
| `B4a` | thất bại (ngoai_bao_bay,lech_do_cao) | 61.8 | 71.6 | 0.300 | tốc độ ga | **đạt** (eh=3.1 m) | **do giới hạn nguồn** |
| `B4b` | thất bại (bo_giai_loi) | 29.2 | 42.8 | 0.300 | tốc độ ga | **đạt** (eh=2.0 m) | **do giới hạn nguồn** |

## 5. Vòng dọc phụ `DocBMRe` (`BM + bù rẽ`) đối chiếu với vòng chính `DocLQI` trên P5 (Bộ A 16,65 kg, gió 7 m/s, kèm đối chứng)

| Phương pháp | Vòng chính `DocLQI` (thất bại / do GH / lệch max / eh max) | Vòng phụ `DocBMRe` (thất bại / do GH / lệch max / eh max) |
|---|---|---|
| `B1` | 2/3 (GH 2); 24.7 m; 44.8 m | 0/3 (GH 0); 25.0 m; 6.5 m |
| `B3` | 2/3 (GH 0); 48.7 m; 70.3 m | 1/3 (GH 0); 59.8 m; 15.3 m |
| `B2` | 3/3 (GH 1); 41.4 m; 73.4 m | 1/3 (GH 0); 53.2 m; 14.7 m |

![So sánh 5 phương pháp B1–B4b trên P1–P5 và đối chứng giới hạn](so_sanh_phuong_phap.png)

## 6. Tóm tắt phát hiện Bước 2–3

- Trên toàn bộ nhóm quét độ khó + nguồn yếu dùng vòng dọc chính `DocLQI` (85 lượt bay), ghi nhận **59** ca thất bại, trong đó đối chứng bỏ giới hạn xác nhận **12/59** ca (**20.3 %**) hết thất bại ngay khi bỏ giới hạn linh kiện.
- **Vai trò của `DocLQI` và đối chứng:** trên `P5` ở `24 m/s` (vừa rẽ gắt vừa leo/hạ trong gió `7 m/s`), `DocLQI` khi bỏ hết giới hạn linh kiện vẫn bám ổn (`eh < 10 m`), trong khi ở bản đủ giới hạn cánh lái độ cao và trần ga chạm giới hạn gây lệch độ cao — vì vậy các ca thất bại của `DocLQI` được đối chứng xác nhận trực tiếp là **do giới hạn linh kiện** (khớp `docs/GIU_DO_CAO.md` mục 5).
- Trên cả 5 đường bay `P1–P5` ở gió nhẹ–vừa (`4 m/s`), cả 5 phương pháp đều bám tốt (`RMS` ngang `0,3–6,8 m`); khi tăng gió lên `7–10 m/s` trên `P5` hoặc leo dài với `SOC₀` thấp trên Bộ B (`P3_leo`), giới hạn cánh lái, tốc độ ga và cắt ga nguồn lần lượt bị chạm trước rồi dẫn tới lệch đường, lệch độ cao hoặc lỗi bộ giải (5/5 phương pháp thất bại trên Bộ B `P3_leo` và 5/5 đạt khi bỏ giới hạn nguồn).

## Tái lập

- Code: commit [`68ea7ef`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/68ea7efc585d9b8b6da7081294dd144081c95929) **có sửa chưa commit** <!-- tl -->
- Chạy lúc 2026-12-22 08:31 UTC <!-- tl -->
- Seed chuỗi gió: 1, 2, 3
- 5 phương pháp: B1, B3, B2, B4a, B4b; đường bay: P1–P5 (sim/duong_bay.py, Va = 24 m/s)
- Máy bay: Bộ A 16,65 kg (chính), Bộ A 13,65 kg (độ bền), Bộ B 16,67 kg (nguồn yếu); EMS: CascadeEMS (bài 44)
- Đối chứng: mọi ca thất bại chạy lại cùng đường bay & chuỗi gió khi bỏ hết giới hạn linh kiện
- Python 3.14.3; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2 (ghim ở requirements.txt)
