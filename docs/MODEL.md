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
| Gió | gió đều + nhiễu giật Dryden | chuẩn (chưa bật trong kiểm tra) | BM mục 4.4 |
| Cơ cấu chấp hành cánh lái | giới hạn góc lệch, giới hạn tốc độ lệch, trễ bậc nhất | giá trị **thiết kế** | BM không có mô hình cơ cấu chấp hành |
| Ắc quy | Tremblay–Dessaint Li-ion | chuẩn | [TD] |
| Pin nhiên liệu | Horizon H-500: đường U-I số hóa từ sổ tay của hãng + giới hạn dòng + giới hạn tốc độ tăng dòng + trễ bậc nhất + công suất phụ trợ | đường tĩnh của hãng (nhóm số hóa và khớp); giới hạn tốc độ và phụ trợ là siêu tham số | sổ tay H-500 (đường đặc tính), bài 44 và 37 (khoảng giới hạn tốc độ), bài 12 (trễ), Donateo 2026 (phụ trợ) |
| Siêu tụ | nhánh tức thời của Zubieta–Bonert (R–C nối tiếp), tham số đo trên module Yunasko 7 F; giảm dòng gần giới hạn điện áp | chuẩn | bài 42 (cấu trúc), 43 (tham số), 44 (giới hạn) |
| Bộ biến đổi / bus | chủ động hoàn toàn, mô hình trung bình, hiệu suất không đổi | thiết kế (dạng dùng trong bài 13, 22, 38) | bài 11, 13 |

## 2. Máy bay

### 2.1 Phương trình
Trạng thái x = (p_n, p_e, p_d, u, v, w, φ, θ, ψ, p, q, r), đầu vào (δ_e, δ_a, δ_r, δ_t). Code: [sim/mav.py](../sim/mav.py). Mỗi dòng code ghi số phương trình BM mà nó cài đặt.

### 2.2 Các lựa chọn ở chỗ bản thảo BM chưa nhất quán
- **Dùng góc Euler, không dùng quaternion.** BM khuyên dùng quaternion khi mô phỏng. Các nhiệm vụ ở đây giữ |θ| rất xa 90°; code dừng nếu |θ| > 80°.
- **Lực cản do cánh lái độ cao.** BM Eq. 4.7 viết C_Dδe·|δ_e|, còn Eq. 4.25 và Eq. 5.4–5.6 viết C_Dδe·δ_e. Cài theo Eq. 4.25 (dạng dùng trong mô hình đầy đủ).
- **Hệ số.** BM Bảng E.2 và code của tác giả khác nhau ở C_Yβ (−0,83 / −0,98) và C_np (−0,069 / +0,069). Dùng giá trị trong sách. Cả hai bộ đều cho dao động chu kỳ ngắn và Dutch roll ổn định, mode xoắn ốc hơi không ổn định ở 25 m/s (kiểm tra bằng tuyến tính hóa).
- **Lỗi in trong bản thảo** có ảnh hưởng tới code (phát hiện khi đọc): Eq. 5.39 phải là −Γ₄Q_p (như Eq. 5.12); thứ tự đầu vào trong code Python ở BM Phụ lục F (δ_t, δ_e, δ_a, δ_r) khác Eq. 5.18.

### 2.3 Động cơ – cánh quạt và tải điện
BM Algorithm 1: V_in = V_bus δ_t → Ω_p từ cân bằng mô men (Eq. 4.21) → T_p, Q_p. Công suất đầu vào động cơ V_in·i_m là tải trên bus DC (coi ESC không tổn hao; thiết kế). BM dùng V_max = 44,4 V (12 cell Li-ion); ở đây bus ổn áp được giữ ở 44,4 V để mô hình động cơ đã công bố và điểm trim không đổi.

Trim (từ `scripts/run_check.py`): ở 25 m/s, δ_t = 0,774, công suất động cơ 382 W; ở 30 m/s, δ_t = 0,925, 611 W; bay bằng ở 35 m/s không trim được (δ_t sẽ vượt 1).

### 2.4 Giới hạn cơ cấu chấp hành (thiết kế)
BM không cho giới hạn góc lệch, giới hạn tốc độ lệch hay động học servo; chỉ có 0 ≤ δ_t ≤ 1. Khi chưa có nguồn, nghiên cứu dùng |δ| ≤ 25°, |δ̇| ≤ 60°/s, trễ servo 0,05 s (config `[actuators]`). Đây chính là các đại lượng nghiên cứu nên sẽ được thay đổi, không cố định.

## 3. Hệ nguồn

### 3.1 Cấu hình (thiết kế)
Chủ động hoàn toàn: FC qua DC/DC một chiều, ắc quy và SC qua DC/DC hai chiều, bus ổn áp. Chọn vì (bài 11) cấu hình này tách rời từng nguồn và cho phép bộ quản lý năng lượng đặt công suất từng nguồn; bài 13 dùng nó khi bay thật. Bộ biến đổi của SC giữ cân bằng bus. Code: [sim/powertrain.py](../sim/powertrain.py).

### 3.2 Pin nhiên liệu
Một stack Horizon H-500 (24 cell, hút khí trời, 500 W định mức ở 14,4 V / 35 A; stack 2,52 kg, bộ điều khiển 0,40 kg), qua một bộ biến đổi. Cỡ 500 W theo UAV bay lâu Ion Tiger của NRL (16 kg, một stack khoảng 550 W, bay 26 h; slide NRL 2019 ghi máy bay chạy hết công suất hơn 20 % thời gian bay và ắc quy không bù đủ). Bay bằng 25 m/s cần khoảng 423 W ở bus. Code: [sim/fuel_cell.py](../sim/fuel_cell.py).
- **Đường tĩnh:** V = V0 − B ln I − R I − m e^{nI} (dạng của bài 43 Eq. 4.1). Sổ tay H-500 chỉ có đồ thị (tr.29), nên nhóm số hóa đồ thị vector ([scripts/so_hoa_h500.py](../scripts/so_hoa_h500.py), dữ liệu [data/h500_iv.csv](../data/h500_iv.csv)) và khớp: V0 21,508 V, B 0,90716 V, R 0, m 0,13112 V, n 0,096665 1/A; sai số RMS 0,10 V, lớn nhất 0,19 V trên 1–40 A. Kiểm tra chéo: V·I lệch đồ thị P-I tối đa 2,4 %; lưu lượng H2 theo Faraday ở 35 A (6,39 L/min) khớp sổ tay (6,5 L/min). R = 0 vì số hạng mũ hấp thụ phần dốc ohm: các tham số chỉ là đường cong thực nghiệm. Đã cân nhắc và không dùng: bộ tham số Amphlett cho "Horizon 500 W" của Processes 2021 (36 cell, 52 cm², chỉ tới 430 W, điện áp hở mạch 29,4 V so với 22,8 V của sổ tay — một stack khác); 4 × FLY-150 của bài 43 (ghép 4 stack là giả thiết, không có hệ thật).
- **Vì sao không dùng mô hình Amphlett (bài 39–41):** hệ số của nó khớp trên stack Ballard nén khí (3 atm; p_O2 0,6–3,1 atm). Stack UAV hút khí trời ở khoảng 1 atm, ngoài vùng đó, và chưa có hệ số Amphlett cho loại stack này. Trạng thái động duy nhất của bài 41 là nhiệt độ stack (hằng số thời gian vài chục phút): không có hằng số thời gian điện hóa, không có giới hạn tốc độ tải.
- **Định hình dòng:** giới hạn 1–35 A (định mức, sổ tay tr.15; ngắt quá dòng 42 A). Giới hạn tốc độ tăng dòng: **siêu tham số** [3,5; 7] A/s, tức [0,1; 0,2] × dòng định mức mỗi giây, quy đổi từ bài 44 (4 A/s cho stack ~0,5 kW) và bài 37 (±40 A/s cho hệ 0–200 A); không nguồn nào đo cho stack này; chạy thử dùng giữa khoảng 5,25 A/s. Trễ 1 s (bài 12). Giới hạn tốc độ tăng dòng tránh thiếu khí phản ứng (bài 12, 44).
- **Phụ trợ:** **siêu tham số** [2; 6] % công suất stack (quạt của stack hút khí trời 1 kW, Donateo et al. 2026); chạy thử dùng 4 %.
- **Không mô hình hóa:** quá độ nhiệt (90–190 s, Donateo 2026; đường tĩnh lấy ở nhiệt độ vận hành), xung ngắn mạch SCU 100 ms mỗi 10 s và xả khí định kỳ (ảnh hưởng trung bình đã nằm trong đường cong của hãng).
- **Suy giảm tuổi thọ:** các hệ số của bài 46 (mỗi cell: khởi động – dừng 13,79 µV/chu kỳ, thay đổi tải 0,4185 µV/chu kỳ, chạy không tải 8,662 µV/h, công suất cao 10,00 µV/h, k = 1,72) đã có trong config nhưng chưa dùng: chúng đo trên stack xe buýt 10 kW, và bài không định nghĩa chu kỳ thay đổi tải theo biên độ hay tốc độ.

### 3.3 Ắc quy (chuẩn)
Tremblay–Dessaint với cell Li-ion trong bài (Bảng 1), cấu hình 13s2p. Hợp lệ với SOC 100–20 % (TD). Code: [sim/battery.py](../sim/battery.py).

### 3.4 Siêu tụ
Hai module Yunasko 7 F / 25 V nối tiếp, qua bộ biến đổi hai chiều. Code: [sim/supercap.py](../sim/supercap.py).
- **Cấu trúc:** bài 42 (Zubieta–Bonert) cho thấy nhánh tức thời (R_i với C_i0 + C_i1 v) chi phối trong thang giây; nhánh trễ có τ ≈ 80–100 s và nhánh dài hạn ≈ 18 phút. Quá độ khi cơ động kéo dài vài giây nên chỉ giữ nhánh tức thời.
- **Tham số:** bài 43 khớp R–C nối tiếp trên đúng module này: C = 8,71 F, R_i = 0,071 Ω (R² = 0,996), không cần C phụ thuộc điện áp (C_i1 = 0). Bảng I của bài 42 là cho cell 2,3 V đời năm 2000 nên không dùng.
- **Giới hạn:** v ≥ v_max/2 (bài 44 Eq. 4; cũng là vùng hợp lệ của bài 42); dòng giảm tuyến tính khi gần giới hạn điện áp (bài 44 Eq. 4); 50 A xung.

### 3.5 Giới hạn nguồn truyền tới bộ điều khiển bay thế nào
Khi các nguồn cộng lại không cấp đủ công suất động cơ, ga thực tế bị giảm xuống giá trị lớn nhất còn đáp ứng được (ga giới hạn theo công suất). Như vậy giới hạn nguồn trở thành giới hạn lực đẩy, bên cạnh giới hạn cánh lái.

## 4. Kiểm tra (`python scripts/run_check.py`)
Nhiệm vụ: 25 m/s ở 100 m → leo lên 200 m (t = 20 s) → 30 m/s (t = 100 s) → rẽ 90° (t = 140 s). Mốc so sánh: các vòng điều khiển BM Ch. 6 có chống bão hòa tích phân (BM Phụ lục C) + giảm chấn hướng; quản lý năng lượng chia theo tần số (tạm thời). Kết quả ở [results/check.txt](../results/check.txt) và [results/check.png](../results/check.png): đạt đủ mọi lệnh; cánh lái độ cao và cánh liệng chạm giới hạn trong thời gian ngắn ở bước leo và bước rẽ; với một stack H-500, FC chạm công suất tối đa (≈484 W thực, 35 A) khi bay 30 m/s (động cơ cần 611 W) nên ắc quy phải bù liên tục (SOC 0,80 → 0,75 trong 200 s); dòng FC tăng tối đa 4,4 A/s (giới hạn 5,25 A/s); ắc quy và SC bù phần quá độ.

## 5. Chưa làm
- Đưa suy giảm tuổi thọ FC (bài 46) thành chi phí trong bộ điều khiển của nghiên cứu, với định nghĩa chu kỳ thay đổi tải.
- Nhiễu giật Dryden trong nhiệm vụ; giới hạn cơ cấu chấp hành có nguồn.
- Bộ điều khiển riêng của nghiên cứu (bộ điều khiển ở trên chỉ để so sánh).
