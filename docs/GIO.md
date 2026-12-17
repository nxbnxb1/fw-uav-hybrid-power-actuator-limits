# Gió trong mô phỏng: các nghiên cứu khác dùng gì, có dùng gió đo thật không

Đọc ngày 15/12/2026. Trả lời câu hỏi của nhóm: các bài khác có dùng gió đo thật không, và dùng theo kiểu gì. Hai phần: (A) rà cách mô hình hóa gió trong các bài nhóm đã có (tóm tắt 1–118); (B) 12 nguồn mới về gió đo thật / độ trung thực cao (bài 131–142, tóm tắt ở [tom_tat/](tom_tat/README.md)). Bộ tạo gió hiện dùng: `sim/gio.py` (Dryden theo MIL-F-8785C, bài 113, cộng giật 1 − cos). Nhóm chưa chốt phương án nào ở mục C.

## Tóm tắt

- Trong các bài nhóm đã có, **không bài nào đưa gió đo thật vào mô phỏng**. Bài điều khiển bay cánh bằng 6 bậc tự do chủ yếu dùng Dryden (6/9 bài), thường kèm gió đều; không bài nào ghi đủ σ, L và độ cao. Bài quản lý năng lượng pin nhiên liệu gần như không đưa gió qua động lực học bay. Gió thật chỉ được đo để mô tả điều kiện, hoặc ước lượng trên máy bay để báo cáo hay đưa vào bộ điều khiển.
- Ngoài các bài đó, gió "thật" vào mô phỏng điều khiển theo hai đường: trường gió LES/CFD ([131]–[133]) và Dryden khớp tham số từ dữ liệu bay ([134]). Không nguồn nào phát lại chuỗi gió đo thật để thử bộ điều khiển UAV cánh bằng.
- Gió thật ở độ cao thấp: phổ dọc/ngang nhìn chung khớp Dryden/von Kármán, nhưng gió đứng phi Gauss và mạnh hơn mô hình ([138], [139]); trong đô thị tải cực đại theo LES lớn hơn von Kármán nhiều, trên địa hình bằng ở 100 m thì gần nhau ([131]).
- Chỉ một nghiên cứu (quadrotor, [133]) so định lượng kết quả điều khiển giữa gió tổng hợp và LES: thứ hạng bộ điều khiển không đổi khi máy bay dư quyền điều khiển. Trường hợp có giới hạn cơ cấu chấp hành như của nhóm chưa ai làm.
- Chưa tìm được chuỗi gió cao tần công khai ở 100–200 m có giấy phép rõ.

## A. Các bài nhóm đã có dùng gió gì

Bảng do người đọc lập từ tóm tắt (TT) và, với bài truy cập mở, từ toàn văn (TV). Chỉ gồm bài có mô phỏng hoặc bay thật của máy bay/UAV.

### Bảng

| Bài [NN] | Đối tượng | Kiểu gió | Tham số (σ, L, mức, độ cao) | Nguồn tham số | Vị trí trong bài | Ghi chú |
|---|---|---|---|---|---|---|
| [1] | Grob G109 1:6, FC/ắc quy/SC, bay thử | Bay thật ngoài trời, không đo/không ghi gió | – | – | (TV) không có chữ wind/gust/turbulence/weather trong toàn văn | Chỉ đo điện; không nói điều kiện khí tượng |
| [2] | Bàn HWIL nguồn Aeropak; hồ sơ công suất từ mô phỏng 6 bậc tự do DSTO (UAV Kahu) | Không rõ (tóm tắt không ghi; PDF là bản ảnh) | – | – | (TT) | Hồ sơ công suất là chuỗi bậc cố định, không thấy thành phần gió |
| [5] | UAV cánh bằng điện FC, chọn cỡ + chia công suất (Simulink) | Không rõ (tóm tắt không ghi, chưa có toàn văn) | – | – | (TT) | Hồ sơ công suất mượn từ bài trước của tác giả |
| [13] | EAV-2 (18,5 kg), FC+PV+ắc quy, bay thử 3,8 h, 400 m | Bay thật ngoài trời không đo gió (tác giả quy dao động công suất 150–400 W cho gió) | – | – | (TT) mục bay thử | Bằng chứng định tính: gió làm công suất hành trình dao động ×2,7 |
| [19] | UAV PV/FC/ắc quy, NMPC năng lượng + quỹ đạo | Không gió (giả thiết bỏ nhiễu và gió giật) | – | – | (TT) mục giả thiết | |
| [20] | UAV PV/FC/ắc quy, tối ưu quỹ đạo + EMS, HIL | Không rõ (tóm tắt không ghi, chưa có toàn văn) | – | – | (TT) | |
| [21] | UAV lai, tối ưu ghép quỹ đạo–năng lượng | Không rõ (tóm tắt không ghi, chưa có toàn văn) | – | – | (TT) | |
| [22] | UAV FC/ắc quy, EMS phân tầng, HIL | Không rõ (tóm tắt không ghi, chưa có toàn văn) | – | – | (TT) | |
| [24] | UAV cánh bằng FC/ắc quy, EMS mờ + RL (mô phỏng) | Tốc độ gió ngẫu nhiên vô hướng (không phải mô hình rối phổ) đưa vào hồ sơ công suất và làm đầu vào bộ mờ | trung bình 5 m/s, độ lệch chuẩn 2 m/s; không nêu phân bố, hướng, độ cao | Tác giả tự chọn, không dẫn nguồn | (TV) lặp lại nhiều chỗ, ví dụ tr. PDF 3, 5, 13–14 | Gió chỉ cộng/trừ vào công suất yêu cầu, không qua động lực học bay |
| [25] | UAV cánh bằng 5 kg FC/ắc quy, EMS mờ | "Gió hỗn loạn": hệ Lorenz sửa đổi, biến z gọi là cường độ nhiễu | σ = 10, ρ = 28, β = 8/3; hệ số ghép k2 = 0,05 (TT, Eq. 6) | Tác giả tự đặt | (TV) tr. PDF 1–5; (TT) Eq. 6–7 | Không phải mô hình khí quyển chuẩn; nhóm đã đánh giá là không nên dùng |
| [27] | Falcon II (11 kg), FC + PV, bay thử 200–300 m | Bay thật ngoài trời, không ghi gió | – | – | (TT) | Không có số liệu điện trong bay |
| [28] | Hydra (≈6 kg), FC, bay thử | Bay thật; chỉ ghi gió lúc bay 2 m/s (kèm 12 °C, ρ = 1,193 kg/m³) | 2 m/s | Không rõ cách đo (TT) | (TT) mục bay thử | Dùng để tính mật độ không khí, không dùng mô phỏng |
| [29] | UAV cánh bằng 22 kg, FC, phân tích nhiệm vụ | Không gió (giả thiết) | – | – | (TT) mục giả thiết | |
| [31] | Hydra (Eskisehir), thiết kế + bay thử bằng ắc quy | Bay thật, tóm tắt không ghi gió | – | – | (TT) | |
| [34] | Quadrotor FC/ắc quy, MPC+ADRC (MATLAB) | Nhiễu cộng phân bố đều (không gọi là gió) | ±0,005 m hoặc rad mỗi chu kỳ | Tác giả đặt | (TT) Eq. 36 | |
| [35] | Quadrotor FC/ắc quy, HMPC năng lượng | Không rõ (tóm tắt không ghi, chưa có toàn văn) | – | – | (TT) | Chỉ có hồ sơ công suất 300–600 W |
| [36] | Multirotor FC/ắc quy, so sánh EMS | Không gió; công suất lấy từ phổ tải đo của hexacopter (bài khác) | – | Donateo et al. 2017 (TT) | (TV) không có chữ wind/gust trong toàn văn | Ảnh hưởng gió (nếu có) nằm ẩn trong phổ tải đo |
| [37] | UAV cánh bằng 40 kg, 24 động cơ, EMS học tăng cường an toàn | Gió là một điều kiện đầu ngẫu nhiên khi huấn luyện; mô hình gió không rõ | không rõ (tóm tắt không ghi, chưa có toàn văn) | – | (TT) mục huấn luyện | Cần toàn văn để biết là gió hằng hay rối |
| [38] | Multirotor PEMFC/ắc quy, bay thử + mô phỏng trên số liệu bay | Bay thật, không ghi gió; mô phỏng EMS phát lại hồ sơ tải đã ghi | – | – | (TT) | Gió (nếu có) nằm ẩn trong hồ sơ tải ghi lại |
| [43] | Luận án Gong: HWIL JSBSim/FlightGear + nguồn thật, UAV Grob G109 | Hai điều kiện: lặng gió và có gió giật | (theo [45]) 12 kt giật tới 25 kt | Không rõ bộ sinh gió (có lẽ của FlightGear/JSBSim – chưa kiểm) | (TT) Mục 6.2, Hình 6.22 | Toàn văn bị chặn tải; cần tải để biết mô hình |
| [45] | Như [43], bài AIAA EATS 2018 | Gió đều + giật (bộ mô phỏng FlightGear được nhắc ở phần gió) | 12 kt (6,2 m/s) giật tới 25 kt (12,9 m/s); mỗi lần chạy chuỗi gió ngẫu nhiên khác nhau | Không rõ (TT) | (TT) Mục VI, Hình 18 | Trả phí; gió giật đẩy ga lên 100 %, năng lượng SC trao đổi ×4 |
| [48] | Tàu con thoi ALT-5, dữ liệu bay thật | Bay thật, báo cáo không ghi gió | – | – | (TV) không có chữ wind/gust/turbulence ngoài tên "Dryden Flight Research" | |
| [49] | Tàu con thoi, mô phỏng bộ lọc chống PIO | Không gió | – | – | (TV) | |
| [50] | JAS 39 Gripen, tai nạn 8/8/1993 + mô phỏng của Saab | (1) Gió đo thật bằng SODAR, chỉ để mô tả điều kiện; (2) mô phỏng người lái trong vòng lặp có nhiễu loạn tăng dần để ép chạm giới hạn tốc độ cánh lái | SODAR: TB 3,8 m/s, 331° ở 175 m; 2,6 m/s ở 50 m (13:52–14:52); gió mặt đất NV 5–10 kt; nhiễu loạn trong mô phỏng không nêu mô hình, bảng chỉ cho một chỉ số "turbulens" 2,2–2,5 cho cả bay thật và mô phỏng | SODAR của cơ quan môi trường Stockholm; mô phỏng của Saab | (TV) §1.1.8 tr. PDF 9; §1.3.8.3–1.3.8.4 tr. PDF 23 | Gió đo thật KHÔNG được đưa vào mô phỏng; mô phỏng dùng nhiễu loạn tổng hợp |
| [52], [53] | ATTAS (bay thử) / phân tích dữ liệu bay PIO | Bay thật, không ghi gió | – | – | (TV, bản trích chữ của kỷ yếu NASA/CP-2001-210389 không có chữ gió trong hai bài) | Bộ slide, trích chữ không hoàn chỉnh |
| [54] | Tiêm kích, thiết kế với cơ cấu chấp hành bão hòa tốc độ | Không gió | – | – | (TV) | |
| [55] | Mô hình dọc máy bay mất ổn định, X-15 | Không gió | – | – | (TV) | |
| [56] | F-8 dọc, ví dụ chống windup | Không gió | – | – | (TV) | |
| [57] | Máy bay ví dụ ngang–hướng, PIO | Không gió | – | – | (TV) | |
| [59] | ATTAS, bay thử bù bão hòa tốc độ | Bay thật, không ghi gió; gió giật chỉ được nhắc trong lập luận | – | – | (TV) tr. PDF 5 | |
| [60] | VTOL lai, ổn định chúc ngóc bằng SOS | Không gió (không có mô phỏng thời gian) | – | – | (TV) | |
| [62] | Ultra Stick / Ibis (UMN), mô phỏng Freyja + bay thử | Bộ mô phỏng có khối "gió, nhiễu loạn"; bài không nêu mô hình hay tham số; bay thật không đo gió (gió giật chỉ là một lý do giải thích sai khác) | không nêu | – | (TV) §2.2.1 tr. PDF 23; tr. PDF 62, 90 | |
| [63] | Skywalker X8, LQR/LQI/DOBC, hạ cánh | Nhiễu bậc cộng vào phương trình trạng thái (u_d, w_d, q_d, h_d), tác giả gọi là đại diện cho gió lúc hạ cánh; kiểm chứng trong X-Plane với cùng kiểu nhiễu bậc | Bảng 1: w_d = 10, q_d = 22, h_d = −13 (đơn vị không ghi rõ); Bảng 2: u_d = −13, w_d = 22, q_d = −1,5; bay danh định 15 m/s, 300 m | Tác giả chọn lớn hơn khả năng khử để cố ý gây bão hòa | (TV) §5.2.1 Bảng 1 (tr. PDF 8–9), §5.3 Bảng 2 (tr. PDF 14) | Không dùng mô hình gió của X-Plane |
| [64] | X8, NMPC tư thế hệ trục gió | Gió đều + Dryden | gió đều (−5, −3, 0) m/s (NED); Dryden mức vừa; không nêu σ, L, độ cao | Beard & McLain 2012 | (TV) Eq. 43, Hình 4, tr. PDF 8 | Gió đều cộng trong hệ quán tính, Dryden trong hệ thân |
| [65] | X8, NMPC nhúng tư thế + tốc độ | Gió đều + Dryden; Monte Carlo lấy ngẫu nhiên gió đều | Dryden mức vừa ("độ dài thang, cường độ" chọn theo mức vừa, không ghi số); ca biên gió hằng (−4, −3, 0) m/s; Monte Carlo ngang ±5, đứng ±1 m/s | Beard & McLain 2012 | (TV) tr. PDF 5–6; (TT) Bảng 3 | |
| [66] | X8, học tăng cường SAC, bay thật | Huấn luyện: Dryden + gió đều ngẫu nhiên; bay thật: gió ước lượng bằng EKF của ArduPlane (chỉ để báo cáo) | gió đều 0–15 m/s, hướng ngẫu nhiên mỗi lượt; bay: ngày 1 < 4 m/s, ngày 2 ≈ 12,5 m/s (70 % tốc độ hành trình 18 m/s), giật nhiều | Dryden theo tài liệu [26] của bài | (TV) §III-D tr. PDF 6; §IV tr. PDF 6–7 | Ước lượng gió không được đưa vào bộ điều khiển hay mô phỏng |
| [67] | X8, dẫn đường bám đường tối ưu + quan sát gió | Mô phỏng: gió hình sin; bay thật: gió ước lượng trực tuyến bằng bộ quan sát trượt bậc cao và dùng để bù trong luật dẫn | mô phỏng w_x = w_y = 2 sin(0,1t), w_z = 0,5 sin(0,1t) + 1 m/s, độ cao đầu 180 m; bay: 4,0 ± 1,2 m/s (chuyển tiếp), 3,8 ± 1,4 m/s (xác lập), ≈30 % tốc độ khí | Tác giả đặt | (TV) §V tr. PDF 6; §VI-C–D, Hình 9, 11 tr. PDF 9–10 | Gió ước lượng dùng vòng kín; dữ liệu bay thô công bố (doi:10.17028/rd.lboro.12124131) |
| [68] | Tekever AR3 và các UAV khác, tai nạn do servo | Bay thật, chỉ ghi "thời tiết tốt" | – | – | (TT) | |
| [70] | F-16 thừa cơ cấu chấp hành, chống mất kiểm soát | Không gió | – | – | (TV) | |
| [71] | UAV cánh bằng, NMPC + quỹ đạo phẳng, PX4 SITL/Gazebo + bay thật | SITL: gió đều (không thấy nhiễu loạn); bay thật: gió ước lượng bởi PX4 EKF2, coi là hằng trên chân trời và dùng để lấy mẫu quỹ đạo tham chiếu | SITL ‖w‖ = 2, 4, 6, 8, 10 m/s (Bảng II); ví dụ 4,2 và 7 m/s | Tác giả chọn | (TV) §V-A Bảng II, Hình 5–7, tr. PDF 6–7; (TT) | Gió ước lượng dùng vòng kín (tham chiếu + NMPC) |
| [72] | Máy bay RC tuyến tính và máy bay chở khách 3 bậc tự do, MPC dữ liệu | Không gió | – | – | (TV) | |
| [74] | AFTI-16 tuyến tính, governor | Không gió | – | – | (TV) | |
| [75] | Máy bay cỡ vừa, PI + chống windup, 6 bậc tự do | Không gió (mô hình có "điều kiện khí quyển" nhưng không nhắc gió) | – | – | (TV) tr. PDF 17 | |
| [76] | UAV "Spartan", phân tích một vụ rơi | Bay thật, tóm tắt không ghi gió | – | – | (TT); toàn văn MDPI bị chặn tải | |
| [77] | UAV cánh bằng PV + siêu tụ, bay ngoài trời | Bay thật, không đo gió; tác giả chỉ nói máy bay chỉ bay được trong một số điều kiện thời tiết | – | – | (TV qua PMC PMC11842705) | |
| [78] | Quadrotor Crazyflie 38 g | Bay trong nhà (khu đo chuyển động) – không gió | – | – | (TV) | |
| [79] | Quadrotor đua 1,2 kg, NMPC ràng buộc pin, bay ngoài trời RTK | Bay thật, không ghi gió (hệ số K_t chỉnh tay theo thời tiết) | – | – | (TV) chỉ nhắc gió ở phần bàn luận | |
| [80] | Rotor đồng trục, quan sát sụt áp | Bay trong nhà – không gió | – | – | (TV) | |
| [96] | UAV cánh bằng, NMPC dẫn đường, bay thật | Mô hình dự đoán: gió tĩnh (biến chậm) lấy từ ước lượng của bộ lái; bay thật trong gió | bay ≈5 m/s | Ước lượng của bộ lái | (TV) Eq. 4 tr. PDF 3; Hình 13–15 tr. PDF 9–10 | Gió ước lượng dùng vòng kín |
| [97] | RAAVEN, NMPC bám đường 3D, bay thật | Bay thật; gió ngang 2D ước lượng bởi PX4 EKF đưa vào NMPC, gió đứng giả thiết bằng 0 | 2–5 m/s | PX4 EKF | (TV) tr. PDF 3, 10 | Tác giả nhận gió thay đổi giữa các vòng làm khó so sánh |
| [98] | X8, NMPC bám đường mức cánh lái (mô phỏng) | Chỉ Dryden, không có gió đều | biên độ khoảng ±5 m/s theo Hình 1; không nêu mức, σ, L, độ cao | Beard & McLain 2012 | (TV) §IV-B, Hình 1, tr. PDF 4–5 | Cùng một chuỗi gió khi quét chân trời; Monte Carlo chuỗi mới |
| [99] | Aerosonde (cùng khung với nhóm), hạ cánh thất tốc sâu, SITL ArduPlane + JSBSim | Gió đều + Dryden "nhẹ"; NMPC nhận gió ước lượng của bộ lái | gió đều 0, 2, 4 m/s; nhiễu loạn mức nhẹ; 10 lần mỗi mức | Dryden theo MathWorks (MIL-F-8785C) | (TV) tr. PDF 15–17, Bảng 3, Hình 6–8 | Bài gần đề tài nhất về khung máy bay |
| [100] | UAV cánh bằng post-stall, bay trong nhà (Vicon) | Không gió | – | – | (TV) | |
| [101] | UAV cánh bằng, MPC dạng ống | Nhiễu cộng phân bố đều, gọi là gió giật | tối đa 0,01 m/s | Tác giả đặt | (TV) tr. PDF 5; (TT) §V | Quá nhỏ để thử độ bền |
| [102] | Máy bay vận tải tuyến tính, governor bền vững | Nhiễu cộng bị chặn, biến chậm (đơn vị rad, khớp kênh điều khiển), không gọi là gió | tập W bị chặn cả giá trị và tốc độ đổi | Tác giả đặt | (TV) §8, tr. PDF 12–15 | |
| [103] | UAV lai động cơ/ắc quy (tham số giả định), lập kế hoạch | Không gió | – | – | (TV) | |
| [107] | B747, TECS (mô phỏng) | Cắt gió + nhiễu loạn | cắt gió −5 kt/s (mạnh); nhiễu loạn không nêu mô hình | Tác giả | (TV) tr. PDF 15–16 (tr. in 403–404) | |
| [108] | Skysurfer X8 1,3 kg, MIL + bay thật | Bay thật, không đo gió; gió là một trong các lý do giải thích sai khác | – | – | (TT) §5; MDPI chặn tải | |
| [109] | Sky Surfer 1400, loop-shaping, bay thật 50 m | Bay thật, tóm tắt không ghi gió | – | – | (TT); MDPI chặn tải | |
| [110] | X8 (JSBSim), PID/PPO/SAC/TD-MPC | Gió đều + Dryden (JSBSim, tham số W20) + giật dạng cosin (tăng 0,25 s, giữ 0,5 s, giảm 0,25 s, hai lần mỗi lượt) – thử riêng từng loại | Bảng 8: gió đều/giật nhẹ 7, vừa 15, mạnh 23 m/s; nhiễu loạn W20 = 7,6 / 15,25 / 22,86; huấn luyện gió đều lấy đều trong [0, 23] m/s | Mức gió theo Bøhn 2019; W20 là phân loại có sẵn của JSBSim | (TV) §3.2.1 tr. PDF 4–5; §6.2 Bảng 8 tr. PDF 9–10 | |
| [111] | Quadrotor, NMPC vs DFBC | Giả thiết gió bằng 0; bay trong phòng có hệ đo chuyển động; độ bền thử bằng nhiễu lực | – | – | (TV) tr. PDF 4 | |
| [114] | UAV cánh bằng nhào lộn, đồng thiết kế | von Kármán | không nêu cường độ, độ dài thang | FAA AC 25.341-1 | (TV) §III-B tr. PDF 5; Bảng I tr. PDF 6 | |
| [115] | Đội hình UAV cánh bằng (động học phẳng) | Giật nửa hình sin (20–22 s) + nhiễu sin đa tần | hệ số nhiễu 0,75–1,25 trong Monte Carlo | Tác giả | (TT); MDPI chặn tải | Không có gió rối ngẫu nhiên |

### Thống kê theo kiểu gió

Có 70 bài trong bảng ([52] và [53] gộp một dòng). Một bài có thể thuộc nhiều kiểu, nên tổng các dòng dưới đây lớn hơn 70.

| Kiểu gió | Số bài | Bài |
|---|---|---|
| Không gió trong mô phỏng (giả thiết hoặc không có nguồn nhiễu khí quyển) | 16 | 19, 29, 36, 49, 54, 55, 56, 57, 60, 70, 72, 74, 75, 103, 111, 34* |
| Bay trong nhà (không gió) | 4 | 78, 80, 100, 111 |
| Gió đều (hằng) | 8 | 64, 65, 66, 71, 96, 99, 110, 45 (phần gió nền) |
| Dryden | 7 (+1 không nêu tên) | 64, 65, 66, 98, 99, 110, 50 (Saab, không nêu mô hình); 62 có khối "nhiễu loạn" không nêu mô hình |
| von Kármán | 1 | 114 |
| Giật rời rạc / dạng xác định (cosin, nửa sin, bậc, sin) | 5 | 110 (cosin), 115 (nửa sin + đa tần), 63 (bậc), 67 (sin), 45/43 (giật, không rõ dạng) |
| Cắt gió | 1 | 107 |
| Nhiễu cộng bị chặn/phân bố đều (không phải mô hình gió) | 3 | 34*, 101, 102 |
| Mô hình riêng của tác giả (ngẫu nhiên vô hướng, hỗn loạn Lorenz) | 2 | 24, 25 |
| Gió đo hoặc ước lượng khi bay thật | 6 | 50 (SODAR), 66, 67, 71, 96, 97 (EKF/bộ quan sát trên máy bay) |
| Bay thật ngoài trời không đo gió (hoặc chỉ ghi định tính) | 17 | 1, 13, 27, 28, 31, 38, 48, 52/53, 59, 62, 68, 76, 77, 79, 108, 109 |
| Không rõ (tóm tắt không ghi, chưa có toàn văn) | 7 | 2, 5, 20, 21, 22, 35, 37 |

\* [34] gọi là "nhiễu ngẫu nhiên", không nói là gió; xếp cả hai dòng.

Riêng các bài điều khiển bay UAV cánh bằng có mô phỏng 6 bậc tự do (63, 64, 65, 66, 98, 99, 110, 114, 71): 6/9 dùng Dryden (thường kèm gió đều), 1 von Kármán, 1 chỉ gió đều (SITL Gazebo), 1 nhiễu bậc. Bốn bài Dryden (64, 65, 98, 110) dẫn Beard & McLain 2012 hoặc JSBSim; không bài nào ghi σ, L, độ cao cụ thể (chỉ ghi "nhẹ/vừa" hoặc tốc độ gió 20 ft). Bài [110] là bài duy nhất cho thang mức số (7/15/23 m/s) và tách riêng nhiễu loạn với giật.

### Bài dùng gió đo thật và dùng thế nào

Không bài nào phát lại chuỗi gió đo, khớp tham số Dryden từ dữ liệu, hay dùng trường gió LES/CFD hoặc tái phân tích khí tượng. Gió "thật" chỉ xuất hiện theo ba cách:
1. Đo độc lập để mô tả điều kiện, không đưa vào mô phỏng: [50] (SODAR của Stockholm: 3,8 m/s ở 175 m, 2,6 m/s ở 50 m; §1.1.8). Mô phỏng của Saab trong cùng báo cáo dùng nhiễu loạn tổng hợp tăng dần, không dùng số đo SODAR.
2. Ước lượng trên máy bay chỉ để báo cáo điều kiện bay: [66] (EKF ArduPlane: < 4 m/s và ≈ 12,5 m/s), [28] (2 m/s, không rõ cách đo).
3. Ước lượng trên máy bay và dùng vòng kín trong bộ điều khiển/dẫn đường: [67] (bộ quan sát trượt bậc cao; 4,0 ± 1,2 m/s, ≈30 % tốc độ khí), [71] (PX4 EKF2, gió hằng trên chân trời dự báo, dùng cả để sinh tham chiếu), [96] (gió tĩnh biến chậm từ bộ lái, ≈5 m/s), [97] (gió ngang 2D từ PX4 EKF, 2–5 m/s; gió đứng = 0), và [99] trong SITL (NMPC nhận gió ước lượng của bộ lái).

Chỉ [67] công bố dữ liệu bay thô (doi:10.17028/rd.lboro.12124131); về nguyên tắc có thể lấy chuỗi gió ước lượng từ đó để phát lại (chưa kiểm nội dung bộ dữ liệu).

### Nhận xét ngắn

- Trong các bài điều khiển bay UAV cánh bằng, cách làm phổ biến là Dryden + gió đều (theo BM hoặc JSBSim), đúng với cách nhóm đang làm trong sim/gio.py. Điểm yếu chung: hầu hết không ghi σ, L, độ cao, nên khó lặp lại. Nhóm ghi đủ tham số Dryden theo MIL-F-8785C ([113]) là hơn mặt bằng các bài này.
- Các bài quản lý năng lượng FC (19–38) gần như không mô hình gió qua động lực học bay: hoặc bỏ qua, hoặc cộng thẳng vào công suất ([24]), hoặc dùng mô hình không chuẩn ([25]). Ngoại lệ là [43]/[45] (HWIL có gió giật 12 kt giật tới 25 kt), và đây là bài cho thấy gió làm ga lên 100 % và năng lượng siêu tụ trao đổi tăng khoảng 4 lần. Ngoài ra chỉ có bằng chứng định tính từ bay thật ([13]: công suất dao động 150–400 W do gió). Mô hình gió tổng hợp nối thẳng vào hệ nguồn lai như nhóm đang làm là điểm ít bài có.
- Chưa bài nào nhóm đã đọc dùng gió đo thật để phát lại hoặc khớp tham số. Gió đo/ước lượng chỉ dùng cho bù vòng kín (bài 67, 71, 96, 97) hoặc để mô tả điều kiện. Nếu muốn có kịch bản "gió thật", phải tìm nguồn mới, ngoài 118 bài.
- [99] dùng đúng khung Aerosonde với gió đều 0/2/4 m/s + Dryden nhẹ; [110] cho thang mức 7/15/23 m/s. Hai bài này có thể dùng để đối chiếu dải kịch bản.

### Mức chắc chắn

- Cao với các bài có ghi "(TV)" (đã đọc lại chỗ nói về gió trong toàn văn).
- Trung bình với các bài "(TT)": tóm tắt có thể bỏ sót chi tiết gió. Bài không có chữ gió trong tóm tắt và chưa có toàn văn được ghi "không rõ", không ghi "không gió".
- Với [52], [53], [48]: bản trích chữ từ bản quét/slide có thể thiếu, nên "không ghi gió" chỉ có nghĩa là không tìm thấy trong phần trích được.

## B. Nguồn mới về gió đo thật (131–142)

### 1. Bảng nguồn

| Mã | Trích dẫn | DOI/URL | Loại |
|---|---|---|---|
| [131] | Krawczyk, Vuppala, Paul, Kara. Urban Wind Field Effects on the Flight Dynamics of Fixed-Wing Drones. *Drones* 9(5) 362, 2025 | 10.3390/drones9050362 (CC BY 4.0) | Mô phỏng: LES đô thị + ArduPlane vòng kín, so với von Kármán |
| [132] | Davoudi, Taheri, Duraisamy, Jayaraman, Kolmanovsky. Quad-rotor Flight Simulation in Realistic Atmospheric Conditions. arXiv:1902.01465, 2019 | https://arxiv.org/abs/1902.01465; mã https://github.com/behdad2018/FlightSim_QR_AIAA | Mô phỏng: LES lớp biên + POD so với Dryden (quadrotor) |
| [133] | Huang. Statistical Turbulence and High-Fidelity Disturbance Fields for Quadrotor Flight Control. arXiv:2610.06874v1, 2026 | https://arxiv.org/abs/2610.06874 (CC BY 4.0) | Mô phỏng: 5 mức gió (không gió → LES), thử chéo PPO/PID/SE(3) |
| [134] | Harms, Lim, Rohr, Rockenbauer, Lawrance, Siegwart. Towards Robust Optimization-Based Autonomous Dynamic Soaring with a Fixed-Wing UAV. arXiv:2512.06610v2, 2026 (đã nhận đăng, chưa rõ tạp chí) | https://arxiv.org/abs/2512.06610 | Mô phỏng + bay: Dryden khớp từ dữ liệu bay, cánh bằng 1,35 kg |
| [135] | Cole, Wickenheiser. Spatio-Temporal Wind Modeling for UAV Simulations. arXiv:1905.09954, 2019 | https://arxiv.org/abs/1905.09954 (CC BY 4.0) | Phương pháp: von Kármán + giật tham số hóa từ dữ liệu trang trại gió |
| [136] | Achermann et al. WindSeer: Real-time volumetric wind prediction over complex terrain aboard a small UAV. *Nat. Commun.* 15, 3507, 2024 (đọc bản arXiv:2401.09944v1) | 10.1038/s41467-024-47778-4 | CFD RANS + kiểm chứng cột đo và bay UAV cánh bằng |
| [137] | Duan, Achermann, Lim, Siegwart. Energy-Optimized Planning in Non-Uniform Wind Fields with Fixed-Wing Aerial Vehicles. arXiv:2404.02077v2, 2024 | https://arxiv.org/abs/2404.02077; https://github.com/ethz-asl/wrf-sim | Mô phỏng lập kế hoạch: gió WRF chạy bằng ERA5 |
| [138] | Ganzer, Joppa, van der Wees. Analysis of Low Altitude Atmospheric Turbulence Data Measured in Flight. NASA CR-2886, 1977 | https://ntrs.nasa.gov/citations/19770025195 | Đo bay thật 30–61 m, so với Dryden/von Kármán, phi Gauss |
| [139] | Yeung. Wind Gust Measuring at Low Altitude Using An Unmanned Aerial System. Luận văn MASc, Ryerson University, 2021 | 10.32920/ryerson.14653290 (In Copyright) | Đo bằng UAV cánh bằng 50–100 m, khớp von Kármán |
| [140] | Jung, Boventer, Platis, Bange. Fixed-wing UAS wind and turbulence measurements at GM Falkenberg during FESSTVAL 2020 and 2021. UHH-RDR, 2023 | 10.25592/uhhfdm.11229 (CC BY 4.0) | Bộ dữ liệu (chỉ đọc mô tả) |
| [141] | de Boer et al. Data generated during the 2018 LAPSE-RATE campaign: an introduction and overview. *ESSD* 12, 3357–3366, 2020 | 10.5194/essd-12-3357-2020 (CC BY 4.0) | Tổng quan bộ dữ liệu UAS |
| [142] | Watkins, Vino. The Turbulent Wind Environment of Birds, Insects and MAVs. 15th AFMC, 2004 | https://people.eng.unimelb.edu.au/imarusic/proceedings/15/AFMC00134.pdf | Đo thực địa ở 4 m, đầu dò đa lỗ |

### 2. Bảng bằng chứng

#### W-a. Dùng dữ liệu gió thật / độ trung thực cao như thế nào

| Cách dùng | Nguồn | Chi tiết (tần số, độ dài, độ cao) |
|---|---|---|
| Phát lại trường 4D từ LES trong vòng kín | [131] | OpenFOAM LES đô thị, lưới 1 m, bước 1 s, 151 bước thời gian, ~29 GB/miền, bảng tra n chiều Simulink; bay 60 m và 100 m |
| Phát lại trường LES lớp biên trên địa hình bằng (+ rút gọn POD) | [132], [133] | [132]: lưới 2 m, 100 ảnh chụp cách 12,1 s, tới 280 m. [133]: lưới 0,78 m, 0,5 s × 600 s, z 1,2–19,9 m; nhân tỉ lệ cho tốc độ khác |
| Khớp tham số Dryden từ gió ước lượng khi bay | [134] | Trừ trường trung bình (quá trình Gauss) → khớp σ, L vào phần dư → phóng σ bao 99,99 %. Kết quả Lu/Lv/Lw = 36/20/10 m, σ = 0,96/0,84/0,57 m/s (sát sườn núi) |
| Khớp σ, L von Kármán từ phổ đo bằng UAV | [139] | Ống 5 lỗ + IMU/GNSS, nhật ký 50 Hz, đoạn 100–130 s ở 50/75/100 m; σ khớp 0,23–0,51 m/s, L 132–1033 m |
| Đo bay thật, so phổ và phân bố với mô hình | [138] | 100 Hz ~150 s hoặc 50 Hz tới 300 s, 30–61 m, máy bay có người lái ~59 m/s |
| Tham số hóa giật rời rạc từ thống kê đo dài hạn | [135] | Dữ liệu tháp trang trại gió Hà Lan, 3 năm, 5 Hz → biên độ, thời gian, tần suất (~13,5 giật/h ở ngưỡng 2 m/s) |
| Trường gió trung bình theo địa hình (CFD RANS + học máy), kiểm chứng bằng cột đo/bay | [136] | Lưới 16,5 m × 11,5 m, tới 1100 m; cột đo 2–100 m; chỉ có trung bình + TKE, không có chuỗi giật |
| Mô hình khí tượng: ERA5 → WRF lồng miền | [137] | 9 km → 111 m, tĩnh theo thời gian, không nhiễu loạn; dùng cho lập kế hoạch |
| Đo sát đất, nhiều điểm, cho cấu trúc theo sải cánh | [142] | 4 m, 375 Hz (lấy từ 6500 Hz), mẫu 10 s / 100 s |

Nhận xét: trong 12 nguồn, KHÔNG có nguồn nào phát lại chuỗi đo anemometer/LIDAR thật trong mô phỏng điều khiển UAV cánh bằng. Các cách "gió thật" thực tế đi vào mô phỏng điều khiển là (i) trường LES/CFD ([131]–[133]) và (ii) Dryden/von Kármán khớp tham số từ dữ liệu ([134]; [139] chỉ khớp, không mô phỏng). Dữ liệu khí tượng ([137]) chỉ dùng cho gió trung bình quy mô lớn.

#### W-b. Gió thật khác Dryden/MIL ở độ cao thấp thế nào

| Khía cạnh | Bằng chứng | Nguồn | Độ mạnh |
|---|---|---|---|
| Phổ một điểm | Dọc/ngang khớp khá Dryden hoặc von Kármán; không mô hình nào luôn khớp hơn | [138], [139], [142] (và Patel, Watkins–Vino theo [135] trích lại) | Trung bình (nhiều nguồn, ít dữ liệu mỗi nguồn) |
| Tần thấp | Đỉnh/hõm ~0,2 Hz do xoáy cuộn; phổ phụ thuộc hướng bay so với gió | [138] | Yếu–trung bình (2 chuyến bay) |
| Gió đứng | Phổ đo cao hơn von Kármán MIL ở mọi độ cao 50–100 m, không phẳng lại ở khuỷu dự đoán | [139] | Yếu (1 chuyến, W20 nội suy) |
| Cường độ | σ khớp gấp 1,3–2,3 lần σ MIL (nhóm tính) | [139] | Yếu, phụ thuộc cách ước lượng W20 |
| Dị hướng | σu > σv > σw; MIL giả định σu = σv | [139] | Yếu |
| Đuôi phân bố | Gió đứng phi Gauss rõ; gió dọc/ngang thường Gauss | [138] | Trung bình (phù hợp mô hình phi Gauss Reeves) |
| Không dừng, giật | Dryden là quá trình dừng, không có giật (lập luận) | [135], [133] (L1 vs L2) | Lập luận, không có số đo trực tiếp |
| Cấu trúc không gian (đô thị) | Tải cực đại LES 60 m: 2,87–3,50 g so với 1,16–2,25 g von Kármán; trên địa hình bằng ở 100 m gần nhau (1,27 vs 1,46 g) | [131] | Trung bình (một mô phỏng, chưa kiểm chứng LES) |
| Thang L | Thang khớp rất khác MIL: 10–36 m sát núi ([134]), 132–1033 m ở cánh đồng ([139]) | [134], [139] | Cho thấy L phụ thuộc địa điểm mạnh |

Chưa đọc được Watkins et al. 2010 (IJMAV, doi:10.1260/1756-8293.2.2.55): SAGE chặn truy cập tự động (403).

#### W-c. Bộ dữ liệu gió/nhiễu loạn công khai (chỉ đọc mô tả, không tải)

| Tên | Đơn vị | Độ cao | Tần số | Giấy phép | URL | Ghi chú |
|---|---|---|---|---|---|---|
| FESSTVaL MASC-3 wind & turbulence ([140]) | Univ. Tübingen / ICDC UHH | 90–580 m AGL | ghi 100 Hz, công bố theo đoạn bay ~2,5 km | CC BY 4.0 (B2FIND) | https://doi.org/10.25592/uhhfdm.11229 | < 200 KB NetCDF; chỉ σ và trung bình, không có chuỗi |
| LAPSE-RATE ([141]) | CU Boulder / nhiều nhóm | khác nhau theo nhóm | khác nhau | bài báo CC BY 4.0; dữ liệu chưa rõ | https://zenodo.org/communities/lapse-rate/ | phần lớn profin trung bình; phải xem từng bản ghi |
| WindSeer CFD + bay UAV ([136]) | ETH Zürich ASL | CFD tới 1100 m; bay núi | trung bình theo cửa sổ 120 s | chưa rõ | https://projects.asl.ethz.ch/datasets/doku.php?id=nmi_23_windseer | tác giả "sẽ công bố"; nhóm chưa kiểm tra |
| Mã LES quadrotor ([132]) | U. Michigan | 0–600 m (LES) | ảnh chụp 12,1 s | chưa rõ | https://github.com/behdad2018/FlightSim_QR_AIAA | dữ liệu mô phỏng, không phải đo |
| Cấu hình WRF ([137]) | ETH Zürich ASL | theo miền | tĩnh | chưa rõ | https://github.com/ethz-asl/wrf-sim | cần tự chạy WRF với ERA5 |

Ứng viên tìm thấy qua tìm kiếm nhưng CHƯA đọc trang mô tả (không được coi là đã kiểm chứng): tháp NREL NWTC M2/M5 (máy chủ nrel.gov không truy cập được từ máy nhóm), tháp Cabauw 213 m của KNMI (sản phẩm 10 phút CC BY 4.0 theo kết quả tìm kiếm; dữ liệu sonic 10 Hz chưa thấy giấy phép), ERA5 (Copernicus), Bolund/Askervein/Perdigão ([136] dùng).

#### W-d. So sánh kết quả điều khiển giữa gió tổng hợp và gió thật/độ trung thực cao

| Nguồn | So sánh | Kết luận có đổi không |
|---|---|---|
| [133] | PPO/PID/SE(3) trên quadrotor, 5 mức gió khớp U, cường độ, L/d | Không đổi thứ hạng; độ trung thực là yếu tố "bậc ba" với máy bay dư quyền điều khiển; ảnh hưởng lớn hơn với máy bay 27 g nhạy gió |
| [132] | Backstepping quadrotor, LES vs POD vs Dryden | Dryden cho lệch quỹ đạo nhỏ hơn (lạc quan hơn); chỉ định tính |
| [131] | ArduPlane, LES đô thị vs von Kármán, 20 kg | Kết luận về tải cực đại đổi ở 60 m (von Kármán đánh giá thấp); không so sánh hiệu năng bộ điều khiển |
| [137] | Lập kế hoạch, WRF vs gió ngang tổng hợp | Đánh đổi năng lượng–thời gian chỉ xuất hiện khi có gió đứng thực tế |
| [134] | Dryden khớp từ dữ liệu → dự đoán bám đường gần bay thật | Không có đối chứng với Dryden mặc định |

Không nguồn nào so sánh hiệu năng bộ điều khiển UAV cánh bằng giữa Dryden mặc định và chuỗi gió đo thật phát lại. Đây là khoảng trống, cũng là một đóng góp khả dĩ cho nhóm.

## C. Phương án cho nhóm


Hiện trạng (sim/gio.py): Dryden MIL-F-8785C, σ và L theo độ cao h_ref cố định, mức u20 = 15/30/45 kt, cộng giật 1 − cos. Ví dụ để so: ở 150 m, mức "mil_nhe" (u20 = 15 kt) cho σw ≈ 0,77 m/s và σu ≈ 0,96 m/s (nhóm tính theo công thức trong gio.py). Ngày gió nhẹ của [139] (gió 5 m/s ở 100 m) đo σ = 0,23–0,51 m/s. Mức nhẹ của nhóm vì thế đã mạnh hơn ngày nhẹ đo được, không nhẹ hơn.

| # | Phương án | Ưu | Nhược | Nguồn ủng hộ | Nguồn phản bác / lưu ý |
|---|---|---|---|---|---|
| P1 | Chỉ Dryden MIL (hiện trạng) + 1 − cos | Chuẩn, lặp lại được, rẻ, khớp BM; phổ dọc/ngang thường khớp đo | Gauss, dừng, đẳng hướng ngang; đánh giá thấp gió đứng lớn (đuôi) và sự kiện cục bộ; L, σ cố định | [138], [139] (phổ dọc/ngang), [133] (thứ hạng không đổi khi dư quyền điều khiển), [142] | [131] (tải 60 m), [138] (gió đứng phi Gauss), [139] (gió đứng bị đánh giá thấp), [132] (Dryden lạc quan) |
| P2 | Dryden với σ, L là siêu tham số có khoảng, quét theo dữ liệu đo ([139], [140], [134]) | Vẫn rẻ; bao được sự bất định cường độ/thang; dễ báo cáo độ nhạy | Vẫn Gauss, dừng; phải chọn khoảng có lý do | [134] (phóng σ bao xấu nhất), [139] (σ khác MIL 1,3–2,3 lần), [140] (σ theo độ cao 90–580 m, CC BY) | Khoảng σ, L rất khác theo địa điểm ([134] vs [139]) |
| P3 | Dryden khớp tham số từ nhật ký bay thật (PX4/ArduPilot, nếu nhóm hoặc đối tác có) | Gắn với điều kiện bay thật của nhóm; quy trình đã có mẫu | Cần dữ liệu tốc độ khí + ước lượng gió tốt; một vài chuyến cho L rất bất định | [134], [139] | [139] tự nhận không đủ dữ liệu; [136] nêu đo gió trên máy bay nhạy hiệu chuẩn |
| P4 | Dryden + thêm thành phần gió đứng phi Gauss (mô hình Reeves) hoặc giật tham số hóa từ thống kê ([135]) | Thử trực tiếp đuôi phân bố → tỉ lệ bão hòa cánh lái/ga | Thêm tham số; mô hình phi Gauss cần nguồn gốc (Reeves CR-2451/2639 chưa đọc) | [138], [135] | Chưa có nguồn dùng cho UAV cánh bằng |
| P5 | Dryden + phát lại chuỗi gió đo thật (100 Hz) như một kịch bản kiểm chứng | Trả lời trực tiếp W-d; giật/không dừng thật | Chưa tìm được chuỗi công khai ở 100–200 m có giấy phép rõ (FESSTVaL chỉ công bố theo đoạn); giả định đóng băng, một điểm | — (khoảng trống) | [140] (không có chuỗi), [136] (trung bình 5 phút khớp kém) |
| P6 | Trường LES lớp biên (địa hình bằng) phát lại 4D | Có tương quan không gian – thời gian, gió đứng có cấu trúc | Đắt ([131]: 29 GB/miền); cần kiểm chứng; [132] lấy mẫu thời gian thô | [131], [132], [133] (Oceananigans 1 GPU) | [133]: không đổi thứ hạng khi dư quyền điều khiển; [131]: khác biệt nhỏ ở 100 m địa hình bằng |
| P7 | Gió trung bình + gió đứng quy mô lớn từ ERA5/WRF, cộng Dryden | Phù hợp bài toán năng lượng (pin nhiên liệu), theo địa điểm/ngày thật | Không cho nhiễu loạn tần điều khiển; phải chạy WRF | [137], [136] | [137] không có điều khiển, gió tĩnh |

Gợi ý của người đọc (để nhóm chọn, không phải quyết định): P2 là bước tối thiểu có lý do (σ, L thành siêu tham số có khoảng). P4 rẻ và nhắm thẳng câu hỏi giới hạn cơ cấu chấp hành (gió đứng lớn). P5/P6 chỉ đáng làm nếu kết quả P2/P4 cho thấy thứ hạng bộ điều khiển nhạy với dạng gió.

### 5. Mức chắc chắn
- Chắc: [131], [133], [134], [137], [138], [139] (số liệu đã đối chiếu trực tiếp với văn bản gốc).
- Khá chắc: [132], [135], [136] (đã đối chiếu các số chính; một số chi tiết mô hình lấy từ đọc lướt).
- Mô tả dữ liệu [140], [141]: chỉ là trang mô tả; giấy phép [140] lấy từ B2FIND.
- Kết luận tổng: "gió thật khác Dryden" có bằng chứng định tính nhất quán (gió đứng, phi Gauss, không dừng, cục bộ), nhưng bằng chứng định lượng ở 100–200 m cho UAV cánh bằng còn mỏng ([139]: một chuyến; [138]: máy bay lớn, 30–61 m). "Kết luận điều khiển có đổi không" chỉ có một nghiên cứu định lượng ([133], quadrotor), kết quả là không đổi khi máy bay dư quyền điều khiển. Điều này chưa chuyển sang được trường hợp có giới hạn cơ cấu chấp hành của nhóm.

Cần tải: xem [LITERATURE.md](LITERATURE.md) mục 9 (số 143–150).

## D. Gió đo thật: đã phát lại một chuỗi đo (17/12/2026)

Phương án P5 và P3 đã thử trên chuỗi đo duy nhất lấy được tự động (gió ngang 80 m, 50 Hz, 10 phút, kênh dọc). Kết quả: với σ, L khớp từ chuỗi đo, Dryden tái hiện phần lớn tác động lên bộ mốc, trừ thời gian ga ở giới hạn tốc độ, chỉ tiêu này phụ thuộc mạnh vào năng lượng gió ở 1–3 Hz. Kênh đứng chưa có dữ liệu. Chi tiết: [GIO_DO.md](GIO_DO.md).
