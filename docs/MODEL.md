# Mô hình UAV cánh bằng với pin nhiên liệu + ắc quy + siêu tụ

Nhãn trạng thái: **chuẩn** = lấy từ nguồn gốc đã đọc toàn văn; **thiết kế** = lựa chọn của nghiên cứu này.

## 1. Vì sao chọn các mô hình này

22 bài trong thư mục ban đầu (đánh giá: [LITERATURE.md](LITERATURE.md)) đều mô hình máy bay dạng chất điểm (3 bậc tự do) và nguồn điện dạng tĩnh hoặc Rint. Mô hình chất điểm không có cánh lái nên không thể hiện được bão hòa góc lệch hay tốc độ lệch cánh lái — chính là đối tượng nghiên cứu. Vì vậy mô hình máy bay là mô hình 6 bậc tự do của Beard & McLain [BM], mô hình giáo khoa chuẩn cho UAV cánh bằng cỡ nhỏ, cùng bộ tham số Aerosonde đã công bố và mô hình động cơ điện + cánh quạt (dòng điện động cơ là chỗ nối mô hình bay với hệ nguồn).

| Khối | Mô hình | Trạng thái | Nguồn |
|---|---|---|---|
| Vật rắn, 12 trạng thái | 6 bậc tự do dùng góc Euler, BM Eq. 3.13–3.16 | chuẩn | BM Ch. 3 |
| Khí động học | C_L phi tuyến (pha trộn sigmoid sang tấm phẳng), C_D bậc hai, mô men tuyến tính | chuẩn | BM Eq. 4.9–4.11, 4.24–4.26 |
| Tham số khung máy bay | Aerosonde, BM Bảng E.1, E.2 | chuẩn | BM Phụ lục E |
| Động cơ – cánh quạt | động cơ DC + cánh quạt C_T(J), C_Q(J); V_in = V_bus·δ_t | chuẩn | BM Eq. 4.17–4.22 |
| Dòng điện động cơ | i_m = (V_in − K_V Ω)/R | suy ra từ BM Eq. 4.19 | — |
| Gió | gió đều + gió rối Dryden + giật rời rạc 1 − cos | chuẩn; đã có [sim/gio.py](../sim/gio.py) (phổ MIL-F-8785C, bài 113), thử ở [results/gio.md](../results/gio.md); chưa chốt mức, chưa bật trong run_check.py | BM mục 4.4, MIL-F-8785C |
| Khối lượng, quán tính | 11 kg của BM + hệ nguồn 10,80 kg = 21,80 kg (H-500 V1.3, bảo thủ); quán tính BM × k_J | khối lượng H-500 và k_J là siêu tham số (`LUA_CHON.md` mục L) | sổ tay H-500 V1.3/V1.1, slide NRL 2019, datasheet A123, bài 1, 13 |
| Cơ cấu chấp hành cánh lái | giới hạn góc lệch + trễ thuần + giới hạn tốc độ lệch (B1) | giá trị đo khi bay; góc, tốc độ, trễ là siêu tham số | Simmons 2023 |
| Ga | 0–1 + giới hạn tốc độ thay đổi 0,3 /s (C2) | tham số bộ lái (HWIL) | BM tr.55, bài 43 Phụ lục K |
| Bao bay | góc tấn −5…16°, góc nghiêng ±45°, góc chúc ngóc ±20° (F1) | ràng buộc trạng thái | bài 37 |
| Ắc quy | Tremblay–Dessaint Li-ion | chuẩn | [TD] |
| Pin nhiên liệu | Horizon H-500: đường U-I số hóa từ sổ tay của hãng + giới hạn dòng + giới hạn tốc độ tăng dòng + trễ bậc nhất + công suất phụ trợ | đường tĩnh của hãng (nhóm số hóa và khớp); giới hạn tốc độ và phụ trợ là siêu tham số | sổ tay H-500 (đường đặc tính), bài 44 và 37 (khoảng giới hạn tốc độ), bài 12 (trễ), Donateo 2026 (phụ trợ) |
| Siêu tụ | nhánh tức thời của Zubieta–Bonert (R–C nối tiếp), tham số đo trên module Yunasko 7 F; giảm dòng gần giới hạn điện áp | chuẩn | bài 42 (cấu trúc), 43 (tham số), 44 (giới hạn) |
| Bộ biến đổi / bus | chủ động hoàn toàn (E1), mô hình trung bình, hiệu suất không đổi | đã chốt (dạng dùng trong bài 13, 22, 38) | bài 11, 13 |

## 2. Máy bay

### 2.1 Phương trình
Trạng thái x = (p_n, p_e, p_d, u, v, w, φ, θ, ψ, p, q, r), đầu vào (δ_e, δ_a, δ_r, δ_t). Code: [sim/mav.py](../sim/mav.py). Mỗi dòng code ghi số phương trình BM mà nó cài đặt.

### 2.2 Các lựa chọn ở chỗ bản thảo BM chưa nhất quán
- **Dùng góc Euler, không dùng quaternion (đã chốt H1).** BM khuyên dùng quaternion khi mô phỏng. Bao bay F1 giữ |θ| ≤ 20°, rất xa 90°; code dừng nếu |θ| > 80°.
- **Lực cản do cánh lái độ cao.** BM Eq. 4.7 viết C_Dδe·|δ_e|, còn Eq. 4.25 và Eq. 5.4–5.6 viết C_Dδe·δ_e. Từ ngày 21/12/2026 mặc định cài theo **Eq. 4.7 (`cd_de_abs = true`)** để lực cản luôn tăng khi cánh lái lệch về cả hai phía (bảo thủ và đúng vật lý; xem [LUA_CHON.md](LUA_CHON.md) mục L2, đặt `longitudinal.cd_de_abs = false` để đối chiếu Eq. 4.25).
- **Hệ số.** BM Bảng E.2 và code của tác giả khác nhau ở C_Yβ (−0,83 / −0,98) và C_np (−0,069 / +0,069). Dùng giá trị trong sách. Cả hai bộ đều cho dao động chu kỳ ngắn và Dutch roll ổn định, mode xoắn ốc hơi không ổn định ở 25 m/s (kiểm tra bằng tuyến tính hóa).
- **Lỗi in trong bản thảo** có ảnh hưởng tới code (phát hiện khi đọc): Eq. 5.39 phải là −Γ₄Q_p (như Eq. 5.12); thứ tự đầu vào trong code Python ở BM Phụ lục F (δ_t, δ_e, δ_a, δ_r) khác Eq. 5.18.

### 2.3 Động cơ – cánh quạt và tải điện
BM Algorithm 1: V_in = V_bus δ_t → Ω_p từ cân bằng mô men (Eq. 4.21) → T_p, Q_p. Công suất đầu vào động cơ V_in·i_m là tải trên bus DC (coi ESC không tổn hao; thiết kế). BM dùng V_max = 44,4 V (12 cell Li-ion); ở đây bus ổn áp được giữ ở 44,4 V để mô hình động cơ đã công bố và điểm trim không đổi.

Trim ở 11 kg (không tính hệ nguồn): 25 m/s cần 382 W ở động cơ, 30 m/s cần 611 W. Trim ở khối lượng đã chốt: mục 2.4.

### 2.4 Khối lượng và quán tính (lựa chọn I2 + cập nhật bảo thủ H-500 V1.3)
Khối lượng = 11 kg của BM + khối lượng hệ nguồn (config `[mass]` trong `hybrid.toml`; xem [LUA_CHON.md](LUA_CHON.md) mục L3):

| Linh kiện | kg (mặc định V1.3) | Nguồn & khoảng siêu tham số |
|---|---|---|
| Stack H-500 kèm quạt, vỏ | **3,37** | sổ tay H-500 V1.3 tr. PDF 15; **SIÊU THAM SỐ `[2,52; 3,37]` kg** (V1.1 tr. 15: 2,52 kg) |
| Bộ điều khiển H-500 | **0,627** | sổ tay H-500 V1.3 tr. PDF 15; **SIÊU THAM SỐ `[0,40; 0,627]` kg** (V1.1 tr. 15: 0,40 kg) |
| Bình H2 Type III, 500 g H2 ở 5000 psi (đã gồm H2) | 3,80 | Ion Tiger, slide NRL 2019 tr.7 |
| Ắc quy 13s2p, 26 cell × 70 g (chưa tính dây, mạch bảo vệ) | 1,82 | datasheet A123 ANR26650M1A |
| Siêu tụ 2 module × 279 g | 0,56 | bài 1 Hình 5 |
| Các bộ DC/DC (bộ quản lý công suất) | 0,62 | bài 13 (UAV lai chủ động 18,5 kg) |
| **Tổng thêm** | **10,80** (`10,795`) | → máy bay **21,80 kg** (cận dưới V1.1: 9,72 kg → 20,72 kg) |

Mô men quán tính = BM × k_J, **siêu tham số** k_J ∈ `[1,0; 1,98]` (21,80/11 = 1,98): 1 = mọi khối lượng thêm đặt đúng trọng tâm; 1,98 = khối lượng thêm phân bố giống khung. Chạy thử dùng giữa khoảng **1,49**. Trọng tâm giữ như BM (giả thiết).
Giả thiết: 11 kg của BM chưa gồm hệ nguồn nào (BM không ghi phân bổ khối lượng). Ion Tiger (16 kg) có 38 % khối lượng là hệ nguồn; ở đây là 49,5 %.

Trim ở cấu hình mặc định bảo thủ **21,80 kg, `C_Dδe·|δe|`** (`results/check.txt`, gồm 20 W thiết bị điện tử và hiệu suất DC/DC η = 0,95; đối chiếu bản V1.1 20,72 kg không `|δe|` ở [results/kiem_tra_h500_eta.md](../results/kiem_tra_h500_eta.md)):

| V_a [m/s] | góc tấn [độ] | cánh lái độ cao [độ] | ga | động cơ [W] | tải bus [W] | FC cần [W] |
|---|---|---|---|---|---|---|
| 20 | — | — | — | — | — | không trim được: cánh lái độ cao vượt ±27,5° (`sim/trim.py` dừng ở cận −34,4°) |
| 22 | 11,1 | −30,0 | 0,76 | 470 | 490 | 516 |
| 23 | 10,0 | −26,8 | 0,78 | 491 | 511 | 538 |
| 24 | 9,0 | −24,0 | 0,80 | 516 | 536 | 565 |
| 25 | 8,1 | −21,5 | 0,83 | 545 | 565 | 595 |
| 28 | 5,9 | −15,7 | 0,90 | 654 | 674 | 710 |
| 30 | 4,9 | −12,7 | 0,96 | 746 | 766 | 806 |

Hệ quả (sau khi sửa lỗi tính trùng hiệu suất η hai lần và áp dụng 3 tham số bảo thủ `|δe|`, V1.3 `21,80 kg`, H-500 `30 A`):
- Một stack H-500 ở ngưỡng bảo thủ **30 A** (`LUA_CHON.md` mục L4) cấp tối đa **461,9 W** đầu ra FC (**438,8 W** trên bus DC); ngay cả ở định mức 35 A là 484,5 W FC (460,3 W bus). Với lực cản `C_Dδe·|δe|` ở 21,80 kg, bay bằng ở mọi tốc độ khả thi ($V_a \ge 22{,}8\text{ m/s}$) đều cần ít nhất ~510 W trên bus (> 535 W đầu ra FC) — **một stack H-500 đơn lẻ không còn đủ cấp trọn vẹn bay bằng**, ắc quy phải luôn bù phần thiếu (ở 25 m/s cần 565 W bus / 595 W FC, thiếu ~126 W trên bus ở 30 A).
- **Biên tốc độ nhỏ nhất theo cánh lái độ cao (`δmax = 27,5°`):** $V_{\min} \approx 22{,}8\text{ m/s}$ (dưới đó cánh lái vượt 27,5°; ở 25 m/s chỉ còn dư lượng nâng mũi $5{,}96^\circ$). Khi quay về cận dưới V1.1 (`20,72 kg`, không `|δe|`, 35 A), dải bay bằng chỉ bằng FC là `22,2–24,2 m/s` ([results/kiem_tra_h500_eta.md](../results/kiem_tra_h500_eta.md)). `HybridUAV.reset` cảnh báo khi trim vượt giới hạn.

### 2.5 Giới hạn cơ cấu chấp hành
- **Cánh lái (B1):** lệnh → giới hạn góc → trễ thuần → giới hạn tốc độ (`sim/actuators.py`). Simmons et al. 2023 (eSPAARO 20 kg, gần cỡ nhất) đo khi bay: 178 độ/s, trễ 0,046 s; tác giả chọn dạng này vì servo điện cho đáp ứng hình thang. Giá trị của cánh liệng dùng cho cả ba cánh lái (giả thiết). Siêu tham số: góc [25; 30]°, tốc độ [75; 235] độ/s, trễ [0,03; 0,07] s (lý do từng đầu khoảng trong `config/aerosonde.toml`).
- **Ga (C2):** 0 ≤ δ_t ≤ 1 (BM tr.55) và |δ̇_t| ≤ 0,3 /s (tham số PX4 trong cấu hình bộ lái các chuyến bay HWIL của bài 43, Phụ lục K). Ga thực tế = min(ga sau giới hạn tốc độ, ga lớn nhất mà nguồn cấp được).
- **Bao bay (F1):** góc tấn −5…16°, góc nghiêng ±45°, góc chúc ngóc ±20° (bài 37 Bảng 3). Bộ lái tự động mốc dùng góc nghiêng, góc chúc ngóc làm giới hạn lệnh; góc tấn được theo dõi.

## 3. Hệ nguồn

### 3.1 Cấu hình (đã chốt E1)
Chủ động hoàn toàn: FC qua DC/DC một chiều, ắc quy và SC qua DC/DC hai chiều, bus ổn áp. Chọn vì (bài 11) cấu hình này tách rời từng nguồn và cho phép bộ quản lý năng lượng đặt công suất từng nguồn; bài 13 dùng nó khi bay thật. Bộ biến đổi của SC giữ cân bằng bus. Code: [sim/powertrain.py](../sim/powertrain.py).

### 3.2 Pin nhiên liệu
Một stack Horizon H-500 (24 cell, hút khí trời, 500 W định mức ở 14,4 V / 35 A; mặc định bảo thủ theo V1.3 tr. PDF 15 & 32: stack 3,37 kg, bộ điều khiển 0,627 kg, giới hạn dòng mặc định **30 A** với siêu tham số `[30; 42] A`, xem [LUA_CHON.md](LUA_CHON.md) mục L), qua một bộ biến đổi. Cỡ 500 W theo UAV bay lâu Ion Tiger của NRL (16 kg, một stack khoảng 550 W, bay 26 h; slide NRL 2019 ghi máy bay chạy hết công suất hơn 20 % thời gian bay và ắc quy không bù đủ). Ở cấu hình bảo thủ 21,80 kg (`|δe|`), bay bằng 25 m/s cần 565 W trên bus (595 W đầu ra FC; ở 20,72 kg không `|δe|` là 485 W bus / 511 W FC; ở 11 kg gốc của BM là 402 W bus / 423 W FC). Code: [sim/fuel_cell.py](../sim/fuel_cell.py).
- **Đường tĩnh:** V = V0 − B ln I − R I − m e^{nI} (dạng của bài 43 Eq. 4.1). Sổ tay H-500 chỉ có đồ thị (tr.29), nên nhóm số hóa đồ thị vector ([scripts/so_hoa_h500.py](../scripts/so_hoa_h500.py), dữ liệu [data/h500_iv.csv](../data/h500_iv.csv)) và khớp: V0 21,508 V, B 0,90716 V, R 0, m 0,13112 V, n 0,096665 1/A; sai số RMS 0,10 V, lớn nhất 0,19 V trên 1–40 A. Kiểm tra chéo: V·I lệch đồ thị P-I tối đa 2,4 %; lưu lượng H2 theo Faraday ở 35 A (6,39 L/min) khớp sổ tay (6,5 L/min). R = 0 vì số hạng mũ hấp thụ phần dốc ohm: các tham số chỉ là đường cong thực nghiệm. Đã cân nhắc và không dùng: bộ tham số Amphlett cho "Horizon 500 W" của Processes 2021 (36 cell, 52 cm², chỉ tới 430 W, điện áp hở mạch 29,4 V so với 22,8 V của sổ tay — một stack khác); 4 × FLY-150 của bài 43 (ghép 4 stack là giả thiết, không có hệ thật).
- **Vì sao không dùng mô hình Amphlett (bài 39–41):** hệ số của nó khớp trên stack Ballard nén khí (3 atm; p_O2 0,6–3,1 atm). Stack UAV hút khí trời ở khoảng 1 atm, ngoài vùng đó, và chưa có hệ số Amphlett cho loại stack này. Trạng thái động duy nhất của bài 41 là nhiệt độ stack (hằng số thời gian vài chục phút): không có hằng số thời gian điện hóa, không có giới hạn tốc độ tải.
- **Định hình dòng:** giới hạn 1–35 A (định mức, sổ tay tr.15; ngắt quá dòng 42 A). Giới hạn tốc độ tăng dòng: **siêu tham số** [3,5; 7] A/s, tức [0,1; 0,2] × dòng định mức mỗi giây, quy đổi từ bài 44 (4 A/s cho stack ~0,5 kW) và bài 37 (±40 A/s cho hệ 0–200 A); không nguồn nào đo cho stack này; chạy thử dùng giữa khoảng 5,25 A/s. Trễ 1 s (bài 12). Giới hạn tốc độ tăng dòng tránh thiếu khí phản ứng (bài 12, 44).
- **Phụ trợ:** **siêu tham số** [2; 6] % công suất stack (quạt của stack hút khí trời 1 kW, Donateo et al. 2026); chạy thử dùng 4 %.
- **Quá độ nhiệt tùy chọn:** mô hình điện hóa vẫn dùng đường tĩnh ở nhiệt độ vận hành, còn quá độ nhiệt bậc nhất của stack H-500 (`τ_fc ∈ [91, 191] s`, Donateo 2026b), động cơ AXI, ESC và cell A123 đã được cài dưới dạng mô-đun tùy chọn ở [sim/nhiet.py](../sim/nhiet.py) (xem [results/nhiet.md](../results/nhiet.md)). Xung ngắn mạch SCU 100 ms mỗi 10 s và xả khí định kỳ vẫn chưa mô hình hóa riêng (ảnh hưởng trung bình đã nằm trong đường cong của hãng).
- **Suy giảm tuổi thọ:** các hệ số của bài 46 (mỗi cell: khởi động – dừng 13,79 µV/chu kỳ, thay đổi tải 0,4185 µV/chu kỳ, chạy không tải 8,662 µV/h, công suất cao 10,00 µV/h, k = 1,72) đã có trong config nhưng chưa dùng: chúng đo trên stack xe buýt 10 kW, và bài không định nghĩa chu kỳ thay đổi tải theo biên độ hay tốc độ.

### 3.3 Ắc quy (chuẩn)
Tremblay–Dessaint với cell Li-ion trong bài (Bảng 1), cấu hình 13s2p. Hợp lệ với SOC 100–20 % (TD). Code: [sim/battery.py](../sim/battery.py).
- **Công thức sạc:** dùng `it + 0,1Q` ở mẫu số của điện trở phân cực. Bản in của TD (Eq. 4) ghi `it − 0,1Q`, làm điện trở vô hạn ở SOC 90 %, trái với lời giải thích trong chính bài (mục 2.2.1). Tài liệu khối Battery của MathWorks R2023b, nơi tác giả đưa mô hình này vào, ghi dấu cộng. Sạc chuẩn của A123 (3 A tới 3,6 V trong 45 phút) cho SOC 98 % với dấu cộng, 88 % với dấu trừ. Sửa ngày 23/12/2026.
- **Giới hạn:** xả 30,4C; sạc 2C và tối đa 3,6 V mỗi cell (datasheet A123, sạc CCCV); SOC 0,3–0,9.

### 3.4 Siêu tụ
Hai module Yunasko 7 F / 25 V nối tiếp, qua bộ biến đổi hai chiều. Code: [sim/supercap.py](../sim/supercap.py).
- **Cấu trúc:** bài 42 (Zubieta–Bonert) cho thấy nhánh tức thời (R_i với C_i0 + C_i1 v) chi phối trong thang giây; nhánh trễ có τ ≈ 80–100 s và nhánh dài hạn ≈ 18 phút. Quá độ khi cơ động kéo dài vài giây nên chỉ giữ nhánh tức thời.
- **Tham số:** bài 43 khớp R–C nối tiếp trên đúng module này: C = 8,71 F (giá trị khớp từ thử nghiệm; định mức module là 7 F, 0,6 Wh, bài 43 Bảng 4.5), R_i = 0,071 Ω (R² = 0,996), không cần C phụ thuộc điện áp (C_i1 = 0). Bảng I của bài 42 là cho cell 2,3 V đời năm 2000 nên không dùng.
- **Giới hạn:** v ≥ v_max/2 (bài 44 mục 2.2.1; cũng là vùng hợp lệ của bài 42); dòng giảm tuyến tính khi gần giới hạn điện áp (bài 44 Eq. 4); 50 A xung.

### 3.5 Giới hạn nguồn truyền tới bộ điều khiển bay thế nào
Khi các nguồn cộng lại không cấp đủ công suất động cơ, ga thực tế bị giảm xuống giá trị lớn nhất còn đáp ứng được (ga giới hạn theo công suất). Như vậy giới hạn nguồn trở thành giới hạn lực đẩy, bên cạnh giới hạn cánh lái.

## 4. Code của mô hình
Toàn bộ mô hình đã chốt nằm trong một lớp: [sim/model.py](../sim/model.py), `HybridUAV`.
- `HybridUAV(dt=0.01, overrides={...})`: đọc `config/`, cộng khối lượng hệ nguồn; `overrides` đặt siêu tham số theo khóa `"<mục>.<tên>"`; `SIEU_THAM_SO` liệt kê khoảng và giá trị danh định.
- `reset(Va, h)`: trạng thái trim bay bằng; FC cấp công suất trim; cảnh báo nếu trim vượt giới hạn cánh lái hoặc ga.
- `step(u_cmd, i_fc_req, p_b_cmd, wind_ned, gust_body)`: một bước. Đầu vào là lệnh cánh lái và ga, dòng FC yêu cầu, công suất ắc quy yêu cầu; SC giữ bus. Thứ tự trong bước: servo (giới hạn góc → trễ → giới hạn tốc độ) và ga (giới hạn tốc độ) → ga giới hạn theo công suất nguồn → lực và mô men → cân bằng bus và cập nhật ba nguồn → tích phân RK4 trạng thái máy bay.
- `constraints()`: mọi giới hạn (cánh lái, tốc độ lệch, trễ, ga, tốc độ ga, bao bay, dòng và tốc độ tăng dòng FC, SOC, công suất ắc quy, điện áp và dòng SC) để bộ điều khiển dùng làm ràng buộc.
- Kiểm tra tự động: `python tests/test_model.py` (khối lượng, trim giữ nguyên, cảnh báo trim ngoài giới hạn, trễ và tốc độ servo, tốc độ ga, điểm 14,4 V/35 A của H-500, siêu tham số, ràng buộc).

## 5. Kiểm tra (`python scripts/run_check.py`)
Nhiệm vụ: 25 m/s ở 100 m → leo lên 200 m (t = 20 s) → 30 m/s (t = 100 s) → rẽ 90° (t = 140 s). Mốc so sánh: các vòng điều khiển BM Ch. 6 có chống bão hòa tích phân (BM Phụ lục C) + giảm chấn hướng, vòng góc chúc ngóc ω_n = 9 rad/s (lý do: docs/THI_NGHIEM.md); quản lý năng lượng chia theo tần số (tạm thời; phương án thay ở [PHUONG_AN_EMS.md](PHUONG_AN_EMS.md)). Kết quả ở [results/check.txt](../results/check.txt) và [results/check.png](../results/check.png), ở cấu hình mặc định bảo thủ **21,80 kg, 30 A, `C_Dδe·|δe|`** với các lựa chọn đã chốt, không gió:
- Cánh lái độ cao chạm nhẹ giới hạn góc 0,08 s (`|δe|` lớn nhất 27,5°), 0,03 s ở giới hạn tốc độ; góc tấn 1,3–10,0°, không ra ngoài bao bay F1; cánh liệng ở giới hạn 0,30 s khi rẽ (`|φ|` lớn nhất 44,5°).
- Leo & hành trình: ga bị nguồn cắt **103,97 s**, ga ở giới hạn tốc độ 103,21 s; SC xuống 25,0 V. Thời gian cắt ga tăng mạnh so với cấu hình cũ (`38,26 s` ở 20,72 kg / 35 A) do khối lượng tăng `+1,08 kg`, lực cản cánh lái độ cao `|δe|` tăng công suất hành trình, trần dòng FC hạ xuống 30 A bảo thủ và bộ quản lý năng lượng tạm (ắc quy chỉ cấp theo lệnh đã lọc; xem [PHUONG_AN_EMS.md](PHUONG_AN_EMS.md) mục 1).
- FC luôn ở trần bảo thủ 462 W (30 A); ắc quy cấp tới 907 W (SOC 0,80 → 0,695); H2 1,50 g trong 200 s; **0 vi phạm mức HỎNG** datasheet, 1 cảnh báo dòng SC liên tục (`12,89 A > 10 A` trong 0,66 s).
- Bản cũ với ω_n = 15 rad/s ([results/check_wn15.txt](../results/check_wn15.txt), **không còn dùng**): từ t ≈ 108 s có dao động tự duy trì ở kênh dọc, cánh lái độ cao ở giới hạn góc 86 s, giới hạn tốc độ 58 s, góc tấn ngoài bao bay 2 s. Nguyên nhân gốc (thí nghiệm T1, 12/12/2026): trễ servo 0,046 s làm vòng góc chúc ngóc chỉnh cho cơ cấu chấp hành lý tưởng mất ổn định tuyến tính ở 30 m/s (dự trữ pha −1°, dự trữ biên độ −0,1 dB; ở 25 m/s: 19° và 3,1 dB); giới hạn góc và tốc độ chỉ chặn biên độ. Dao động này là lỗi của bộ mốc chỉnh quá gắt, **không** dùng làm bằng chứng rằng chạm giới hạn gây hại.

## 6. Chưa làm
- Đưa suy giảm tuổi thọ FC (bài 46) thành chi phí trong bộ điều khiển của nghiên cứu, với định nghĩa chu kỳ thay đổi tải.
- Chốt mức gió (đã có sim/gio.py và results/gio.md; phương án ở docs/GIO.md).
- Kiểm tra lại dư lượng cánh lái độ cao ở 21,80 kg (vị trí trọng tâm khi lắp hệ nguồn) và cỡ pin nhiên liệu so với vận tốc hành trình (phương án ở [PHUONG_AN_QUA_TAI.md](PHUONG_AN_QUA_TAI.md)).
- Bộ điều khiển riêng của nghiên cứu (bộ điều khiển ở trên chỉ để so sánh).
