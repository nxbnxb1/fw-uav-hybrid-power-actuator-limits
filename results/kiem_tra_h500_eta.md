# Kiểm tra trùng hiệu suất η = 0,95 (MODEL.md 2.4) và độ nhạy Horizon H-500

Tạo bởi `scripts/kiem_tra_h500_eta.py` (mọi số liệu, bảng và hình dưới đây được tính trực tiếp từ code trong repo). Giải quyết 3 điểm trong mục "Cần anh xem" của [docs/bao_cao/2026-12-19.md](../docs/bao_cao/2026-12-19.md): (1) nghi vấn tính hiệu suất DC/DC η = 0,95 hai lần trong `docs/MODEL.md` mục 2.4 và kiểm toán code; (2) độ nhạy ngưỡng dòng stack H-500 (30 A vs 35 A vs 42 A); (3) độ nhạy khối lượng stack + bộ điều khiển H-500 V1.3 (3370 g + 627 g) so với V1.1 (2520 g + 400 g).

## Tóm tắt kết luận chính

1. **Xác nhận `docs/MODEL.md` mục 2.4 đã tính hiệu suất `η = 0,95` HAI LẦN — còn code cân bằng bus ĐÚNG (chỉ tính 1 lần).** Bảng ở `docs/MODEL.md` dòng 60–66 đặt nhãn cột là "cần ở bus [W]" nhưng các số `429, 511, 628, 727 W` thực chất là $(P_{\mathrm{mot}} + 20)/0{,}95$ (= công suất ở **đầu ra FC**, đã chia η một lần); sau đó dòng 69 lại nhân η thêm lần nữa xuống `460,3 W` (phía bus) rồi so với cột `511 W`. So sánh sai quy chiếu này tương đương dùng $\eta^2 = 0{,}9025$, kéo tụt $V_{\max,\mathrm{FC}}$ từ **24,18 m/s** xuống **23,32 m/s** (−0,85 m/s), thu hẹp sai dải bay bằng chỉ bằng FC từ `22,22–24,18 m/s` (rộng 1,96 m/s) xuống `22,22–23,32 m/s` (hụt 44 % bề rộng). Trong code, `sim/powertrain.py` và `sim/model.py` (`step`) tính η đúng 1 lần (sai số cân bằng bus `< 1e−12 W`); riêng `sim/model.py` dòng 118 (`reset`) **quên cộng `p_avionics = 20 W`** khi khởi tạo `i_fc` (không ảnh hưởng khi khởi tạo ở 25 m/s / 20,72 kg vì cả hai đều bão hòa 35 A, nhưng làm thiếu 1,6–2,7 A khi khởi tạo ở 22–24 m/s).
2. **Ngưỡng dòng H-500: 30 A làm giảm 22,5 W (4,7 %), còn 42 A KHÔNG tăng công suất mà gây HỎNG thấp áp (< 12 V).** Nếu ngưỡng 30 A (sổ tay V1.3 tr. PDF 32) là đúng: $P_{\mathrm{FC,max}}$ tụt từ `484,5 W` xuống `461,9 W`, $V_{\max,\mathrm{FC}}$ ở 20,72 kg tụt từ `24,18` xuống `23,38 m/s` (dải bay bằng chỉ bằng FC co còn `22,22–23,38 m/s`); trên nhiệm vụ chuẩn `lenh_doc` không gió, thời gian ga bị nguồn cắt tăng `18,17 → 31,27 s` (`mil_vua` trung vị `28,77 → 37,38 s`), SOC cuối giảm `0,7184 → 0,7139` (`mil_vua` `0,7265 → 0,7229`), đổi lại **xóa sạch cảnh báo vượt 30 A** trong `sim/kiem_gioi_han.py`. Ngược lại, đường P-I H-500 đạt đỉnh ngay tại **35,21 A** (`484,5 W`, chỉ hơn 35 A đúng `+0,05 W`) rồi đi xuống: kéo quá dòng lên 42 A làm điện áp sụt dưới ngưỡng ngắt **12,0 V** từ `39,83 A` (tới `10,52 V`, `424,0 W` ở 42 A) và `sim/kiem_gioi_han.py` đánh dấu **HỎNG** (`i_fc > 35 A` và `v_fc < 12 V`). Ngoài ra, phát hiện **lỗi ẩn trong `sim/fuel_cell.py` dòng 77–83**: nếu đặt thẳng `fuel_cell.i_max_stack = 42.0`, `current_for_power()` vi phạm giả thiết đơn điệu và cắt nhầm dòng FC xuống **26,12 A (424,0 W)**.
3. **Khối lượng H-500 V1.3 (+1,077 kg → 21,80 kg) làm xấu đồng thời cả dư lượng cánh lái lẫn nguồn:** ở 25 m/s bay bằng, dư lượng nâng mũi giảm `7,35° → 5,92°` (−1,44°); khi rẽ đều 45° ở 25 m/s thiếu cánh lái trầm trọng hơn (`−6,29° → −8,30°`, $\phi_{\max}$ trim được ở 25 m/s giảm `35,0° → 31,2°`); $V_{\min}$ bay bằng tăng `22,22 → 22,79 m/s`, trong khi $V_{\max,\mathrm{FC}}$ (35 A) tụt `24,18 → 23,64 m/s` → dải bay bằng chỉ bằng FC thu hẹp còn 22,79–23,64 m/s (rộng 0,85 m/s) (và nếu kết hợp ngưỡng 30 A thì dải FC là **RỖNG** ($V_{\min} = 22,79 > V_{\max,\mathrm{FC}} = 22,73$ m/s)). Trên nhiệm vụ chuẩn `lenh_doc` (35 A), máy bay 21,80 kg **không vi phạm mức HỎNG** datasheet (0/6 lần HỎNG, 2 cảnh báo như V1.1), nhưng ga bị nguồn cắt tăng `18,17 → 37,78 s` (không gió) và `28,77 → 35,83 s` (`mil_vua`), `|δe|` lớn nhất tăng `24,73° → 25,77°` (không gió) và `27,50° → 27,50°` (`mil_vua`, chạm giới hạn góc 27,5° ở 5/5 seed gió).

## 1. Kiểm tra tính hiệu suất η = 0,95 hai lần trong `docs/MODEL.md` mục 2.4 và code

### 1.1 Đối chiếu công suất trim ở 20,72 kg (`Va ∈ [20; 30] m/s`)

Với cấu hình danh định (`20,718 kg`, `V_bus = 44,4 V`, `p_avionics = 20 W`, `η = 0,95`, phụ trợ `4 %`): một stack H-500 ở 35 A tạo `504,67 W` thô, sau trừ 4 % phụ trợ còn **$P_{\mathrm{FC,max}} = 484,48$ W** (đầu ra FC trước DC/DC), đưa lên phía bus DC được **$P_{\mathrm{FC,bus,max}} = 0{,}95 \times 484,48 = 460,25$ W**.

| $V_a$ [m/s] | $\alpha$ [°] | $\delta_e$ [°] | ga | $P_{\mathrm{mot}}$ [W] | $P_{\mathrm{bus}} = P_{\mathrm{mot}}+20$ [W] | $P_{\mathrm{FC,cần}} = P_{\mathrm{bus}}/0{,}95$ [W] | Cột "cần ở bus" MODEL.md [W] | Dư phía FC ($484{,}5 - P_{\mathrm{FC,cần}}$) [W] | Dư phía bus ($460{,}3 - P_{\mathrm{bus}}$) [W] |
|---|---|---|---|---|---|---|---|---|---|
| 20,0 | 13,15 | −35,61 (repo −34,38*) | 0,685 | 354,8 | 374,8 | **394,5** | — | 90,0 | 85,5 |
| 22,0 | 10,47 | −28,19 | 0,727 | 387,1 | 407,1 | **428,6** | 429 | 55,9 | 53,1 |
| 23,0 | 9,37 | −25,16 | 0,751 | 409,3 | 429,3 | **451,9** | — | 32,6 | 31,0 |
| 24,0 | 8,41 | −22,50 | 0,775 | 435,3 | 455,3 | **479,3** | — | 5,2 | 5,0 |
| 24,2 | 8,23 | −22,00 | 0,780 | 441,0 | 461,0 | **485,2** | — | −0,7 | −0,7 |
| 25,0 | 7,56 | −20,15 | 0,801 | 465,1 | 485,1 | **510,6** | 511 | −26,1 | −24,8 |
| 28,0 | 5,53 | −14,52 | 0,882 | 577,0 | 597,0 | **628,4** | 628 | −143,9 | −136,7 |
| 30,0 | 4,49 | −11,66 | 0,939 | 670,8 | 690,8 | **727,2** | 727 | −242,7 | −230,5 |

*Lưu ý tại $V_a = 20{,}0$ m/s: `sim/trim.py` khóa cận $\delta_e \ge -0{,}6$ rad ($-34{,}38^\circ$) nên dừng chưa hội tụ (phần dư `1,6e−1`, $P_{\mathrm{mot}} = 373$ W); khi nới cận, trim hội tụ ở $\delta_e = -35{,}61^\circ$ (phần dư `< 1e−14`, $P_{\mathrm{mot}} = 355{,}0$ W). Cả hai đều vượt giới hạn $\pm 27{,}5^\circ$.*

**Chứng minh định lượng lỗi tính trùng η trong `docs/MODEL.md` dòng 60–70:**
- Cột cuối của bảng dòng 60–66 được đặt tên **"cần ở bus [W]"** nhưng bốn con số `429, 511, 628, 727 W` trùng chính xác tới từng watt với cột **$P_{\mathrm{FC,cần}} = (P_{\mathrm{mot}} + 20) / 0{,}95$** (`428,6; 510,6; 628,4; 727,2 W`), KHÔNG phải tải phía bus $P_{\mathrm{bus}} = P_{\mathrm{mot}} + 20$ (`407,1; 485,1; 597,0; 690,8 W`). Nghĩa là các số trong bảng **đã chia cho $\eta = 0{,}95$ một lần** để quy về phía đầu ra FC.
- Sau đó, dòng 69 viết *"484 W thực, tức khoảng 460 W ở bus: chỉ đủ bay bằng quanh 22–23 m/s"* và dòng 70 ghi *"22,3–23,3 m/s"* — tức đã lấy $P_{\mathrm{FC,bus,max}} = \eta P_{\mathrm{FC,max}} = 460,25$ W đem so trực tiếp với cột $P_{\mathrm{FC,cần}} = P_{\mathrm{bus}}/\eta$. Phép so sánh sai quy chiếu này tương đương điều kiện $P_{\mathrm{bus}} \le \eta^2 P_{\mathrm{FC,max}} = 0,9025 \times 484,48 = 437,24$ W (nhân tổn hao DC/DC **hai lần**!).
- Giải chính xác bằng `brentq`:
  - **Tính đúng (1 lần η, $P_{\mathrm{FC,cần}} \le 484{,}48$ W $\Leftrightarrow P_{\mathrm{bus}} \le 460{,}26$ W):** $V_{\max,\mathrm{FC}} = \mathbf{24,18}$ m/s (với phụ trợ siêu tham số `[6 %; 2 %]`: `23,83–24,50 m/s`); dải bay bằng chỉ bằng FC là **`22,22–24,18 m/s`** (bề rộng `1,96 m/s`).
  - **Tính sai (2 lần η, $P_{\mathrm{FC,cần}} \le 460{,}26$ W):** $V_{\max,\mathrm{FC}} = \mathbf{23,32}$ m/s — tái tạo chính xác từng chữ số con số `23,3 m/s` ở `docs/MODEL.md` dòng 70!
- **Phát hiện phụ ở `docs/MODEL.md` dòng 84 (và `config/hybrid.toml` dòng 30):** câu *"Bay bằng 25 m/s cần khoảng 423 W ở bus"* thực chất là số liệu cũ ở khối lượng khung BM **11 kg** ($P_{\mathrm{mot}} = 382,0$ W, $P_{\mathrm{bus}} = 402,0$ W, $P_{\mathrm{FC,cần}} = 423,2$ W) và cũng bị gắn nhầm nhãn "ở bus" thay vì "ở đầu ra FC". Ở 20,72 kg, bay bằng 25 m/s cần **485 W trên bus** (**511 W ở đầu ra FC**).

### 1.2 Kiểm toán code: `sim/powertrain.py` và `sim/model.py`

| Vị trí code | Công thức hiện hành | Quy chiếu công suất | Đánh giá |
|---|---|---|---|
| `sim/powertrain.py` dòng 7–9 | `eta * P_fc + eta^{±1} * P_b + eta^{±1} * P_sc = P_load` | Phía bus DC | **ĐÚNG** (mỗi bộ DC/DC tính `η` đúng 1 lần) |
| `sim/powertrain.py` dòng 47–55 (`bus_power_available`) | `e * p_fc + p_b_bus + e * p_sc_hi` | Phía bus DC | **ĐÚNG** (tính `η` 1 lần) |
| `sim/powertrain.py` dòng 57–66 (`step`) | `p_sc_bus = p_load - e * p_fc - p_b_bus`; `p_sc = p_sc_bus / e` (xả) hoặc `p_sc_bus * e` (sạc) | `p_sc_bus` phía bus → `p_sc` đầu cực SC | **ĐÚNG** (tính `η` 1 lần) |
| `sim/powertrain.py` dòng 99–103 (`FrequencySplitEMS`) | `p_fc_ref = lp_fc / e + ...`; `p_b_cmd = (lp_b - lp_fc) / e + ...` | `lp_*` phía bus → `p_*` đầu cực nguồn | **ĐÚNG** (tính `η` 1 lần) |
| `sim/model.py` dòng 125–131 | `p_motor_now() = V_in * max(i_m, 0)`; `p_load_now() = p_motor_now() + p_avionics` | Phía bus DC | **ĐÚNG** |
| `sim/model.py` dòng 142–155 (`step` cắt ga theo nguồn) | So `p_motor(d) + p_avionics` với `p_avail` (`e * p_fc + ...`) | Cả hai vế phía bus DC | **ĐÚNG** (tính `η` 1 lần) |
| `sim/model.py` dòng 171 (`step` gọi `pt.step`) | `p_load = aux['V_in'] * aux['i_m'] + bus['p_avionics']` | Phía bus DC | **ĐÚNG** (ghi chú nhỏ: không có `max(i_m, 0)` như dòng 127, không ảnh hưởng khi `i_m > 0`) |
| `sim/model.py` **dòng 118** (`reset`) | `fc.current_for_power(self.p_motor_now() / self.bus['eta_conv'])` | **Thiếu `+ p_avionics` (20 W)** | **LỖI NHỎ** (nên dùng `self.p_load_now() / self.bus['eta_conv']`) |

**Kiểm chứng trực tiếp bằng mô phỏng giữ trim 20 s trên `HybridUAV.step()`** (20,72 kg, đặt `i_fc_req = 35 A`, `p_b_cmd = 0 W`, đo công suất đầu cực siêu tụ `p_sc` trung bình 5 s cuối; `p_sc > 0` là SC phải xả bù, `p_sc < 0` là FC dư đang sạc SC):

| $V_a$ [m/s] | $V_a$ cuối [m/s] | $P_{\mathrm{mot}}$ cuối [W] | $P_{\mathrm{FC}}$ cuối [W] | $P_{\mathrm{SC}}$ trung bình 5 s cuối [W] | Số bước cắt ga | Sai số cân bằng bus lớn nhất [W] |
|---|---|---|---|---|---|---|
| 23,32 | 23,32 | 417,2 | 484,48 | **−21,89** | 0 | `0.0e+00` |
| 24,00 | 24,00 | 435,3 | 484,48 | **−4,71** | 0 | `0.0e+00` |
| 24,18 | 24,18 | 440,3 | 484,48 | **0,00** | 0 | `0.0e+00` |
| 24,50 | 24,50 | 449,7 | 484,48 | **9,96** | 0 | `0.0e+00` |

Tại `23,32 m/s` (mốc sai do tính trùng η), siêu tụ nhận điện sạc trung bình `−21,89 W` (FC còn dư lớn); đến đúng `24,18 m/s` thì $P_{\mathrm{SC}} \approx 0,00$ W; tới `24,50 m/s` siêu tụ mới phải xả bù `+9,96 W`. Đẳng thức cân bằng bus trong `sim/powertrain.py` thỏa mãn tới sai số máy (`< 1e−12 W`).

**Định lượng tác động của lỗi quên `+ p_avionics` ở `sim/model.py` dòng 118 (`HybridUAV.reset`):**

| $V_a$ khởi tạo [m/s] | $P_{\mathrm{mot}}/\eta$ [W] | $(P_{\mathrm{mot}}+20)/\eta$ [W] | $i_{\mathrm{FC}}(0)$ hiện tại [A] | $i_{\mathrm{FC}}(0)$ đúng [A] | Chênh $\Delta i_{\mathrm{FC}}(0)$ [A] | Thiếu $\Delta P_{\mathrm{FC}}(0)$ [W] |
|---|---|---|---|---|---|---|
| 22,0 | 407,5 | 428,6 | 24,73 | 26,52 | 1,79 | 21,1 |
| 23,0 | 430,8 | 451,9 | 26,73 | 28,82 | 2,09 | 21,1 |
| 24,0 | 458,2 | 479,3 | 29,54 | 32,82 | 3,28 | 21,1 |
| 24,2 | 464,2 | 485,2 | 30,29 | 35,00 | 4,71 | 20,3 |
| 25,0 | 489,5 | 510,6 | 35,00 | 35,00 | 0,00 | 0,0 |
| 28,0 | 607,3 | 628,4 | 35,00 | 35,00 | 0,00 | 0,0 |
| 30,0 | 706,1 | 727,2 | 35,00 | 35,00 | 0,00 | 0,0 |

Ở nhiệm vụ chuẩn (khởi tạo `25 m/s`, `20,72 kg`), cả $P_{\mathrm{mot}}/\eta = 489,5$ W lẫn $(P_{\mathrm{mot}}+20)/\eta = 510,6$ W đều vượt $P_{\mathrm{FC,max}} = 484,5$ W nên đều kẹp về `35,0 A` — **không làm sai kết quả các thí nghiệm hiện có ở 25 m/s**. Tuy nhiên khi khởi tạo dưới `24,2 m/s` (hoặc ở khung 11 kg tại 25 m/s: `24,30 A` thay vì `26,04 A`), dòng FC ban đầu bị đặt thấp hơn `1,6–2,7 A` (`~21 W` đầu ra FC), buộc siêu tụ xả bù 20 W trên bus trong vài giây đầu.

## 2. Độ nhạy ngưỡng dòng stack Horizon H-500 (30 A vs 35 A vs 42 A)

### 2.1 Đặc tính phân cực tĩnh trên dải `1–42 A`, ngưỡng thấp áp `12 V` và lỗi ẩn trong `sim/fuel_cell.py`

Đường phân cực tĩnh của H-500 được khớp trên dải `1–40 A` từ đồ thị sổ tay V1.1 tr. 29 (`data/h500_iv.csv`, sai số RMS `0,10 V`): $V(I) = 21{,}508 - 0{,}90716 \ln I - 0{,}13112 e^{0{,}096665 I}$, phụ trợ `4 %` (SIÊU THAM SỐ `[2; 6] %`, Donateo 2026). Trên đồ thị P-I số hóa của hãng (`data/h500_iv.csv`), công suất thô đạt đỉnh tại **`35,5 A`** (`502,9 W`), sau đó giảm dần về `477,6 W` và `12,01 V` ở `40,0 A`. Đường khớp trong `sim/fuel_cell.py` phản ánh đúng tính chất vật lý này:

| Mốc dòng | $I_{\mathrm{FC}}$ [A] | $V_{\mathrm{stack}}$ [V] | $P_{\mathrm{thô}}$ [W] | $P_{\mathrm{FC,thực}}$ (−4 %) [W] | $\Delta P$ so với 35 A [W] | $P_{\mathrm{bus,max}}$ [W] | H₂ [L/min] | Đủ H₂ (500 g) [h] | $V_{\max,\mathrm{FC}}$ 20,72 kg [m/s] | $V_{\max,\mathrm{FC}}$ 21,80 kg [m/s] |
|---|---|---|---|---|---|---|---|---|---|---|
| 30 A (ngưỡng bộ ĐK tr. 32) | 30,00 | 16,04 | 481,2 | **461,9** | −22,5 | 438,8 | 5,48 | 18,5 | 23,38 | 22,73 |
| 35 A (định mức tr. 15) | 35,00 | 14,42 | 504,7 | **484,5** | 0,0 | 460,3 | 6,39 | 15,8 | 24,18 | 23,64 |
| Đỉnh đường khớp (35.21 A) | 35,21 | 14,33 | 504,7 | **484,5** | 0,0 | 460,3 | 6,43 | 15,7 | 24,18 | 23,64 |
| Ngắt thấp áp 12 V (39.83 A) | 39,83 | 12,00 | 478,0 | **458,9** | −25,6 | 435,9 | 7,27 | 13,9 | 23,27 | 22,60 |
| 40 A (mép trên vùng khớp) | 40,00 | 11,90 | 475,9 | **456,8** | −27,6 | 434,0 | 7,30 | 13,8 | 23,19 | 22,51 |
| 42 A (ngắt quá dòng tr. 15, ngoại suy) | 42,00 | 10,52 | 441,7 | **424,0** | −60,5 | 402,8 | 7,67 | 13,2 | 21,78 | 20,69 |

**Ba phát hiện quan trọng từ đường đặc tính tĩnh:**
1. **Nếu ngưỡng 30 A (sổ tay V1.3 tr. PDF 32) là đúng:** công suất thực đầu ra FC tụt từ `484,48 W` xuống `461,94 W` (**−22,54 W**, tức **−4,65 %**; phía bus tụt `−21,41 W`, từ `460,3` xuống `438,8 W`). Tốc độ bay bằng tối đa chỉ bằng FC ở 20,72 kg tụt từ **`24,18 m/s`** xuống **`23,38 m/s`** (**−0,79 m/s**), làm bề rộng dải bay bằng chỉ bằng FC (`V_min = 22,22 m/s`) co gần một nửa từ `1,96 m/s` xuống `1,17 m/s`. Ở 25 m/s, FC thiếu tới `48,7 W` (so với `26,1 W` ở 35 A).
2. **Ngưỡng 42 A (sổ tay V1.3 tr. PDF 15) là bảo vệ quá dòng phần cứng, KHÔNG phải mức khai thác thêm công suất:** đường cong công suất đạt đỉnh tại **`35,21 A`** (`484,52 W`, chỉ nhỉnh hơn 35 A đúng `+0,05 W`). Vượt quá đỉnh, tổn hao nồng độ làm điện áp rơi nhanh: chạm ngưỡng ngắt thấp áp **`12,0 V`** (tr. PDF 15 & 32) tại **`39,83 A`** (`458,9 W`), và ngoại suy đến `42,0 A` (ngoài vùng số hóa `1–40 A`) điện áp chỉ còn **`10,52 V`**, công suất tụt xuống **`424,0 W`** (`−60,5 W` so với 35 A) trong khi tiêu thụ H₂ tăng `+20 %` (`7,67` vs `6,39 L/min`).
3. **Lỗi ẩn trong `sim/fuel_cell.py` khi đặt `fuel_cell.i_max_stack = 42.0` trực tiếp:** hàm `current_for_power(p)` (dòng 77–83) dùng `np.interp(np.clip(p, pp[0], pp[-1]), pp, ii)` với giả thiết $P(I)$ đồng biến trên `[i_min, i_max]`. Khi `i_max_stack = 42.0`, do $P(42) = 424,02$ W thấp hơn đỉnh `484,52 W`, hàm `np.clip` tự động cắt mọi yêu cầu công suất lớn hơn `424,0 W` về `424,0 W` và trả về **`26,12 A`** (kém hơn cả cấu hình 30 A!). Đồng thời thuộc tính `fc.p_max` trả về `424,02 W` thay vì `484,52 W`.

### 2.2 Kết quả nhiệm vụ chuẩn `lenh_doc` (không gió + 5 seed `mil_vua`, `ωn = 9 rad/s`) và kiểm giới hạn

Để phản ánh trọn vẹn ba khía cạnh của ngưỡng 42 A mà không sửa `sim/*.py`, cấu hình 42 A được chạy ở 3 biến thể: `42 A (code gốc)` = truyền thẳng `overrides={'fuel_cell.i_max_stack': 42.0}`; `42 A (đỉnh 35,21 A)` = bọc sửa `current_for_power` trên nhánh đồng biến `[1; 35,21] A`; `42 A (ngoại suy quá dòng)` = cho phép EMS kéo dòng lên 42 A khi tải vượt đỉnh công suất để kiểm chứng hành vi vùng `v_fc < 12 V`.

**Bảng 2a. Không gió (tất định, `20,72 kg`, `lenh_doc`, 200 s):**

| Cấu hình dòng FC | $P_{\mathrm{FC}}$ max / TB [W] | $i_{\mathrm{FC}}$ max [A] | $v_{\mathrm{FC}}$ min [V] | Ga bị nguồn cắt [s] | Giới hạn tốc độ ga [s] | SOC cuối | H₂ [g] | RMS h [m] | RMS $V_a$ [m/s] | HỎNG / cảnh báo |
|---|---|---|---|---|---|---|---|---|---|---|
| 30 A (ngưỡng bộ ĐK) | 461,9 / 458,4 | 30,00 | 16,04 | **31,27** | 31,80 | **0,7139** | 1,49 | 0,90 | 0,78 | **0** / 1 |
| **35 A (danh định repo)** | 484,5 / 478,5 | 35,00 | 14,42 | **18,17** | 17,74 | **0,7184** | 1,71 | 0,93 | 0,70 | **0** / 2 |
| 42 A (code gốc — lỗi tra bảng) | 424,0 / 424,0 | 26,12 | 16,91 | **52,60** | 53,06 | **0,7060** | 1,31 | 1,41 | 0,86 | **0** / 1 |
| 42 A (nhánh đồng biến 35,21 A) | 484,5 / 478,6 | 35,21 | 14,33 | **18,05** | 17,70 | **0,7185** | 1,72 | 0,93 | 0,70 | **1** / 2 |
| 42 A (ngoại suy kéo tới 42 A) | 484,5 / 426,5 | 42,00 | 10,52 | **52,49** | 52,94 | **0,7067** | 2,01 | 1,41 | 0,86 | **2** / 2 |

**Bảng 2b. Gió `mil_vua` (5 seed `1..5`, trung vị `[nhỏ nhất–lớn nhất]`, `20,72 kg`, `lenh_doc`):**

| Cấu hình dòng FC | $i_{\mathrm{FC}}$ max [A] | $v_{\mathrm{FC}}$ min [V] | Ga bị nguồn cắt [s] | SOC cuối | H₂ [g] | RMS h [m] | RMS $V_a$ [m/s] | Số lần HỎNG / 5 |
|---|---|---|---|---|---|---|---|---|
| 30 A (ngưỡng bộ ĐK) | 30,00 | 16,04 | 37,38 [2,69–60,59] | 0,7229 [0,7034–0,7306] | 1,46 [1,45–1,49] | 4,42 [1,90–14,18] | 1,65 [1,44–2,42] | **0 / 5** |
| **35 A (danh định repo)** | 35,00 | 14,42 | 28,77 [0,00–57,15] | 0,7265 [0,7063–0,7356] | 1,69 [1,65–1,71] | 3,97 [1,97–12,76] | 1,63 [1,44–2,07] | **0 / 5** |
| 42 A (code gốc — lỗi tra bảng) | 26,12 | 16,91 | 51,64 [11,17–82,38] | 0,7166 [0,6975–0,7223] | 1,29 [1,28–1,31] | 6,20 [1,90–17,14] | 1,76 [1,55–2,68] | **0 / 5** |
| 42 A (nhánh đồng biến 35,21 A) | 35,21 | 14,33 | 28,75 [0,00–57,15] | 0,7265 [0,7063–0,7356] | 1,70 [1,66–1,72] | 3,97 [1,97–12,76] | 1,63 [1,44–2,07] | **5 / 5** |
| 42 A (ngoại suy kéo tới 42 A) | 42,00 | 10,52 | 51,46 [11,09–82,35] | 0,7181 [0,6983–0,7239] | 2,00 [1,94–2,02] | 6,15 [1,90–17,13] | 1,76 [1,55–2,68] | **5 / 5** |

**Chi tiết kiểm tra giới hạn datasheet (`sim/kiem_gioi_han.py`) cho 3 ngưỡng dòng (lần không gió và 5 seed `mil_vua`):**

- **30 A:** không gió — HỎNG: không; cảnh báo: Dòng siêu tụ so với dòng liên tục 10 A (xấu nhất `30,10 A`, vượt `1,13 s`). Trên 5 seed `mil_vua`: **0/5 lần HỎNG**.
- **35 A (danh định):** không gió — HỎNG: không; cảnh báo: Dòng stack H-500 so với ngưỡng 30 A của bộ điều khiển (xấu nhất `35,00 A`, vượt `177,03 s`), Dòng siêu tụ so với dòng liên tục 10 A (xấu nhất `27,82 A`, vượt `1,30 s`). Trên 5 seed `mil_vua`: **0/5 lần HỎNG**.
- **42 A (code gốc):** không gió — HỎNG: không; cảnh báo: Dòng siêu tụ so với dòng liên tục 10 A (xấu nhất `25,83 A`, vượt `0,69 s`). Trên 5 seed `mil_vua`: **0/5 lần HỎNG**.
- **42 A (nhánh đồng biến):** không gió — HỎNG: Dòng stack H-500 (định mức) (xấu nhất `35,21 A`, vượt `172,21 s`, từ `0,00 s`); cảnh báo: Dòng stack H-500 so với ngưỡng 30 A của bộ điều khiển (xấu nhất `35,21 A`, vượt `177,08 s`), Dòng siêu tụ so với dòng liên tục 10 A (xấu nhất `27,81 A`, vượt `1,30 s`). Trên 5 seed `mil_vua`: **5/5 lần HỎNG**.
- **42 A (ngoại suy kéo tới 42 A):** không gió — HỎNG: Dòng stack H-500 (định mức) (xấu nhất `42,00 A`, vượt `174,22 s`, từ `0,00 s`), Điện áp stack H-500 (xấu nhất `10,52 V`, vượt `172,67 s`, từ `27,33 s`); cảnh báo: Dòng stack H-500 so với ngưỡng 30 A của bộ điều khiển (xấu nhất `42,00 A`, vượt `177,08 s`), Dòng siêu tụ so với dòng liên tục 10 A (xấu nhất `25,82 A`, vượt `0,69 s`). Trên 5 seed `mil_vua`: **5/5 lần HỎNG**.

**Nhận xét Mục 2:**
- So với 35 A, giới hạn **30 A** làm thời gian ga bị nguồn cắt tăng thêm `+13,10 s` (không gió) và `+8,61 s` (`mil_vua` trung vị); SOC cuối tụt thêm `0,46 %` (không gió) và `0,37 %` (`mil_vua`), do ắc quy phải xả bù thêm ~`22,5 W` gần như liên tục suốt đoạn leo và hành trình 30 m/s. Lượng H₂ tiêu thụ giảm `0,22 g` (vì dòng FC nhỏ hơn 14 %), và không còn cảnh báo `i_fc > 30 A` (còn duy nhất cảnh báo xung SC `> 10 A`).
- Với **42 A**: dùng nhánh đồng biến (`35,21 A`) cho kết quả bay gần như trùng khít `35 A` (chênh thời gian cắt ga `< 0,1 s`, SOC chênh `< 0,0001`), chỉ tạo thêm vi phạm HỎNG hình thức `i_fc = 35,21 > 35,0 A`; trong khi kéo quá dòng lên `42 A` (ngoại suy) vừa **làm xấu mọi chỉ tiêu năng lượng** (ga bị nguồn cắt tăng lên `52,49 s`, SOC cuối tụt còn `0,7067`, H₂ vọt lên `2,01 g`) vừa vi phạm **HỎNG ngắt thấp áp `v_fc = 10,52 V < 12,0 V`** ở `6/6` lần chạy (từ `t ≈ 27,3 s`). Do đó, **42 A chắc chắn là ngưỡng ngắt sự cố, không phải mức công suất vận hành**; lựa chọn kỹ thuật thực chất chỉ nằm giữa **35 A** (định mức) và **30 A** (nếu bộ điều khiển thật ngắt ở 30 A).

## 3. Độ nhạy khối lượng stack H-500 V1.3 (3370 g + 627 g) so với V1.1 (2520 g + 400 g)

### 3.1 Chênh lệch khối lượng, bảng trim bay bằng và rẽ đều 45°

- **V1.1 (`config/hybrid.toml`):** stack `2,520 kg` + bộ điều khiển `0,400 kg` = `2,920 kg` → tổng hệ nguồn `9,718 kg` → máy bay **`20,718 kg`** (`20,72 kg`, tải trọng cánh `W/S = 37,67 kg/m²`).
- **V1.3 (sổ tay `Manual_FCS-C500_V1.3_EN` tr. PDF 15, `docs/GIOI_HAN.md` 2.5):** stack `3,370 kg` (`+0,850 kg`) + bộ điều khiển `0,627 kg` (`+0,227 kg`) = `3,997 kg` → tăng **`+1,077 kg` (+5,20 %)** → tổng hệ nguồn `10,795 kg` → máy bay **`21,795 kg`** (`21,80 kg`, tải trọng cánh `W/S = 39,63 kg/m²`).
- **SIÊU THAM SỐ mô men quán tính $k_J$ ở 21,80 kg:** giữ quy tắc `config/hybrid.toml [mass]` ($k_J \in [1{,}00;\ m/11]$): tại 21,80 kg khoảng mới là **`[1,00; 1,98]`**, trung điểm **`1,49`** (so với `[1,00; 1,88]`, danh định `1,44` ở 20,72 kg). Trim tĩnh không phụ thuộc $k_J$; mô phỏng vòng kín so sánh chính giữ $k_J = 1{,}44$ để cô lập hiệu ứng khối lượng, và kiểm thêm độ nhạy ở $k_J = 1{,}49$ và $1{,}98$.

**Bảng 3a. Trim bay bằng tại 21,80 kg (V1.3) đối chiếu 20,72 kg (V1.1), trọng tâm như BM (`Δx = 0`, `δmax = 27,5°`):**

| $V_a$ [m/s] | $\alpha$ 21,8 kg [°] | $\delta_e$ 21,8 kg (vs 20,7 kg) [°] | Dư lên 21,8 kg [°] | Ga 21,8 kg | $P_{\mathrm{mot}}$ 21,8 kg [W] | $P_{\mathrm{bus}}$ [W] | $P_{\mathrm{FC,cần}}$ [W] | FC dư 35 A / 30 A [W] | Hợp lệ |
|---|---|---|---|---|---|---|---|---|---|
| 20,0 | 13,95 | −37,82 (−35,61) | −10,32 | 0,693 | 374,7 | 394,7 | 415,5 | 69,0 / 46,5 | không |
| 22,0 | 11,13 | −30,03 (−28,19) | −2,53 | 0,733 | 403,9 | 423,9 | 446,2 | 38,2 / 15,7 | không |
| 23,0 | 9,98 | −26,85 (−25,16) | 0,65 | 0,756 | 424,9 | 444,9 | 468,3 | 16,2 / −6,3 | có |
| 24,0 | 8,97 | −24,06 (−22,50) | 3,44 | 0,780 | 449,8 | 469,8 | 494,5 | −10,0 / −32,6 | có |
| 24,2 | 8,79 | −23,54 (−22,00) | 3,96 | 0,785 | 455,2 | 475,2 | 500,2 | −15,8 / −38,3 | có |
| 25,0 | 8,08 | −21,58 (−20,15) | 5,92 | 0,805 | 478,6 | 498,6 | 524,8 | −40,4 / −62,9 | có |
| 28,0 | 5,94 | −15,67 (−14,52) | 11,83 | 0,885 | 588,2 | 608,2 | 640,2 | −155,7 / −178,2 | có |
| 30,0 | 4,86 | −12,66 (−11,66) | 14,84 | 0,942 | 680,8 | 700,8 | 737,6 | −253,2 / −275,7 | có |

**Bảng 3b. Tổng hợp các chỉ số biên điều khiển và nguồn: V1.1 (`20,72 kg`) vs V1.3 (`21,80 kg`):**

| Chỉ số (`Δx = 0`, `δmax = 27,5°`, phụ trợ `4 %`) | V1.1 (20,72 kg) | V1.3 (21,80 kg) | Chênh lệch (V1.3 − V1.1) |
|---|---|---|---|
| Bay bằng 25 m/s: $\delta_e$ trim [°] | −20,15 | −21,58 | −1,44 |
| Bay bằng 25 m/s: **dư lượng nâng mũi** ($27{,}5 + \delta_e$) [°] | 7,35 | 5,92 | −1,44 |
| Bay bằng 25 m/s: $P_{\mathrm{mot}}$ [W] | 465,1 | 478,6 | +13,5 |
| Bay bằng 25 m/s: $P_{\mathrm{FC,cần}}$ [W] | 510,6 | 524,8 | +14,2 |
| Rẽ đều 45° ở 25 m/s: $\delta_e$ trim [°] | −33,79 | −35,80 | −2,01 |
| Rẽ đều 45° ở 25 m/s: **dư lượng nâng mũi** [°] | −6,29 | −8,30 | −2,01 |
| Góc nghiêng rẽ đều lớn nhất trim được ở 25 m/s ($\phi_{\max}$) [°] | 34,98 | 31,24 | −3,74 |
| $V_{\min}$ bay bằng (`δmax = 27,5°`) [m/s] | 22,22 | 22,79 | +0,57 |
| $V_{\min}$ bay bằng (`δmax = 25° / 30°`) [m/s] | 23,06 / 21,46 | 23,65 / 22,01 | +0,59 / +0,55 |
| $V_{\min}$ rẽ đều 45° (`δmax = 27,5°`) [m/s] | 27,17 | 27,83 | +0,66 |
| $V_{\max,\mathrm{FC}}$ bay bằng ở **35 A** (484,5 W) [m/s] | 24,18 | 23,64 | −0,54 |
| $V_{\max,\mathrm{FC}}$ bay bằng ở 35 A, phụ trợ `[6 %; 2 %]` [m/s] | 23,83–24,50 | 23,25–24,00 | −0,58 / −0,50 |
| $V_{\max,\mathrm{FC}}$ bay bằng ở **30 A** (461,9 W) [m/s] | 23,38 | 22,73 | −0,65 |
| Bề rộng dải bay bằng chỉ bằng FC ở 35 A ($V_{\max,\mathrm{FC}} - V_{\min}$) [m/s] | 1,96 | 0,85 | −1,11 |
| Bề rộng dải bay bằng chỉ bằng FC ở 30 A [m/s] | 1,17 | −0,05 | −1,22 |
| $V_{\max}$ bay bằng ở ga = 1 [m/s] | 32,08 | 32,02 | −0,06 |
| Góc leo lớn nhất / tốc độ leo lớn nhất ở 25 m/s, ga = 1 [° / m/s] | 6,92° / 3,01 m/s | 6,45° / 2,81 m/s | −0,47° / −0,20 m/s |

Tốc độ leo lớn nhất ở 25 m/s, ga = 1 giảm từ `3,01` xuống `2,81 m/s` (vẫn lớn hơn `TOC_DO_LEO = 1,5 m/s` của `lenh_doc`, nhưng dự trữ leo giảm `6,8 %`). Đáng chú ý nhất: khi tăng `+1,077 kg`, **$V_{\min}$ tăng +0,57 m/s** còn **$V_{\max,\mathrm{FC}}$ (35 A) giảm −0,54 m/s** — dải bay bằng chỉ bằng FC co lại còn 22,79–23,64 m/s (rộng 0,85 m/s); nếu kết hợp thêm ngưỡng 30 A thì dải bay chỉ bằng FC trở thành **RỖNG** ($V_{\min} = 22,79 > V_{\max,\mathrm{FC}} = 22,73$ m/s)!

### 3.2 Kết quả nhiệm vụ chuẩn ở 21,80 kg và kiểm tra giới hạn datasheet

**Bảng 3c. Nhiệm vụ chuẩn `lenh_doc` (`ωn = 9`, không gió và 5 seed `mil_vua`) và đối chiếu `lenh_chuan` (không gió):**

| Cấu hình | Chế độ gió / lệnh | $|\delta_e|$ max [°] | Thời gian chạm góc $\delta_e$ [s] | Ga bị nguồn cắt [s] | SOC cuối | H₂ [g] | RMS h [m] | RMS $V_a$ [m/s] | $i_m$ max [A] | $|i_{\mathrm{sc}}|$ max [A] | HỎNG / CB |
|---|---|---|---|---|---|---|---|---|---|---|---|
| V1.1 (20,72 kg, 35 A, $k_J=1{,}44$) | không gió / `lenh_doc` | 24,73 | 0,00 | 18,17 | 0,7184 | 1,71 | 0,93 | 0,70 | 28,0 | 27,8 | **0** / 2 |
| **V1.3 (21,80 kg, 35 A, $k_J=1{,}44$)** | không gió / `lenh_doc` | 25,77 | 0,00 | 37,78 | 0,7141 | 1,72 | 0,96 | 0,81 | 27,7 | 29,5 | **0** / 2 |
| V1.3 (21,80 kg, 35 A, $k_J=1{,}49$) | không gió / `lenh_doc` | 26,87 | 0,00 | 37,76 | 0,7135 | 1,72 | 0,98 | 0,85 | 27,8 | 30,2 | **0** / 2 |
| V1.3 (21,80 kg, 35 A, $k_J=1{,}98$) | không gió / `lenh_doc` | 27,50 | 1,38 | 36,74 | 0,7132 | 1,72 | 0,75 | 0,85 | 28,4 | 30,2 | **0** / 2 |
| V1.3 + 30 A (21,80 kg, $k_J=1{,}44$) | không gió / `lenh_doc` | 25,40 | 0,00 | 47,56 | 0,7095 | 1,49 | 1,42 | 0,81 | 26,3 | 24,8 | **0** / 1 |
| V1.1 (20,72 kg, 35 A) — `lenh_chuan` | không gió / `lenh_chuan` | 25,89 | 0,00 | 37,57 | 0,7192 | 1,71 | 26,75 | 0,99 | 30,5 | 21,5 | **0** / 2 |
| V1.3 (21,80 kg, 35 A) — `lenh_chuan` | không gió / `lenh_chuan` | 27,09 | 0,00 | 44,26 | 0,7139 | 1,72 | 28,16 | 1,01 | 30,4 | 22,6 | **0** / 2 |

**Đối chiếu trên 5 seed gió `mil_vua` (`lenh_doc`, trung vị `[nhỏ nhất–lớn nhất]`):**

| Cấu hình | $|\delta_e|$ max [°] | Thời gian chạm góc $\delta_e$ [s] | Thời gian chạm tốc độ $\delta_e$ [s] | Ga bị nguồn cắt [s] | SOC cuối | RMS h [m] | $i_m$ max [A] | $|i_{\mathrm{sc}}|$ max [A] | Số lần HỎNG / 5 |
|---|---|---|---|---|---|---|---|---|---|
| V1.1 (20,72 kg, 35 A) | 27,50 [27,50–27,50] | 2,40 [0,90–3,94] | 0,00 [0,00–0,00] | 28,77 [0,00–57,15] | 0,7265 [0,7063–0,7356] | 3,97 [1,97–12,76] | 32,7 [32,1–33,0] | 23,9 [19,7–32,2] | **0 / 5** |
| **V1.3 (21,80 kg, 35 A)** | 27,50 [27,50–27,50] | 9,59 [5,55–12,70] | 0,00 [0,00–0,00] | 35,83 [2,49–59,04] | 0,7246 [0,7025–0,7326] | 5,41 [2,24–16,09] | 32,2 [31,9–32,8] | 24,9 [22,1–29,0] | **0 / 5** |
| V1.3 + 30 A (21,80 kg, 30 A) | 27,50 [27,50–27,50] | 10,69 [5,50–13,86] | 0,00 [0,00–0,00] | 47,53 [5,48–70,99] | 0,7207 [0,6991–0,7277] | 6,80 [2,21–17,83] | 32,2 [31,8–32,8] | 23,8 [21,8–29,6] | **0 / 5** |

**Nhận xét Mục 3:**
- **Kiểm tra giới hạn datasheet (`sim/kiem_gioi_han.py`):** mọi lần chạy ở 21,80 kg (cả `lenh_doc` không gió, 5 seed `mil_vua`, lẫn `lenh_chuan` không gió và tổ hợp `V1.3 + 30 A`) đều cho **0 vi phạm mức HỎNG** (dòng động cơ tối đa `27,7 A < 85 A` không gió và `32,8 A` khi có gió; vòng quay cánh quạt `658 rad/s < 785 rad/s`; dòng SC đỉnh `29,0 A < 50 A`). Các cảnh báo giống V1.1: `i_fc > 30 A` (trừ khi giới hạn 30 A) và `|i_sc| > 10 A`.
- **Độ nhạy siêu tham số quán tính $k_J$ ở 21,80 kg:** nâng $k_J$ từ `1,44` lên `1,49` (trung điểm mới) và `1,98` (đầu trên mới) hầu như không đổi các chỉ tiêu năng lượng (ga bị nguồn cắt: `37,78` / `37,76` / `36,74 s`; SOC cuối: `0,7141` / `0,7135` / `0,7132`); chỉ có $|\delta_e|$ lớn nhất nhích nhẹ `25,77° → 26,87° → 27,50°`.
- **Tác động nghiêm trọng nhất của V1.3 là thu hẹp biên thiết kế tĩnh:** trên nhiệm vụ chuẩn có gió `mil_vua`, cánh lái độ cao chạm giới hạn góc `27,5°` ở `5/5` seed (so với `5/5` seed ở 20,72 kg), dư lượng bay bằng 25 m/s chỉ còn `5,92°`, và dải tốc độ bay bằng chỉ dùng FC thu hẹp còn 22,79–23,64 m/s (rộng 0,85 m/s) (ở 35 A) và **RỖNG** ($V_{\min} = 22,79 > V_{\max,\mathrm{FC}} = 22,73$ m/s) (ở 30 A).

## 4. Khuyến nghị sửa văn bản `docs/MODEL.md` và mã nguồn (chờ trưởng nhóm duyệt)

*(Tác vụ này không sửa trực tiếp các file dưới đây; ghi rõ từng đoạn đề nghị cập nhật để mở PR riêng.)*

### 4.1 Sửa `docs/MODEL.md` mục 2.4 (dòng 58–70) và mục 3.2 (dòng 84)

1. **Dòng 58–66 (`docs/MODEL.md`):** đổi tiêu đề cột cuối của bảng trim từ `cần ở bus [W]` thành tách rõ hai cột `tải bus [W]` (`= P_động cơ + 20 W`: `407, 485, 597, 691`) và `FC cần [W]` (`= tải bus / 0,95`: `429, 511, 628, 727`), để không còn nhầm lẫn giữa phía bus DC và phía đầu ra FC. Đề xuất bảng mới:

   | V_a [m/s] | góc tấn [độ] | cánh lái độ cao [độ] | ga | động cơ [W] | tải bus [W] | FC cần [W] |
   |---|---|---|---|---|---|---|
   | 20 | — | — | — | — | — | không trim được: cánh lái độ cao cần −35,6° (`sim/trim.py` dừng ở cận −34,4°), vượt ±27,5° |
   | 22 | 10,5 | −28,2 | 0,73 | 387 | 407 | 429 |
   | 25 | 7,6 | −20,2 | 0,80 | 465 | 485 | 511 |
   | 28 | 5,5 | −14,5 | 0,88 | 577 | 597 | 628 |
   | 30 | 4,5 | −11,7 | 0,94 | 671 | 691 | 727 |

2. **Dòng 69–70 (`docs/MODEL.md`):** sửa câu kết luận hệ quả để so sánh **cùng một phía của bộ biến đổi DC/DC** (484 W đầu ra FC so với cột `FC cần`, hoặc 460 W phía bus so với cột `tải bus`):
   - Thay *"chỉ đủ bay bằng quanh 22–23 m/s"* → **"đủ bay bằng tới 24,2 m/s (tải bus 460 W / FC 484 W ở phụ trợ 4 %; khoảng 23,8–24,5 m/s với phụ trợ 6–2 %); nhanh hơn hoặc leo thì ắc quy phải bù"**.
   - Thay *"Dải bay bằng dùng được rất hẹp: khoảng 22,3–23,3 m/s"* → **"Dải bay bằng chỉ bằng FC ở trọng tâm BM hẹp: 22,2–24,2 m/s (với δmax 27,5°, phụ trợ 4 %); dưới 22,2 m/s cánh lái độ cao vượt 27,5°, trên 24,2 m/s ắc quy phải bù"**.
3. **Dòng 84 (`docs/MODEL.md`) và dòng 30 (`config/hybrid.toml`):** sửa *"Bay bằng 25 m/s cần khoảng 423 W ở bus"* → **"Ở khối lượng 20,72 kg, bay bằng 25 m/s cần 485 W trên bus (511 W ở đầu ra FC; ở 11 kg gốc của BM là 402 W trên bus / 423 W ở đầu ra FC)"**.

### 4.2 Khuyến nghị sửa lỗi nhỏ trong code và chốt thông số H-500

1. **`sim/model.py` dòng 118:** sửa `self.p_motor_now() / self.bus['eta_conv']` thành `self.p_load_now() / self.bus['eta_conv']` để tính đủ `20 W` thiết bị điện tử khi khởi tạo `i_fc` trong `HybridUAV.reset()` (không đổi kết quả khi khởi tạo ở 25 m/s / 20,72 kg, nhưng sửa đúng cho dải 22–24 m/s và 11 kg).
2. **`sim/fuel_cell.py` dòng 73–83:** giới hạn bảng tra `current_for_power()` trong nhánh đồng biến `[i_min, i_peak]` (tìm điểm `argmax` của `power(I)`) và định nghĩa `p_max = float(np.max(pp))` thay vì `self.power(self.i_max)`, tránh lỗi âm thầm cắt dòng xuống `26,12 A / 424 W` khi thử `i_max_stack > 35,21 A`.
3. **Chốt thông số phần cứng H-500 với trưởng nhóm:**
   - **Ngưỡng dòng:** loại trừ phương án nâng lên 42 A (vừa không thêm công suất vừa gây HỎNG thấp áp `< 12 V`). Chỉ cần xác nhận với phần cứng/hãng giữa **35 A** (định mức tr. PDF 15) và **30 A** (bảo vệ bộ điều khiển tr. PDF 32); nếu là 30 A thì bắt buộc xem lại cỡ nguồn hoặc hạ tốc độ hành trình nhiệm vụ.
   - **Khối lượng V1.1 vs V1.3:** nếu stack thực tế nặng theo V1.3 (`21,80 kg`), dải bay bằng chỉ bằng FC thu hẹp còn 22,79–23,64 m/s (rộng 0,85 m/s) (35 A) hoặc **RỖNG** ($V_{\min} = 22,79 > V_{\max,\mathrm{FC}} = 22,73$ m/s) (30 A), củng cố thêm kết luận của `docs/PHUONG_AN_QUA_TAI.md` rằng cần phương án giảm khối lượng hệ nguồn / chỉnh trọng tâm hoặc đổi cỡ stack.

![Kiểm tra η = 0,95 và độ nhạy H-500](kiem_tra_h500_eta.png)

## Tái lập

- Code: commit [`9cbfe22`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/9cbfe229bff8493a44e05c10426398882c0c356e) **có sửa chưa commit** <!-- tl -->
- Chạy lúc 2026-12-21 11:28 UTC <!-- tl -->
- Seed chuỗi gió: 1, 2, 3, 4, 5
- Bộ mốc: ωn = 9 rad/s, lệnh lenh_doc (TOC_DO_LEO = 1,5 m/s), Tend = 200 s, dt = 0.01 s
- Gió: không gió + 5 seed mil_vua (sim/gio.py, V = 25 m/s, h_ref = 100 m)
- Khối lượng V1.3: m_fc_stack = 3.370 kg, m_fc_ctrl = 0.627 kg (tổng 21,795 kg, +1,077 kg)
- Python 3.14.3; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2 (ghim ở requirements.txt)
