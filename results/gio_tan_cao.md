# Độ nhạy gió tần cao f_c × tốc độ ga (tạo bởi `scripts/thu_gio_tan_cao.py`)

Hoàn thiện đề xuất mục 4 của [docs/GIO_DO.md](../docs/GIO_DO.md): coi năng lượng gió tần cao (tần số cắt trên 1 Hz trong khung máy bay) và giới hạn tốc độ ga là hai **SIÊU THAM SỐ**, khảo sát đồng thời trên lưới `f_c × throttle_slew` với ghép cặp chuỗi gió.

## 1. Thiết lập thí nghiệm và nguồn gốc siêu tham số

- **Nhiệm vụ và mô hình:** nhiệm vụ chuẩn `lenh_doc` (độ cao dốc khả thi 100 → 200 m với tốc độ leo 1,5 m/s, tốc độ 25 → 30 m/s lúc 100 s, rẽ 90° lúc 140 s; `Tend = 200 s`, `dt = 0.01 s`), mô hình đầy đủ `HybridUAV(gioi_han_nguon=True)`, bộ điều khiển mốc BM Ch. 6 `ωn = 9 rad/s` và EMS chia tần số tạm thời.
- **Chuỗi gió nền (ghép cặp):** Dryden mức `mil_vua` tại `h_ref = 100 m`, `V = 25 m/s` (`sim/gio.py`, MIL-F-8785C [113]): `σ = (2.13; 2.13; 1.54) m/s`, `L = (263; 263; 100) m`, qua 5 seed `SEEDS = [1, 2, 3, 4, 5]`. Cùng seed dùng đúng cùng một chuỗi gió gốc trước khi lọc.
- **SIÊU THAM SỐ 1 — Tần số cắt gió tần cao `f_c ∈ [1,0; ∞) Hz` (khung máy bay):** áp bộ lọc thông thấp bậc một rời rạc chính xác `sim.gio_do.loc_thong_thap` lên **cả 3 kênh `(u, v, w)`** tại 5 mốc: `1,0`, `1,5`, `2,6`, `5,0 Hz` và `None` (Dryden gốc không lọc). Lý do: theo [docs/GIO_DO.md](../docs/GIO_DO.md) mục 3, dưới 1 Hz khung máy bay phổ đo MHKiT 80 m khớp Dryden, còn trên 1 Hz cả Dryden (độ dốc −2 thay vì −5/3) và chuỗi đo MHKiT (có dấu hiệu suy giảm tần cao cỡ phong kế chén) đều không chắc chắn. Mốc `2,6 Hz` là tần số cắt khớp bậc một từ dữ liệu MHKiT 80 m đổi sang khung máy bay (`0,82 Hz × 25 / 7,77 = 2,63 Hz`). Việc áp cùng `f_c` cho cả `v, w` là giả thiết đẳng hướng của khảo sát độ nhạy này vì repo chưa có dữ liệu đo gió đứng 3 chiều cao tần.
- **SIÊU THAM SỐ 2 — Giới hạn tốc độ ga `throttle_slew ∈ [0,3; 0,5] /s`:** lấy hai đầu khoảng trong [config/gioi_han.toml](../config/gioi_han.toml) mục `[ga]` và [docs/GIOI_HAN.md](../docs/GIOI_HAN.md) mục 3: `0,3 /s` là tham số phần mềm PX4 `FW_THR_SLEW_MAX` (bài 43 Phụ lục K tr. in 226; giá trị danh định trong `config/aerosonde.toml`); `0,5 /s` là khuyến nghị phần cứng ESC JETI SPIN pro (tr. PDF 26, in 25: đặt thời gian tăng tốc ≥ 2 s cho động cơ outrunner lớn 0 → 100 %).
- **Tổng số lần chạy:** `5 f_c × 2 throttle_slew × 5 seed = 50` lần chạy có gió, cộng 2 lần đối chứng không gió (một lần cho mỗi tốc độ ga).

## 2. Ảnh hưởng của bộ lọc thông thấp `f_c` lên đặc trưng thống kê chuỗi gió (3 kênh `u, v, w`)

Bảng dưới đo trực tiếp trên 5 chuỗi Dryden `mil_vua` (trung vị qua 5 seed): độ lệch chuẩn biên độ `σ` thay đổi rất ít khi cắt trên 1 Hz, nhưng **độ lệch chuẩn tốc độ biến thiên theo thời gian `RMS(du/dt)`, `RMS(dw/dt)` giảm mạnh**.

| f_c (khung máy bay) | σ_u lọc (m/s) [tỉ lệ gốc] | σ_v lọc (m/s) [tỉ lệ gốc] | σ_w lọc (m/s) [tỉ lệ gốc] | RMS(du/dt) (m/s²) | RMS(dw/dt) (m/s²) |
|---|---|---|---|---|---|
| 1,0 Hz | 1.94 (99.2 %) | 1.85 (98.6 %) | 1.49 (97.1 %) | 1.63 | 2.31 |
| 1,5 Hz | 1.94 (99.4 %) | 1.86 (99.1 %) | 1.51 (98.0 %) | 2.00 | 2.85 |
| 2,6 Hz (MHKiT) | 1.95 (99.7 %) | 1.87 (99.5 %) | 1.52 (98.9 %) | 2.65 | 3.77 |
| 5,0 Hz | 1.95 (99.8 %) | 1.87 (99.7 %) | 1.53 (99.4 %) | 3.66 | 5.24 |
| không lọc (Dryden gốc) | 1.95 (100.0 %) | 1.88 (100.0 %) | 1.54 (100.0 %) | 9.27 | 13.36 |

Cơ chế vật lý trực tiếp cho bộ điều khiển mốc (`sim/autopilot.py`): vòng tốc độ dùng PI `kp = 0,05`, nên phần tỉ lệ của lệnh ga biến thiên với tốc độ `≈ kp · |dV_a/dt| ≈ 0,05 · |du/dt|`. Để vượt giới hạn tốc độ ga `0,3 /s` cần `|du/dt| ≳ 6,0 m/s²`, và để vượt `0,5 /s` cần `|du/dt| ≳ 10,0 m/s²`. Với Dryden gốc không lọc tại `dt = 0,01 s`, `RMS(du/dt)` lớn hơn hẳn ngưỡng này dù năng lượng tần cao chỉ chiếm vài phần trăm phương sai gió.

## 3. Kiểm tra giới hạn datasheet (`sim/kiem_gioi_han.py`) và tính hợp lệ

- **Tổng hợp 50 lần chạy có gió:** **50/50 lần hợp lệ**; **0 lần HỎNG** (vượt giới hạn datasheet mức `hong`); **0 lần mất kiểm soát** (dừng sớm do `|θ| > 80°`).
- **Đối chứng không gió (2 lần):** cả 2 lần (`0,3 /s` và `0,5 /s`) đều hợp lệ (0 HỎNG, 0 mất kiểm soát).
- Không có lần chạy nào bị HỎNG hay mất kiểm soát trên toàn bộ 50 ca (và 2 ca không gió); mọi ô thống kê bên dưới tính trên đủ 5/5 seed.
- **Giá trị biên linh kiện qua cả 50 lần chạy có gió:** `i_m max = 33.0 A` (ngưỡng hỏng 85 A), `Ω max = 660 rad/s` (ngưỡng 785 rad/s), `P_mot max = 1467 W` (ngưỡng 3870 W), `i_fc max = 35.0 A` (ngưỡng 35 A), `v_fc min = 14.42 V` (ngưỡng 12 V), `i_b_cell ∈ [-4.6; 10.9] A` (ngưỡng [−10; 70] A), `|i_sc| max = 36.8 A` (ngưỡng xung 50 A), `H2 max = 1.71 g` (ngưỡng 500 g).
- **Vi phạm mức cảnh báo (`canh_bao`) ghi kèm theo quy ước `sim/kiem_gioi_han.py`:**
  - Dòng siêu tụ so với dòng liên tục 10 A (`i_sc` ≤ 10 A): xuất hiện ở **50/50** lần chạy; xấu nhất `36.75 A`, tổng thời gian vượt lớn nhất `19.79 s`, đoạn liên tục dài nhất `2.19 s`.
  - Dòng stack H-500 so với ngưỡng 30 A của bộ điều khiển (`i_fc` ≤ 30 A): xuất hiện ở **50/50** lần chạy; xấu nhất `35.00 A`, tổng thời gian vượt lớn nhất `181.45 s`, đoạn liên tục dài nhất `179.50 s`.

## 4. Kết quả trên lưới `f_c × tốc độ ga`

Mỗi ô ghi **trung vị [nhỏ nhất – lớn nhất]** qua các seed hợp lệ (tối đa 5 seed). Mốc không gió là một lần chạy tất định cho mỗi tốc độ ga.

### 4.1. Hai chỉ tiêu của kênh ga: thời gian ở giới hạn tốc độ ga so với thời gian ga bị nguồn cắt

| f_c (khung máy bay) | Tốc độ ga 0,3 /s: ở GH tốc độ ga (s) | Tốc độ ga 0,5 /s: ở GH tốc độ ga (s) | Tốc độ ga 0,3 /s: ga bị nguồn cắt (s) | Tốc độ ga 0,5 /s: ga bị nguồn cắt (s) | Hợp lệ (0,3 / 0,5) |
|---|---|---|---|---|---|
| Đối chứng không gió | 17.74 | 17.20 | 18.17 | 18.28 | 1/1 / 1/1 |
| 1,0 Hz | 34.81 [1.62 – 65.00] | 33.81 [1.20 – 64.28] | 34.31 [0.00 – 65.17] | 34.08 [0.54 – 65.17] | 5/5 / 5/5 |
| 1,5 Hz | 35.29 [2.90 – 63.80] | 33.35 [1.20 – 62.29] | 33.65 [0.00 – 63.51] | 33.50 [0.54 – 63.51] | 5/5 / 5/5 |
| 2,6 Hz (MHKiT) | 39.71 [9.64 – 66.07] | 32.65 [1.22 – 60.65] | 32.75 [0.00 – 61.23] | 32.74 [0.47 – 61.25] | 5/5 / 5/5 |
| 5,0 Hz | 57.13 [31.25 – 78.81] | 32.86 [2.82 – 60.29] | 31.63 [0.00 – 59.84] | 31.84 [0.29 – 59.90] | 5/5 / 5/5 |
| không lọc (Dryden gốc) | 131.11 [120.91 – 140.35] | 81.49 [64.30 – 100.60] | 28.77 [0.00 – 57.15] | 29.42 [0.00 – 57.83] | 5/5 / 5/5 |

### 4.2. Cánh lái độ cao, sai số bám và dao động tốc độ góc chúc ngóc `q`

| f_c (khung máy bay) | Tốc độ ga (/s) | GH góc cánh lái độ cao (s) | GH tốc độ cánh lái độ cao (s) | RMS sai số độ cao (m) | RMS sai số tốc độ (m/s) | Dao động q đỉnh-đỉnh (độ/s) |
|---|---|---|---|---|---|---|
| Đối chứng không gió | 0.3 | 0.00 | 0.00 | 0.93 | 0.70 | 7.42 |
| Đối chứng không gió | 0.5 | 0.00 | 0.00 | 0.93 | 0.69 | 7.31 |
| 1,0 Hz | 0.3 | 0.32 [0.00 – 2.10] | 0.00 | 3.99 [1.84 – 12.54] | 1.55 [1.38 – 2.02] | 19.28 [16.90 – 23.49] |
| 1,0 Hz | 0.5 | 0.32 [0.00 – 2.10] | 0.00 | 3.99 [1.83 – 12.54] | 1.54 [1.38 – 2.02] | 20.11 [16.88 – 23.59] |
| 1,5 Hz | 0.3 | 0.72 [0.13 – 2.96] | 0.00 | 3.99 [1.93 – 12.69] | 1.57 [1.40 – 2.04] | 21.91 [18.10 – 24.88] |
| 1,5 Hz | 0.5 | 0.73 [0.13 – 2.96] | 0.00 | 3.99 [1.92 – 12.69] | 1.57 [1.39 – 2.04] | 22.18 [18.04 – 24.92] |
| 2,6 Hz (MHKiT) | 0.3 | 1.54 [0.34 – 3.29] | 0.00 | 3.99 [1.96 – 12.76] | 1.58 [1.41 – 2.06] | 24.90 [19.81 – 26.26] |
| 2,6 Hz (MHKiT) | 0.5 | 1.56 [0.34 – 3.29] | 0.00 | 3.99 [1.95 – 12.76] | 1.58 [1.40 – 2.06] | 24.93 [19.64 – 26.16] |
| 5,0 Hz | 0.3 | 2.10 [0.58 – 3.63] | 0.00 | 3.98 [1.97 – 12.77] | 1.59 [1.42 – 2.07] | 26.95 [21.44 – 28.31] |
| 5,0 Hz | 0.5 | 2.11 [0.58 – 3.63] | 0.00 | 3.98 [1.96 – 12.77] | 1.59 [1.41 – 2.07] | 26.95 [21.14 – 28.11] |
| không lọc (Dryden gốc) | 0.3 | 2.40 [0.90 – 3.94] | 0.00 | 3.97 [1.97 – 12.76] | 1.63 [1.44 – 2.07] | 28.42 [23.20 – 29.88] |
| không lọc (Dryden gốc) | 0.5 | 2.37 [0.90 – 3.92] | 0.00 | 3.96 [1.96 – 12.75] | 1.61 [1.44 – 2.07] | 28.42 [22.85 – 29.78] |

### 4.3. Báo cáo chỉ tiêu theo khoảng siêu tham số `(f_c ∈ [1,0; ∞) Hz × throttle_slew ∈ [0,3; 0,5] /s)`

Bảng tóm tắt khoảng biến thiên của **trung vị qua 5 seed** trên 10 ô `(f_c, slew)` và khoảng `[nhỏ nhất – lớn nhất]` qua toàn bộ các lần hợp lệ:

| Chỉ tiêu | Không gió (0,3 / 0,5 /s) | Trung vị nhỏ nhất – lớn nhất trên 10 ô | Khoảng toàn bộ lần hợp lệ (50 ca) | Tỉ số lớn nhất / nhỏ nhất (trung vị) |
|---|---|---|---|---|
| Thời gian ga ở giới hạn tốc độ (s) | 17.74 / 17.20 | 32.65 – 131.11 | 1.20 – 140.35 | 4.02× |
| Thời gian ga bị nguồn cắt (s) | 18.17 / 18.28 | 28.77 – 34.31 | 0.00 – 65.17 | 1.19× |
| Thời gian cánh lái độ cao ở giới hạn góc (s) | 0.00 / 0.00 | 0.32 – 2.40 | 0.00 – 3.94 | 7.50× |
| Thời gian cánh lái độ cao ở giới hạn tốc độ (s) | 0.00 / 0.00 | 0.00 – 0.00 | 0.00 – 0.00 | 1,00× (đều 0) |
| RMS sai số độ cao (m) | 0.93 / 0.93 | 3.96 – 3.99 | 1.83 – 12.77 | 1.01× |
| RMS sai số tốc độ (m/s) | 0.70 / 0.69 | 1.54 – 1.63 | 1.38 – 2.07 | 1.06× |
| Dao động q đỉnh-đỉnh, đoạn ổn định (độ/s) | 7.42 / 7.31 | 19.28 – 28.42 | 16.88 – 29.88 | 1.47× |

![Độ nhạy gió tần cao f_c × tốc độ ga](gio_tan_cao.png)

## 5. Kết luận chính rút từ số liệu

1. **Thời gian ga ở giới hạn tốc độ nhạy cực mạnh với cả `f_c` lẫn `throttle_slew`:** trên cùng 5 chuỗi Dryden `mil_vua`, trung vị trải rộng từ **32.65 s** (`f_c = 1,0 Hz`, `slew = 0,5 /s`) đến **131.11 s** (Dryden gốc không lọc, `slew = 0,3 /s`, nhiệm vụ 200 s) — chênh nhau **4.0 lần** (toàn bộ 50 lần nằm trong khoảng **1.20 – 140.35 s**).
   - Riêng khi giữ `throttle_slew = 0,3 /s` (PX4) và đổi `f_c`: trung vị giảm từ **131.11 s** (không lọc) → **57.13 s** (5,0 Hz) → **39.71 s** (2,6 Hz, mốc MHKiT) → **35.29 s** (1,5 Hz) → **34.81 s** (1,0 Hz), tiệm cận mức không gió (17.74 s).
   - Khi tăng giới hạn tốc độ ga từ `0,3 /s` (PX4) lên `0,5 /s` (ESC): ở Dryden không lọc giảm từ **131.11 s** xuống **81.49 s**; tại mốc MHKiT `f_c = 2,6 Hz` giảm từ **39.71 s** xuống **32.65 s**; tại `f_c = 1,0 Hz` giảm từ **34.81 s** xuống **33.81 s** (so với không gió 17.20 s).
2. **Thời gian ga bị nguồn cắt ít nhạy hơn hẳn với `f_c` và `throttle_slew`:** trung vị trên cả 10 ô chỉ dao động trong khoảng **28.77 – 34.31 s** (biến thiên qua các seed là 0.00 – 65.17 s, chủ yếu do thực hiện ngẫu nhiên tần thấp của từng seed chứ không do phần tần cao > 1 Hz). Điều này xác nhận nhận định ở `docs/GIO_DO.md` mục 3 trên cả trường gió 3 chiều `(u, v, w)`.
3. **Tác động của lọc 3 kênh lên cánh lái độ cao và động lực dọc:**
   - *Thời gian cánh lái độ cao ở giới hạn góc:* trung vị trên 10 ô nằm trong **0.32 – 2.40 s** (tại `slew = 0,3 /s`: 0.32 s ở 1,0 Hz → 1.54 s ở 2,6 Hz → 2.40 s không lọc; gần như không phụ thuộc `throttle_slew`). Thời gian ở giới hạn tốc độ cánh lái độ cao gần bằng 0 ở mọi ca (trung vị tối đa **0.00 s**).
   - *Dao động tốc độ góc `q` đỉnh-đỉnh (đoạn ổn định 110–140 s):* giảm rõ khi cắt gió đứng `w` tần cao, từ **28.42 độ/s** (không lọc, 0,3 /s) xuống **24.90 độ/s** (2,6 Hz) và **19.28 độ/s** (1,0 Hz); trên 10 ô nằm trong **19.28 – 28.42 độ/s**.
   - *Bám quỹ đạo:* `RMS sai số độ cao` (**3.96 – 3.99 m**) và `RMS sai số tốc độ` (**1.54 – 1.63 m/s**) hầu như bất biến theo cả `f_c` lẫn `throttle_slew`, cho thấy phần năng lượng trên 1 Hz chủ yếu gây bão hòa tốc độ ga và rung `q` chứ không làm xấu sai số bám tầm thấp.
4. **Khuyến nghị báo cáo chỉ tiêu ga cho các thí nghiệm tiếp theo:** mọi so sánh bộ điều khiển sử dụng "thời gian ở giới hạn tốc độ ga" trên gió Dryden không lọc có thể phóng đại rất mạnh phần tác động do nhiễu tần cao > 1 Hz. Khi báo cáo chỉ tiêu này cần ghi rõ bộ cặp `(f_c, throttle_slew)` hoặc báo cáo theo khoảng trên lưới `f_c ∈ [1,0; ∞) Hz × throttle_slew ∈ [0,3; 0,5] /s`, đồng thời đi kèm chỉ tiêu bền với tần cao hơn như "thời gian ga bị cắt do nguồn".

## 6. Giới hạn của khảo sát

- Chỉ dùng 5 seed trên một mức gió nền (`mil_vua`, `h_ref = 100 m`, `V = 25 m/s`) và một bộ điều khiển (bộ mốc BM `ωn = 9 rad/s`).
- Áp cùng tần số cắt `f_c` cho cả 3 kênh `(u, v, w)` là giả thiết để thăm dò độ nhạy; dữ liệu MHKiT 80 m trong `docs/GIO_DO.md` mới chỉ có kênh `u`.
- Bộ lọc thông thấp bậc một làm giảm phổ với độ dốc tăng thêm −2 (tổng −4 trên `f_c`), nhanh hơn độ dốc −5/3 của vùng quán tính Kolmogorov và khác đặc tính không gian thật của cánh máy bay (lọc trung bình theo sải cánh/dây cung); cần đối chiếu lại khi có dữ liệu phong kế siêu âm 3 chiều.

## Tái lập

- Code: commit [`9cbfe22`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/9cbfe229bff8493a44e05c10426398882c0c356e) **có sửa chưa commit** <!-- tl -->
- Chạy lúc 2026-12-21 11:21 UTC <!-- tl -->
- Seed chuỗi gió: 1, 2, 3, 4, 5
- Gió gốc: Dryden mil_vua (sim/gio.py, V = 25 m/s, h_ref = 100 m), ghép cặp cùng seed
- Tần số cắt khung máy bay f_c (SIÊU THAM SỐ [1,0; ∞) Hz, lọc bậc một 3 kênh u, v, w): 1,0 Hz, 1,5 Hz, 2,6 Hz (MHKiT), 5,0 Hz, không lọc (Dryden gốc)
- Giới hạn tốc độ ga throttle_slew (SIÊU THAM SỐ [0,3; 0,5] /s, config/gioi_han.toml [ga]): 0.3 /s, 0.5 /s
- Lệnh: lenh_doc (độ cao dốc khả thi); bộ mốc ωn = 9 rad/s; Tend = 200 s; dt = 0.01 s
- Python 3.14.3; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2 (ghim ở requirements.txt)
