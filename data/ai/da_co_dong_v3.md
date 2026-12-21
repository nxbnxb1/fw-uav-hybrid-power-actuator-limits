# Dữ liệu đa cơ động Vòng 3 cho mô hình AI (tạo bởi scripts/ai_v3_chay.py)

240 mẫu mô phỏng mô hình đầy đủ `HybridUAV(gioi_han_nguon=True)` qua kịch bản đa cơ động (`sim/re_goc_v3.py`): 2 góc rẽ chữ S liên tiếp (`w0 → w1 → w2 → w3`, khoảng thẳng giữa hai cung `L_giua = 150 m`), kết hợp thay đổi độ cao bằng lệnh dốc `±1.5 m/s` và thay đổi tốc độ bắt đầu trước góc 1. Bộ lái tự động mốc `APDanDuong` tính hệ số tại `V_THIET_KE = 25 m/s`.

## Miền lấy mẫu và tiêu chí nhãn "khó Vòng 3"

- Miền lấy mẫu đều độc lập (`SEED_DATA = 300`): `V0 ∈ [24, 28] m/s`, `ΔV ∈ [-1,5; +3,5] m/s`, `Δh ∈ [-30, +60] m`, `Δχ1 ∈ [45, 110]°`, `Δχ2 ∈ [30, 90]°`, `φ_eq ∈ [10, 42]°`, 3 mức gió `{khong, bm_nhe, mil_vua}` với chuỗi gió riêng cho từng mẫu.
- **Nhãn `kho`** (đồng thời bốn nhóm ràng buộc): chạm giới hạn cánh lái (`sat_a`, `rate_a`, `sat_e`) > 0.1 s (SIÊU THAM SỐ `[0,05; 0,2] s`), HOẶC ga bị nguồn cắt (`pwr_lim`) > 2 s (SIÊU THAM SỐ `[1,0; 4,0] s`), HOẶC lệch đường bo > 10 m (SIÊU THAM SỐ `[5; 15] m`), HOẶC lệch độ cao so với lệnh dốc > 10 m (SIÊU THAM SỐ `[5; 15] m`), HOẶC mất kiểm soát / HỎNG theo giới hạn datasheet (`sim/kiem_gioi_han.py`).

## Tổng hợp nhãn và kiểm tra giới hạn datasheet

- **Số mẫu HỎNG theo giới hạn datasheet: 0/240**
- Số mẫu mất kiểm soát (`|θ| > 80°`): 0/240
- Tỉ lệ khó Vòng 3: **85.4 %** (205/240)
- Phân rã theo điều kiện vi phạm (một mẫu có thể vi phạm nhiều điều kiện cùng lúc):
  - Chạm giới hạn cánh lái (> 0.1 s): 182/240 (75.8 %)
  - Ga bị nguồn cắt (> 2 s): **23/240 (9.6 %)** (trong đó 9 mẫu khó **duy nhất** do giới hạn nguồn)
  - Lệch đường bo (> 10 m): 142/240 (59.2 %)
  - Lệch độ cao so với lệnh dốc (> 10 m): 150/240 (62.5 %)
- Thời gian ga bị nguồn cắt (`t_ga_cat`): trung bình 0.74 s, lớn nhất 20.40 s.

## Theo mức gió

| Mức gió | Số mẫu | Tỉ lệ khó | Khó do nguồn (> 2 s) | Ga bị nguồn cắt TB (s) |
|---|---|---|---|---|
| khong | 85 | 72.9 % | 12.9 % | 1.09 |
| bm_nhe | 92 | 88.0 % | 8.7 % | 0.42 |
| mil_vua | 63 | 98.4 % | 6.3 % | 0.76 |

## Theo góc nghiêng tương đương `φ_eq`

| `φ_eq` (độ) | Số mẫu | Tỉ lệ khó | Khó do cánh lái | Khó do nguồn (> 2 s) |
|---|---|---|---|---|
| 10–14 | 27 | 40.7 % | 14.8 % | 7.4 % |
| 14–18 | 21 | 42.9 % | 14.3 % | 23.8 % |
| 18–22 | 32 | 78.1 % | 53.1 % | 18.8 % |
| 22–26 | 34 | 100.0 % | 97.1 % | 11.8 % |
| 26–30 | 30 | 100.0 % | 96.7 % | 10.0 % |
| 30–34 | 29 | 100.0 % | 100.0 % | 6.9 % |
| 34–38 | 39 | 100.0 % | 100.0 % | 0.0 % |
| 38–42 | 28 | 100.0 % | 100.0 % | 3.6 % |

## Theo chế độ thay đổi độ cao `Δh`

| Nhóm `Δh` (m) | Số mẫu | Tỉ lệ khó | Khó do nguồn (> 2 s) | Ga bị nguồn cắt TB (s) |
|---|---|---|---|---|
| Hạ (`Δh < 0`) | 83 | 85.5 % | 0.0 % | 0.01 |
| Leo vừa (`0 ≤ Δh < 30`) | 92 | 77.2 % | 1.1 % | 0.10 |
| Leo cao (`30 ≤ Δh ≤ 60`) | 65 | 96.9 % | 33.8 % | 2.59 |

## Tái lập

- Code: commit [`9cbfe22`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/9cbfe229bff8493a44e05c10426398882c0c356e) **có sửa chưa commit** <!-- tl -->
- Chạy lúc 2026-12-21 16:47 UTC <!-- tl -->
- Seed chuỗi gió: 300
- Seed bộ lấy mẫu điều kiện: 300; seed chuỗi gió từng mẫu lưu trong da_co_dong_v3.npz
- Siêu tham số nhãn: T_GH = 0.1 s, T_PWR = 2 s, E_MAX = 10 m, H_MAX = 10 m, L_giua = 150 m, tốc độ dốc ±1.5 m/s
- Python 3.14.3; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2 (ghim ở requirements.txt)
