# Phân tích vật lý và độ nhạy tốc độ ga (Issue #1 mục 2, ô 3)

Tạo bởi `scripts/nhay_toc_do_ga.py` (mọi số, bảng và hình đều do script chạy thật sinh ra). Giải quyết câu hỏi còn mở ở [docs/GIOI_HAN.md](../docs/GIOI_HAN.md) mục 3: tốc độ ga `0,3 /s` trong `config/aerosonde.toml` là tham số phần mềm PX4 `FW_THR_SLEW_MAX` (bài 43 Phụ lục K), không phải giới hạn vật lý; cần xác định giới hạn vật lý thật của hệ đẩy AXI 5345/20 + APC 20x10E + ESC và kiểm tra độ nhạy vòng kín trên khoảng siêu tham số `[0,3; 0,5] /s` (cùng mốc đối chứng `1,0 /s`).

## Tóm tắt kết quả chính

1. **Quán tính cơ học của rotor + cánh quạt KHÔNG phải nút cổ chai.** Trên toàn khoảng **SIÊU THAM SỐ** mô-men quán tính $J_{\text{rot}} \in [10^{-4};\; 2,6\times 10^{-3}]$ kg·m² (ước lượng từ công thức hình học $J_{\text{prop}} = k\, m_{\text{prop}}(D/2)^2$ cho cánh quạt APC 20x10E, $D = 0,508$ m), ngay cả khi kẹp dòng động cơ tại giới hạn datasheet AXI 5345/20 ($i_m \le 85$ A), tốc độ tăng ga cơ học tương đương $\Delta\delta_t / t_{95}$ đạt **2,14–55,7 /s** cho bước trim→1,0 (tại $J = 10^{-3}$ kg·m²: **5,57 /s**), **3,47–90,3 /s** cho bước 0,2→1,0 ở 25 m/s (tại $10^{-3}$: **9,03 /s**), và **2,92 /s** cho toàn hành trình tĩnh 0→1,0 ở cận trên thanh mảnh $2,6\times 10^{-3}$ kg·m² (ngay ở cực đoan $3,5\times 10^{-3}$ kg·m² vẫn còn **1,59–2,17 /s**). Mọi mức này đều nhanh hơn ít nhất **4–10 lần** khuyến nghị **0,5 /s** của ESC.
2. **ESC là nút cổ chai phần cứng thật sự.** Một bước nhảy điện áp tức thời $\delta_t: 0,801 \to 1,0$ hay $0,2 \to 1,0$ tạo dòng xung lý thuyết tới **223,5 A** và **826,6 A** (gấp 2,6–9,7 lần giới hạn 85 A/60 s của AXI 5345/20) vì điện trở cuộn dây rất nhỏ ($R = 42$ mΩ). Khuyến nghị đặt thời gian tăng tốc $\ge 2$ s (0→100 %, tương ứng **0,5 /s**) của sổ tay ESC JETI SPIN pro (tr. PDF 26) cho động cơ outrunner lớn nhằm bảo vệ đồng bộ chuyển mạch không cảm biến và tránh xung dòng pha. Khi kéo dốc ga ở 0,5 /s, đỉnh dòng quá độ có xét quán tính chỉ đạt **29,3–40,2 A** (dưới xa 63 A và 85 A); chỉ khi $\dot{\delta}_t \ge 2,48$ /s (ở cận trên $2,6\times 10^{-3}$ kg·m²) hay $\ge 6,45$ /s (ở $10^{-3}$ kg·m²) thì dòng quá độ quán tính mới chạm 85 A.
3. **Kiểm tra giới hạn datasheet vòng kín (`sim.kiem_gioi_han.kiem`): 0/36 lần chạy HỎNG.** Trên cả 6 mốc tốc độ ga `0,3–1,0 /s`, không gió lẫn 5 seed gió `mil_vua`, không lần chạy nào vượt giới hạn mức HỎNG: $i_{m,\max} \le 33,22$ A (giới hạn 85 A), $P_{\text{mot},\max} \le 1470$ W (3870 W), $\Omega_{\max} \le 660$ rad/s (785,4 rad/s), $|i_{\text{sc}}|_{\max} \le 36,75$ A (50 A xung), $i_{b,\text{cell},\max} \le 10,39$ A (70 A liên tục). Ngay cả khi cộng bảo thủ biên quá độ quán tính ở Phần 1 vào đỉnh tĩnh vòng kín, tổng dòng động cơ vẫn dưới xa 85 A tại cả 0,5 /s lẫn 1,0 /s.
4. **Độ nhạy vòng kín trên `[0,3; 0,5] /s` và đối chứng `1,0 /s`:** tăng tốc độ ga làm giảm mạnh thời gian ga kẹt ở giới hạn tốc độ dưới gió `mil_vua` (trung vị **131,11 s** → **81,49 s** → **32,93 s**), nhưng **RMS sai số độ cao và tốc độ hầu như không đổi** (không gió: 0,934 → 0,931 → 0,928 m; `mil_vua` trung vị: 3,97 → 3,96 → 3,96 m) vì nút cổ chai của bộ mốc + EMS tạm là **ga bị nguồn cắt** (~18,2 s không gió, ~28,8 s gió vừa). Ngược lại, khi không gió, đỉnh dòng siêu tụ $|i_{\text{sc}}|_{\max}$ tăng theo tốc độ ga (**27,82 → 29,94 → 31,62 A**) do siêu tụ phải gánh xung công suất sắc hơn khi FC và ắc quy chưa theo kịp.
5. **Khuyến nghị cho repo:** giữ **SIÊU THAM SỐ `throttle_slew ∈ [0,3; 0,5] /s`** như `config/gioi_han.toml [ga]` (0,3 /s = cài đặt phần mềm PX4 đã bay ở bài 43; 0,5 /s = giới hạn phần cứng khuyến nghị bởi sổ tay ESC JETI SPIN pro), dùng 0,3 /s làm giá trị danh định để không đổi kết quả cũ và quét tới 0,5 /s trong khảo sát độ nhạy.

## Phần 1. Phân tích vật lý cụm động cơ AXI 5345/20 + cánh quạt APC 20x10E

### 1.1 Phương trình mô-men từ `sim/mav.py` và điểm làm việc

Trong `sim/mav.py` (`propulsion`, theo BM Eq. 4.17–4.22), điện áp vào động cơ là $V_{\text{in}} = V_{\text{bus}} \delta_t$ ($V_{\text{bus}} = 44,4$ V), mô-men điện từ động cơ và mô-men cản khí động cánh quạt là:

$$Q_m(V_{\text{in}}, \Omega) = K_Q\left(\frac{V_{\text{in}} - K_V \Omega}{R_{\text{motor}}} - i_0\right), \qquad Q_p(V_a, \Omega) = \frac{\rho D^5}{4\pi^2} C_{Q0}\Omega^2 + \frac{\rho D^4}{2\pi} C_{Q1} V_a \Omega + \rho D^3 C_{Q2} V_a^2$$

Mô hình `sim/mav.py` giải phương trình cân bằng đại số tức thời $Q_m = Q_p$ (tương đương bỏ qua quán tính quay $J_{\text{rot}} = 0$). Khi giữ lại động lực học cơ học trục quay:

$$J_{\text{rot}} \frac{d\Omega}{dt} = \Delta Q(V_{\text{in}}, V_a, \Omega) = Q_m(V_{\text{in}}, \Omega) - Q_p(V_a, \Omega)$$

Thông số từ `config/aerosonde.toml` (BM Bảng E.1, khớp trang hãng AXI 5345/20): $R_{\text{motor}} = 42,0$ mΩ, $i_0 = 1,5$ A, $K_V = 0,0659$ V·s/rad, $K_Q = 0,0659$ N·m/A, $D = 0,508$ m (20 in), $\rho = 1,268$ kg/m³. Tại điểm trim bay bằng $V_a = 25$ m/s (khối lượng 20,72 kg): $\delta_{t,\text{trim}} = 0,8010$, $\Omega_0 = 531,34$ rad/s (5074 vòng/phút), $i_m = 13,08$ A, $Q_p = 0,763$ N·m. Tại toàn ga $\delta_t = 1,0$ ở $V_a = 25$ m/s: hệ số giảm chấn quay tuyến tính hóa $\lambda = \partial(Q_p - Q_m)/\partial\Omega = 0,1125$ N·m·s/rad, trong đó giảm chấn điện từ $K_Q K_V / R_{\text{motor}} = 0,1034$ N·m·s/rad chiếm **91,9 %** (gấp 11,3 lần giảm chấn khí động 0,0091 N·m·s/rad).

### 1.2 Mô-men khởi động / tăng tốc khả dụng $\Delta Q$ khi bước ga

| Kịch bản bước ga | $\Omega_0 \to \Omega_1$ [rad/s] | $\Delta\Omega$ [rad/s] | $i_{m,0} \to i_{m,1}$ tĩnh [A] | $Q_{p,0} \to Q_{p,1}$ [N·m] | $i_m(0^+)$ không kẹp [A] | $\Delta Q(0^+)$ không kẹp [N·m] | $\Delta Q_{85}(0^+)$ kẹp 85 A [N·m] |
|---|---|---|---|---|---|---|---|
| Trim 25 m/s (δ_t = 0.801) → 1,0 | 531,3 → 655,3 | 124,0 | 13,08 → 28,91 | 0,763 → 1,806 | **223,5** | 13,864 | 4,740 |
| Ga thấp 0,2 → 1,0 (V_a = 25 m/s) | 147,0 → 655,3 | 508,4 | −19,15 → 28,91 | −1,361 → 1,806 | **826,6** | 55,733 | 6,863 |
| Ga thấp 0,2 → 1,0 (tĩnh, V_a = 0 m/s) | 132,8 → 649,6 | 516,8 | 3,02 → 37,89 | 0,100 → 2,398 | **848,7** | 55,733 | 5,402 |
| Toàn hành trình 0,0 → 1,0 (tĩnh, V_a = 0 m/s) | 0,0 → 649,6 | 649,6 | 1,50 → 37,89 | 0,000 → 2,398 | **1057,1** | 69,567 | 5,503 |

Ghi chú vật lý: ở $V_a = 25$ m/s và $\delta_t = 0,2$, dòng tĩnh trong đa thức BM mang dấu âm ($i_{m,0} = −19,15$ A, $Q_{p,0} = −1,361$ N·m) vì tốc độ gió tới làm cánh quạt quay theo chế độ hãm/tái sinh (windmilling); do đó bảng bổ sung hai kịch bản đối chứng ở $V_a = 0$ m/s (tĩnh, có $Q_{p,0} \ge 0$) tương ứng trực tiếp với cài đặt *Acceleration 0→100 %* của ESC. Ở mọi kịch bản, nhảy bậc điện áp không hạn dòng đều tạo xung dòng $i_m(0^+) = 223\text{–}1057$ A, vượt xa giới hạn 85 A/60 s của AXI 5345/20 và 90–125 A của ESC JETI SPIN pro — chứng minh về mặt điện từ rằng **không thể nhảy bậc ga tức thời**.

### 1.3 Ước lượng mô-men quán tính $J_{\text{rot}}$ (SIÊU THAM SỐ)

Trang sản phẩm AXI 5345/20 và quy tắc vòng quay APC Rev 5 đã đọc trong repo ([docs/GIOI_HAN.md](../docs/GIOI_HAN.md)) **không công bố** mô-men quán tính rotor hay cánh quạt, cũng không công bố khối lượng cánh quạt APC 20x10E. Vì vậy $J_{\text{rot}}$ là **SIÊU THAM SỐ**. Ta ước lượng $J_{\text{prop}}$ theo công thức hình học chính xác:

$$J_{\text{prop}} = k \cdot m_{\text{prop}} \cdot \left(\frac{D}{2}\right)^2, \qquad D = 0,508\text{ m } (R = 0,254\text{ m})$$

với khối lượng cánh quạt 20×10E là **SIÊU THAM SỐ** $m_{\text{prop}} \in [120;\; 160]$ g và hệ số phân bố khối lượng dọc bán kính $k$ là **SIÊU THAM SỐ hình học** ∈ `[0,065; 1/3]`:

| Dạng phân bố khối lượng dọc lá cánh | Hệ số hình dạng $k$ | $J_{\text{prop}}$ với $m = 120$ g [kg·m²] | $J_{\text{prop}}$ với $m = 160$ g [kg·m²] |
|---|---|---|---|
| Cánh điện mỏng tập trung ở moay-ơ (~35 % moay-ơ + 65 % lá thuôn bậc hai) | 0,0650 | `5.032e-04` | `6.710e-04` |
| Lá thuôn bậc hai λ(r) ∝ (1 − r/R)² (bề rộng và bề dày cùng thuôn) | 0,1000 | `7.742e-04` | `1.032e-03` |
| Lá thuôn tuyến tính λ(r) ∝ (1 − r/R) | 0,1667 | `1.290e-03` | `1.720e-03` |
| Thanh mảnh đồng nhất J = m·D²/12 (cận trên hình học bảo thủ) | 0,3333 | `2.581e-03` | `3.441e-03` |

Phần vỏ quay ngoài (*rotor bell*) của động cơ outrunner AXI 5345/20 có bán kính nhỏ hơn rất nhiều so với bán kính cánh quạt ($R = 254$ mm), nên bình phương bán kính nhỏ hơn cỡ hai bậc độ lớn; đóng góp $J_{\text{rotor}}$ ước lượng bậc độ lớn khoảng $1\text{–}3\times 10^{-4}$ kg·m² (**SIÊU THAM SỐ**, không có số đo từ hãng). Gộp lại, ta khảo sát toàn bộ dải **SIÊU THAM SỐ** $J_{\text{rot}} \in [10^{-4};\; 3,5\times 10^{-3}]$ kg·m², bao trùm cả khoảng tham chiếu `[1e-4, 1e-3]` kg·m², dải hình học thực tế cánh quạt 20x10E `[5e-4, 2,6e-3]` kg·m² ($2,6\times 10^{-3} \approx m D^2/12$ tại 120 g), lẫn cận trên cực bảo thủ $3,5\times 10^{-3}$ kg·m² (thanh mảnh 160 g + vỏ rotor).

### 1.4 Thời gian tăng tốc cơ học và đỉnh dòng khi kéo dốc ga theo $J_{\text{rot}}$

Với mỗi mốc $J_{\text{rot}}$, bảng dưới so sánh: (i) công thức tuyến tính khởi động $t_{\text{mech},0} = J_{\text{rot}}\Delta\Omega / \Delta Q(0^+)$ (không kẹp dòng); (ii) công thức khởi động kẹp dòng 85 A $t_{\text{mech},85} = J_{\text{rot}}\Delta\Omega / \Delta Q_{85}(0^+)$; (iii) thời gian $t_{63}$ và thời gian xác lập 95 % $t_{95}$ tích phân RK4 chính xác phương trình vi phân phi tuyến khi kẹp dòng $i_m \le 85$ A; và (iv) tốc độ ga cơ học tương đương $\Delta\delta_t / t_{95}$ [1/s].

| Kịch bản | $J_{\text{rot}}$ [kg·m²] | $t_{\text{mech},0}$ không kẹp [s] | $t_{95}$ không kẹp [s] | $t_{\text{mech},85}$ kẹp 85 A [s] | $t_{63}$ kẹp 85 A [s] | $t_{95}$ kẹp 85 A [s] | Tốc độ ga cơ học $\Delta\delta_t/t_{95}$ (85 A) [1/s] | Tốc độ ga cơ học (kẹp 63 A) [1/s] |
|---|---|---|---|---|---|---|---|---|
| Trim 25 m/s (δ_t = 0.801) → 1,0 | `1.0e-04` | 0,0009 | 0,0027 | 0,0026 | 0,0018 | 0,0036 | **55,66** | 42,37 |
| Trim 25 m/s (δ_t = 0.801) → 1,0 | `5.0e-04` | 0,0045 | 0,0133 | 0,0131 | 0,0089 | 0,0179 | **11,13** | 8,47 |
| Trim 25 m/s (δ_t = 0.801) → 1,0 | `1.0e-03` | 0,0089 | 0,0267 | 0,0262 | 0,0177 | 0,0358 | **5,57** | 4,24 |
| Trim 25 m/s (δ_t = 0.801) → 1,0 | `2.6e-03` | 0,0233 | 0,0694 | 0,0680 | 0,0461 | 0,0930 | **2,14** | 1,63 |
| Trim 25 m/s (δ_t = 0.801) → 1,0 | `3.5e-03` | 0,0313 | 0,0934 | 0,0916 | 0,0621 | 0,1251 | **1,59** | 1,21 |
| Ga thấp 0,2 → 1,0 (V_a = 25 m/s) | `1.0e-04` | 0,0009 | 0,0027 | 0,0074 | 0,0053 | 0,0089 | **90,26** | 65,77 |
| Ga thấp 0,2 → 1,0 (V_a = 25 m/s) | `5.0e-04` | 0,0046 | 0,0134 | 0,0370 | 0,0264 | 0,0443 | **18,05** | 13,15 |
| Ga thấp 0,2 → 1,0 (V_a = 25 m/s) | `1.0e-03` | 0,0091 | 0,0268 | 0,0741 | 0,0527 | 0,0886 | **9,03** | 6,58 |
| Ga thấp 0,2 → 1,0 (V_a = 25 m/s) | `2.6e-03` | 0,0237 | 0,0698 | 0,1926 | 0,1371 | 0,2304 | **3,47** | 2,53 |
| Ga thấp 0,2 → 1,0 (V_a = 25 m/s) | `3.5e-03` | 0,0319 | 0,0940 | 0,2592 | 0,1846 | 0,3102 | **2,58** | 1,88 |
| Ga thấp 0,2 → 1,0 (tĩnh, V_a = 0 m/s) | `1.0e-04` | 0,0009 | 0,0027 | 0,0096 | 0,0066 | 0,0110 | **73,03** | 48,67 |
| Ga thấp 0,2 → 1,0 (tĩnh, V_a = 0 m/s) | `5.0e-04` | 0,0046 | 0,0136 | 0,0478 | 0,0331 | 0,0548 | **14,61** | 9,73 |
| Ga thấp 0,2 → 1,0 (tĩnh, V_a = 0 m/s) | `1.0e-03` | 0,0093 | 0,0273 | 0,0957 | 0,0662 | 0,1095 | **7,30** | 4,87 |
| Ga thấp 0,2 → 1,0 (tĩnh, V_a = 0 m/s) | `2.6e-03` | 0,0241 | 0,0709 | 0,2487 | 0,1722 | 0,2848 | **2,81** | 1,87 |
| Ga thấp 0,2 → 1,0 (tĩnh, V_a = 0 m/s) | `3.5e-03` | 0,0325 | 0,0955 | 0,3348 | 0,2318 | 0,3834 | **2,09** | 1,39 |
| Toàn hành trình 0,0 → 1,0 (tĩnh, V_a = 0 m/s) | `1.0e-04` | 0,0009 | 0,0027 | 0,0118 | 0,0079 | 0,0132 | **75,91** | 51,58 |
| Toàn hành trình 0,0 → 1,0 (tĩnh, V_a = 0 m/s) | `5.0e-04` | 0,0047 | 0,0137 | 0,0590 | 0,0397 | 0,0659 | **15,18** | 10,32 |
| Toàn hành trình 0,0 → 1,0 (tĩnh, V_a = 0 m/s) | `1.0e-03` | 0,0093 | 0,0273 | 0,1181 | 0,0795 | 0,1317 | **7,59** | 5,16 |
| Toàn hành trình 0,0 → 1,0 (tĩnh, V_a = 0 m/s) | `2.6e-03` | 0,0243 | 0,0711 | 0,3069 | 0,2066 | 0,3425 | **2,92** | 1,98 |
| Toàn hành trình 0,0 → 1,0 (tĩnh, V_a = 0 m/s) | `3.5e-03` | 0,0327 | 0,0957 | 0,4132 | 0,2782 | 0,4611 | **2,17** | 1,47 |

Đỉnh dòng động cơ quá độ $i_{m,\text{peak}}$ [A] khi đưa **dốc ga tuyến tính** $\dot{\delta}_t = r_t$ (bước $0,2 \to 1,0$ ở $V_a = 25$ m/s, dòng tĩnh cuối $i_{m,1} = 28,91$ A), cùng hai ngưỡng tốc độ dốc ga tối đa $r_{\max,63}$ và $r_{\max,85}$ làm dòng quá độ chạm 63 A và 85 A:

| $J_{\text{rot}}$ [kg·m²] | $r_t = 0,3$ /s | $r_t = 0,5$ /s | $r_t = 1,0$ /s | $r_t = 2,0$ /s | $r_t = 3,0$ /s | $r_t = 5,0$ /s | $r_{\max}$ chạm 63 A [1/s] | $r_{\max}$ chạm 85 A [1/s] |
|---|---|---|---|---|---|---|---|---|
| `1.0e-04` | 29,2 A | 29,3 A | 29,8 A | 30,6 A | 31,5 A | 33,2 A | 39,33 | **64,50** |
| `5.0e-04` | 30,2 A | 31,1 A | 33,2 A | 37,5 A | 41,9 A | 50,6 A | 7,87 | **12,90** |
| `1.0e-03` | 31,5 A | 33,2 A | 37,6 A | 46,2 A | 54,9 A | 72,4 A | 3,93 | **6,45** |
| `2.6e-03` | 35,6 A | 40,2 A | 51,4 A | 74,1 A | 97,0 A | 143,1 A | 1,51 | **2,48** |
| `3.5e-03` | 38,0 A | 44,1 A | 59,3 A | 89,9 A | 120,9 A | 182,7 A | 1,12 | **1,84** |

### 1.5 So sánh 3 mốc tốc độ ga — chứng minh ESC là nút cổ chai phần cứng

| Mốc tốc độ ga | Bản chất | Nguồn | Thời gian 0→100 % | Đỉnh dòng quán tính $i_{m,\text{peak}}$ ($J \le 2,6\times 10^{-3}$) | Nhận xét kỹ thuật |
|---|---|---|---|---|---|
| **0,3 /s** | Tham số **phần mềm** bộ lái | PX4 `FW_THR_SLEW_MAX`, bài 43 Phụ lục K tr. in 226 (Grob G109 6,5 kg HWIL) | 3,33 s | 29,2–35,6 A | Cài đặt phần mềm thận trọng của một chuyến bay khác, không phản ánh giới hạn vật lý của AXI 5345/20 |
| **0,5 /s** | Khuyến nghị **phần cứng ESC** | Sổ tay JETI SPIN pro tr. PDF 26 (in 25): *Acceleration ≥ 2 s* cho *big reversed motors* | ≥ 2,00 s | 29,3–40,2 A | **Nút cổ chai phần cứng**: bảo vệ đồng bộ chuyển mạch không cảm biến và dòng pha cho outrunner cỡ lớn |
| **~2,1–9,0 /s** (tới > 15 /s nếu $J \le 5\times 10^{-4}$) | Giới hạn **cơ học** rotor + cánh quạt (kẹp 85 A) | Tính từ `sim/mav.py` + `J_rot` SIÊU THAM SỐ `[5e-4, 2,6e-3]` kg·m² | 0,066–0,343 s (0→100 %) | Chạm 85 A khi $r_t \ge$ 2,48–12,9 /s | Nhanh hơn giới hạn ESC 0,5 /s từ 4 đến > 30 lần → **quán tính cơ không phải nút cổ chai** |

## Phần 2. Thí nghiệm độ nhạy vòng kín và kiểm tra giới hạn datasheet

### 2.1 Thiết lập thí nghiệm

- **Mô hình:** `HybridUAV(dt=0.01, gioi_han_nguon=True)` (20,72 kg, cấu hình nguồn lai chủ động hoàn toàn E1, servo B1 danh định 27,5° / 178 °/s / trễ 0,046 s, FC H-500 35 A, ắc quy A123 13s2p, SC Yunasko 2s).
- **Bộ điều khiển và EMS:** bộ mốc BM Ch. 6 có chống bão hòa tích phân, $\omega_n = 9$ rad/s (bản hiện hành của repo, [docs/THI_NGHIEM.md](../docs/THI_NGHIEM.md)), EMS chia tần số tạm thời (`sim/powertrain.py`).
- **Nhiệm vụ:** nhiệm vụ chuẩn lệnh dốc `sim.kich_ban.lenh_doc` (bay bằng 25 m/s ở 100 m → leo lên 200 m lúc 20 s với tốc độ leo 1,5 m/s → bậc tốc độ 30 m/s lúc 100 s → rẽ 90° lúc 140 s; kết thúc 200 s).
- **Quét tham số:** `actuators.throttle_slew` ∈ `[0,30, 0,35, 0,40, 0,45, 0,50, 1,00] /s` (toàn khoảng SIÊU THAM SỐ `[0,3; 0,5] /s` cộng mốc đối chứng `1,0 /s`).
- **Mức gió:** không gió (1 lần tất định) + gió rối Dryden mức `mil_vua` (`sim/gio.py`, $V = 25$ m/s, $h_{\text{ref}} = 100$ m), 5 seed `[1, 2, 3, 4, 5]` (so sánh ghép cặp cùng chuỗi gió cho mọi tốc độ ga). Tổng cộng 36 lần mô phỏng (chạy trong 612 s).
- **Kiểm tra giới hạn:** mọi lần chạy đều qua `sim.kiem_gioi_han.kiem(L)` đối chiếu với `config/gioi_han.toml`.

### 2.2 Kiểm tra giới hạn datasheet (`sim.kiem_gioi_han.kiem`) — Không gió

Ngưỡng HỎNG: $i_m \le 85$ A, $P_{\text{mot}} \le 3870$ W, $\Omega \le 785,4$ rad/s, $i_{\text{fc}} \le 35$ A, $v_{\text{fc}} \ge 12$ V, $i_{b,\text{cell}} \in [-10;\; 70]$ A (liên tục; xung 120 A), $v_{b,\text{cell}} \in [1,6;\; 3,8]$ V, $|i_{\text{sc}}| \le 50$ A, $v_{\text{sc}} \le 50$ V, $H_2 \le 500$ g.

| Tốc độ ga [1/s] | HỎNG | Cảnh báo | $i_m$ max [A] | $P_{\text{mot}}$ max [W] | $\Omega$ max [rad/s] | $i_{\text{fc}}$ max [A] | $v_{\text{fc}}$ min [V] | $i_{b,\text{cell}}$ max/min [A] | $v_{b,\text{cell}}$ min/max [V] | $|i_{\text{sc}}|$ max [A] | $t(|i_{\text{sc}}|>10\text{ A})$ [s] | $v_{\text{sc}}$ min/max [V] | H2 [g] |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0,30 | 0 | 2 | 28,03 | 1244,6 | 658,6 | 35,00 | 14,42 | 8,04 / −0,82 | 3,241 / 3,362 | **27,82** | 1,30 | 25,00 / 45,00 | 1,71 |
| 0,35 | 0 | 2 | 28,01 | 1243,8 | 658,6 | 35,00 | 14,42 | 8,01 / −0,82 | 3,241 / 3,362 | **28,53** | 1,29 | 25,00 / 45,00 | 1,71 |
| 0,40 | 0 | 2 | 28,01 | 1243,5 | 658,6 | 35,00 | 14,42 | 8,00 / −0,82 | 3,241 / 3,362 | **29,09** | 1,28 | 25,00 / 45,00 | 1,71 |
| 0,45 | 0 | 2 | 28,00 | 1243,4 | 658,6 | 35,00 | 14,42 | 7,98 / −0,82 | 3,241 / 3,362 | **29,53** | 1,26 | 25,00 / 45,00 | 1,71 |
| 0,50 | 0 | 2 | 28,00 | 1243,3 | 658,7 | 35,00 | 14,42 | 7,97 / −0,82 | 3,241 / 3,362 | **29,94** | 1,25 | 25,00 / 45,00 | 1,71 |
| 1,00 | 0 | 2 | 28,03 | 1244,6 | 658,7 | 35,00 | 14,42 | 7,92 / −0,82 | 3,242 / 3,362 | **31,62** | 1,21 | 25,00 / 45,00 | 1,71 |

### 2.3 Kiểm tra giới hạn datasheet (`sim.kiem_gioi_han.kiem`) — Gió `mil_vua` (5 seed)

Ô ghi trung vị [nhỏ nhất–lớn nhất] qua 5 seed; cột HỎNG ghi tổng số lần hỏng / tổng số seed.

| Tốc độ ga [1/s] | HỎNG | Cảnh báo (mỗi seed) | $i_m$ max [A] | $P_{\text{mot}}$ max [W] | $\Omega$ max [rad/s] | $i_{\text{fc}}$ max [A] | $v_{\text{fc}}$ min [V] | $i_{b,\text{cell}}$ max [A] | $i_{b,\text{cell}}$ min [A] | $v_{b,\text{cell}}$ min [V] | $|i_{\text{sc}}|$ max [A] | $t(|i_{\text{sc}}|>10\text{ A})$ [s] | $v_{\text{sc}}$ min [V] | H2 [g] |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0,30 | 0/5 | 2 | 32,74 [32,11–33,04] | 1453 [1426–1467] | 659 [658–659] | 35,0 | 14,42 | 9,74 [9,32–10,39] | −4,01 [−4,60–−3,57] | 3,233 [3,228–3,237] | 23,87 [19,70–32,15] | 16,90 [11,88–19,42] | 25,00 [25,00–25,49] | 1,69 [1,65–1,71] |
| 0,35 | 0/5 | 2 | 32,78 [32,11–33,04] | 1455 [1426–1467] | 659 [658–660] | 35,0 | 14,42 | 9,73 [9,31–10,39] | −4,01 [−4,60–−3,57] | 3,233 [3,228–3,237] | 24,89 [21,43–33,92] | 16,82 [12,02–19,52] | 25,00 [25,00–25,39] | 1,69 [1,65–1,71] |
| 0,40 | 0/5 | 2 | 32,82 [32,11–33,04] | 1457 [1426–1467] | 659 [658–660] | 35,0 | 14,42 | 9,73 [9,30–10,39] | −4,01 [−4,60–−3,57] | 3,233 [3,228–3,237] | 24,07 [22,58–32,60] | 16,61 [12,08–19,50] | 25,00 [25,00–25,33] | 1,69 [1,65–1,71] |
| 0,45 | 0/5 | 2 | 32,82 [32,11–33,04] | 1457 [1426–1467] | 659 [658–660] | 35,0 | 14,42 | 9,73 [9,29–10,39] | −4,02 [−4,60–−3,57] | 3,233 [3,228–3,237] | 23,45 [23,03–33,82] | 16,46 [12,15–19,44] | 25,00 [25,00–25,24] | 1,69 [1,66–1,71] |
| 0,50 | 0/5 | 2 | 32,82 [32,11–33,04] | 1457 [1426–1467] | 659 [658–660] | 35,0 | 14,42 | 9,72 [9,28–10,39] | −4,01 [−4,60–−3,57] | 3,233 [3,228–3,237] | 25,34 [22,61–36,75] | 16,35 [12,17–19,46] | 25,00 [25,00–25,14] | 1,69 [1,66–1,71] |
| 1,00 | 0/5 | 2 | 32,82 [32,11–33,22] | 1457 [1426–1470] | 659 [659–660] | 35,0 | 14,42 | 9,72 [9,25–10,38] | −3,96 [−4,60–−3,56] | 3,233 [3,228–3,237] | 25,51 [21,23–32,66] | 16,79 [12,15–19,54] | 25,00 [25,00–25,02] | 1,69 [1,66–1,71] |

### 2.4 Chỉ tiêu bám quỹ đạo và bão hòa cơ cấu chấp hành vòng kín

#### Không gió

| Chỉ tiêu | 0,30 /s | 0,35 /s | 0,40 /s | 0,45 /s | 0,50 /s | 1,00 /s |
|---|---|---|---|---|---|---|
| mất kiểm soát (s) | - | - | - | - | - | - |
| RMS sai số độ cao (m) | 0,934 | 0,933 | 0,932 | 0,931 | 0,931 | 0,928 |
| RMS sai số tốc độ (m/s) | 0,702 | 0,696 | 0,692 | 0,688 | 0,685 | 0,673 |
| dao động độ cao đỉnh-đỉnh, đoạn ổn định (m) | 2,01 | 2,00 | 1,99 | 1,99 | 1,98 | 1,96 |
| dao động công suất động cơ đỉnh-đỉnh, đoạn ổn định (W) | 167,4 | 165,8 | 164,7 | 163,8 | 163,2 | 160,4 |
| \|de\| lớn nhất (độ) | 24,73 | 24,73 | 24,73 | 24,73 | 24,73 | 24,73 |
| thời gian ở giới hạn góc cánh lái độ cao (s) | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 |
| thời gian ở giới hạn tốc độ cánh lái độ cao (s) | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 |
| thời gian ở giới hạn tốc độ ga (s) | 17,74 | 17,58 | 17,44 | 17,26 | 17,20 | 16,64 |
| thời gian ga bị cắt do nguồn (s) | 18,17 | 18,17 | 18,21 | 18,24 | 18,28 | 18,48 |
| thời gian góc tấn ngoài bao bay (s) | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 |
| thời gian nguồn không cấp đủ tải (s) | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 |
| H2 đã dùng (g) | 1,71 | 1,71 | 1,71 | 1,71 | 1,71 | 1,71 |
| SOC cuối | 0,7184 | 0,7184 | 0,7184 | 0,7184 | 0,7184 | 0,7183 |

#### Gió `mil_vua` (5 seed, trung vị [nhỏ nhất–lớn nhất])

| Chỉ tiêu | 0,30 /s | 0,35 /s | 0,40 /s | 0,45 /s | 0,50 /s | 1,00 /s |
|---|---|---|---|---|---|---|
| mất kiểm soát (s) | - | - | - | - | - | - |
| RMS sai số độ cao (m) | 3,966 [1,967–12,761] | 3,963 [1,964–12,760] | 3,961 [1,963–12,758] | 3,961 [1,961–12,756] | 3,960 [1,959–12,755] | 3,960 [1,951–12,751] |
| RMS sai số tốc độ (m/s) | 1,629 [1,445–2,074] | 1,620 [1,442–2,074] | 1,612 [1,440–2,073] | 1,608 [1,438–2,073] | 1,606 [1,437–2,072] | 1,601 [1,431–2,072] |
| dao động độ cao đỉnh-đỉnh, đoạn ổn định (m) | 6,50 [5,54–8,11] | 6,49 [5,52–8,11] | 6,49 [5,50–8,11] | 6,48 [5,48–8,11] | 6,48 [5,47–8,11] | 6,17 [5,41–8,11] |
| dao động công suất động cơ đỉnh-đỉnh, đoạn ổn định (W) | 1404,8 [950,3–1418,5] | 1386,6 [951,4–1417,5] | 1381,9 [946,8–1416,7] | 1388,6 [948,4–1415,9] | 1393,6 [950,1–1416,1] | 1407,9 [936,5–1414,3] |
| \|de\| lớn nhất (độ) | 27,50 | 27,50 | 27,50 | 27,50 | 27,50 | 27,50 |
| thời gian ở giới hạn góc cánh lái độ cao (s) | 2,40 [0,90–3,94] | 2,37 [0,89–3,94] | 2,37 [0,89–3,94] | 2,37 [0,90–3,92] | 2,37 [0,90–3,92] | 2,37 [0,90–3,92] |
| thời gian ở giới hạn tốc độ cánh lái độ cao (s) | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 |
| thời gian ở giới hạn tốc độ ga (s) | 131,11 [120,91–140,35] | 116,81 [104,70–128,64] | 104,14 [90,28–118,68] | 92,05 [76,43–109,12] | 81,49 [64,30–100,60] | 32,93 [7,31–60,21] |
| thời gian ga bị cắt do nguồn (s) | 28,77 [0,00–57,15] | 29,13 [0,00–57,58] | 29,30 [0,00–57,69] | 29,37 [0,00–57,78] | 29,42 [0,00–57,83] | 29,43 [0,11–57,89] |
| thời gian góc tấn ngoài bao bay (s) | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 |
| thời gian nguồn không cấp đủ tải (s) | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 |
| H2 đã dùng (g) | 1,69 [1,65–1,71] | 1,69 [1,65–1,71] | 1,69 [1,65–1,71] | 1,69 [1,66–1,71] | 1,69 [1,66–1,71] | 1,69 [1,66–1,71] |
| SOC cuối | 0,7265 [0,7063–0,7356] | 0,7265 [0,7063–0,7355] | 0,7265 [0,7062–0,7355] | 0,7265 [0,7062–0,7356] | 0,7265 [0,7062–0,7356] | 0,7264 [0,7062–0,7362] |

### 2.5 Giải thích các cảnh báo và đối chiếu quá độ quán tính

- **Cả hai cảnh báo trong mọi lần chạy đều là hai cảnh báo cố hữu của cấu hình hiện hành** (đã nêu ở [docs/GIOI_HAN.md](../docs/GIOI_HAN.md) mục 6), không phải do tăng tốc độ ga gây ra:
  1. *Dòng stack H-500 > 30 A* (mâu thuẫn giữa ngưỡng 30 A ở sổ tay tr. PDF 32 và định mức 35 A / ngắt 42 A ở tr. PDF 15): xảy ra ~177,0 s (không gió) và ~180,3 s (`mil_vua`), hầu như không đổi theo tốc độ ga.
  2. *Dòng siêu tụ $|i_{\text{sc}}| > 10$ A* (dòng liên tục của bài 1, vẫn dưới xa giới hạn xung 50 A): khi không gió, tăng tốc độ ga từ 0,3 → 0,5 → 1,0 /s làm đỉnh $|i_{\text{sc}}|$ tăng từ **27,82 A → 29,94 A → 31,62 A** (tổng thời gian vượt 10 A đổi nhẹ: 1,30 → 1,25 → 1,21 s); dưới gió `mil_vua`, đỉnh trung vị nằm quanh 23,87–25,51 A (lớn nhất qua mọi seed: 36,75 A < 50 A).
- **Kiểm tra cộng dồn quá độ quán tính (phần `sim/mav.py` bỏ qua):** mô hình lực đẩy trong `sim/mav.py` là đại số giả tĩnh ($J_{\text{rot}} = 0$), nên log vòng kín không chứa thành phần dòng tăng tốc quán tính $\Delta i_{m,\text{dyn}}$. Từ Phần 1 (ở cận trên bảo thủ $J_{\text{rot}} = 2,6\times 10^{-3}$ kg·m²): $\Delta i_{m,\text{dyn}} \le 6,7$ A (0,3 /s), $\le 11,2$ A (0,5 /s), $\le 22,5$ A (1,0 /s). Cộng bảo thủ vào đỉnh tĩnh vòng kín lớn nhất (33,22 A), tổng dòng đỉnh ước lượng là ≤ 44,5 A tại 0,5 /s và ≤ 55,7 A tại 1,0 /s — đều thấp hơn cả ngưỡng hiệu suất tối đa 63 A lẫn giới hạn hỏng 85 A của AXI 5345/20.

## Giả thiết và giới hạn

- Mô-men quán tính $J_{\text{rot}}$, khối lượng cánh quạt $m_{\text{prop}} \in [120;\; 160]$ g, hệ số hình dạng $k$, và quán tính vỏ rotor đều là **SIÊU THAM SỐ** ước lượng vật lý vì datasheet AXI 5345/20 và tài liệu APC Rev 5 đã đọc không công bố. Khi đo trực tiếp cánh quạt 20x10E + rotor trên bàn thử (con lắc xoắn), chỉ cần tra thẳng vào bảng Phần 1.
- ESC JETI SPIN 99/125 pro opto là mẫu **đề xuất** (repo chưa chốt mẫu ESC); khuyến nghị *Acceleration ≥ 2 s* ở sổ tay tr. PDF 26 là hướng dẫn bảo vệ tổng quát của hãng cho outrunner lớn, không phải phương trình điện–từ chi tiết của mạch chuyển mạch.
- Phương trình mô-men trong Phần 1 giả thiết bus DC ổn áp cứng 44,4 V, bỏ qua điện cảm cuộn dây $L_a$ (hằng số thời gian điện $L_a/R$ cỡ dưới mili-giây, nhỏ hơn nhiều hằng số thời gian cơ và thời gian dốc ESC) và bỏ qua hiệu ứng không dừng của luồng khí qua cánh quạt.
- Phần 2 chạy trên một bộ điều khiển (bộ mốc BM $\omega_n = 9$ rad/s) và EMS chia tần số tạm thời; với EMS tốt hơn (giảm thời gian ga bị nguồn cắt), vai trò của tốc độ ga ở các cơ động tăng lực đẩy đột ngột có thể rõ hơn — cần kiểm lại sau khi chốt EMS.
- Không kiểm được nhiệt độ cuộn dây động cơ, nhiệt độ MOSFET ESC, nhiệt độ stack FC và cell ắc quy (chưa mô hình hóa).

![Phân tích vật lý và độ nhạy tốc độ ga](toc_do_ga.png)

## Tái lập

- Code: commit [`9cbfe22`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/9cbfe229bff8493a44e05c10426398882c0c356e) **có sửa chưa commit** <!-- tl -->
- Chạy lúc 2026-12-21 11:26 UTC <!-- tl -->
- Seed chuỗi gió: 1, 2, 3, 4, 5
- Nhiệm vụ: sim/kich_ban.lenh_doc (tốc độ leo 1.5 m/s); Tend = 200 s; dt = 0.01 s; bộ mốc BM ω_n = 9 rad/s
- Mức gió: không gió và mil_vua (sim/gio.py, V = 25 m/s, h_ref = 100 m)
- Tốc độ ga quét (actuators.throttle_slew): 0.3, 0.35, 0.4, 0.45, 0.5, 1 /s
- J_rot SIÊU THAM SỐ khảo sát: 1.0e-04, 5.0e-04, 1.0e-03, 2.6e-03, 3.5e-03 kg·m²
- Python 3.14.3; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2 (ghim ở requirements.txt)
