# Các lựa chọn cần nhóm chốt cho mô hình động học

Quy tắc chọn (xem thêm README, mục "Quy tắc chọn mô hình và tham số"):
1. Mỗi lựa chọn phải có **nguồn** đã đọc toàn văn và **lý do** vì sao hợp với bài toán này (máy bay Aerosonde 11 kg, hệ FC + ắc quy + siêu tụ). Không chọn bừa.
2. Nếu các nguồn không đủ để chọn một giá trị, giá trị đó thành **siêu tham số**: ghi khoảng giá trị, lý do của hai đầu khoảng (lấy từ nguồn), và kết quả phải được khảo sát trên cả khoảng chứ không chỉ một điểm.
3. Lựa chọn đã chốt được ghi vào cột "Đã chốt" kèm ngày và người chốt; code và config đổi theo.

Danh mục nguồn: [LITERATURE.md](LITERATURE.md). "BM" = sách Beard & McLain; số bài = số tài liệu của nhóm.

**Lưu ý chung:** không nguồn nào đo servo hay hệ nguồn trên đúng máy bay cỡ 11 kg như Aerosonde. Máy bay gần cỡ nhất có số đo servo là eSPAARO (≈20 kg, sải cánh 3,66 m; Simmons 2023). Hệ nguồn lai đã bay thật gần nhất là Grob G109 6,5 kg (bài 1, 43, 45).

---

## A. Giới hạn góc lệch cánh lái

| Mã | Giá trị | Nguồn | Lý do nên chọn | Điểm yếu |
|---|---|---|---|---|
| A1 | ±25° cho cả 3 cánh lái | Dorobantu 2013 tr.7 (ghi bằng chữ); Murch 2011 (±0,436 rad) | giá trị duy nhất được ghi rõ bằng chữ; hai nguồn độc lập trùng nhau | đo trên UAV 2 kg |
| A2 | cánh liệng ±27° | Simmons 2023 Hình 17 | máy bay gần cỡ nhất (20 kg) | đọc từ đồ thị; không có cánh lái độ cao, hướng |
| A3 | cánh liệng ±25°, cánh lái hướng ±30° | Steffensen 2024 Hình 18–19 | có tách theo từng mặt cánh | đọc từ đồ thị; UAV 1–2 kg |

Nếu không chọn được → **siêu tham số** δ_max ∈ [25°, 30°] (hai đầu là giá trị nhỏ nhất và lớn nhất trong các nguồn trên).

## B. Động học servo và giới hạn tốc độ lệch

| Mã | Mô hình | Giá trị | Nguồn | Lý do nên chọn | Điểm yếu |
|---|---|---|---|---|---|
| B1 | giới hạn tốc độ + trễ thuần | 178 ± 21 độ/s, trễ 0,046 s (khi bay) | Simmons 2023 Bảng 4 | máy bay gần cỡ nhất; đo **khi bay** (có tải khí động); tác giả khuyên dạng này vì servo điện đáp ứng hình thang | chỉ đo cánh liệng; không nêu loại servo |
| B2 | bậc hai + trễ | ω 50,27 rad/s, ζ 0,80, trễ 0,05 s | Dorobantu 2013 tr.18, Bảng 4 | tuyến tính, tiện thiết kế bộ điều khiển; đo khi bay | UAV 2 kg; trễ đã "hấp thụ" giới hạn tốc độ nên **không** có giới hạn tốc độ riêng — không thể hiện được bão hòa tốc độ |
| B3 | bậc hai + trễ theo loại servo | MS320: ω0 46,4 rad/s, ζ 0,77, trễ 0,032 s; M5252H: ω0 88,1, ζ 0,75, 0,028 s | Steffensen 2024 Bảng 3 | đo trực tiếp góc mặt cánh khi bay, có nhiều loại servo | UAV 1–2 kg; không có giới hạn tốc độ (chỉ số không tải của nhà sản xuất) |
| B4 | phi tuyến đầy đủ (trễ chết, bậc nhất, giới hạn gia tốc, tốc độ, khe hở, góc) | 4,3 ms; 25 Hz; 79 540 độ/s²; 1129 độ/s; khe hở 1° | Tang 2021 Bảng 1 | cấu trúc đầy đủ nhất | cánh thử ống khí động, tải gần như bằng 0; giới hạn gia tốc phụ thuộc quán tính của cánh nhỏ đó |
| B1+B3 | phần tuyến tính của B3 + giới hạn tốc độ và trễ của B1 | như trên | Simmons 2023 + Steffensen 2024 | vừa có động học tuyến tính vừa có bão hòa tốc độ đo khi bay | ghép hai nguồn, phải nêu rõ trong bài |

Nếu không chọn được giá trị tốc độ → **siêu tham số** giới hạn tốc độ lệch ∈ [75, 235] độ/s: đầu dưới = quy tắc "giữ dưới 10 % tốc độ không tải" của Steffensen 2024 áp cho servo MS320 (750 độ/s); đầu trên = giá trị trên mặt đất (không tải khí động) của Simmons 2023. Trễ ∈ [0,03; 0,07] s (Steffensen 2024 đến Simmons 2023 trên mặt đất).

Ghi chú: giới hạn tốc độ lệch là đại lượng chính của nghiên cứu, nên dù chọn một giá trị danh định vẫn nên khảo sát độ nhạy theo khoảng trên.

## C. Ga

| Mã | Giá trị | Nguồn | Lý do nên chọn | Điểm yếu |
|---|---|---|---|---|
| C1 | chỉ 0 ≤ δ_t ≤ 1 | BM tr.55 | đúng mô hình gốc | bỏ qua giới hạn tốc độ thay đổi ga có trên máy bay thật |
| C2 | 0 ≤ δ_t ≤ 1 và tốc độ thay đổi ga ≤ 0,3 /s | BM tr.55 + tham số PX4 `FW_THR_SLEW_MAX = 0.3` trong cấu hình PIXHAWK của các chuyến bay HWIL với Grob G109 (bài 43, Phụ lục K, tr. in 226 = tr. PDF 257; bài 43 mục 3.10.2) | giá trị thật trên bộ lái dùng cho UAV FC/ắc quy/SC; bài không nói rõ cấu hình này có giữ nguyên khi bay thật (phụ lục ghi BAT_N_CELLS = 3, khác ắc quy 4S thật) | là tham số cấu hình phần mềm của một chuyến bay, không phải giới hạn vật lý |

## D. Giới hạn tốc độ tăng dòng pin nhiên liệu

| Mã | Giá trị (mỗi stack FLY-150, 10 A định mức) | Nguồn | Lý do nên chọn | Điểm yếu |
|---|---|---|---|---|
| D1 | 0,1 × định mức /s (FLY-150: 1 A/s; H-500: 3,5 A/s) | quy đổi từ 4 A/s cho stack ≈0,5 kW, 12,5 V mà bài 44 trích | stack cỡ công suất gần nhất (0,5 kW) | quy đổi theo dòng định mức là giả thiết |
| D2 | 0,2 × định mức /s (FLY-150: 2 A/s; H-500: 7 A/s) | quy đổi từ ±40 A/s cho hệ 8 kW, 0–200 A của bài 37 (số chỉ có ở Bảng 3; bài không nói ràng buộc này được áp trong bộ tối ưu) | bài duy nhất cho UAV cánh bằng | hệ lớn hơn 13 lần |

Bài 43 (stack FLY-150 thật) không đo giới hạn A/s. Nếu không chọn được → **siêu tham số** ∈ [1, 2] A/s mỗi stack.

**Hiện dùng** (sau khi chốt một stack H-500, định mức 35 A): siêu tham số `didt_max` ∈ [3,5; 7] A/s (= D1…D2 quy cho H-500), danh định 5,25 A/s; xem [config/hybrid.toml](../config/hybrid.toml) và `SIEU_THAM_SO` trong [sim/model.py](../sim/model.py). Khoảng [1, 2] A/s ở trên là cho stack FLY-150, không còn dùng.

## E. Cấu hình hệ nguồn

| Mã | Cấu hình | Nguồn | Lý do nên chọn | Điểm yếu |
|---|---|---|---|---|
| E1 | chủ động hoàn toàn (mỗi nguồn một DC/DC) | bài 11, 13, 44 | có biến điều khiển chia công suất → bài toán tối ưu có nghĩa; giới hạn từng nguồn đặt được độc lập | thêm khối lượng và tổn hao bộ biến đổi (η ≈ 0,95, bài 13, 38); bài 11 nêu hỏng DC/DC là nguyên nhân hỏng chính |
| E2 | thụ động (nối thẳng bus) | bài 1, 43, 45 | đúng phần cứng đã bay thật, có số liệu đối chiếu | không điều khiển được chia công suất → chỉ còn điều khiển bay |
| E3 | bán chủ động (một nguồn có DC/DC) | bài 11 | trung gian về khối lượng và khả năng điều khiển | chưa có bài nào trong danh mục cho số liệu UAV cánh bằng |

## F. Giới hạn bao bay

| Mã | Giá trị | Nguồn | Lý do nên chọn | Điểm yếu |
|---|---|---|---|---|
| F1 | α −5…16°, góc nghiêng ±45°, góc chúc ngóc ±20° | bài 37 Bảng 3 | bài UAV cánh bằng duy nhất có số | không phải Aerosonde |
| F2 | không ràng buộc riêng (chỉ dừng khi \|θ\| > 80°) | BM | không thêm giả thiết | bộ điều khiển có thể đưa máy bay ra ngoài vùng mô hình khí động tin cậy |

Ghi chú: mô hình C_L của BM chuyển sang tấm phẳng quanh α₀ = 0,47 rad (27°), nên F1 (α ≤ 16°) nằm trong vùng tuyến tính.

## G. Gió

| Mã | Giá trị | Nguồn | Lý do |
|---|---|---|---|
| G1 | Dryden độ cao thấp, nhẹ: σ_u = σ_v = 1,06, σ_w = 0,7 m/s; L_u = L_v = 200 m, L_w = 50 m | BM Bảng 4.1 (theo MIL-F-8785C) | trường hợp thường |
| G2 | Dryden độ cao thấp, vừa: σ_u = σ_v = 2,12, σ_w = 1,4 m/s | BM Bảng 4.1 | bài 43 cho thấy gió giật đẩy ga lên 100 % → kịch bản gây bão hòa |
| G1+G2 | cả hai làm hai kịch bản | BM Bảng 4.1 | so sánh được mức nhiễu |

## H. Biểu diễn góc

| Mã | Cách | Nguồn | Lý do nên chọn | Điểm yếu |
|---|---|---|---|---|
| H1 | góc Euler, dừng khi \|θ\| > 80° | BM Eq. 3.13–3.16 | đơn giản, đã chạy | suy biến ở θ = ±90° |
| H2 | quaternion | BM tr.32, 39 (khuyên dùng khi mô phỏng); phương trình ở BM Phụ lục B | không suy biến | cần đọc thêm Phụ lục B |

## I. Khối lượng và quán tính máy bay

| Mã | Giá trị | Nguồn | Lý do nên chọn | Điểm yếu |
|---|---|---|---|---|
| I1 | giữ 11 kg và quán tính BM | BM Bảng E.1 | giữ nguyên bộ tham số đã công bố; coi hệ nguồn lai thay cho động cơ + ắc quy có sẵn | không phản ánh khối lượng hệ nguồn |
| I2 | 11 kg + khối lượng hệ nguồn | khối lượng linh kiện: stack FLY-150 320 g, module SC 279 g (bài 43); ắc quy theo cấu hình chọn | sát thực tế hơn | phần quán tính tăng thêm phải tự tính (vị trí đặt linh kiện), không có nguồn |

Đã chốt I2 với stack H-500 thay cho FLY-150 (cập nhật bảo thủ theo V1.3 thành **21,80 kg** với cận dưới V1.1 20,72 kg ở mục L; khối lượng từng linh kiện ở mục `[mass]` của [config/hybrid.toml](../config/hybrid.toml) và [MODEL.md](MODEL.md) 2.4).

## J. Số stack pin nhiên liệu

Trim của mô hình (do code tạo ra, `results/check.txt`): bay bằng 25 m/s cần 382 W ở động cơ; 30 m/s cần 611 W; leo 8° ở 25 m/s cần 848 W.

| Mã | Tiêu chí | Kết quả | Lý do nên chọn | Điểm yếu |
|---|---|---|---|---|
| J1 | FC đủ cho bay bằng ở vận tốc hành trình, ắc quy + SC cấp phần đỉnh | ở 25 m/s cần (382 + 20) / 0,95 ≈ 423 W → tối thiểu 3 stack (450 W định mức); code hiện dùng 4 (dư ≈40 %, mức dư này chưa có lý do) | cách chọn cỡ của bài 43 (FC cho hành trình, ắc quy cho leo, SC cho quá độ; luận án Hình 4.1) | phụ thuộc vận tốc hành trình chọn |
| J2 | FC đủ cho cả leo 8° ở 25 m/s | (848 + 20) / 0,95 ≈ 914 W → 7 stack (1050 W) | ít phụ thuộc ắc quy | nặng hơn; trái với cách chọn cỡ của bài 43 |

Nếu chưa chốt vận tốc hành trình → **siêu tham số** số stack ∈ {3, 4, 5}.

**Không còn dùng:** bảng J tính theo stack FLY-150 (150 W). Mục này đã được thay bằng lựa chọn đã chốt "Mô hình pin nhiên liệu": một stack Horizon H-500 (`n_par = 1` trong [config/hybrid.toml](../config/hybrid.toml)); câu "code hiện dùng 4" ở J1 không còn đúng. Giữ bảng lại để tham khảo.

## K. Các giá trị THIẾT KẾ còn lại trong config (cần lý do hoặc chuyển thành siêu tham số)

| Tham số | Giá trị hiện tại | Lý do hiện có | Đề xuất xử lý |
|---|---|---|---|
| Điện áp bus V_bus | 44,4 V | bằng V_max của BM để giữ nguyên mô hình động cơ và trim đã công bố | giữ, lý do đủ |
| Ắc quy n_s × n_p | 13s2p cell Tremblay 3,3 V / 2,3 Ah | 13 × 3,3 V ≈ điện áp bus; n_p chưa có lý do | n_p chọn theo công suất đỉnh mà ắc quy phải cấp (từ J) hoặc là siêu tham số {1, 2, 3} |
| Dòng xả tối đa ắc quy | 30,4C (70 A mỗi cell) | datasheet A123 ANR26650M1A | **đã chốt** (xem mục "Đã chốt", dòng K) |
| Cửa sổ SOC | 0,3–0,9 | bài 13 giữ dự trữ 30 %; bài 37 dùng 0,4–0,9; bài 21 dùng 0,6–0,95; TD hợp lệ 0,2–1 | chọn một trong các bài, hoặc siêu tham số SOC_min ∈ [0,3; 0,6] |
| SOC ban đầu | 0,8 | chưa có lý do | đặt bằng SOC_max của cửa sổ chọn (bắt đầu đầy) |
| Số module siêu tụ | 2 nối tiếp | chưa có lý do rõ | bài 43: 1 module (7 F) đủ cho trường hợp gió, 2 module thêm ít; chọn theo năng lượng quá độ cần bù, hoặc siêu tham số {1, 2} |
| Dải giảm dòng siêu tụ dv | 1 V | bài 44 dùng 0,5 V cho dãy 30 V | quy đổi theo tỉ lệ điện áp (≈0,8 V cho 50 V) hoặc giữ 0,5 V như bài 44 |
| Công suất thiết bị điện tử | 20 W | chưa có nguồn | cần nguồn hoặc siêu tham số |
| Hệ số bộ lái tự động mốc | ω_φ 12, ω_θ 15 rad/s, … | đặt cực theo BM Ch. 6 | chỉ dùng cho bộ điều khiển so sánh; ghi rõ cách chọn |
| Quản lý năng lượng mốc | lọc tần số τ_FC 20 s, τ_b 2 s | chưa có nguồn | chỉ là bộ so sánh; thay bằng luật của bài 44 (SC giữ bus, ắc quy giữ SC, FC giữ ắc quy) nếu muốn có nguồn |

## L. Giải quyết 4 tham số treo theo nguyên tắc bảo thủ (21/12/2026)

Theo quy tắc mới từ Issue #1 (bình luận ngày 21/12/2026): khi tài liệu mâu thuẫn hoặc chưa rõ ràng thì không chờ chốt tay mà **tự chọn giá trị bảo thủ (bất lợi hơn cho máy bay) làm mặc định**, đặt giá trị kia làm đầu khoảng và quét như **SIÊU THAM SỐ**.

| Mục | Mặc định mới (bảo thủ) | Khoảng SIÊU THAM SỐ / đối chiếu | Nguồn (trang) & ngữ cảnh | Lý do bảo thủ và vị trí sửa |
|---|---|---|---|---|
| **L1. Lỗi tính trùng `η = 0,95`** | Tính đúng 1 lần `η = 0,95` ở mỗi bộ DC/DC | — (lỗi tài liệu, không phải siêu tham số) | `sim/powertrain.py` (cân bằng bus `< 1e-12 W`), kiểm chứng ở [results/kiem_tra_h500_eta.md](../results/kiem_tra_h500_eta.md) | `docs/MODEL.md` mục 2.4 trước đó chia `η` hai lần (nhầm cột `P_FC,cần` là tải bus rồi nhân `η` lần nữa); đã sửa bảng tách rõ `tải bus [W]` và `FC cần [W]` |
| **L2. Dấu `C_Dδe`** | Dùng `C_D_delta_e · \|δ_e\|` (`longitudinal.cd_de_abs = true`) | `cd_de_abs ∈ {true, false}` (đối chiếu dạng tuyến tính Eq. 4.25) | BM (bản thảo 2/10/2025): **Eq. 4.7** (mục 4.2.1) viết rõ $C_D(\alpha, q, \delta_e) = C_D(\alpha) + C_{D_q}\frac{c}{2V_a}q + C_{D_{\delta_e}}\|\delta_e\|$; Eq. 4.25 và Eq. 5.4–5.6 viết tuyến tính không trị tuyệt đối | Về vật lý, lệch cánh lái về bất kỳ phía nào đều làm tăng lực cản biên dạng; với trim nâng mũi $\delta_e \approx -21{,}5^\circ$ và $C_{D_{\delta_e}} = +0{,}0135 > 0$, dạng có dấu làm giảm lực cản một cách phi vật lý ($\Delta C_D \approx -0{,}0051$). Đổi sang `\|δ_e\|` tăng lực cản thêm $\Delta C_D \approx +0{,}0102$, đẩy công suất động cơ bay bằng ở 25 m/s / 21,80 kg tăng **`+66,6 W`** (`478,6 → 545,2 W`) nên bảo thủ hơn hẳn (`config/aerosonde.toml`, `sim/mav.py`) |
| **L3. Khối lượng H-500** | Stack **3,37 kg** + bộ điều khiển **0,627 kg** → máy bay **21,80 kg**, `k_J = 1,49` | `mass.m_fc_stack ∈ [2,52; 3,37]` kg; `mass.m_fc_ctrl ∈ [0,40; 0,627]` kg; `mass.k_J ∈ [1,0; 1,98]` | Sổ tay `Manual_FCS-C500_V1.3_EN` **tr. PDF 15 (in 12)** ghi stack 3370 g và bộ điều khiển 627 g; sổ tay cũ V1.1 **tr. 15** (và trang bán hàng fuelcellstore) ghi 2520 g và 400 g | V1.3 là bản mới hơn và nặng hơn `+1,077 kg` (bất lợi hơn về dư lượng cánh lái độ cao và công suất bay bằng → bảo thủ hơn). Đưa vào `config/hybrid.toml [mass]` và `SIEU_THAM_SO` ở `sim/model.py` |
| **L4. Ngưỡng dòng H-500** | **30,0 A** (`fuel_cell.i_max_stack = 30.0`, $P_{\mathrm{FC,max}} = 461{,}9\text{ W}$ thực / `438,8 W` bus) | `fuel_cell.i_max_stack ∈ [30,0; 42,0]` A | Sổ tay `Manual_FCS-C500_V1.3_EN`: **tr. PDF 15 (in 12)** ghi định mức `35 A @ 14,4 V (500 W)` và ngắt quá dòng phần cứng `42 A` (ngắt thấp áp `12 V` tương ứng `39,83 A` trên đường U-I số hóa); **tr. PDF 32 (in 29)** bảng xử lý sự cố ghi bộ điều khiển ngắt tải khi dòng `> 30 A set by the controller` (ghi chung cho dãy H-500–H-1000, không phân định rõ liên tục hay đỉnh ngắn hạn) | Vì ngữ cảnh hai trang mâu thuẫn chưa loại trừ được việc bộ điều khiển thật ngắt ở 30 A, chọn **30 A** (bảo thủ nhất, giảm `22,5 W` so với 35 A) làm mặc định trong `config/hybrid.toml` và `sim/fuel_cell.py`, quét `[30, 42] A` như siêu tham số (`sim/model.py`; lưu ý vượt `35,21 A` công suất bắt đầu giảm và từ `39,83 A` vi phạm HỎNG thấp áp `< 12 V`, xem [results/kiem_tra_h500_eta.md](../results/kiem_tra_h500_eta.md)) |

---

## Đã chốt

| Mục | Lựa chọn | Lý do | Ngày | Người chốt |
|---|---|---|---|---|
| Khung máy bay | Aerosonde theo Beard & McLain (11 kg, tham số Bảng E.1/E.2) | khung 6 bậc tự do chuẩn giáo khoa, tham số đầy đủ; cùng cỡ với UAV pin nhiên liệu bay lâu Ion Tiger của NRL (≈16 kg, ≈550 W, bay 26–48 h). Không hệ bay lâu nào công bố đủ cả mô hình bay lẫn mô hình nguồn; hệ của Gong (bài 43) đủ cả hai nhưng chỉ bay khoảng 15–20 phút | 2026-12-12 | trưởng nhóm |
| Cỡ hệ nguồn | loại bay lâu: pin nhiên liệu ≈500–600 W lo toàn bộ bay hành trình, ắc quy + siêu tụ lo phần đỉnh; mô hình pin nhiên liệu cỡ 500 W lấy từ nguồn đo thật (đang tìm) | theo cỡ Ion Tiger; bay bằng 25 m/s cần 382 W ở động cơ (11 kg gốc) | 2026-12-12 | trưởng nhóm |
| Mô hình pin nhiên liệu | một stack Horizon H-500 (P1): đường U-I của sổ tay hãng, nhóm số hóa và khớp | đúng cỡ 500 W; số liệu trong sổ tay tự nhất quán (lưu lượng H2 khớp Faraday); các phương án khác: tham số Processes 2021 chỉ tới 430 W và là stack khác, 4 × FLY-150 là ghép giả định | 2026-12-12 | trưởng nhóm |
| B. Servo cánh lái | B1: giới hạn tốc độ 178 độ/s + trễ 0,046 s (Simmons 2023); góc, tốc độ, trễ là siêu tham số | có bão hòa tốc độ (đối tượng nghiên cứu); đo khi bay trên máy bay gần cỡ nhất; đưa thẳng vào ràng buộc MPC | 2026-12-12 | trưởng nhóm |
| C. Ga | C2: 0–1 và 0,3 /s (SIÊU THAM SỐ [0,3; 0,5] /s) | 0,3 /s theo cấu hình PX4 bài 43; 0,5 /s theo khuyến nghị ESC JETI SPIN tr. PDF 26 (đã chứng minh quán tính cơ không phải nút thắt ở `results/toc_do_ga.md`) | 2026-12-21 | Huy (bảo thủ) |
| E. Cấu hình nguồn | E1: chủ động hoàn toàn | chia công suất thành biến điều khiển; dễ so sánh với bài 13, 19–22, 37, 38, 44 | 2026-12-12 | trưởng nhóm |
| F. Bao bay | F1: α −5…16°, φ ±45°, θ ±20° (bài 37) | chặn bộ điều khiển đẩy máy bay vào vùng gần thất tốc khi cơ cấu chấp hành bão hòa | 2026-12-12 | trưởng nhóm |
| H. Biểu diễn góc | H1: góc Euler | với F1 (θ ≤ 20°) không gần điểm suy biến; ràng buộc viết trực tiếp | 2026-12-12 | trưởng nhóm |
| I & L3. Khối lượng (cập nhật V1.3) | I2 với H-500 V1.3: 11 kg + hệ nguồn 10,80 kg = **21,80 kg**; `m_fc_stack ∈ [2,52; 3,37]`, `m_fc_ctrl ∈ [0,40; 0,627]` kg; `k_J ∈ [1,0; 1,98]` (mặc định 1,49) | sổ tay V1.3 tr. PDF 15 mới hơn và bảo thủ hơn V1.1 (+1,08 kg); giữ cận dưới V1.1 để quét siêu tham số | 2026-12-21 | Huy (theo nguyên tắc bảo thủ, Issue #1) |
| K. Dòng xả tối đa ắc quy | 70 A mỗi cell (30,4C) | datasheet A123 ANR26650M1A; cell của Tremblay–Dessaint khớp datasheet (3,3 V, 2,3 Ah, 10 mΩ) | 2026-12-12 | theo nguồn |
| L2. Dấu lực cản cánh lái độ cao | `C_D_delta_e · \|δ_e\|` (`longitudinal.cd_de_abs = true`) | đúng BM Eq. 4.7 và vật lý (lực cản tăng khi lệch về cả hai phía); đặt `false` để đối chiếu Eq. 4.25 | 2026-12-21 | Huy (theo nguyên tắc bảo thủ, Issue #1) |
| L4. Ngưỡng dòng H-500 | mặc định **30 A**, siêu tham số `[30; 42] A` | bảo thủ theo ngưỡng ngắt bộ ĐK `> 30 A` (V1.3 tr. PDF 32), quét tới định mức 35 A và ngắt quá dòng 42 A (tr. PDF 15) | 2026-12-21 | Huy (theo nguyên tắc bảo thủ, Issue #1) |
| Dư lượng ở 21,80 kg | giữ nguyên (a): không đổi trọng tâm, không thêm stack, không thu nhỏ bình H2; ở 30 A + 21,80 kg (`|δe|`) dải bay bằng chỉ bằng FC rỗng ($V_{\min} > V_{\max,\mathrm{FC}}$), còn ở cận dưới V1.1 20,72 kg / 35 A (sau sửa lỗi tính trùng η) là 22,2–24,2 m/s ([results/kiem_tra_h500_eta.md](../results/kiem_tra_h500_eta.md)) | cập nhật từ quyết định 2026-12-12 sau khi áp tham số bảo thủ L2–L4; số liệu ở `MODEL.md` 2.4 | 2026-12-21 | Huy (cập nhật bảo thủ) |
