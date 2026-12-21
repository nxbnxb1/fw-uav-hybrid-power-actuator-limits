# Thí nghiệm đánh giá nhiệt độ linh kiện và kiểm chứng giới hạn nhiệt

Tạo bởi `scripts/kiem_tra_nhiet_va_gioi_han.py` (ô 2 & 3 Mục 1 Issue #1, tác vụ T06). Mọi số liệu dưới đây được sinh trực tiếp từ mô phỏng vòng kín `HybridUAV` + `sim/kich_ban.chay` (bước `dt = 0.01 s`, bộ lái tự động mốc `ω_n = 9 rad/s`, `gioi_han_nguon = True`) ghép hậu xử lý mô hình nhiệt bậc nhất `R_th–C_th` cho 4 linh kiện chính.

> **Ghi chú tích hợp:** Các khóa nhiệt chuẩn `T_fc`, `T_bat`, `T_mot`, `T_esc` đã được tích hợp trực tiếp vào mô hình nhiệt [sim/nhiet.py](../sim/nhiet.py) (`HybridUAV(..., mo_hinh_nhiet=True)`) và 4 quy tắc `[[kiem]]` tương ứng trong [config/gioi_han.toml](../config/gioi_han.toml).

## 1. Mô hình nhiệt bậc nhất và bảng tham số

Mỗi linh kiện được mô tả bằng cân bằng nhiệt tập trung bậc nhất:

$$C_{\mathrm{th}} \frac{dT}{dt} = P_{\mathrm{loss}}(t) - \frac{T - T_{\mathrm{amb}}}{R_{\mathrm{th}}}, \qquad \tau = R_{\mathrm{th}} C_{\mathrm{th}}, \qquad T_{\mathrm{eq}} = T_{\mathrm{amb}} + R_{\mathrm{th}} P_{\mathrm{loss}}$$

Các hàm tổn hao nhiệt $P_{\mathrm{loss}}$ [W]:
- **Stack H-500:** $P_{\mathrm{loss,fc}} = \max(0,\; 24 \cdot 1{,}254 - v_{\mathrm{fc}})\, i_{\mathrm{fc}}$ (thế nhiệt trung hòa theo LHV hơi nước $1{,}254\text{ V/cell}$; tại định mức 35 A / 14,42 V tỏa $\approx 549\text{ W}$).
- **Động cơ AXI 5345/20:** $P_{\mathrm{loss,mot}} = i_m^2 \cdot 0{,}042 + V_{\mathrm{in}} \cdot 1{,}5$ với $V_{\mathrm{in}} = V_{\mathrm{bus}} \cdot \delta_t$ (`V_bus = 44,4 V`, `R_motor = 42 mΩ`, `i0 = 1,5 A`).
- **ESC JETI SPIN 99/125:** $P_{\mathrm{loss,esc}} = (1 - \eta_{\mathrm{esc}})\, \max(0, P_{\mathrm{mot}})$ với $1 - \eta_{\mathrm{esc}} = 0{,}03$ danh định (SIÊU THAM SỐ $[0{,}02;\; 0{,}05]$).
- **Cell ắc quy A123 ANR26650M1A:** $P_{\mathrm{loss,bat}} = i_{b,\mathrm{cell}}^2 \cdot 0{,}010$ (`R_cell = 10 mΩ` từ datasheet MD100001-02).

| Linh kiện | $T_0$ [°C] | $R_{\mathrm{th}}$ [K/W] | $C_{\mathrm{th}}$ [J/K] | $\tau$ [s] | $T_{\max}$ [°C] | Trạng thái nguồn / SIÊU THAM SỐ |
|---|---|---|---|---|---|---|
| H-500 stack (`T_fc`) | 45,0 | 0,065 (`[0,055; 0,085]`) | 2154 (`τ/R_th`) | 140 (`[91; 191]`) | **65,0** | $T_{\max}$: sổ tay H-500 V1.3 tr. PDF 8, 15; $\tau$: Donateo 2026b; $R_{\mathrm{th}}$: **SIÊU THAM SỐ** |
| Động cơ AXI 5345/20 (`T_mot`) | $T_{\mathrm{amb}}$ | 0,25 (`[0,15; 0,40]`) | 250 (`[180; 400]`) | 62,5 | **100,0** | $R_{\mathrm{th}}, C_{\mathrm{th}}$ và $T_{\max} \in [80; 120]\,^\circ\mathrm{C}$ đều là **SIÊU THAM SỐ** |
| ESC JETI SPIN 99/125 (`T_esc`) | $T_{\mathrm{amb}}$ | 0,55 (`[0,35; 0,85]`) | 80 (`[50; 120]`) | 44,0 | **80,0** | Chưa chọn mẫu; $1-\eta_{\mathrm{esc}} \in [0{,}02; 0{,}05]$, $R_{\mathrm{th}}, C_{\mathrm{th}}, T_{\max} \in [70; 90]\,^\circ\mathrm{C}$ là **SIÊU THAM SỐ** |
| Cell A123 26650 (`T_bat`) | $T_{\mathrm{amb}}$ | 8,0 (`[5,0; 12,0]`) | 70 (`0,070 kg × 1000`) | 560,0 | **60,0** | $T_{\max}$ (−30…+60 °C) & khối lượng 70 g: datasheet MD100001-02 tr. 1; $R_{\mathrm{th}}, c_p$ là **SIÊU THAM SỐ** |

## 2. Kết quả 4 kịch bản thí nghiệm

Các kịch bản:
1. **KB1 — Nhiệm vụ chuẩn, không gió, danh định:** `lenh_doc` (`Tend = 200 s`), không gió, `T_amb = 25 °C`, `R_th_fc = 0,065 K/W`, `tau_fc = 140 s`.
2. **KB2 — Nhiệm vụ chuẩn, gió `mil_vua`, danh định:** `lenh_doc` (`Tend = 200 s`), gió Dryden `mil_vua` (`seed = 1`, `h_ref = 100 m`), tham số nhiệt danh định.
3. **KB3 — Nhiệm vụ chuẩn, gió `mil_vua`, đầu xấu SIÊU THAM SỐ nhiệt:** cùng chuỗi bay & gió `mil_vua` (`seed = 1`) như KB2, đặt `T_amb = 30 °C` (đầu trên dải 5–30 °C của sổ tay H-500 V1.3 tr. PDF 15), `R_th_fc = 0,085 K/W`, `tau_fc = 91 s`.
4. **KB4 — Bay kéo dài 600 s ở 25 m/s + leo, danh định:** bay bằng 100 m trong 20 s đầu, leo dốc `1,5 m/s` lên 300 m (`t = 20–153,3 s`), sau đó giữ hành trình 25 m/s ở 300 m tới `600 s`; không gió; tham số nhiệt danh định (`tau_fc = 140 s`).

### Bảng 1. Nhiệt độ cực đại từng linh kiện so với giới hạn

| Kịch bản | Mất kiểm soát | $T_{fc}$ max / cuối [°C] (GH 65) | Biên $T_{fc}$ [K] | Thời gian $T_{fc} > 65$ [s] | $T_{bat}$ max [°C] (GH 60) | $T_{mot}$ max [°C] (GH 100) | $T_{esc}$ max [°C] (GH 80) | Cảnh báo nhiệt | HỎNG điện/cơ |
|---|---|---|---|---|---|---|---|---|---|
| KB1 (Nhiệm vụ chuẩn, không gió, danh định) | - | **56,35** / 56,35 | 8,65 | 0,00 | 25,34 | 42,77 | 36,75 | 0 | 0 |
| KB2 (Nhiệm vụ chuẩn, gió mil_vua (seed 1), danh định) | - | **56,42** / 56,42 | 8,58 | 0,00 | 25,54 | 43,49 | 37,67 | 0 | 0 |
| KB3 (Nhiệm vụ chuẩn, gió mil_vua (seed 1), đầu xấu nhiệt (30 °C, R_th=0,085, τ=91 s)) | - | **72,64** / 72,64 | −7,64 | 97,31 | 30,54 | 48,49 | 42,67 | 1 | 0 |
| KB4 (Bay kéo dài 600 s ở 25 m/s + leo, danh định (τ_fc = 140 s)) | - | **56,96** / 55,59 | 8,04 | 0,00 | 25,39 | 42,68 | 38,10 | 0 | 0 |

### Bảng 2. Tổn hao nhiệt trung bình / cực đại và trạng thái điện chính

| Kịch bản | $P_{\mathrm{loss,fc}}$ TB / max [W] | $P_{\mathrm{loss,mot}}$ TB / max [W] | $P_{\mathrm{loss,esc}}$ TB / max [W] | $P_{\mathrm{loss,bat}}$ TB / max [W/cell] | $i_{fc}$ TB [A] | SOC cuối | H₂ [g] |
|---|---|---|---|---|---|---|---|
| KB1 | 525,9 / 548,7 | 74,1 / 99,6 | 21,5 / 37,3 | 0,146 / 0,646 | 34,04 | 0,718 | 1,71 |
| KB2 | 528,4 / 548,7 | 75,8 / 111,0 | 22,6 / 43,3 | 0,224 / 0,949 | 34,14 | 0,706 | 1,71 |
| KB3 | 528,4 / 548,7 | 75,8 / 111,0 | 22,6 / 43,3 | 0,224 / 0,949 | 34,14 | 0,706 | 1,71 |
| KB4 | 487,3 / 548,7 | 64,7 / 89,0 | 16,5 / 31,4 | 0,055 / 0,461 | 32,66 | 0,692 | 4,91 |

![Diễn biến nhiệt độ 4 linh kiện theo thời gian](nhiet.png)

## 3. Phân tích phát hiện chính: nguy cơ quá nhiệt H-500 khi chạy 35 A kéo dài ở 30 °C

1. **Stack H-500 là linh kiện duy nhất tiếp cận và vượt giới hạn nhiệt.** Do máy bay 20,72 kg cần khoảng 511 W ở bus khi bay bằng 25 m/s (vượt công suất thực 484 W của một stack H-500), stack bị ghìm sát dòng định mức 35 A (trung bình 34,04 A ở KB1, 32,66 A ở KB4), tỏa nhiệt gần như liên tục $\approx 487,3\text{ W}$ ($v_{fc} \approx 14,42\text{ V}$).
2. **Ở điều kiện danh định ($T_{amb} = 25\,^\circ\mathrm{C}$, $R_{th,fc} = 0{,}065\text{ K/W}$, $\tau_{fc} = 140\text{ s}$):** trong nhiệm vụ 200 s (KB1 & KB2), $T_{fc}$ tăng từ 45,0 °C lên 56,35 °C (KB1) và 56,42 °C (KB2), còn dưới 65 °C vì 200 s mới bằng $1{,}43\,\tau_{fc}$. Khi kéo dài lên 600 s ($4{,}29\,\tau_{fc}$, KB4), $T_{fc}$ tiệm cận bão hòa ở 56,96 °C (cân bằng lý thuyết $25 + 0{,}065 \times 548,7 \approx 60,67\,^\circ\mathrm{C}$), chỉ còn biên nhiệt 8,04 K so với ngưỡng ngắt 65 °C.
3. **Nguy cơ quá nhiệt H-500 ở đầu xấu SIÊU THAM SỐ (KB3: $T_{amb} = 30\,^\circ\mathrm{C}$, $R_{th,fc} = 0{,}085\text{ K/W}$, $\tau_{fc} = 91\text{ s}$):** stack vượt ngưỡng ngắt 65 °C ngay tại **$t = 102,69\text{ s}$**, nằm trên 65 °C suốt **97,31 s** trên nhiệm vụ 200 s và đạt đỉnh **72,64 °C** (vượt giới hạn 7,64 K).
4. **Nguy cơ xảy ra ngay cả khi $R_{th,fc}$ giữ giá trị danh định 0,065 K/W nếu môi trường đạt 30 °C** (đầu trên dải nhiệt độ môi trường 5–30 °C của sổ tay H-500 V1.3 tr. PDF 15): nhiệt độ cân bằng khi chạy liên tục 35 A là $30 + 0{,}065 \times 548,7 \approx 65,67\,^\circ\mathrm{C} > 65\,^\circ\mathrm{C}$. Bảng 3 kiểm tra trực tiếp trên đúng chuỗi tải 600 s của KB4:

### Bảng 3. Độ nhạy nhiệt độ H-500 trên chuyến bay kéo dài 600 s (KB4)

| Trường hợp trên chuỗi điện KB4 (600 s) | $T_{amb}$ [°C] | $R_{th,fc}$ [K/W] | $\tau_{fc}$ [s] | $T_{fc}$ cân bằng ở 35 A [°C] | $T_{fc}$ max đo được [°C] | Bắt đầu vượt 65 °C [s] | Thời gian vượt 65 °C [s] |
|---|---|---|---|---|---|---|---|
| Danh định (môi trường 25 °C) | 25 | 0,065 | 140 | 60,67 | **56,96** | — | 0,00 |
| Đầu trên R_th ở 25 °C (tản nhiệt kém) | 25 | 0,085 | 140 | 71,64 | **65,60** | 209,67 | 76,16 |
| Môi trường 30 °C, R_th danh định | 30 | 0,065 | 140 | 65,67 | **60,99** | — | 0,00 |
| Môi trường 30 °C, đầu xấu nhiệt (KB3 kéo dài 600 s) | 30 | 0,085 | 91 | 76,64 | **73,35** | 104,21 | 495,79 |

5. **Động cơ, ESC và cell ắc quy đều còn biên nhiệt lớn trên cả 4 kịch bản:**
   - **Động cơ AXI 5345/20:** $T_{mot}$ max đạt 42,77 °C (KB1), 43,49 °C (KB2), 48,49 °C (KB3) và 42,68 °C (KB4, đạt đỉnh cuối pha leo 153 s rồi hạ về 40,20 °C khi bay hành trình 25 m/s) — rất xa giới hạn SIÊU THAM SỐ 100 °C (và thấp hơn cả đầu dưới 80 °C).
   - **ESC JETI SPIN 99/125:** ở mức tổn hao danh định 3 %, $T_{esc}$ max chỉ đạt 36,75–42,67 °C (KB1–KB3) và 38,10 °C (KB4). Kiểm tra thêm cả khoảng SIÊU THAM SỐ $1 - \eta_{esc} \in [0{,}02;\; 0{,}05]$ trên chuỗi gió `mil_vua` ở $T_{amb} = 30\,^\circ\mathrm{C}$: $T_{esc}$ max tăng từ 38,44 °C ($2\,\%$) lên 42,67 °C ($3\,\%$) và 51,11 °C ($5\,\%$) — vẫn dưới cả đầu dưới 70 °C của khoảng $T_{\max,\mathrm{esc}}$.
   - **Cell A123 ANR26650M1A:** do dòng xả mỗi cell trong các kịch bản này nhỏ ($P_{loss,bat}$ trung bình tối đa 0,224 W/cell) và hằng số thời gian dài ($\tau_{bat} = 560\text{ s}$), $T_{bat}$ tăng rất ít (max 30,54 °C ở KB3, 25,39 °C ở KB4), còn biên tối thiểu 29,46 K so với giới hạn 60 °C.
6. **Tác động của gió `mil_vua` (KB2 vs KB1):** chênh lệch nhiệt độ cực đại giữa KB2 và KB1 rất nhỏ ($\Delta T_{fc} = 0,07\text{ K}$, $\Delta T_{mot} = 0,72\text{ K}$, $\Delta T_{esc} = 0,92\text{ K}$, $\Delta T_{bat} = 0,20\text{ K}$) vì dao động gió có thang thời gian vài giây bị các hằng số thời gian nhiệt 44–560 s lọc phẳng.

## 4. Kiểm chứng 4 quy tắc nhiệt `[[kiem]]` trong `config/gioi_han.toml` qua `sim/kiem_gioi_han.py`

Chạy `sim.kiem_gioi_han.kiem(L)` (đọc trực tiếp 20 quy tắc từ `config/gioi_han.toml`) sau khi gắn 4 khóa `T_fc`, `T_bat`, `T_mot`, `T_esc` vào log `L`:

### KB1 — Nhiệm vụ chuẩn, không gió, danh định

| mức | đại lượng | xấu nhất | giới hạn | tổng thời gian vượt (s) | đoạn dài nhất (s) | bắt đầu (s) |
|---|---|---|---|---|---|---|
| cảnh báo | Dòng stack H-500 so với ngưỡng 30 A của bộ điều khiển (`i_fc`) | 35 A | ≤ 30 A | 177.03 | 175.23 | 0.00 |
| cảnh báo | Dòng siêu tụ so với dòng liên tục 10 A (`i_sc`) | 27.82 A | ≤ 10 A | 1.30 | 1.30 | 100.43 |

### KB2 — Nhiệm vụ chuẩn, gió mil_vua (seed 1), danh định

| mức | đại lượng | xấu nhất | giới hạn | tổng thời gian vượt (s) | đoạn dài nhất (s) | bắt đầu (s) |
|---|---|---|---|---|---|---|
| cảnh báo | Dòng stack H-500 so với ngưỡng 30 A của bộ điều khiển (`i_fc`) | 35 A | ≤ 30 A | 180.32 | 178.51 | 0.00 |
| cảnh báo | Dòng siêu tụ so với dòng liên tục 10 A (`i_sc`) | 25.51 A | ≤ 10 A | 11.88 | 1.88 | 4.67 |

### KB3 — Nhiệm vụ chuẩn, gió mil_vua (seed 1), đầu xấu nhiệt (30 °C, R_th=0,085, τ=91 s)

| mức | đại lượng | xấu nhất | giới hạn | tổng thời gian vượt (s) | đoạn dài nhất (s) | bắt đầu (s) |
|---|---|---|---|---|---|---|
| cảnh báo | Dòng stack H-500 so với ngưỡng 30 A của bộ điều khiển (`i_fc`) | 35 A | ≤ 30 A | 180.32 | 178.51 | 0.00 |
| cảnh báo | Dòng siêu tụ so với dòng liên tục 10 A (`i_sc`) | 25.51 A | ≤ 10 A | 11.88 | 1.88 | 4.67 |
| cảnh báo | Nhiệt độ stack pin nhiên liệu H-500 (`T_fc`) | 72.64 °C | ≤ 65 °C | 97.31 | 97.31 | 102.69 |

### KB4 — Bay kéo dài 600 s ở 25 m/s + leo, danh định (τ_fc = 140 s)

| mức | đại lượng | xấu nhất | giới hạn | tổng thời gian vượt (s) | đoạn dài nhất (s) | bắt đầu (s) |
|---|---|---|---|---|---|---|
| cảnh báo | Dòng stack H-500 so với ngưỡng 30 A của bộ điều khiển (`i_fc`) | 35 A | ≤ 30 A | 577.03 | 575.23 | 0.00 |

Nhận xét kiểm chứng:
- Tổng số vi phạm mức **HỎNG** trên cả 4 kịch bản: **0** (không lần chạy nào hỏng điện/cơ).
- Ở **KB3**, quy tắc kiểm nhiệt mới bắt đúng cảnh báo `T_fc > 65 °C` ở mức `canh_bao` (đúng nguyên tắc repo vì `R_th_fc` và `tau_fc` là siêu tham số), bên cạnh hai cảnh báo điện cũ (`i_fc > 30 A`, `|i_sc| > 10 A`).
- Các khóa nhiệt chưa có trong log của script cũ vẫn được `sim/kiem_gioi_han.py` tự động đưa vào `.bo_qua`, giữ tương thích ngược 100 % khi tích hợp vào `config/gioi_han.toml`.

## 5. Giới hạn của mô hình nhiệt hiện tại

- **Một chiều (hậu xử lý):** nhiệt độ chưa phản hồi ngược về điện áp phân cực $v_{fc}(T)$ của H-500, điện trở cuộn đồng $R_{\mathrm{motor}}(T)$ của động cơ, hay điện trở trong $R_{\mathrm{cell}}(T)$ của ắc quy.
- **$R_{\mathrm{th}}$ cố định:** chưa mô hình hóa sự phụ thuộc của hệ số đối lưu vào vận tốc bay $V_a$, mật độ không khí theo độ cao $\rho(h)$, hay tốc độ quạt làm mát tự điều chỉnh của bộ điều khiển H-500.
- **Chưa xét nhiệt DC/DC và siêu tụ:** chưa có mẫu DC/DC chính thức và chưa có datasheet nhiệt của module Yunasko.
- **Siêu tham số nhiệt:** các giá trị $R_{\mathrm{th}}, C_{\mathrm{th}}$ và $T_{\max}$ của động cơ, ESC cần đo thực nghiệm trên khung thật hoặc thử hầm gió trước khi nâng mức kiểm tra từ `canh_bao` lên `hong`.

## Tái lập

- Code: commit [`9cbfe22`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/9cbfe229bff8493a44e05c10426398882c0c356e) **có sửa chưa commit** <!-- tl -->
- Chạy lúc 2026-12-21 16:57 UTC <!-- tl -->
- Seed chuỗi gió: 1
- Kịch bản 1–3: lenh_doc (Tend = 200 s), bộ mốc ω_n = 9 rad/s, dt = 0.01 s; KB2 & KB3 dùng gió mil_vua (seed 1, h_ref = 100 m)
- Kịch bản 4: bay kéo dài 600 s ở Va = 25 m/s + leo dốc 1.5 m/s (100 → 300 m), không gió
- Tham số nhiệt danh định: T_amb = 25 °C, T_fc0 = 45 °C, R_th_fc = 0,065 K/W, tau_fc = 140 s; đầu xấu KB3: T_amb = 30 °C, R_th_fc = 0,085 K/W, tau_fc = 91 s
- Python 3.14.3; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2 (ghim ở requirements.txt)
