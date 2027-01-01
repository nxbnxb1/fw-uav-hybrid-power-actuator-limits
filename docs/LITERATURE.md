# Tài liệu đã đọc để chọn mô hình

Quy tắc của repo: tài liệu chỉ được trích dẫn sau khi đã đọc toàn văn, và chỉ cho đúng nội dung có trong đó.
Bài đọc xong thấy không liên quan được liệt kê ở đây kèm lý do và **không** được trích dẫn ở chỗ khác.

Số ở cột đầu là số thứ tự tài liệu của nhóm (file `bản gốc/<N>.pdf` trong thư mục tài liệu chung); bài mới được đánh số tiếp theo. Repo không kèm PDF (bản quyền): thành viên cần bài nào thì tải theo DOI ghi trong bảng. Tóm tắt chi tiết từng bài (mô hình, thông số, kết quả, lỗi phát hiện): [tom_tat/](tom_tat/README.md).
Đọc ngày 12/12/2026 (mọi trang; phương trình được đối chiếu với ảnh trang).

## 1. Các bài trong thư mục ban đầu

### Được dùng

| # | Tài liệu | Truy cập mở | Phần được dùng |
|---|---|---|---|
| 1 | A. Gong, J. L. Palmer, D. Verstraete, "Flight test of a fuel-cell/battery/supercapacitor triple hybrid UAV propulsion system", ICAS 2018 | miễn phí (icas.org) | Hành vi đo được của UAV cánh bằng FC/ắc quy/SC thật (mô hình Grob G109 6,5 kg): bus thụ động; FC Spectronik FLY-150 (25 cell, 15–23 V, 150 W); SC Yunasko 7 F / 25 V (10 A liên tục, 50 A xung); SC cấp tới 310 W và hấp thụ 100 W; dòng FC tăng chậm (≈1→10 A trong ≈15–20 s, đọc từ Fig. 12, văn bản không nêu). Không có phương trình. |
| 2 | D. Verstraete, J. R. Harvey, J. L. Palmer, "Hardware-in-the-loop simulation of fuel-cell-based hybrid-electrical UAV propulsion", ICAS 2012 | miễn phí (icas.org) | Quá độ FC đo được (Aeropak 200 W, 35 cell, 32→21 V): FC trễ theo bước công suất, ắc quy bù phần thiếu; ngắn mạch stack mỗi 10 s (cắt tải ≈50 ms; có xả khí định kỳ nhưng bài không cho chu kỳ); ổn định nhiệt/độ ẩm 14–20 phút; trễ từ V–I. |
| 11 | J. Mus et al., "A review of the impact of ambient conditions and degradation in hybrid fuel cell powered UAVs", J. Power Sources 624 (2024) 235571, doi:10.1016/j.jpowsour.2024.235571 | không | Hằng số thời gian FC ≈ 2 s trong hệ lai trực tiếp (trích Nishizawa 2013); suy giảm tăng theo số lần và tốc độ thay đổi tải, khởi động – dừng, công suất rất cao/thấp; các cấu hình thụ động / chủ động hoàn toàn / bán chủ động; hỏng DC/DC là một trong những nguyên nhân hỏng quan trọng của hệ FC (trích Vichard et al.). |
| 12 | A. Gong, D. Verstraete, "Fuel cell propulsion in small fixed-wing UAVs: current status and research needs", Int. J. Hydrogen Energy 42 (2017) 21311–21333, doi:10.1016/j.ijhydene.2017.06.148 | không | Thang thời gian quá độ PEMFC: lớp kép µs–ms, vận chuyển khí 0,1–1 s, độ ẩm màng ≈10–25 s; phải ràng buộc động học thay đổi tải hoặc thêm nguồn phụ đáp ứng nhanh; chạy gần công suất cực đại thường kéo điện áp cell xuống dưới ≈0,45 V, kèm nguy cơ khô màng, ngập nước, thiếu khí (bài không đặt thành ngưỡng); khuyên dùng siêu tụ để san phẳng tải. |
| 13 | B. Lee, S. Kwon, P. Park, K. Kim, "Active power management system for an UAV powered by solar cells, a fuel cell, and batteries", IEEE TAES 50 (2014) 3167–3177, doi:10.1109/TAES.2014.130468 | không | PV và FC qua buck-boost (> 95 %), ắc quy nối thẳng bus (gần bán chủ động theo phân loại của bài 11); cửa sổ công suất FC 50–180 W; cửa sổ SOC; mô hình FC = phân cực + RC lớp kép (Eq. 8 sai dấu: phải là dv_d/dt = I/C − v_d/τ); ắc quy = khối Battery của Simulink (dạng Tremblay–Dessaint, tham số Bảng III; bài gọi là "kinetic battery model"). |
| 19 | W. Tian, L. Liu, X. Zhang, D. Yang, "Double-layer fuzzy adaptive NMPC coordinated control of energy management and trajectory tracking for hybrid electric fixed wing UAVs", Int. J. Hydrogen Energy 47 (2022) 39239–39254, doi:10.1016/j.ijhydene.2022.09.083 | không | Công trình gần nhất với nghiên cứu này: NMPC có phạt Δu, ghép mô hình cánh bằng chất điểm với hệ PV/FC/ắc quy; khung Aerosonde; giới hạn công suất ắc quy theo C-rate. Không có giới hạn cánh lái, không SC, không động học FC. |
| 21 | W. Tian, L. Liu, X. Zhang, J. Shao, "Flight trajectory and energy management coupled optimization for hybrid electric UAVs with adaptive SCP", Applied Energy 364 (2024) 123166, doi:10.1016/j.apenergy.2024.123166 | không | Công trình trước; các cận số (T 0–32 N, P_fc 0–600 W, P_b −500…1000 W, SOC 60–95 %). Tác giả nói rõ bỏ qua tốc độ đáp ứng FC. Eq. 12/14 (đạo hàm SOC) in sai (thiếu số hạng "U_oc −"). |
| 22 | W. Tian, L. Liu, X. Zhang, J. Shao, J. Ge, "Adaptive hierarchical energy management strategy for fuel cell/battery hybrid electric UAVs", Aerosp. Sci. Technol. 146 (2024) 108938, doi:10.1016/j.ast.2024.108938 | không | Công trình trước (mô hình chất điểm + ắc quy Rint + DC/DC hiệu suất hằng, chỉ có cận hộp). |
| 28 | E. Özbek et al., "Architecture design and performance analysis of a hybrid hydrogen fuel cell system for UAV", Int. J. Hydrogen Energy 46 (2021) 16453–16464, doi:10.1016/j.ijhydene.2020.12.216 | không | Bằng chứng đo được rằng giới hạn nguồn có xảy ra: stack 250 W chỉ cấp được 160–170 W và dòng bão hòa ở 7,8 A; ngưỡng cắt ắc quy 3,4 V/cell. |
| 37 | Q. Gao, T. Lei, W. Yao, X. Zhang, X. Zhang, "A health-aware energy management strategy for fuel cell hybrid electric UAVs based on safe reinforcement learning", Energy 283 (2023) 129092, doi:10.1016/j.energy.2023.129092 | không | Bài cánh bằng duy nhất có giới hạn tốc độ dòng FC bằng số (±40 A/s cho hệ 8 kW, 0–200 A) và giới hạn bao bay (α −5…16°, góc nghiêng ±45°, góc chúc ±20°); mô hình tốc độ suy giảm FC (thay đổi tải, khởi động – dừng, không tải, công suất cao; hệ số từ Chen, Pei & Song 2015). |
| 38 | X. Guo et al., "Noise-adaptive multimode online energy management for PEMFC/battery hybrid UAVs", IEEE Trans. Transp. Electrif. 11 (2025) 2609–2618, doi:10.1109/TTE.2024.3422108 | không | Mô hình phân cực tĩnh kiểu Amphlett viết đầy đủ (trích Amphlett et al. 1994); cân bằng bộ biến đổi; ECMS có giới hạn ΔP_fc. Là UAV nhiều cánh quạt nên không lấy mô hình bay. |

### Đã đọc, không dùng cho mô hình

| # | Tài liệu | Lý do |
|---|---|---|
| 5 | Y. Achour et al., Aerospace Systems 8 (2025) 483–490, doi:10.1007/s42401-024-00285-2 | Chỉ tính chọn cỡ tĩnh; sai đơn vị (hệ số khối lượng H2, Ah ắc quy). |
| 20 | W. Tian et al., Int. J. Hydrogen Energy 50 (2024) 1110–1121, doi:10.1016/j.ijhydene.2023.11.030 | Có PV + FC + ắc quy; cùng mô hình bay với 21/22 (cùng nhóm); số hạng cản trong V̇ thiếu thừa số m·g (cùng lỗi ở bài 21 Eq. 2, 14 và bài 22 Eq. 1). Không có gì mới cho mô hình. |
| 24 | M. Rostami, A. Farajollahi, P. Habibi, Sci. Rep. 16 (2026) 2534, doi:10.1038/s41598-025-32313-2 | Phương trình chung chung lấy lại từ nguồn khác, nhiều chỗ mâu thuẫn (đơn vị, khối lượng H2, tên bộ tối ưu); không có động học FC, không có mô hình SC. |
| 25 | M. Rostami, P. Habibi, A. Farajollahi, Sci. Rep. 16 (2026) 4196, doi:10.1038/s41598-025-34306-7 | Gần như chép lại bài 24, thêm mô hình "bất định" Lorenz không có cơ sở vật lý. |
| 27 | B. G. Gang, S. Kwon, Int. J. Hydrogen Energy 43 (2018) 9787–9796, doi:10.1016/j.ijhydene.2018.04.049 | Bài phần cứng, chuyển mạch relay, không có mô hình. |
| 29 | Priyanshu et al., Int. J. Hydrogen Energy 240 (2026) 155341, doi:10.1016/j.ijhydene.2026.155341 | Mô hình tĩnh theo từng đoạn, có lỗi in; bỏ qua C-rate ắc quy (công suất cất cánh không khả thi). |
| 31 | E. Özbek et al., Energy 213 (2020) 118757 | Kinh nghiệm thiết kế, không có mô hình. |
| 32 | W. Tian et al., Energy 323 (2025) 135751 | Tổng quan dạng tường thuật, không có phương trình. |
| 34 | H. Liu et al., Int. J. Hydrogen Energy 47 (2022) 15236–15253 | UAV bốn cánh quạt. |
| 35 | Y. Yao et al., Energy 262 (2023) 125405 | UAV bốn cánh quạt. |
| 36 | H. Liu et al., Energy Sci. Eng. 10 (2022) 3987–4006 | UAV nhiều cánh quạt. |

### Điều mà cả 22 bài đều không có

- mô hình cánh bằng 6 bậc tự do có giới hạn góc lệch và tốc độ lệch cánh lái;
- mô hình siêu tụ;
- nguồn gốc (bản gốc) của mô hình FC hay ắc quy — các bài trích dẫn lẫn nhau hoặc trích nguồn thứ cấp.

Vì vậy cần các nguồn gốc ở mục 2 và 3.

## 2. Nguồn gốc do nhóm tải về (file 39–46)

| # | Tài liệu | Dùng cho | Ghi chú khi đọc toàn văn |
|---|---|---|---|
| 39 | J. C. Amphlett, R. M. Baumert, R. F. Mann, B. A. Peppley, P. R. Roberge, T. J. Harris, "Performance modeling of the Ballard Mark IV solid polymer electrolyte fuel cell: I. Mechanistic model development", J. Electrochem. Soc. 142 (1995) 1–8, doi:10.1149/1.2043866 | lý do **không** dùng mô hình Amphlett | Nernst + kích hoạt (ξ1–ξ4) + ohm; cell 50,56 cm², p_O2 0,6–3,1 atm, 328–358 K; không có số hạng nồng độ. Dấu ở Eq. 32 không khớp với Eq. 36–37. |
| 40 | cùng tác giả, "… II. Empirical model development", J. Electrochem. Soc. 142 (1995) 9–15, doi:10.1149/1.2043959 | như bài 39 | ξ1 −0,9514, ξ2 0,00312, ξ3 7,4e-5, ξ4 −1,87e-4; R_int = 0,01605 − 3,5e-5 T + 8e-5 i; khớp trong 50–300 ASF (tự kiểm chứng tới 470 ASF); thử ở 3,06 atm; điện áp hở mạch mô hình 1,18–1,21 V cao hơn đo 1,02–1,08 V (lệch 0,10–0,19 V). Bảng VI đảo hàng ξ3/ξ4. |
| 41 | J. C. Amphlett, R. F. Mann, B. A. Peppley, P. R. Roberge, A. Rodrigues, "A model predicting transient responses of proton exchange membrane fuel cells", J. Power Sources 61 (1996) 183–188, doi:10.1016/S0378-7753(96)02360-9 | lý do bỏ quá độ nhiệt của FC | Ballard Mark V, 35 cell; trạng thái động duy nhất là nhiệt độ stack (MC ≈ 35 kJ/K, hA ≈ 17 W/K, vài chục phút); điện áp là quan hệ đại số; Bảng 1 ghi ξ3 = 7,80e-3 là lỗi in của 7,80e-5. |
| 42 | L. Zubieta, R. Bonert, "Characterization of double-layer capacitors for power electronics applications", IEEE Trans. Ind. Appl. 36 (2000) 199–205, doi:10.1109/28.821816 | cấu trúc mô hình SC (nhánh tức thời); vùng hợp lệ trên 40–45 % điện áp định mức | ba nhánh RC + rò; τ_d ≈ 80–100 s, τ_l ≈ 18 phút; không dùng tham số cell ở Bảng I (cell 2,3 V); Eq. 14 in sai ("= C_d" thay vì "− C_d"). |
| 43 | A. T. Y. Gong, "Impact of supercapacitors on a fuel-cell-based triple hybrid for small unmanned aircraft", luận án tiến sĩ, University of Sydney, 2018, hdl:2123/18912 | đường tĩnh FC (FLY-150, Eq. 4.1, Bảng 4.2); tham số module SC (8,71 F, 0,071 Ω); bao số liệu đo để đối chiếu | hệ lai thụ động 14–23 V trên Grob G109 6,5 kg; không có mô hình động FC, không có giới hạn tốc độ A/s; trường hợp gió giật đẩy ga lên 100 % (600 W), và ở 19 m/s FC chạy ở công suất tối đa: bão hòa có trong số liệu đo. Nhiều chỗ mâu thuẫn nội bộ (hằng số thời gian 2,5 hay 5 s, khối lượng ắc quy, diện tích đuôi). |
| 44 | P. Thounthong, S. Raël, B. Davat, "Energy management of fuel cell/battery/supercapacitor hybrid power source for vehicle applications", J. Power Sources 193 (2009) 376–385, doi:10.1016/j.jpowsour.2008.12.120 | cửa sổ điện áp và giảm dòng SC (Eq. 4); sự cần thiết của giới hạn tốc độ tăng dòng FC và giá trị 4 A/s mà bài trích dẫn; cấu hình chủ động | bus 42 V; SC giữ bus, ắc quy giữ điện áp SC, FC giữ ắc quy; không công bố hệ số điều khiển hay tham số bộ lọc; "giới hạn tốc độ" FC thực chất là bộ lọc bậc hai. |
| 45 | A. Gong, R. MacNeill, D. Verstraete, J. L. Palmer, "Analysis of a fuel-cell/battery/supercapacitor hybrid propulsion system for a UAV using a hardware-in-the-loop flight simulator", 2018 AIAA/IEEE EATS, doi:10.2514/6.2018-5017 | chỉ làm số liệu đối chiếu | cùng phần cứng với bài 43; không có phương trình nguồn; số liệu trùng Ch. 6 của luận án. |
| 46 | H. Chen, P. Pei, M. Song, "Lifetime prediction and the economic lifetime of proton exchange membrane fuel cells", Applied Energy 142 (2015) 154–163, doi:10.1016/j.apenergy.2014.12.062 | hệ số suy giảm FC (có trong config, chưa dùng) | hệ số theo cell cho stack xe buýt 10 kW; Eq. 3 kiểm tra đúng; Bảng 2 không suy lại được từ Bảng 1; "thay đổi tải" không được định nghĩa theo biên độ hay tốc độ. |

## 3. Nguồn gốc truy cập mở

| Mã | Tài liệu | Truy cập mở | Trạng thái |
|---|---|---|---|
| BM | R. W. Beard, T. W. McLain, *Small Unmanned Aircraft: Theory and Practice*, Princeton University Press 2012; bản thảo cập nhật của tác giả `uavbook.pdf` (link từ github.com/byu-magicc/mavsim_public) | bản thảo miễn phí từ tác giả | Đã đọc toàn văn Ch. 1–6, 9, Phụ lục A, C, E, F, I |
| TD | O. Tremblay, L.-A. Dessaint, "Experimental validation of a battery dynamic model for EV applications", World Electric Vehicle Journal 3 (2009) 289–298, doi:10.3390/wevj3020289 | có (MDPI) | Đã đọc toàn văn. Eq. 4 in sai dấu của 0,1Q; xem [MODEL.md](MODEL.md) mục 3.3 |

## 4. Nguồn về mô hình servo cánh lái (truy cập mở, đã đọc toàn văn)

| Mã | Tài liệu | Phần dùng được | Ghi chú khi đọc |
|---|---|---|---|
| Simmons 2023 | B. M. Simmons, J. L. Gresham, C. A. Woolsey, "Flight-test system identification techniques and applications for small, low-cost, fixed-wing aircraft", J. Aircraft 60(5) (2023) 1503–1521, doi:10.2514/1.C037260 (bản post-print) | mô hình giới hạn tốc độ + trễ; cánh liệng eSPAARO (≈20 kg): 178 độ/s, 0,046 s khi bay; 235 độ/s, 0,068 s trên mặt đất | chỉ đo một mặt cánh; không nêu loại servo; độ trễ gồm cả trễ ghi dữ liệu |
| Dorobantu 2013 | A. Dorobantu, A. Murch, B. Mettler, G. Balas, "System identification for small, low-cost, fixed-wing unmanned aircraft", J. Aircraft 50(4) (2013) 1117–1130, doi:10.2514/1.C032065 (bản thảo tác giả) | ±25° mọi cánh lái; bậc hai ω 50,27 rad/s, ζ 0,80, trễ 0,05 s | Ultra Stick 25e 2 kg; cột "time constant" Bảng 4 thực ra là 2π/ω |
| Steffensen 2024 | R. Steffensen, K. Ginnell, F. Holzapfel, "Practical system identification and incremental control design for a subscale fixed-wing aircraft", Actuators 13(4) (2024) 130, doi:10.3390/act13040130 | bậc hai + trễ theo từng servo (Bảng 3); giới hạn cánh liệng ≈25°, cánh lái hướng ≈30° (đồ thị) | Mini Talon 1–2 kg; không đo giới hạn tốc độ; hai hàng ζ = 1,00 không tính lại được băng thông |
| Tang 2021 | Tang et al., "Identification and assessment of a nonlinear dynamic actuator model for controlling an experimental flexible wing", CEAS Aeronaut. J. (2021), doi:10.1007/s13272-021-00504-y | cấu trúc phi tuyến đầy đủ và giá trị Bảng 1 | cánh thử ống khí động, tải không đáng kể; Eq. 7 đảo dấu (u0 = −b/a) |
| Carlson 2013 | R. Carlson, A. Dorobantu, B. Taylor, P. Seiler, "Analysis of modeling techniques for low-cost actuators", Univ. of Minnesota (bản tác giả, không ghi hội nghị) | chỉ để tham khảo: servo không tải trên bàn thử, +240/−350 độ/s | servo thử khác servo lắp trên máy bay |
| Murch 2011 | A. Murch, "UMN UAV Simulation: Trim Tutorial", Univ. of Minnesota | ±0,436 rad cho cánh lái Ultra Stick | chỉ có giới hạn góc |
| Widodo 2024 | Widodo et al., "Enhancing UAV elevator actuator model using multibody dynamics simulation", INCAS Bulletin 16(1) (2024) 117–124, doi:10.13111/2066-8201.2024.16.1.12 | không dùng số; chỉ định tính: mô men bản lề làm servo chậm hơn | mô phỏng cho UAV 1300 kg; mô men bản lề vẽ ra không khớp công thức (2) |

Các lựa chọn rút ra từ những nguồn này: [LUA_CHON.md](LUA_CHON.md).

## 5. Nguồn về pin nhiên liệu cỡ 500 W và UAV bay lâu (truy cập mở, đã đọc toàn văn)

| Mã | Tài liệu | Phần dùng | Ghi chú khi đọc |
|---|---|---|---|
| H-500 | Horizon Fuel Cell Technologies, *H-500 Fuel Cell Stack User Manual*, FCS-C500 V1.1 (14/8/2013), fuelcellstore.com | thông số (tr.15), đường U-I và P-I (tr.29, nhóm số hóa) | trang xử lý sự cố ghi "rated power at 21.6 V", không khớp 14,4 V của bảng thông số; giới hạn quá dòng 42 A ở tr.15 nhưng 30 A ở trang khác |
| Donateo 2026a | T. Donateo, F. Bonatesta, A. Ficarella, *Sustainability* 18(1) (2026) 163, doi:10.3390/su18010163 | hằng số thời gian nhiệt, luật xả khí và SCU (tham khảo) | stack hút khí trời 1 kW, 50 cell; không công bố tham số điện hóa |
| Donateo 2026b | T. Donateo et al., *Appl. Sci.* 16(12) (2026) 5949, doi:10.3390/app16125949 | khoảng công suất quạt 2–6 % (siêu tham số phụ trợ); quá độ nhiệt 91–191 s | cùng stack 1 kW; không có giá trị A/s |
| Processes 2021 | Al-Shamma'a et al., *Processes* 9(8) (2021) 1416, doi:10.3390/pr9081416 | không dùng | stack 36 cell khác sổ tay H-500; Eq. 9 thiếu T ở số hạng ξ4 (kiểm tra lại số mới khớp SSE) |
| Saleh 2016 | Saleh, Ali, Zhang, *J. Mod. Power Syst. Clean Energy* 4 (2016) 668, doi:10.1007/s40565-016-0196-5 | không dùng | H-1000; tham số Mann chung, dữ liệu chỉ trên đồ thị |
| H-500XP | Horizon, *H-500XP User Manual* (2013) | không dùng | đồ thị phân cực không khớp số cell của chính sổ tay |
| NRL 2018 | R. Stroman, B. Edwards, *The Hybrid Tiger*, DOE AMR 2018 (slide) | bối cảnh: Ion Tiger 16 kg, 26 h (H2 nén), 48 h (H2 lỏng) | chỉ là slide |
| NRL 2019 | K. Swider-Lyons, R. Stroman, B. Gould, HTAC 13/3/2019 (slide) | cỡ stack ~550 W; chuyến bay 23 h: hành trình 200–450 W, chạy hết công suất > 20 % thời gian, ắc quy không bù đủ | chỉ là slide; 550 W và 580 W ghi ở hai trang khác nhau |

Chưa đọc được (trả phí): Stroman et al., Int. J. Hydrogen Energy 39(21) (2014) 11279, doi:10.1016/j.ijhydene.2014.05.065; Swider-Lyons et al., AIAA 2011-6975, doi:10.2514/6.2011-6975.

## 6. Nguồn về khối lượng linh kiện (đã đọc toàn văn)

| Mã | Tài liệu | Phần dùng |
|---|---|---|
| A123 2009 | A123 Systems, *High Power Lithium Ion ANR26650M1A*, datasheet MD100001-02 (4/2009) | 70 g mỗi cell; 70 A liên tục, 120 A xung 10 s; 3,3 V, 2,3 Ah, 10 mΩ (khớp tham số Tremblay–Dessaint) |
| bài 13 | (đã có trong danh mục) | bộ quản lý công suất gồm các DC/DC nặng 620 g, UAV lai chủ động EAV-2 18,5 kg |
| bài 1 | (đã có trong danh mục) | module siêu tụ 279 g (Hình 5) |

## 7. Định vị đề tài: các nghiên cứu gần nhất

Đối chiếu ngày 12/12/2026 trên các bài đã đọc toàn văn. Chưa thấy công trình nào gộp đủ: mô hình bay 6 bậc tự do + giới hạn cánh lái (góc, tốc độ, trễ) + ba nguồn FC/ắc quy/SC + điều khiển tối ưu chung cho bay và chia công suất.

| Bài | Máy bay | Mô hình bay | Nguồn | Động học FC | Giới hạn cơ cấu chấp hành | Điều khiển |
|---|---|---|---|---|---|---|
| 19 Tian 2022 | cánh bằng (khung Aerosonde) | chất điểm | PV + FC + ắc quy | không | C-rate ắc quy, cận hộp; không có cánh lái | NMPC hai tầng ghép quỹ đạo + năng lượng |
| 21 Tian 2024 | cánh bằng | chất điểm | PV + FC + ắc quy | bỏ qua | cận hộp | SCP ghép quỹ đạo + năng lượng |
| 20, 22 Tian 2024 | cánh bằng | chất điểm | 20: PV + FC + ắc quy; 22: FC + ắc quy; ắc quy Rint | không | cận hộp | quản lý năng lượng phân tầng |
| 37 Gao 2023 | cánh bằng | chất điểm | FC + ắc quy | ±40 A/s (chỉ trong Bảng 3), suy giảm | bao bay; không có cánh lái | học tăng cường an toàn (năng lượng) |
| 24, 25 Rostami 2026 | cánh bằng | chất điểm | FC + ắc quy | không | không | fuzzy + học tăng cường |
| 13 Lee 2014 | EAV-2 18,5 kg, bay thật | không | PV + FC + ắc quy, chủ động | phân cực + RC | cửa sổ công suất FC, SOC | luật quản lý công suất |
| 1, 43, 45 Gong 2018 | Grob G109 6,2–6,5 kg (các bài ghi khác nhau), bay thật + HWIL | 1: không; 43: 6 bậc tự do (JSBSim/FlightGear); 45: 6 bậc tự do (FlightGear) | FC + ắc quy + SC, thụ động | đường tĩnh | không có mô hình servo | bộ lái PIXHAWK (43: PX4), không tối ưu |
| 34 Liu 2022 | bốn cánh quạt | có | FC + ắc quy | — | — | ghép điều khiển bám quỹ đạo với quản lý năng lượng (không tối ưu quỹ đạo) |
| 35 Yao 2023 | bốn cánh quạt | đường bay cố định, chỉ để tính công suất | FC + ắc quy | \|ΔP_FC\| ≤ P_FCrate (Eq. 21, không cho số) | — | MPC phân tầng bám quỹ đạo SOC tham chiếu (không ghép bay) |
| 38 Guo 2025 | nhiều cánh quạt | — | FC + ắc quy | Amphlett tĩnh | giới hạn ΔP_fc | ECMS |
| **Nhóm** | Aerosonde 20,7 kg | 6 bậc tự do (BM) | H-500 + ắc quy + SC, chủ động | giới hạn dòng, tốc độ tăng dòng, trễ | góc, tốc độ, trễ servo; tốc độ ga; bao bay | tối ưu chung bay + năng lượng |

Tổng quan mới nhất đã đọc: S. Wu, M. Lv, Z. Ning, S. Guo, Y. Chen, "Advancements in energy management strategies for hydrogen fuel cell hybrid UAVs", *Aerospace* 12(12) (2025) 1097, doi:10.3390/aerospace12121097 (truy cập mở; đọc toàn văn trừ phần cuối danh mục tài liệu 110–123). Bài không nêu công trình nào có giới hạn cánh lái hay mô hình 6 bậc tự do với hệ lai pin nhiên liệu, và nói cấu hình ba nguồn FC/ắc quy/SC "hiếm khi dùng trong thực tế" vì khối lượng. Khoảng trống bài tự nêu: quản lý năng lượng coi công suất do bộ lái bay yêu cầu là đầu vào cố định, không thương lượng được; mô hình quá đơn giản; đề xuất lập kế hoạch nhiệm vụ và năng lượng chung (mới ở mức đường bay, độ cao, tốc độ). Công trình gần nhất bài này nêu cũng là bài 19.

Chưa đọc được (trang chặn truy cập tự động): bài "Physics-guided adaptive frequency-decoupling EMS for multi-source UAVs" (ScienceDirect, pii S2773153726000770, UAV nhiều cánh quạt); bản thảo SSRN 7361993 (MPC + học tăng cường, chỉ quản lý năng lượng). Bài PMC12859147 có cùng tiêu đề với bài 25 (doi:10.1038/s41598-025-34306-7) nên đã được đọc.

## 8. Nguồn cho luận điểm "chạm giới hạn cơ cấu chấp hành gây hại" (47–83, truy cập công khai, đã đọc toàn văn)

Đọc ngày 12/12/2026 để chứng minh luận điểm chính của đề tài. Các câu luận điểm có trích dẫn: [LUAN_DIEM.md](LUAN_DIEM.md); các vụ thực tế: [SU_CO.md](SU_CO.md); tóm tắt từng bài: [tom_tat/](tom_tat/README.md). Bài 64 có hai lần đọc độc lập (chủ đề C và D) gộp thành một trang.

| Số | Tài liệu | DOI / toàn văn | Loại | Chủ đề |
|---|---|---|---|---|
| 47 | D. T. McRuer, *Pilot-Induced Oscillations and Human Dynamic Behavior*, NASA CR-4683, 1995 | NTRS 19960020960, https://ntrs.nasa.gov/citations/19960020960 | báo cáo kỹ thuật NASA, tổng quan | sự cố, PIO |
| 48 | J. W. Smith, *Analysis of a Longitudinal Pilot-Induced Oscillation Experienced on the Approach and Landing Test of the Space Shuttle*, NASA TM-81366, 1981 | NTRS 19820005276 | báo cáo phân tích sự cố | sự cố, PIO |
| 49 | J. W. Smith, J. W. Edwards, *Design of a Nonlinear Adaptive Filter for Suppression of Shuttle Pilot-Induced Oscillation Tendencies*, NASA TM-81349, 1980 | NTRS 19800012870 | báo cáo kỹ thuật | sự cố, PIO |
| 50 | Statens haverikommission, *Rapport ML 1993:3, JAS 39.102, Långholmen, 8 augusti 1993*, 6/12/1993 | https://shk.se/download/18.2d6f089b18faca29dc815cfb/1698927104735/RM-1993_3-JAS-39-F-7.pdf | báo cáo điều tra tai nạn chính thức (tiếng Thụy Điển) | sự cố, PIO |
| 51 | J. C. Gibson, "Designing to prevent safety-related PIO", trong NASA/CP-2001-210389 Vol. 3, tr. 455–464, 2001 | NTRS 20010037948 | bài hội thảo | sự cố, PIO |
| 52 | H. Duda, G. Duus, "Recent results of APC testing with ATTAS", trong NASA/CP-2001-210389 Vol. 3, tr. 413–438, 2001 | NTRS 20010037948 | slide hội thảo (DLR) | sự cố, PIO |
| 53 | D. H. Klyde, D. G. Mitchell, "Extraction of pilot-vehicle characteristics from flight data in the presence of rate limiting", trong NASA/CP-2001-210389 Vol. 3, tr. 329–342, 2001 | NTRS 20010037948 | slide hội thảo | sự cố, PIO |
| 54 | R. A. Hess, S. A. Snell, "Flight control system design with rate saturating actuators", J. Guid. Control Dyn. 20(1) (1997) 90–96 | doi:10.2514/2.3999; bản NTRS 19980017538 | bình duyệt | sự cố, PIO |
| 55 | B. R. Andrievsky, E. V. Kudryashova, N. V. Kuznetsov, O. A. Kuznetsova, G. A. Leonov, "Hidden attractors in aircraft control systems with saturated inputs", arXiv:1711.10302 (2017) | 10.48550/arXiv.1711.10302 ; https://arxiv.org/pdf/1711.10302 | bản thảo (chưa thấy bản bình duyệt) | lý thuyết bão hòa |
| 56 | S. Galeani, S. Onori, A. R. Teel, L. Zaccarian, "A magnitude and rate saturation model and its use in the solution of a static anti-windup problem", Systems & Control Letters 57(1) (2008) 1–9 | 10.1016/j.sysconle.2007.06.011 ; bản đặt trên trang đồng tác giả: https://pangea.stanford.edu/ERE/pdf/OnoriPDF/Journals/1.pdf | bình duyệt | lý thuyết bão hòa |
| 57 | R. Katayanagi, "Pilot-induced oscillation analysis with actuator rate limiting and feedback control loop", Trans. Japan Soc. Aero. Space Sci. 44(143) (2001) 48–53 | 10.2322/tjsass.44.48 ; J-STAGE miễn phí | bình duyệt | lý thuyết bão hòa |
| 58 | H. J. Sussmann, E. D. Sontag, Y. Yang, "A general result on the stabilization of linear systems using bounded controls", IEEE Trans. Automat. Contr. 39(12) (1994) 2411–2425 | 10.1109/9.362853 ; bản đặt trên trang tác giả: http://www.sontaglab.org/FTPDIR/saturated-stab.pdf | bình duyệt | lý thuyết bão hòa |
| 59 | O. Brieger, M. Kerr, D. Leißling, I. Postlethwaite, J. Sofrony, M. Turner, "Flight testing of a rate saturation compensation scheme on the ATTAS aircraft", Deutscher Luft- und Raumfahrtkongress 2006, DGLR-2006-111 | https://www.fzt.haw-hamburg.de/pers/Scholz/dglr/dlrk2006/pdf/jt2006-111.pdf | hội nghị, bay thử | lý thuyết bão hòa |
| 60 | D. Wahby, L. Schenk, J. Vu, G. Ducard, "SOS-based stability verification for saturated INDI control of hybrid-VTOL aircraft pitch rate dynamics", arXiv:2606.14198v2 (2026), đã nộp ECC | 10.48550/arXiv.2606.14198 | bản thảo | lý thuyết bão hòa |
| 61 | P. Sarhadi, "Simple yet effective anti-windup techniques for amplitude and rate saturation: an autonomous underwater vehicle case study", arXiv:2601.01302v3 (2026) | 10.48550/arXiv.2601.01302 ; CC BY 4.0 | bản thảo | lý thuyết bão hòa |
| 62 | P. M. Freeman, *Reliability Assessment for Low-cost Unmanned Aerial Vehicles*, luận án TS, University of Minnesota, 11/2014 | hdl:11299/170136; https://dept.aem.umn.edu/~SeilerControl/Thesis/2014/Freeman_14PhD_ReliabilityAssessmentForLowCostUAVs.pdf | luận án (bản nháp có lỗi trình bày) | bão hòa ở UAV |
| 63 | J. Smith, J. Su, C. Liu, W.-H. Chen, "Disturbance observer based control with anti-windup applied to a small fixed wing UAV for disturbance rejection", J. Intell. Robot. Syst. 88 (2017) 329–346 | doi:10.1007/s10846-017-0534-5 (CC BY 4.0) | bình duyệt, mô phỏng | bão hòa ở UAV |
| 64 | D. Reinhardt, T. A. Johansen, "Nonlinear model predictive attitude control for fixed-wing unmanned aerial vehicle based on a wind frame formulation", ICUAS 2019, tr. 503–512 | doi:10.1109/ICUAS.2019.8798229; bản tác giả https://folk.ntnu.no/torarnj/ICUAS_NMPC.pdf | hội nghị bình duyệt, mô phỏng | bão hòa ở UAV |
| 65 | D. Reinhardt, T. A. Johansen, "Control of fixed-wing UAV attitude and speed based on embedded nonlinear model predictive control", IFAC-PapersOnLine 54(6) (2021) 91–98 | doi:10.1016/j.ifacol.2021.08.529; bản tác giả https://folk.ntnu.no/torarnj/main_ifac_nmpc2021.pdf | hội nghị bình duyệt, mô phỏng + đo thời gian giải nhúng | bão hòa ở UAV |
| 66 | E. Bøhn, E. M. Coates, D. Reinhardt, T. A. Johansen, "Data-efficient deep reinforcement learning for attitude control of fixed-wing UAVs: field experiments", IEEE TNNLS 35(3) (2024) 3168–3180 | doi:10.1109/TNNLS.2023.3263430; bản tác giả https://folk.ntnu.no/torarnj/DRL_UAV.pdf, arXiv:2111.04153 | bình duyệt, bay thử | bão hòa ở UAV |
| 67 | J. Yang, C. Liu, M. Coombes, Y. Yan, W.-H. Chen, "Optimal path following for small fixed-wing UAVs under wind disturbances", IEEE TCST 29(3) (2021) 996–1008 | doi:10.1109/TCST.2020.2980727 (CC BY 4.0) | bình duyệt, bay thử | bão hòa ở UAV |
| 68 | UK AAIB, Bulletin 8/2025 (Tekever AR3, AAIB-30752) và "Record-only UAS investigations reviewed: June – July 2023" | gov.uk (OGL v3.0), URL trong [68].md | báo cáo cơ quan điều tra tai nạn | bão hòa ở UAV |
| 69 | A. ElSaid, D. Adjekum, J. Nordlie, F. El Jamiy, "A test-bed for measuring UAS servo reliability", arXiv:1901.11486v2 (2019); bản tạp chí Aerospace 6(9) 96 | doi:10.3390/aerospace6090096 (nhóm đọc bản arXiv) | tiền in / bình duyệt; chất lượng thấp | bão hòa ở UAV |
| 70 | E. Ç. Altunkaya, A. Çatak, E. Koyuncu, İ. Özkol, "Loss-of-control prevention of an agile aircraft: dynamic command saturation approach", J. Guid. Control Dyn. 48(2) (2025) 424–436 (đọc bản arXiv:2406.01246v2) | doi:10.2514/1.G008188; https://arxiv.org/pdf/2406.01246 (CC BY 4.0) | bình duyệt (tạp chí), mô phỏng | dự đoán tránh bão hòa |
| 71 | N. Bobbili, P. Rao, L. Morando, L. Masci, G. Loianno, "Nonlinear model predictive control for trajectory tracking of differentially flat fixed-wing aerial systems", arXiv:2608.20655 (2026) | doi:10.48550/arXiv.2608.20655 (CC BY 4.0) | bản thảo, SITL + bay thử | dự đoán tránh bão hòa |
| 72 | R. J. Richards, J. A. Paredes, D. S. Bernstein, "A data-driven autopilot for fixed-wing aircraft based on model predictive control", arXiv:2402.00352 (2024) | doi:10.48550/arXiv.2402.00352 (CC BY 4.0) | bản thảo, mô phỏng | dự đoán tránh bão hòa |
| 73 | E. Garone, S. Di Cairano, I. Kolmanovsky, "Reference and command governors for systems with constraints: a survey on theory and applications", Automatica 75 (2017) 306–328 (đọc bản MERL TR2016-102) | doi:10.1016/j.automatica.2016.08.013; https://merl.com/publications/docs/TR2016-102.pdf | tổng quan bình duyệt | dự đoán tránh bão hòa |
| 74 | P. Kapasouris, M. Athans, G. Stein, "Design of feedback control systems for unstable plants with saturating actuators", MIT LIDS-P-1838 / NASA CR-183392 (1988) | NTRS 19890005006; https://ntrs.nasa.gov/api/citations/19890005006/downloads/19890005006.pdf | báo cáo kỹ thuật (NASA tài trợ) | dự đoán tránh bão hòa |
| 75 | M. Menner, E. Lavretsky, "Robust linear design for flight control systems with operational constraints", AIAA SciTech 2026 Forum (đọc bản arXiv:2511.07335) | doi:10.2514/6.2026-1742; https://arxiv.org/pdf/2511.07335 | bình duyệt (hội nghị), lý thuyết + mô phỏng | dự đoán tránh bão hòa |
| 76 | D. Udris, D. Bručas, R. Pomarnacki, "Reliability improvement of power distribution system for UAV", *Electronics* 8(6) (2019) 636 | doi:10.3390/electronics8060636; https://www.mdpi.com/2079-9292/8/6/636 (CC BY 4.0) | bình duyệt, có phân tích vụ rơi thật + đo bàn thử | giới hạn nguồn |
| 77 | J. Liller, R. Goel, A. Aziz, J. Hester, P. Nguyen, "Development of a battery free, solar powered, and energy aware fixed wing unmanned aerial vehicle", *Scientific Reports* (2025) | doi:10.1038/s41598-025-90729-2; PMC11842705 (mở) | bình duyệt, chế tạo + thử nghiệm | giới hạn nguồn |
| 78 | A. Sánchez Roncero, O. Andersson, P. Ögren, "Battery-aware reinforcement learning for aggressive quadrotor flight", arXiv 2609.37316v1 (2026) | doi:10.48550/arXiv.2609.37316 | bản thảo chưa bình duyệt (gửi ICRA 2027), có bay thử | giới hạn nguồn |
| 79 | P. M. Gupta, M. Mihulka, M. Novosad, R. Pěnička, M. Saska, "BC-NMPC: Battery-constrained NMPC with propulsion prediction and replanning for high-speed flight", arXiv 2607.23867v2 (2026) | doi:10.48550/arXiv.2607.23867 | bản thảo chưa bình duyệt, bay thật + mô phỏng | giới hạn nguồn |
| 80 | Y. Liu, J. Jia, Z. Yang, K. Guo, B. Yang, L. Xu, T. Chen, "Accurate control under voltage drop for rotor drones", arXiv 2503.09017v3 (2025) | doi:10.48550/arXiv.2503.09017 | bản thảo, bay thử trong nhà | giới hạn nguồn |
| 81 | J. T. Pukrushpan, A. G. Stefanopoulou, H. Peng, "Control of fuel cell breathing: initial results on the oxygen starvation problem", bản thảo tác giả; bản in: "Control of fuel cell breathing", *IEEE Control Systems Magazine* 24(2) (2004) 30–46 | https://public.websites.umich.edu/~annastef/FuelCellPdf/fcsjrn.pdf; DOI bản in chưa xác minh | bản thảo của bài bình duyệt (mô phỏng) | giới hạn nguồn |
| 82 | A. Vahidi, A. Stefanopoulou, H. Peng, "Current management in a hybrid fuel cell power system: a model-predictive control approach", *IEEE Trans. Control Syst. Technol.* 14(6) (2006) 1047–1057 | doi:10.1109/TCST.2006.880199; https://websites.umich.edu/~annastef/papers/IEEE_TCST_FinalSubmission.pdf | bình duyệt (đọc bản thảo sửa cuối của tác giả), mô phỏng | giới hạn nguồn |
| 83 | A. Vahidi, I. Kolmanovsky, A. Stefanopoulou, "Constraint handling in a fuel cell system: a fast reference governor approach", *IEEE Trans. Control Syst. Technol.* 15(1) (2007) 86–98 | doi:10.1109/TCST.2006.883242; https://public.websites.umich.edu/~annastef/papers/constrainthandling.pdf | bình duyệt (bản dàn trang do tác giả đăng), mô phỏng + thời gian thực | giới hạn nguồn |

## 9. Cần tải (bài trả phí hoặc trang chặn truy cập tự động)

Số đã đặt sẵn: khi tải, đặt tên file theo số này vào thư mục tài liệu chung, nhóm sẽ đọc toàn văn rồi mới trích. DOI ghi "cần kiểm" là chưa đối chiếu được trên trang nhà xuất bản.

| Số | Tài liệu | DOI | Vì sao cần |
|---|---|---|---|
| 84 | H. Duda, "Prediction of pilot-in-the-loop oscillations due to rate saturation", J. Guid. Control Dyn. 20(3) (1997) 581–587 | cần kiểm (10.2514/2.4080 hoặc 2.4081) | nguồn gốc hàm mô tả khâu giới hạn tốc độ và tiêu chí OLOP (L4) |
| 85 | D. H. Klyde, D. T. McRuer, T. T. Myers, "Pilot-induced oscillation analysis and prediction with actuator rate limiting", J. Guid. Control Dyn. 20(1) (1997) 81–89 | cần kiểm (10.2514/2.3998) | phân tích PIO loại II bằng hàm mô tả (L4) |
| 86 | National Research Council, *Aviation Safety and Pilot Control*, National Academy Press, 1997 | 10.17226/5469 (miễn phí trên nap.edu, mở bằng trình duyệt) | tổng quan chính thức nhiều vụ: YF-22, Gripen, C-17, MD-11 (L4, SU_CO) |
| 87 | S. Galeani, S. Tarbouriech, M. Turner, L. Zaccarian, "A tutorial on modern anti-windup design", Eur. J. Control 15(3–4) (2009) 418–440 | 10.3166/ejc.15.418-440 | tổng quan chống bão hòa và giới hạn của nó (L5) |
| 88 | D. Simon, O. Härkegård, J. Löfberg, "Command governor approach to maneuver limiting in fighter aircraft", J. Guid. Control Dyn. 40(6) (2017) 1514–1527 | 10.2514/1.G002272 | command governor có số liệu trên Gripen (L6) |
| 89 | D. Martino, "Flight control with amplitude and rate constraints: a command governor approach", ACC 2008, 1788–1793 | 10.1109/ACC.2008.4586751 | ràng buộc cả biên độ và tốc độ cánh lái (L6) |
| 90 | N. E. Kahveci, I. V. Kolmanovsky, "Constrained control of UAVs using adaptive anti-windup compensation and reference governors", SAE 2009-01-3097 | 10.4271/2009-01-3097 | duy nhất về UAV kết hợp governor và chống bão hòa (L6, L8) |
| 92 | J. Sun, I. Kolmanovsky, "Load governor for fuel cell oxygen starvation protection: a robust nonlinear reference governor approach", IEEE TCST 13(6) (2005) 911–920 | cần kiểm | governor chống thiếu oxy cho pin nhiên liệu (L6, L7) |
| 93 | T. Hu, Z. Lin, *Control Systems with Actuator Saturation: Analysis and Design*, Birkhäuser, 2001 | 10.1007/978-1-4612-0205-9 | vùng điều khiển được của hệ không ổn định (L3) |
| 94 | L. Rundqwist, R. Hillgren, "Phase compensation of rate limiters in JAS 39 Gripen", AIAA 1996-3368 | 10.2514/6.1996-3368 | biện pháp của Saab sau vụ 1993 (L5, L6) |
| 95 | S. Watkins, M. Thompson, B. Loxton, M. Abdulrahim, "On low altitude flight through the atmospheric boundary layer", Int. J. Micro Air Vehicles 2(2) (2010) 55–68 | 10.1260/1756-8293.2.2.55 (truy cập mở, tải bằng trình duyệt) | gió giật cùng cỡ tốc độ bay của UAV nhỏ (L8) |


Bổ sung ngày 13/12/2026 (từ đợt đọc về kiến trúc điều khiển, bộ mốc, thí nghiệm; xem [PHUONG_AN_DIEU_KHIEN.md](PHUONG_AN_DIEU_KHIEN.md)):

| Số | Tài liệu | DOI | Vì sao cần |
|---|---|---|---|
| 119 | S. Poksawat, L. Wang, A. Mohamed, "Gain scheduled attitude control of fixed-wing UAV with automatic controller tuning", IEEE TCST 26(4) (2018) 1192–1203 | 10.1109/TCST.2017.2709274 | duy nhất có trễ + lập lịch + chỉnh theo dự trữ, thử hầm gió (bộ mốc) |
| 120 | S. Poksawat, L. Wang, A. Mohamed, "Automatic tuning of attitude control system for fixed-wing unmanned aerial vehicles", IET Control Theory Appl. 10(17) (2016) 2233–2242 | 10.1049/iet-cta.2016.0236 | cách chỉnh khi có trễ (bộ mốc) |
| 121 | E. M. Coates, D. Reinhardt, K. Gryte, T. A. Johansen, "Toward nonlinear flight control for fixed-wing UAVs: system architecture, field experiments, and lessons learned", ICUAS 2022, 724–734 | cần kiểm (bản chấp nhận: NTNU Open hdl 11250/3052343, mở bằng trình duyệt) | phần cứng, độ trễ đo được, vì sao NMPC một tầng chưa bay (kiến trúc) |
| 122 | M. Mammarella, E. Capello và cộng sự, bài J. Intell. Robot. Syst. (~2020) về tube MPC vòng trong UAV cánh bằng | cần kiểm (bản tác giả iris.polito.it bị chặn tự động) | giá trị thắt ràng buộc cánh lái, gió lớn (biên lùi) |
| 124 | S. Gros, R. Quirynen, M. Diehl, "Aircraft control based on fast non-linear MPC & multiple-shooting", IEEE CDC 2012 | cần kiểm | NMPC một tầng giải nhanh cho máy bay |
| 125 | M. A. Santos, A. Ferramosca, G. V. Raffo, "Energy-aware model predictive control with obstacle avoidance", ICUAS 2021, 647–655 | cần kiểm | MPC có trạng thái năng lượng (ghép nguồn) |
| 126 | A. A. Lambregts, "Vertical flight path and speed control autopilot design using total energy principles", AIAA 83-2239 (1983) | 10.2514/6.1983-2239 | bản đầy đủ của TECS ([107] chỉ là trang chiếu) |
| 127 | M. Faleiro, A. A. Lambregts, "Analysis and tuning of a 'Total Energy Control System' control law using eigenstructure assignment", Aerosp. Sci. Technol. 3 (1999) 127–140 | 10.1016/S1270-9638(99)80037-6 | cách chỉnh TECS |
| 128 | P. Oettershagen và cộng sự, "Explicit model predictive control and L1-navigation strategies for fixed-wing UAV path tracking", MED 2014 | 10.1109/MED.2014.6961532 | MPC thay bộ mặc định PX4, có bay |
| 129 | MIL-HDBK-1797 (1997) hoặc 1797B (2012), mục nhiễu khí quyển; MIL-DTL-9490E (2008) / SAE AS94900 | không (tiêu chuẩn; có thể có trên everyspec, mở bằng trình duyệt) | bản thay thế của [113], [106] |
| 130 | F. Bonsignorio, A. P. del Pobil, "Toward replicable and measurable robotics research", IEEE Robot. Autom. Mag. 22(3) (2015) 32–35 | cần kiểm (10.1109/MRA.2015.2452073) | hướng dẫn tái lập cho robot học |


Bổ sung ngày 15/12/2026 (từ đợt đọc về gió; xem [GIO.md](GIO.md)):

| Số | Tài liệu | DOI | Vì sao cần |
|---|---|---|---|
| 143 | M. Thompson và cộng sự, "Span-wise wind fluctuations in open terrain as applicable to small flying craft", Aeronautical Journal | cần kiểm | dao động gió theo sải cánh, địa hình trống |
| 144 | S. Watkins và cộng sự, "An overview of experiments on the dynamic sensitivity of MAVs to turbulence", Aeronautical Journal (2010) | cần kiểm | tái tạo nhiễu loạn đo được trong hầm gió |
| 145 | Patel và cộng sự, đo giật bằng UAV nhỏ so với Dryden (được [135] trích) | chưa rõ | bằng chứng phổ khớp Dryden mới chỉ có qua trích lại |
| 146 | J. C. Reeves và cộng sự, NASA CR-2451 (1974) | NTRS (truy cập công khai, chưa mở được) | mô hình nhiễu loạn phi Gauss, cho phương án gió đứng phi Gauss |
| 147 | J. C. Reeves và cộng sự, NASA CR-2639 (1976) | NTRS (truy cập công khai, chưa mở được) | như trên |
| 148 | Tài liệu mô tả tháp đo NREL NWTC M5/M2 | nrel.gov (máy nhóm không phân giải được tên miền) | ứng viên bộ dữ liệu gió cao tần |
| 149 | A. T. Y. Gong, luận án ĐH Sydney 2018 (bài 43), Mục 6.2 | hdl:2123/18912 (kho trả 403 cho truy cập tự động; nhóm có bản gốc bài 43) | bộ sinh gió giật trong HWIL |
| 150 | Bài 45, AIAA 2018 | 10.2514/6.2018-5017 | mô hình gió giật trong HWIL |
| 172 | Lee, điều khiển LQG có bay thật (tên đầy đủ kiểm khi tải) | 10.1017/S0001924000005340 | bằng chứng bay thật cho LQR/LQI kênh dọc |

Truy cập mở nhưng máy chủ chặn truy cập tự động (thành viên mở bằng trình duyệt rồi đặt vào thư mục chung là được): I. Queinnec và cộng sự, "Anti-windup algorithms for pilot-induced-oscillation alleviation", Aerospace Lab 13 (2017), doi:10.12762/2017.AL13-07; D. H. Klyde, luận án TU Delft 2022 về PIO và giới hạn tốc độ mặt lái, doi:10.4233/uuid:5c7e535b-0110-488a-b9d5-073ee3c39059; E. Ljudén, luận văn KTH 2020, urn:nbn:se:kth:diva-276461; RCC 326-16 *UAV Mishap Taxonomy*, DTIC AD1002959; bài Sci. Rep. 2022 về suy giảm PEMFC theo bậc tải, doi:10.1038/s41598-022-25037-0.

## 10. Nguồn cho phương án bộ điều khiển, bộ mốc và thí nghiệm (96–118, đã đọc toàn văn)

Đọc ngày 13/12/2026 để trả lời ba quyết định còn mở: kiến trúc bộ điều khiển, bộ mốc, thiết kế thí nghiệm và ablation. Phương án rút ra: [PHUONG_AN_DIEU_KHIEN.md](PHUONG_AN_DIEU_KHIEN.md). Bài 97, 98, 111 có hai lần đọc độc lập, gộp thành một trang mỗi bài. Mã nguồn PX4 (104) và ArduPilot (105) ghim theo commit.

| Số | Tài liệu | DOI / toàn văn | Loại | Chủ đề |
|---|---|---|---|---|
| 96 | T. Stastny, R. Siegwart, "Nonlinear model predictive guidance for fixed-wing UAVs using identified control augmented dynamics", ICUAS 2018, 432–442 | DOI IEEE chưa xác minh; https://arxiv.org/abs/1802.02624 | bình duyệt (hội nghị), bay thật | kiến trúc điều khiển |
| 97 | C. A. Hirst, C. Reale, E. Frew, "3D path-following guidance via nonlinear model predictive control for FW-sUAS", arXiv:2512.24326 (2025) | 10.48550/arXiv.2512.24326; https://arxiv.org/html/2512.24326v1 (CC BY 4.0) | bản thảo, HIL + bay thật có đối chứng | kiến trúc điều khiển |
| 98 | D. P. Reinhardt, S. Gros, T. A. Johansen, "Fixed-wing UAV path-following control via NMPC on the lowest level", IEEE CCTA 2023 | DOI chưa xác minh; https://folk.ntnu.no/torarnj/ccta2023.pdf | bình duyệt (hội nghị), mô phỏng | kiến trúc điều khiển |
| 99 | S. H. Mathisen, K. Gryte, S. Gros, T. A. Johansen, "Precision deep-stall landing of fixed-wing UAVs using nonlinear model predictive control", J. Intell. Robot. Syst. 101 (2021) 24 | 10.1007/s10846-020-01264-3; https://folk.ntnu.no/torarnj/mainSource.pdf | bình duyệt (tạp chí), SITL Aerosonde | kiến trúc điều khiển |
| 100 | M. Basescu, J. Moore, "Direct NMPC for post-stall motion planning with fixed-wing UAVs", ICRA 2020, 9592–9598 | DOI IEEE chưa xác minh; https://arxiv.org/abs/2001.11478 | bình duyệt (hội nghị), bay thật trong nhà | kiến trúc điều khiển |
| 101 | M. Mammarella, E. Capello, "A tube-based robust MPC for a fixed-wing UAV: an application for precision farming", arXiv:1805.04295 (2018) | 10.48550/arXiv.1805.04295; https://arxiv.org/pdf/1805.04295 | bản thảo, SIL + HIL | kiến trúc điều khiển |
| 102 | M. Castroviejo-Fernandez, H. Li, A. Cotorruelo, E. Garone, I. Kolmanovsky, "Less conservative robust reference governors and their applications", arXiv:2401.02054 (2024) | 10.48550/arXiv.2401.02054; https://arxiv.org/pdf/2401.02054 | bản thảo, lý thuyết + mô phỏng tuyến tính | kiến trúc điều khiển |
| 103 | J. A. Robbins, A. F. Thompson, S. Brennan, H. C. Pangborn, "Energy-aware predictive motion planning for autonomous vehicles using a hybrid zonotope constraint representation", arXiv:2411.03189 (2024) | 10.48550/arXiv.2411.03189; https://arxiv.org/html/2411.03189v2 | bản thảo, mô phỏng | kiến trúc điều khiển |
| 104 | PX4 Autopilot, fw_rate_control, fw_att_control, rate_control/gain_compression, lib/tecs, fw_autotune + tài liệu docs/en, commit 1b9faa6b (11/12/2026) | https://github.com/PX4/PX4-Autopilot/tree/1b9faa6b88c89b7ffd1c85e674d808e8ff0ba113 | tài liệu chính thức + mã nguồn, bay thật | bộ mốc, dự trữ ổn định |
| 105 | ArduPilot ArduPlane: calc_speed_scaler, AP_FW_Controller, AP_PitchController, AP_AutoTune, AP_TECS, commit 5e0714da (11/12/2026) | https://github.com/ArduPilot/ardupilot/tree/5e0714da7e4412cfc6b2333963697df169b90634 | mã nguồn, bay thật | bộ mốc, dự trữ ổn định |
| 106 | USAF, MIL-F-9490D, Flight Control Systems – Design, Installation and Test of Piloted Aircraft, 6/6/1975 | https://everyspec.com/MIL-SPECS/MIL-SPECS-MIL-F/MIL-F-9490D_5297/ | tiêu chuẩn | bộ mốc, dự trữ ổn định |
| 107 | A. A. Lambregts, "Functional integration of vertical flight path and speed control using energy principles", 1st NASA Aircraft Controls Workshop, 1983, tr. 389–409 | NTRS 19840012520; https://ntrs.nasa.gov/api/citations/19840012520/downloads/19840012520.pdf | hội thảo, mô phỏng | bộ mốc, dự trữ ổn định |
| 108 | T.-J. Shen, C.-L. Chen, "Model-in-the-loop design and flight test validation of flight control laws for a small fixed-wing UAV", Drones 9 (2025) 624 | doi:10.3390/drones9090624 (CC BY) | tạp chí bình duyệt, bay thật | bộ mốc, dự trữ ổn định |
| 109 | N.-W. Zhang, C.-C. Peng, "Loop shaping-based attitude controller design and flight validation for a fixed-wing UAV", Drones 9 (2025) 697 | doi:10.3390/drones9100697 (CC BY) | tạp chí bình duyệt, bay thật | bộ mốc, dự trữ ổn định |
| 110 | D. Olivares, P. Fournier, P. Vasishta, J. Marzat, "Model-free versus model-based reinforcement learning for fixed-wing UAV attitude control under varying wind conditions", ICINCO 2024 | arXiv:2409.17896 | hội nghị bình duyệt, mô phỏng | bộ mốc, dự trữ ổn định |
| 111 | S. Sun, A. Romero, P. Foehn, E. Kaufmann, D. Scaramuzza, "A comparative study of nonlinear MPC and differential-flatness-based control for quadrotor agile flight", IEEE T-RO 38(6) (2022) 3357–3373 | doi:10.1109/TRO.2022.3177279; arXiv:2109.01365 | tạp chí bình duyệt, mô phỏng + bay thật | bộ mốc, dự trữ ổn định |
| 112 | C. Grimholt, S. Skogestad, "Should we forget the Smith predictor?", IFAC-PapersOnLine 51(4) (2018) 769–774 | doi:10.1016/j.ifacol.2018.06.203; https://skoge.folk.ntnu.no/prost/proceedings/PID-2018/0130.PDF | hội nghị bình duyệt, phân tích | bộ mốc, dự trữ ổn định |
| 113 | MIL-F-8785C, Military Specification – Flying Qualities of Piloted Airplanes, 5/11/1980, §3.7 | https://everyspec.com/MIL-SPECS/MIL-SPECS-MIL-F/MIL-F-8785C_5295/ | tiêu chuẩn chính thức | thí nghiệm, gió, thống kê |
| 114 | A. A. Buda, X. Chen, N. Botteghi, U. Fasel, "Robust co-design optimisation for agile fixed-wing UAVs", ICUAS 2026, 9–17 | doi:10.1109/ICUAS69441.2026.11598704; https://arxiv.org/html/2603.11130v2 | bình duyệt (hội nghị), mô phỏng | thí nghiệm, gió, thống kê |
| 115 | Y. Zhang, H. Zhu, C. Li, S. Sun, W. Liang, "Resilient recovery control for fixed-wing UAV formations in the event of actuator failures", Mathematics 14(17) 3144 (2026) | doi:10.3390/math14173144 | bình duyệt (tạp chí OA), mô phỏng phẳng | thí nghiệm, gió, thống kê |
| 116 | S. Kucherenko, D. Albrecht, A. Saltelli, "Exploring multi-dimensional spaces: a comparison of Latin hypercube and quasi Monte Carlo sampling techniques", arXiv:1505.02350 (2015), JRC98050 | doi:10.48550/arXiv.1505.02350 | tiền in / báo cáo, không xác nhận bình duyệt | thí nghiệm, gió, thống kê |
| 117 | P. Henderson, R. Islam, P. Bachman, J. Pineau, D. Precup, D. Meger, "Deep reinforcement learning that matters", AAAI-18 | doi:10.48550/arXiv.1709.06560 | bình duyệt (hội nghị), phương pháp đánh giá | thí nghiệm, gió, thống kê |
| 118 | R. Agarwal, M. Schwarzer, P. S. Castro, A. Courville, M. G. Bellemare, "Deep reinforcement learning at the edge of the statistical precipice", NeurIPS 2021 | doi:10.48550/arXiv.2108.13264; bản NeurIPS trên proceedings.neurips.cc | bình duyệt (hội nghị), phương pháp thống kê | thí nghiệm, gió, thống kê |

## 11. Nguồn về gió đo thật và gió độ trung thực cao (131–142, đã đọc toàn văn; 140, 141 chỉ là trang mô tả bộ dữ liệu)

Đọc ngày 15/12/2026. Tổng hợp và phương án: [GIO.md](GIO.md).

| Số | Tài liệu | DOI / URL | Loại |
|---|---|---|---|
| 131 | Krawczyk, Vuppala, Paul, Kara. Urban Wind Field Effects on the Flight Dynamics of Fixed-Wing Drones. *Drones* 9(5) 362, 2025 | 10.3390/drones9050362 (CC BY 4.0) | Mô phỏng: LES đô thị + ArduPlane vòng kín, so với von Kármán |
| 132 | Davoudi, Taheri, Duraisamy, Jayaraman, Kolmanovsky. Quad-rotor Flight Simulation in Realistic Atmospheric Conditions. arXiv:1902.01465, 2019 | https://arxiv.org/abs/1902.01465; mã https://github.com/behdad2018/FlightSim_QR_AIAA | Mô phỏng: LES lớp biên + POD so với Dryden (quadrotor) |
| 133 | Huang. Statistical Turbulence and High-Fidelity Disturbance Fields for Quadrotor Flight Control. arXiv:2610.06874v1, 2026 | https://arxiv.org/abs/2610.06874 (CC BY 4.0) | Mô phỏng: 5 mức gió (không gió → LES), thử chéo PPO/PID/SE(3) |
| 134 | Harms, Lim, Rohr, Rockenbauer, Lawrance, Siegwart. Towards Robust Optimization-Based Autonomous Dynamic Soaring with a Fixed-Wing UAV. arXiv:2512.06610v2, 2026 (đã nhận đăng, chưa rõ tạp chí) | https://arxiv.org/abs/2512.06610 | Mô phỏng + bay: Dryden khớp từ dữ liệu bay, cánh bằng 1,35 kg |
| 135 | Cole, Wickenheiser. Spatio-Temporal Wind Modeling for UAV Simulations. arXiv:1905.09954, 2019 | https://arxiv.org/abs/1905.09954 (CC BY 4.0) | Phương pháp: von Kármán + giật tham số hóa từ dữ liệu trang trại gió |
| 136 | Achermann et al. WindSeer: Real-time volumetric wind prediction over complex terrain aboard a small UAV. *Nat. Commun.* 15, 3507, 2024 (đọc bản arXiv:2401.09944v1) | 10.1038/s41467-024-47778-4 | CFD RANS + kiểm chứng cột đo và bay UAV cánh bằng |
| 137 | Duan, Achermann, Lim, Siegwart. Energy-Optimized Planning in Non-Uniform Wind Fields with Fixed-Wing Aerial Vehicles. arXiv:2404.02077v2, 2024 | https://arxiv.org/abs/2404.02077; https://github.com/ethz-asl/wrf-sim | Mô phỏng lập kế hoạch: gió WRF chạy bằng ERA5 |
| 138 | Ganzer, Joppa, van der Wees. Analysis of Low Altitude Atmospheric Turbulence Data Measured in Flight. NASA CR-2886, 1977 | https://ntrs.nasa.gov/citations/19770025195 | Đo bay thật 30–61 m, so với Dryden/von Kármán, phi Gauss |
| 139 | Yeung. Wind Gust Measuring at Low Altitude Using An Unmanned Aerial System. Luận văn MASc, Ryerson University, 2021 | 10.32920/ryerson.14653290 (In Copyright) | Đo bằng UAV cánh bằng 50–100 m, khớp von Kármán |
| 140 | Jung, Boventer, Platis, Bange. Fixed-wing UAS wind and turbulence measurements at GM Falkenberg during FESSTVAL 2020 and 2021. UHH-RDR, 2023 | 10.25592/uhhfdm.11229 (CC BY 4.0) | Bộ dữ liệu (chỉ đọc mô tả) |
| 141 | de Boer et al. Data generated during the 2018 LAPSE-RATE campaign: an introduction and overview. *ESSD* 12, 3357–3366, 2020 | 10.5194/essd-12-3357-2020 (CC BY 4.0) | Tổng quan bộ dữ liệu UAS |
| 142 | Watkins, Vino. The Turbulent Wind Environment of Birds, Insects and MAVs. 15th AFMC, 2004 | https://people.eng.unimelb.edu.au/imarusic/proceedings/15/AFMC00134.pdf | Đo thực địa ở 4 m, đầu dò đa lỗ |

## 12. Datasheet và sổ tay giới hạn linh kiện (đọc ngày 17/12/2026)

Nguồn mới cho bảng giới hạn vật lý của linh kiện trong [GIOI_HAN.md](GIOI_HAN.md) và [config/gioi_han.toml](../config/gioi_han.toml). Các nguồn A123 2009, H-500 V1.1, NRL 2019 và bài 1, 13, 38, 43, 44 đã có ở các mục trên.

| Mã | Tài liệu | Nơi lấy | Mức độ đã đọc | Phần dùng và ghi chú |
|---|---|---|---|---|
| AXI 5345/20 | Model Motors, trang sản phẩm "AXI 5345/20 HD GOLD LINE V3" | modelmotors.cz/product/detail/463/ (bản lưu 7/10/2026) | toàn trang | Dòng động cơ 85 A/60 s (`Current capacity`), công suất cực đại 3870 W (`Max power`), dải hiệu suất tối đa 25–63 A (>85 % → đầu dưới siêu tham số dòng liên tục [63, 85] A), R = 42 mΩ, i0 = 1,5 A, Kv 145 vòng/phút/V (khớp BM Bảng E.1), 10–12 Li-Po, gợi ý ESC 99–125 A; hãng không công bố dòng liên tục và nhiệt độ cuộn dây. |
| APC RPM | Landing Products / APC Propellers, "APC Propeller Speed Specification", Rev 5, 23/3/2022, 1 trang | apcprop.com/wp-content/uploads/2022/03/APC-Propeller-RPM-Limits-rev5.pdf | toàn văn | Giới hạn tốc độ quay nhóm "Thin Electric (E)": 150 000 / đường kính (in) (tr.1) → với APC 20x10E là 7500 vòng/phút = 785,4 rad/s. |
| JETI SPIN | JETI model, sổ tay "SPIN PRO CZ/EN/DE" (48 trang) | jetimodel.com/uloz/5b108db9-3a62-49f2-9409-7840fc39f84f.pdf | phần tiếng Anh (bảng thông số, menu) | ESC đề xuất (SPIN 99/125 pro opto): dòng liên tục 90 A / 125 A (siêu tham số [90, 125] A, tr. PDF 19; trang web hãng ghi SPIN 99 là 99 A, mâu thuẫn với sổ tay), điện áp vào 12–50 V; khuyến nghị thời gian tăng tốc (`Acceleration`) ≥ 2 s cho động cơ outrunner lớn (tr. PDF 26, in 25 → cận trên 0,5 /s cho siêu tham số tốc độ ga [0,3; 0,5] /s). |
| Volz DA 26 | Volz Servos, "DA 26 Technical Specification, DA 26-30-5024", Rev B, 27 trang | unmannedsystemstechnology.com/wp-content/uploads/2016/01/DA-26-Datasheet.pdf | tr. 1–5 (thông số) | Servo cánh lái đề xuất (tr. PDF 4): tốc độ 290 °/s không tải / 200 °/s ở mô men định mức (nằm trong siêu tham số [75, 235] °/s), hành trình mặc định ±45° (tối đa ±50°), mô men định mức 2,7 N·m / đỉnh 5,0 N·m, dòng 0,8 A định mức / 1,3 A đỉnh ở 28 V, nhiệt độ −30…+70 °C; không ghi trễ. |
| H-500 V1.3 | Horizon, "Manual_FCS-C500_V1.3_EN" (36 trang) | fuelcellstore.com/manuals/horiozon-educational-500watt-user-manual.pdf | toàn văn (bản văn bản) | Giới hạn H-500: định mức 35 A @ 14,4 V / 500 W, ngắt quá dòng 42 A, ngắt thấp áp 12 V, quá nhiệt 65 °C, áp suất H2 0,55–0,65 bar, khởi động ≤ 30 s (tr. PDF 15, in 12); ngắn mạch SCU 100 ms mỗi 10 s (tr. PDF 27, in 24). Ghi nhận hai mâu thuẫn cần trưởng nhóm chốt: ngưỡng quá dòng "> 30 A" ở tr. PDF 32 (in 29) và khối lượng stack 3370 g / bộ điều khiển 627 g (tr. PDF 15) khác bản V1.1 (2520 g / 400 g). |

## 13. Nguồn về dự đoán khả thi bằng học máy và rẽ từ trước (151–154, đã đọc toàn văn)

Đọc ngày 17/12/2026 qua bản toàn văn công khai (arXiv, NSF PAR, trang của trường). Tổng hợp và đối chiếu điểm mới: [AI_DU_DOAN.md](AI_DU_DOAN.md) mục 5. Đánh số tiếp sau 150 (mục 9 đã đặt sẵn số 143–150).

| Số | Tài liệu | Truy cập mở / toàn văn | Phần dùng và ghi chú |
|---|---|---|---|
| 151 | J. Osborne, R. Rysdyk, "Waypoint guidance for small UAVs in wind", Univ. Washington, bài AIAA (năm không ghi trên trang; tên file 2005) | bản toàn văn công khai (trang trường) | Khoảng cách rẽ trước d_p lấy từ bảng tra dựng bằng mô phỏng rẽ ở góc nghiêng lớn nhất trên Aerosonde 6 bậc tự do (theo Δχ, gió, tốc độ khí); kết quả chính không có nhiễu loạn và so định tính bằng hình. Đối chiếu gần nhất về ý tưởng rẽ trước trên cùng khung Aerosonde. |
| 152 | C. Y. Lim, H. Ossareh, I. Kolmanovsky, "Reference governors based on offline training of regression neural networks" (NSF PAR, năm/nơi đăng không ghi trên trang) | bản toàn văn công khai (NSF PAR) | Mạng hồi quy học khoảng cách tới ràng buộc từ dữ liệu mô phỏng offline, dùng trực tuyến để sửa lệnh tham chiếu. Chỉ ra rằng cách phân loại an toàn/không an toàn (kiểu Lanchares et al.) không bảo đảm thỏa ràng buộc ở mọi trường hợp → căn cứ để nhóm chỉ dùng ngưỡng xác suất và kiểm định thống kê, không tuyên bố bảo đảm an toàn cứng. |
| 153 | M. Ayubirad, H. R. Ossareh, "A machine learning-based reference governor for nonlinear systems with application to automotive fuel cells", IEEE 2025, arXiv:2410.03894 | arXiv:2410.03894 (toàn văn công khai) | Mạng nơ-ron xấp xỉ bộ điều chỉnh tham chiếu dự đoán cho pin nhiên liệu (giới hạn tỉ lệ dư oxy) kèm bước hiệu chỉnh độ nhạy; riêng mạng nơ-ron vẫn vi phạm ràng buộc. Gợi ý hướng nối tiếp cho giới hạn dòng và tốc độ tăng dòng của pin nhiên liệu. |
| 154 | A. Srikanthan, H. Zhang, S. Folk, V. Kumar, N. Matni, "Quad-LCD: Layered control decomposition enables actuator-feasible quadrotor trajectory planning", arXiv:2505.10228, 2025 | arXiv:2505.10228 (toàn văn công khai) | MLP học "mức khó bám" từ 200 000 lần mô phỏng quadrotor, dùng làm phạt khi lập quỹ đạo để tránh bão hòa động cơ (tỉ lệ rơi 6 % so với 41–54 % ở đối chứng). Gần nhất về ý tưởng với nhóm nhưng trên quadrotor, không gió, không giới hạn nguồn và không báo đường học. |

## 14. Nguồn về phương pháp bám quỹ đạo và đổi quỹ đạo (91, 123, 155–165, đã đọc toàn văn)

Đọc ngày 22/12/2026. Dùng cho [KE_HOACH.md](KE_HOACH.md); tóm tắt từng bài ở [tom_tat/](tom_tat/README.md).

| Số | Tài liệu | Phần dùng và ghi chú |
|---|---|---|
| 91 | Randal W. Beard, Jeff Ferrin, Jeffrey Humpherys (Brigham Young University), "Fixed Wing UAV Path Following in Wind With Input Constraints", IEEE Trans. Control Systems Technology 22(6) (2014) 2103–2117, doi:10.1109/TCST.2014.2303787 | Phương pháp so sánh B3: giới hạn **lệnh** góc nghiêng và góc leo nằm trong thiết kế. Luật vòng tròn khi có gió và công thức độ cao in trong bài có lỗi, phải dùng bản sửa của nhóm. |
| 123 | Yeonsik Kang, J. Karl Hedrick (UC Berkeley), "Linear Tracking for a Fixed-Wing UAV Using Nonlinear Model Predictive Control", IEEE Trans. Control Systems Technology 17(5) (2009) 1202–1210, doi:10.1109/TCST.2008.2004878 | Không dùng để so sánh: 2D, tốc độ cố định, không có gió trong mô hình dự đoán. Dùng lại quy tắc chuyển đoạn đường sớm. |
| 155 | Shulong Zhao, Jiayi Zheng, Feng Yi, Xiangke Wang, Zongyu Zuo, "Exponential Predefined Time Trajectory Tracking Control for Fixed-Wing UAV With Input Saturation", IEEE Trans. Aerospace and Electronic Systems 60(5) (2024) 6406–6419, doi:10.1109/TAES.2024.3402656 | Không dùng để so sánh: "đầu vào bão hòa" là lệnh dẫn đường, không phải cánh lái; bám theo thời gian nên khác bài toán. Không trích sai số trung bình 4,46 m (không khớp Bảng IV). |
| 156 | Sanghyuk Park, John Deyst, Jonathan P. How, "Performance and Lyapunov Stability of a Nonlinear Path-Following Guidance Method", J. Guidance, Control, and Dynamics 30(6) (2007) 1718–1728, doi:10.2514/1.28957 | Phương pháp so sánh B1: dẫn đường L1, chỉ phần ngang. |
| 157 | Francisco Gavilan, Rafael Vazquez, Eduardo F. Camacho (Universidad de Sevilla), "An Iterative Model Predictive Control Algorithm for UAV Guidance", IEEE Trans. Aerospace and Electronic Systems 51(3) (2015) 2406–2419, doi:10.1109/TAES.2015.140153 | Phương pháp so sánh B4a: MPC ở mức lệnh. Chỉ ràng buộc lệnh tốc độ, góc leo, độ cong. |
| 158 | Espen Oland, Tom Stian Andersen, Raymond Kristiansen, "Actuator Desaturation for a Fixed-wing UAV using Speed Modification", AIP Conference Proceedings 1637 (2014) 1335–1344, doi:10.1063/1.4907299 (hội nghị) | Quy tắc phản ứng để so sánh: tăng tốc khi lệnh cánh lái vượt ngưỡng. **Phải trích**: ý sửa tham chiếu để tránh bão hòa đã có trước nhóm. |
| 159 | Namhoon Cho, Youdan Kim, Sanghyuk Park, "Three-Dimensional Nonlinear Differential Geometric Path-Following Guidance Law", J. Guidance, Control, and Dynamics (2015), doi:10.2514/1.G001060; bản đã đọc là bản đăng trước, chưa in tập và số trang | Dự phòng: bản 3 chiều của L1; mới mô phỏng chất điểm. |
| 160 | Devaprakash Muniraj, Mark C. Palframan, Kyle T. Guthrie, Mazen Farhood (Virginia Tech), "Path-following control of small fixed-wing unmanned aircraft systems with H∞ type performance", Control Engineering Practice 67 (2017) 76–91, doi:10.1016/j.conengprac.2017.07.006 | Bằng chứng: bay thật đường số 8 gắt, cánh lái hướng bão hòa làm bộ điều khiển LTI thất bại ở một số đoạn (tr. 88; một trường hợp, không nói máy bay rơi). Không dùng để so sánh. |
| 161 | Derek R. Nelson, D. Blake Barber, Timothy W. McLain, Randal W. Beard, "Vector Field Path Following for Miniature Air Vehicles", IEEE Trans. Robotics 23(3) (2007) 519–529, doi:10.1109/TRO.2007.898976 | Dự phòng: trường véc-tơ, chỉ phần ngang, đã bay trong gió mạnh. |
| 162 | Hao Lu, Lan Gao, Yunda Yan, Mingzhe Hou, Chenliang Wang, "Wind disturbance compensated path-following control for fixed-wing UAVs in arbitrarily strong winds", Chinese Journal of Aeronautics 37(2) (2024) 431–445, doi:10.1016/j.cja.2023.09.020 | Phương án thay B2: vòng ngoài backstepping, mô phỏng trên Aerosonde 6 bậc tự do. Không xét giới hạn cánh lái. |
| 163 | Amanda Hodgson, Natalie Kelly, David Peel, "Unmanned Aerial Vehicles (UAVs) for Surveying Marine Fauna: A Dugong Case Study", PLoS ONE 8(11) (2013) e79556, doi:10.1371/journal.pone.0079556 | Căn cứ đường bay khảo sát P1: 10 dải × 1,8 km, cách 72 m, gió 3,1–13,4 m/s. Không có thứ tự dải, bán kính rẽ. |
| 164 | Mehmet Iscan, Batuhan Temiz, "Autopilot-Preserving Residual Q-Learning with HJB-Inspired Finite-Action Risk Filtering for Fixed-Wing UAV Command Supervision", arXiv:2606.01397v1 (2026), bản thảo | Gần nhất về học cách chỉnh lệnh cho UAV cánh bằng; chọn 1 trong 7 hành động, không nhìn đoạn đường sắp tới, không có nguồn. Bằng chứng yếu. |
| 165 | Huan Nguyen, Sondre Holm Fyhn, Paolo De Petris, Kostas Alexis (NTNU), "Motion Primitives-based Navigation Planning using Deep Collision Prediction (ORACLE)", arXiv:2201.03254v3 (2022) | Nguồn của ý "đoán rồi chọn"; quadrotor tránh vật cản. Độ chính xác cao vẫn va chạm 10/20 lần ở môi trường khó. |

## 15. Nguồn về giữ độ cao và tốc độ (166–171, đã đọc toàn văn)

Đọc ngày 22/12/2026. Dùng cho [GIU_DO_CAO.md](GIU_DO_CAO.md). Phần bù khi rẽ trong mã PX4, ArduPilot: [tom_tat/104_105_bu_re.md](tom_tat/104_105_bu_re.md).

| Số | Tài liệu | Phần dùng và ghi chú |
|---|---|---|
| 166 | Peter Bauer, "A Modified Total Energy Control Scheme for Unmanned Aircraft", J. Intelligent & Robotic Systems 109 (2023) 66, doi:10.1007/s10846-023-01998-w | So PI, TECS, TECSMOD bằng bay thật; vòng góc chúc ngóc PD: lệnh 30°, thật 12°. |
| 167 | Eric Schaar (DLR), "Comparing Incremental Nonlinear Dynamic Inversion and Total Energy Control for Morphing Wing UAVs", báo cáo DLR-IB-FT-BS-2024-83 (2024), đồ án, không bình duyệt | INDI so với TECS trên mô hình tuyến tính. Bằng chứng yếu. |
| 168 | J.-M. Kai, T. Hamel, C. Samson, "A unified approach to fixed-wing aircraft path following guidance and control", Automatica 108 (2019) 108491, doi:10.1016/j.automatica.2019.07.004; nhóm đọc bản arXiv:1803.05184v2 | Bù khi rẽ có sẵn trong luật; công thức chặn góc tấn (Eq. 43), không báo kết quả. |
| 169 | Zimao Sheng, Hong'an Yang, Shuxiang Yang, Zirui Yu, "Robust Longitudinal-lateral Look-ahead Pursuit Path-Following Control: Fast Finite-Time Stability Guarantee", arXiv:2505.16407v2 (2025), bản thảo; chưa đọc bản tạp chí | Nối tầng bám hệ số tải; lệnh chứa 1/cos φ. |
| 170 | Jon Mullen, Sean C. C. Bailey, Jesse B. Hoagg, "Filtered dynamic inversion for altitude control of fixed-wing unmanned air vehicles", Aerospace Science and Technology 54 (2016) 241–252, doi:10.1016/j.ast.2016.04.013 | Bay thật: chỉ thay vòng góc chúc ngóc, sai số độ cao (m²) giảm khoảng 3 lần khi k = 30. |
| 171 | Andrew G. P. Sarmento và cộng sự, "Optimization of Longitudinal Control of an Agricultural UAV Using LQR-PID Control", ICAS 2020, bài 1187 | LQR kênh dọc, chỉ mô phỏng, UAV 60 kg. Bằng chứng yếu. |

## 16. Số thứ tự cho nguồn trước đây chỉ có mã (173–179)

Các nguồn dưới đây trước ngày 30/12/2026 chỉ có mã chữ, nên không đặt được tên file theo số. Trong docs/ vẫn dùng mã cũ; báo cáo và file lưu trên máy dùng số. Phần dùng và mức độ đã đọc xem ở mục ghi trong cột cuối.

| Số | Mã dùng trong repo | Tài liệu | Nơi lấy | Xem thêm |
|---|---|---|---|---|
| 173 | BM | R. W. Beard, T. W. McLain, *Small Unmanned Aircraft: Theory and Practice*, bản thảo 2/10/2025, 401 trang | link `uavbook.pdf` ở [README của mavsim_public](https://github.com/byu-magicc/mavsim_public) | mục 3 |
| 174 | AXI 5345/20 | Model Motors, trang sản phẩm "AXI 5345/20 HD GOLD LINE V3" | [modelmotors.cz](https://www.modelmotors.cz/product/detail/463/) | mục 12 |
| 175 | APC RPM | APC Propellers, "APC Propeller Speed Specification", Rev 5, 23/3/2022 | [apcprop.com](https://www.apcprop.com/wp-content/uploads/2022/03/APC-Propeller-RPM-Limits-rev5.pdf) | mục 12 |
| 176 | Aerostak | H3 Dynamics, brochure Aerostak 2022, 13 trang; Aerostak 500 ở trang PDF 7, bình H₂ F3 (1,75 kg, 63 g) ở trang 10, bộ điều áp ở trang 11 | [unmannedsystemstechnology.com](https://www.unmannedsystemstechnology.com/wp-content/uploads/2022/09/H3D_Brochure_AEROSTAK_compressed.pdf) (chặn tải tự động) | [KE_HOACH.md](KE_HOACH.md) mục 1 |
| 177 | IE-SOAR | Intelligent Energy, datasheet IE-SOAR 800 W Gen2, 12/2025 | [intelligent-energy.com](https://www.intelligent-energy.com/wp-content/uploads/2024/02/IE-SOAR-800W-Gen2-DEC-2025.pdf) | [KE_HOACH.md](KE_HOACH.md) mục 1 |
| 178 | A123 2009 | A123 Systems, datasheet ANR26650M1A, MD100001-02, 4/2009 | [bản lưu ở robocore.net](https://www.robocore.net/upload/lojavirtual/ANR26650M1A_Datasheet_APRIL_2009.pdf) | mục 6 |
| 179 | Simmons 2023 | B. M. Simmons, J. L. Gresham, C. A. Woolsey, J. Aircraft 60(5) (2023) 1503–1521 | [kho Virginia Tech](https://vtechworks.lib.vt.edu/items/22740cb4-3bcc-4590-a895-36051a7aabfa) | mục 4 |

## 17. Nguồn thêm khi lập bảng nghiên cứu liên quan (180–185, 187–189, đã đọc toàn văn)

Đọc ngày 31/12/2026. Bảng so sánh: [BANG_LIEN_QUAN.md](BANG_LIEN_QUAN.md).

| Số | Tài liệu | Phần dùng và ghi chú |
|---|---|---|
| 180 | R. Norouzi, A. Kosari, M. H. Lowenberg, "Real-time Trajectory Optimization of Impaired Aircraft based on Steady State Manoeuvres", arXiv:2408.02316 (2024), bản thảo | Lập đường hạ cánh trong vùng bay được còn lại khi kẹt cánh lái hướng; có giới hạn cánh lái và ga. Không gió, không bay vòng kín. |
| 181 | S. J. Deal, H. L. Nichols, A. Mazumdar, "Autonomous Emergency Landing for Fixed-Wing Aircraft with Energy-Constrained Closed-Loop Prediction", J. Aerospace Information Systems 21(5) (2024) 430–442, doi:10.2514/1.I011328; đọc bản thảo ở [OSTI](https://www.osti.gov/servlets/purl/2371082) | Mất động cơ thì mô phỏng trước cả đường còn lại để chọn đường tới được. "Năng lượng" là thế năng và động năng, không phải nguồn điện. |
| 182 | S. Schopferer, "Extensions to the Dubins Airplane Method – Flight Performance Constraints in Uniform Wind", IEEE TAES 62 (2026) 22165–22182, doi:10.1109/TAES.2026.3752426; đọc bản arXiv:2611.08004v2 | Vạch đường trong giới hạn lực đẩy khi có gió đều. Không cánh lái, không nguồn, không bay vòng kín. |
| 183 | G. Ryou, G. Wang, S. Karaman, "Multi-fidelity reinforcement learning for time-optimal quadrotor re-planning", Int. J. Robotics Research 45(4) 645–669, doi:10.1177/02783649251364393; đọc bản arXiv:2403.08152v2 | Học khả năng bay được rồi chỉnh thời gian từng đoạn; quadrotor, trong phòng. |
| 184 | T. Darrah, M. Quiñones-Grueiro, G. Biswas, J. Frank, "A Health-Aware Framework for Online Replanning of Unmanned Aerial Vehicles Missions under Faulty Conditions", hội thảo IntEx tại ICAPS 2023, [bản toàn văn](https://icaps23.icaps-conference.org/papers/intex/IntEx2023_paper_5.pdf) | Đoán thời gian bay còn lại khi hỏng một cell pin rồi bỏ bớt điểm. Bằng chứng yếu: một UAV, một quỹ đạo. |
| 185 | G. Zogopoulos-Papaliakos, G. C. Karras, K. J. Kyriakopoulos, "A Fault-Tolerant Control Scheme for Fixed-Wing UAVs with Flight Envelope Awareness", J. Intelligent & Robotic Systems 102 (2021) 46, doi:10.1007/s10846-021-01393-3 | **Gần đề tài nhất, phải trích.** Tính vùng bay được từ giới hạn cánh lái và ga ngay khi bay (0,6 s mỗi lần, tr. 6); hỏng thì xét lại đường cũ và tìm đường mới. Chỉ mô phỏng, UAV 2 kg; không nguồn điện. |
| 187 | H.-S. Shin, E. Casaban-Lillo Conekt, A. Tsourdos, V. Lappas, "Integrated reconfigurable control and guidance based on evaluation of degraded performance", ICUAS 2016, 974–979, doi:10.1109/ICUAS.2016.7502636 | Cùng khung Aerosonde, 25 m/s. Kẹt cánh lái đuôi thì bán kính rẽ nhỏ nhất tăng từ 100 lên 240 m (Bảng I, tr. 3), bộ dẫn đường rẽ sớm hơn. Không gió. |
| 188 | P. F. A. Di Donato, S. Balachandran, K. McDonough, E. Atkins, I. Kolmanovsky, "Envelope-Aware Flight Management for Loss of Control Prevention Given Rudder Jam", JGCD 40(4) (2017) 1027–1041, doi:10.2514/1.G000252 | Tập trạng thái an toàn cho biết trước có vượt giới hạn không; giành quyền điều khiển rồi lập đường hạ cánh mới. Twin Otter, không gió, một ca kẹt 8°. |
| 189 | T. Uppal, S. Raha, S. Srivastava, "Trajectory feasibility evaluation using path prescribed control of unmanned aerial vehicle in differential algebraic equations framework", The Aeronautical Journal 121(1240) (2017) 770–789, doi:10.1017/aer.2017.36 | Kiểm trước đường đặt sẵn có bay được trong giới hạn cánh lái và ga không, bằng mô phỏng ngược 6 bậc tự do. Không gió, không tự sửa đường, không tính trễ cơ cấu. Đồ thị chuẩn hóa nên không lấy được số. |

Số 186 để trống: bản hội nghị cùng nhóm với 185, chưa đọc.

## 18. Nguồn theo ý tưởng chính: đoán trước rồi đổi quỹ đạo (190–197, đã đọc toàn văn)

Đọc ngày 01/01/2027. Bảng so sánh: [BANG_LIEN_QUAN.md](BANG_LIEN_QUAN.md).

| Số | Tài liệu | Phần dùng và ghi chú |
|---|---|---|
| 190 | H. Sanghvi, S. Folk, V. Kumar và cộng sự, "TACO: Trajectory-Aware Controller Optimization for Quadrotors", arXiv:2511.02060v1 (2025), bản thảo | Đầu vào của mạng gần đề tài nhất: trạng thái và đoạn đường 1 giây sắp tới. Phần sửa quỹ đạo chỉ mô phỏng, chưa kịp thời gian thực. |
| 191 | Y. Ren, Z. Zhu, J. Xing, D. Scaramuzza, "Learning Agile Quadrotor Flight in the Real World", RSS 2026, arXiv:2602.10111v2 | Giữ hình đường bay, chỉnh tốc độ theo sai số bám đoán được; bay thật có gió. |
| 192 | E. Yel, N. Bezzo, "A Meta-Learning-based Trajectory Tracking Framework for UAVs under Degraded Conditions", IROS 2021, đọc bản arXiv:2104.15081v2 | Đoán độ lệch bước kế tiếp rồi dời điểm tham chiếu; động cơ hỏng, không gió. |
| 193 | K. Mao, I. Spasojevic, M. A. Hsieh, V. Kumar, "TOPPQuad: Dynamically-Feasible Time-Optimal Path Parametrization for Quadrotors", arXiv:2309.11637v2 (2024) | Tính trước lực đẩy trên đường cho sẵn rồi chọn lại tốc độ. Không AI, không gió. Hợp làm phương pháp đối chiếu không dùng học. |
| 194 | P. Bérard, S. Bertrand, B. Levasseur, "Risk-Aware Guidance of a Fixed-Wing UAV using Neural Network Model Predictive Control", ICUAS 2022, [bản của ONERA](https://w3.onera.fr/copernic/sites/default/files/2022_icuas_risk_aware_nn_mpc.pdf) | UAV cánh bằng lệch khỏi đường cho sẵn khi mạng nơ-ron báo nguy hiểm rồi quay về. Lý do là rủi ro dưới đất. |
| 195 | E. Yel và cộng sự, "Assured Runtime Monitoring and Planning: Toward Verification of Neural Networks for Safe Autonomous Operations", IEEE Robotics & Automation Magazine (2020), doi:10.1109/MRA.2020.2981114 | Khung gần đề tài nhất: mạng nơ-ron học trước từ mô phỏng xấu nhất, khi bay đoán quỹ đạo có an toàn không, không thì lập lại. Chọn mạng thà báo nhầm chứ không bỏ sót (trên tập huấn luyện: 0 % bỏ sót, báo nhầm khoảng 0,2–16 % tùy mạng, tr. 7, 11, 13). Lý do là vật cản, không phải giới hạn máy bay; gió coi như không đổi (tr. 6). |
| 196 | C. Di Franco, N. Bezzo, "Interpretable Run-Time Monitoring and Replanning for Safe Autonomous Systems Operations", IEEE Robotics and Automation Letters (2020), doi:10.1109/LRA.2020.2972828 | **Cách làm gần đề tài nhất.** Cây quyết định theo dõi khi bay, đoán sắp không an toàn thì dời quỹ đạo gốc sang bên, qua vật cản thì trả về. Nêu được vì sao đoán như vậy. Lý do là vật cản, khoảng dời đặt sẵn, gió coi như gần không đổi. |
| 197 | E. Yel, N. Bezzo, "GP-based Runtime Planning, Learning, and Recovery for Safe UAV Operations under Unforeseen Disturbances", IROS 2020, doi:10.1109/IROS45743.2020.9341641 | Hồi quy Gauss đoán độ tụt độ cao theo tải và tốc độ, lấy mép trên khoảng tin cậy 95 % (tr. 3), rồi chọn tốc độ lớn nhất còn an toàn (tr. 4). Không có gió. |
