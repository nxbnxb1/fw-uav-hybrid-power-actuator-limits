# Phương án bộ quản lý năng lượng (EMS) cho bộ mốc

Trạng thái: **đề xuất, chờ nhóm chốt** (Issue #1, mục 2). Chưa cài phương án nào; bộ mốc vẫn dùng `FrequencySplitEMS` (sim/powertrain.py).

EMS ở đây chỉ là một phần của **bộ mốc so sánh** (cùng với bộ lái BM Ch. 6). Bộ điều khiển của nhóm tự chia công suất trong bài toán tối ưu chung, nên EMS mốc cần: có nguồn, đơn giản, chạy trực tuyến, đúng cấu hình ba nguồn chủ động của mô hình (FC qua DC/DC một chiều, ắc quy và SC qua DC/DC hai chiều, SC giữ bus; MODEL.md mục 3).

Chỉ trích nội dung có trong docs/tom_tat/ và LITERATURE.md.

## 1. Vì sao bản hiện tại phải thay

- `FrequencySplitEMS`: FC bám bộ lọc thông thấp τ = 20 s của tải, ắc quy bám phần chênh giữa bộ lọc τ = 2 s và bộ lọc 20 s, cộng số hạng hồi SOC và điện áp SC. Mọi hệ số là THIẾT KẾ, **không có nguồn** (LUA_CHON.md, dòng "Quản lý năng lượng mốc").
- Theo code (`Powertrain.bus_power_available`), công suất bus có thể cấp = FC hiện tại + **lệnh** ắc quy của EMS (chặn theo giới hạn ắc quy) + khả năng xả SC. Khi SC đã xuống đáy, ga bị cắt theo lệnh ắc quy đã lọc chứ không theo khả năng ắc quy (giới hạn xả ≈ 4,8 kW ở SOC 0,8, tính từ `bat_power_limits`).
- Hệ quả đo được (results/T1.md, ω_n = 9, không gió): ga bị nguồn cắt 37,57 s với lệnh bậc và vẫn 18,17 s với lệnh dốc 1,5 m/s, dù trim leo 1,5 m/s chỉ cần 850 W động cơ (results/kha_nang_leo.md); results/check.txt: SC xuống 25,0 V, ga bị cắt 38,26 s. Như vậy "ga bị nguồn cắt" trong các thí nghiệm hiện nay phần lớn do EMS tạm, chưa dùng được làm bằng chứng về giới hạn nguồn.

## 2. Các phương án

### P1. Ba vòng điện áp lồng nhau (bài 44, Thounthong, Raël, Davat 2009)

Nội dung (tóm tắt 44): xếp nguồn theo tốc độ đáp ứng; **SC giữ điện áp bus, ắc quy giữ điện áp SC, FC giữ ắc quy**. Vòng bus là PI trên năng lượng bus ra p_SC,ref, bão hòa theo hàm giới hạn SC (Eq. 4: dòng nạp/xả giảm tuyến tính về 0 trong dải Δv sát hai đầu cửa sổ điện áp; V_min thường lấy V_max/2). Vòng điện áp SC là bộ P, chặn biên độ dòng ắc quy và lọc bậc hai F2. Vòng nạp ắc quy là bộ P ra i_FC,ref, chặn [0, I_FC,max] và lọc bậc hai F1 (Eq. 5, 6). Bài nêu lý do phải giới hạn tốc độ dòng FC (tránh thiếu khí làm hỏng xúc tác) và trích 4 A/s cho PEMFC 0,5 kW. Bus 42 V; cấu hình chủ động.

- Ưu: cấu hình ba nguồn chủ động giống mô hình nhóm (bus 44,4 V so với 42 V); mô hình nhóm đã lấy từ bài này hàm giới hạn SC (Eq. 4, `v_min_frac = 0.5`) và căn cứ cho `didt_max`; LUA_CHON.md đã ghi đây là phương án thay thế nếu muốn có nguồn. Cài đơn giản (ba bộ P/PI + chặn + lọc), không cần biết trước nhiệm vụ. Ắc quy phản ứng theo điện áp SC nên sẽ không còn cảnh SC cạn mà ắc quy chỉ cấp theo bộ lọc.
- Nhược: bài **không công bố hệ số điều khiển hay tham số bộ lọc** → các hệ số vẫn là THIẾT KẾ (chọn theo băng thông tách tầng và ghi siêu tham số). Ứng dụng xe điện, ắc quy chì–axit, điện áp ắc quy làm đại diện SOC (với Li-ion nên dùng SOC của mô hình). Không tối ưu hydro.

### P2. Luật chia vùng theo công suất yêu cầu và SOC (bài 13, Lee et al. 2014)

Nội dung (tóm tắt 13): luật quản lý công suất trên UAV EAV-2 18,5 kg bay thật; trục công suất yêu cầu và trục SOC mỗi trục chia ba khoảng. FC tắt nếu cần dưới 50 W, chặn trên 180 W (FC 200 W); ở hành trình FC là nguồn chính theo luật "thermostat có ràng buộc" P_fc = P_req − P_sc + P_chg,max·(SOC_L − SOC) (Eq. 1); ắc quy bù phần thiếu, ngừng nạp ở SOC 95 %, SOC_L = 45 %; dưới SOC_L và thiếu công suất thì vào vùng khẩn cấp.

- Ưu: có số liệu bay thật, máy bay cùng cỡ (18,5 kg so với 20,72 kg); luật rõ ràng, dễ giải thích; đã là nguồn của `soc_min` trong config/hybrid.toml.
- Nhược: không có SC (bài có pin mặt trời) → phải tự thêm phần SC; cửa sổ 50–180 W gắn với FC 200 W, quy đổi sang H-500 là THIẾT KẾ; không có giới hạn tốc độ tăng dòng FC (tóm tắt 13 ghi rõ là thiếu).

### P3. ECMS có ràng buộc ΔP_fc (bài 38, Guo et al. 2025)

Nội dung (tóm tắt 38): khi bay bằng, cực tiểu C_fc + k·C_bat với hệ số phạt k = 1 − μ·(SOC − SOC_giữa)/(nửa khoảng SOC), μ = 0,6; ràng buộc cửa sổ SOC, cận P_bat, cận P_fc và giới hạn tăng/giảm P_fc mỗi chu kỳ (Eq. 24, bài không cho số). Khi không bay bằng (độ lệch chuẩn công suất tải vượt ngưỡng) dùng luật theo SOC. Bảng III: hydro tương đương 27,82 g (luật) so với 25,36 g (ECMS) và 25,54 g (đề xuất).

- Ưu: hướng tới tiêu thụ hydro nhỏ nhất, là chuẩn so sánh hay gặp; có sẵn dạng hệ số phạt SOC.
- Nhược: hai nguồn FC + ắc quy, UAV nhiều cánh quạt; không cho giá trị ΔP_fc, cửa sổ SOC, cận công suất → nhiều tham số tự đặt; phải thêm phần chia cho SC; đổi bộ mốc sang "tối ưu tức thời" làm so sánh với bộ điều khiển của nhóm khó tách phần lợi do dự đoán.

### P4. Giữ lọc tần số hiện tại, chỉ ghi rõ là THIẾT KẾ

- Ưu: không tốn công; kết quả cũ so sánh được.
- Nhược: không có nguồn; gây cắt ga do chính EMS (mục 1), làm nhiễu luận điểm "chạm giới hạn nguồn gây hại".

Không đề xuất làm bộ mốc: MPC/quy hoạch lồi phân tầng (bài 22, Tian et al. 2024: tầng ngoại tuyến tạo quỹ đạo SOC tham chiếu, tầng trực tuyến MPC bám SOC) vì cần biết trước nhiệm vụ và trùng với phần đóng góp của nhóm (tối ưu chung bay + năng lượng).

## 3. Bảng so sánh

| | P1 bài 44 | P2 bài 13 | P3 bài 38 | P4 hiện tại |
|---|---|---|---|---|
| Có nguồn cho cấu trúc | có | có | có | không |
| Có SC | có | không | không | có |
| Giới hạn tốc độ dòng FC | có (lọc bậc hai; 4 A/s trích dẫn) | không | có (không có số) | qua bộ lọc τ 20 s |
| Hệ số có trong bài | không | có (ngưỡng W, SOC) | một phần (μ = 0,6) | — |
| Kiểm chứng | băng thử | bay thật UAV 18,5 kg | buồng thử + hồ sơ tải bay thật | — |
| Công cài đặt | thấp | thấp–vừa | vừa | không |

## 4. Đề xuất để nhóm chốt

**P1 (bài 44) làm EMS mốc**, dùng SOC của mô hình thay cho điện áp ắc quy, cửa sổ SOC và `didt_max` lấy từ config/hybrid.toml (đã có nguồn), các hệ số P/PI và bộ lọc là SIÊU THAM SỐ chọn theo tách băng thông (bus nhanh nhất, FC chậm nhất). Lý do: đúng cấu hình ba nguồn chủ động, các thành phần mô hình đã lấy từ bài này, không cần biết trước nhiệm vụ, và sửa được nguyên nhân cắt ga ở mục 1.

P2 có thể dùng làm phép thử độ nhạy (EMS mốc khác thì kết luận T1–T3 có đổi không). Sau khi chốt: cài dưới dạng lớp mới trong sim/powertrain.py, tùy chọn trong `chay(..., ems=...)`, mặc định giữ `FrequencySplitEMS` cho tới khi nhóm đổi; chạy lại T1 và ghi vào THI_NGHIEM.md.

Cần nhóm trả lời: (1) chọn P1/P2/P3/P4; (2) có cần EMS mốc thứ hai để thử độ nhạy không; (3) khi đổi, có chạy lại toàn bộ T1–T4 không.
