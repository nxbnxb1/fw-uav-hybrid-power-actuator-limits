# Giới hạn linh kiện theo datasheet (Issue #1, mục 1)

Mục đích: mỗi giới hạn vật lý của linh kiện có một nguồn (datasheet/sổ tay + trang), hoặc được ghi rõ là **SIÊU THAM SỐ** (khoảng + lý do) khi repo chưa chọn mẫu cụ thể hoặc không tìm được datasheet công khai. Số trong bảng chỉ lấy từ tài liệu đã đọc (danh sách ở cuối). Giá trị máy đọc được: [config/gioi_han.toml](../config/gioi_han.toml). Kiểm tra tự động một lần chạy: [sim/kiem_gioi_han.py](../sim/kiem_gioi_han.py).

"tr. PDF" = số trang của file PDF; "in" = số trang in trên giấy, khi khác nhau.

## 1. Linh kiện đã chọn và trạng thái

| Linh kiện | Mẫu | Ai chọn | Datasheet |
|---|---|---|---|
| Động cơ | AXI 5345/20 | BM Phụ lục E (văn bản) | trang sản phẩm hãng (modelmotors.cz); R = 42 mΩ, i0 = 1,5 A, Kv 145 khớp BM Bảng E.1 |
| Cánh quạt | APC 20x10E | BM Phụ lục E | quy tắc vòng quay APC Rev 5 |
| ESC | **chưa chọn mẫu** | — | đề xuất JETI SPIN 99 pro opto hoặc SPIN 125 pro opto (sổ tay SPIN pro) |
| Servo cánh lái | **chưa chọn mẫu** | — | đề xuất Volz DA 26-30-5024 (Technical Specification Rev B) |
| Pin nhiên liệu | Horizon H-500 | nhóm | sổ tay FCS-C500 (repo trích V1.1; bản đọc được lần này là V1.3) |
| Ắc quy | A123 ANR26650M1A, 13s2p | nhóm | datasheet MD100001-02 (4/2009) |
| Siêu tụ | Yunasko 7 F / 25 V, 2 nối tiếp | nhóm | **không tìm thấy datasheet hãng công khai**; số từ bài 1, 43, 45 |
| Các DC/DC | **chưa chọn mẫu** | — | không có datasheet; hiệu suất 0,95 từ bài 13, 38 |
| Bình H2 | Type III 500 g H2, 5000 psi | theo Ion Tiger | slide NRL 2019 tr.7 (không phải datasheet) |

**Tóm tắt:** 6/9 linh kiện có datasheet/sổ tay của hãng (động cơ, cánh quạt, H-500, A123; ESC và servo là mẫu **đề xuất**, có datasheet). 3/9 không có datasheet: siêu tụ (số từ bài báo), DC/DC và bình H2 (giới hạn là SIÊU THAM SỐ hoặc số từ slide).

## 2. Bảng giới hạn

Cột "config": khóa đã có trong `config/aerosonde.toml` / `config/hybrid.toml` (mô hình dùng), hoặc mục `[[kiem]]` mới trong `config/gioi_han.toml` (chỉ kiểm tra sau khi chạy), hoặc "không" (chưa mô hình hóa).

### 2.1 Động cơ AXI 5345/20 (trang sản phẩm "AXI 5345/20 HD GOLD LINE V3", modelmotors.cz/product/detail/463)

| Đại lượng | Giới hạn | Nguồn | config |
|---|---|---|---|
| Dòng động cơ | 85 A trong 60 s ("Current capacity 85A/60 s") | trang hãng | `gioi_han.toml` kiểm `i_m` ≤ 85 A (hỏng); tùy chọn mô hình `[mo_hinh] i_m_max` |
| Dòng liên tục | hãng **không công bố** → SIÊU THAM SỐ [63, 85] A; 63 = đầu trên dải dòng hiệu suất tối đa "25–63 A (>85 %)" | trang hãng | `gioi_han.toml` cảnh báo `i_m` > 63 A quá 60 s |
| Công suất | 3870 W ("Max power") | trang hãng | `gioi_han.toml` kiểm `P_mot` |
| Số cell | 10–12 Li-Po (≈ 37–44,4 V danh định) | trang hãng | bus 44,4 V = 12 cell (`aerosonde.toml [motor] V_max`) |
| Điện trở, dòng không tải, Kv | 42 mΩ; 1,5 A (không ghi điện áp đo); 145 vòng/phút/V | trang hãng | `R_motor`, `i0`, `K_V` (BM, khớp) |
| Bộ điều khiển hãng gợi ý | bảng "Best Practices": "99A" đến "125A" | trang hãng | — |
| Nhiệt độ cuộn dây / thân động cơ | hãng không cho → **SIÊU THAM SỐ [80; 120] °C**, danh định 100 °C | ước lượng nam châm NdFeB / cách điện | `gioi_han.toml` cảnh báo `T_mot` ≤ 100 °C (`sim/nhiet.py`, `R_th`, `C_th` là SIÊU THAM SỐ) |

### 2.2 Cánh quạt APC 20x10E

| Đại lượng | Giới hạn | Nguồn | config |
|---|---|---|---|
| Vòng quay lớn nhất | 150 000 / 20 in = **7500 vòng/phút = 785,4 rad/s** (nhóm "Thin Electric (E)") | APC Propeller Speed Specification Rev 5 (23/3/2022), tr.1 | `gioi_han.toml` kiểm `Omega` |

### 2.3 ESC: chưa chọn mẫu

Đề xuất (cỡ hợp với AXI 5345/20 ở 12 cell, theo cột bộ điều khiển 99–125 A của hãng động cơ): JETI SPIN 99 pro opto hoặc SPIN 125 pro opto. Sổ tay "SPIN PRO CZ/EN/DE" (jetimodel.com):

| Đại lượng | Giới hạn | Nguồn | config |
|---|---|---|---|
| Dòng liên tục | SPIN 99 opto pro: 90 A; SPIN 125 pro opto: 125 A (trang web hãng ghi SPIN 99 là 99 A, mâu thuẫn) → **SIÊU THAM SỐ [90, 125] A** | sổ tay SPIN pro, tr. PDF 19 (bảng tiếng Anh) | `gioi_han.toml` cảnh báo `i_m` > 90 A |
| Điện áp vào | 12–50 V (bus 44,4 V nằm trong) | như trên | — |
| Thời gian tăng tốc ("Acceleration") | động cơ outrunner lớn ("big reversed motors"): đặt **từ 2 s trở lên** | sổ tay SPIN pro, tr. PDF 26 (in 25) | `gioi_han.toml [ga]` |
| Nhiệt độ | ESC tự ngắt khi vượt nhiệt độ đặt (không cho số) → **SIÊU THAM SỐ [70; 90] °C**, danh định 80 °C | tr. PDF 21, 24 | `gioi_han.toml` cảnh báo `T_esc` ≤ 80 °C (`sim/nhiet.py`, `1 − η_esc`, `R_th`, `C_th` là SIÊU THAM SỐ) |

Ghi chú: dòng định mức ESC thường so với dòng pha động cơ; ở đây kiểm bằng `i_m` (dòng động cơ của mô hình BM), là phía an toàn.

### 2.4 Servo cánh lái: chưa chọn mẫu

Đề xuất: Volz DA 26-30-5024 (servo điện cho UAV, 28 V). "DA 26 Technical Specification", Rev B, tr. PDF 4:

| Đại lượng | Datasheet | Mô hình hiện tại | config |
|---|---|---|---|
| Tốc độ không tải / ở mô men định mức | 290 °/s / 200 °/s | SIÊU THAM SỐ [75, 235] °/s, danh định 178 °/s (Simmons 2023) | `actuators.rate_max_deg_s` (đã có) |
| Hành trình | mặc định ±45°, tiêu chuẩn tối đa ±50° | SIÊU THAM SỐ [25, 30]° (giới hạn mặt cánh, không phải servo) | `actuators.delta_max_deg` (đã có) |
| Mô men | định mức 2,7 N·m, đỉnh 5,0 N·m | **không** (mô hình chưa có mô men bản lề) | không |
| Dòng | định mức 0,8 A, đỉnh 1,3 A ở 28 V | không. Nếu dùng mẫu này: 3 servo × 0,8 A × 28 V ≈ 67 W định mức (≈ 109 W đỉnh), lớn hơn cả 20 W thiết bị điện tử đang tính (`bus.p_avionics`, THIẾT KẾ) | không |
| Điện áp | 28 V định mức, 12–32 V | không | không |
| Nhiệt độ làm việc | −30 … +70 °C | không | không |
| Trễ | datasheet không cho | SIÊU THAM SỐ [0,03; 0,07] s | `actuators.delay_servo` (đã có) |

Kết luận: tốc độ 200 °/s ở mô men định mức nằm trong khoảng siêu tham số [75, 235] đang dùng, nên khoảng hiện tại không mâu thuẫn với một servo UAV có datasheet. Mô men bản lề chưa được kiểm (cần hệ số mô men bản lề, chưa có nguồn).

### 2.5 Pin nhiên liệu Horizon H-500 (sổ tay "Manual_FCS-C500_V1.3_EN", fuelcellstore.com)

| Đại lượng | Giới hạn | Nguồn | config |
|---|---|---|---|
| Dòng định mức | 35 A @ 14,4 V, 500 W | tr. PDF 15 (in 12) | `fuel_cell.i_max_stack = 30` (bảo thủ theo tr. PDF 32; siêu tham số `[30; 42] A`, xem [LUA_CHON.md](LUA_CHON.md) mục L) |
| Ngắt quá dòng | 42 A (tr. PDF 15); nhưng "> 30 A set by the controller" cho H-500 đến H-1000 (tr. PDF 32, in 29) | mâu thuẫn trong sổ tay | mặc định bảo thủ `i_max_stack = 30 A` (quét `[30; 42] A`); `gioi_han.toml`: > 35 A hỏng, > 30 A cảnh báo |
| Ngắt thấp áp | 12 V (tr. PDF 15); trung bình mỗi cell < 0,5 V (tr. PDF 32) | sổ tay | `gioi_han.toml` kiểm `v_fc` ≥ 12 V |
| Tốc độ tăng dòng | sổ tay **không cho** | — | `fuel_cell.didt_max` SIÊU THAM SỐ [3,5; 7] A/s (đã có) |
| Nhiệt độ stack | vận hành 65 °C (tr. PDF 8, in 5); ngắt quá nhiệt 65 °C (tr. PDF 15) | sổ tay | `gioi_han.toml` cảnh báo `T_fc` ≤ 65 °C (`sim/nhiet.py`; `R_th_fc` SIÊU THAM SỐ, `τ_fc ∈ [91; 191] s` Donateo 2026b) |
| Nhiệt độ môi trường | 5–30 °C (tr. PDF 15); không khởi động được nếu > 45 °C (tr. PDF 32) | sổ tay | đầu vào `T_amb` của `sim/nhiet.py` (danh định 25 °C, đầu xấu 30 °C) |
| Áp suất H2 vào | 0,55–0,65 bar (V1.3, tr. PDF 15); trang bán hàng fuelcellstore ghi 0,45–0,55 bar | sổ tay / web | không |
| Khởi động | ≤ 30 s | tr. PDF 15 | không |
| Ngắn mạch SCU | 100 ms mỗi 10 s | tr. PDF 27 (in 24) | không (MODEL.md 3.2) |

**Đã xử lý theo nguyên tắc bảo thủ (21/12/2026, [LUA_CHON.md](LUA_CHON.md) mục L):** bản V1.3 mới hơn ghi khối lượng stack 3370 g và bộ điều khiển 627 g (tr. PDF 15), nặng hơn `+1,077 kg` so với V1.1 (2520 g / 400 g). Repo đã chọn mặc định bảo thủ **3,37 kg / 0,627 kg** (tổng máy bay **21,80 kg**, `k_J = 1,49`) và giữ số V1.1 (2,52 kg / 0,40 kg → 20,72 kg) làm cận dưới siêu tham số.

### 2.5b Pin nhiên liệu của bộ A và bộ B

Mục 2.5 là linh kiện của máy bay gốc. Các thí nghiệm từ 22/12/2026 dùng bộ A và bộ B ([KE_HOACH.md](KE_HOACH.md) mục 1), nên bộ kiểm so mỗi máy bay với đúng datasheet của nó: khóa `bo` trong `gioi_han.toml`, tham số `bo=` của `kiem()`.

| Bộ | Đại lượng | Giới hạn | Nguồn | config |
|---|---|---|---|---|
| A, IE-SOAR 800 W | Công suất đầu ra | 800 W, bằng 18,02 A ở 44,4 V | datasheet IE-SOAR 800 W Gen2, 12/2025; hãng cho công suất đã ổn áp nên 44,4 V là lựa chọn của mô hình | `i_fc` ≤ 18,019 A (hỏng) |
| B, Aerostak 500 | Công suất, dòng | 500 W; 0–20 A. Tại 28 V, 500 W bằng 17,86 A | brochure Aerostak, 2022 | `i_fc` ≤ 17,858 A (hỏng) |
| B, Aerostak 500 | Điện áp | 28,0–42,8 V | brochure Aerostak, 2022 | `v_fc` ≥ 28 V (hỏng) |
| A, B | H₂ trong bình 3 L / 300 bar | khoảng 60 g | nhóm tính: 3 L × khoảng 20 g/L | `m_h2` ≤ 0,060 kg (cảnh báo, vì số cell để đếm H₂ là giả định) |

### 2.6 Ắc quy A123 ANR26650M1A (datasheet MD100001-02, 4/2009, 1 trang)

| Đại lượng (mỗi cell) | Giới hạn | config |
|---|---|---|
| Dòng xả liên tục | 70 A | `battery.i_dis_max_C = 30.4` (đã có) + `gioi_han.toml` |
| Dòng xả xung 10 s | 120 A | `gioi_han.toml` |
| Dòng sạc | chuẩn 3 A (CCCV đến 3,6 V, 45 phút); nhanh 10 A (15 phút) | `battery.i_chg_max_C = 2.0` (= 4,6 A, từ bài 19, 21, 22; nằm giữa 3 A và 10 A) và `battery.v_chg_max_cell = 3.6` (sạc giữ áp: gần đầy thì giảm dòng; thêm 23/12/2026) + `gioi_han.toml` ≥ −10 A |
| Điện áp cắt xung | 3,8 V (sạc) đến 1,6 V (xả) | `gioi_han.toml` kiểm `v_b_cell` |
| Nhiệt độ làm việc | −30 … +60 °C | `gioi_han.toml` cảnh báo `T_bat` ∈ [−30; +60] °C (`sim/nhiet.py`, `R_th`, `C_th` là SIÊU THAM SỐ) |
| Khối lượng | 70 g | `mass.m_cell` (đã có) |

### 2.7 Siêu tụ Yunasko 7 F / 25 V

Không tìm thấy datasheet hãng công khai (tìm 17/12/2026). Giới hạn lấy từ bài 1 (đo trên phần cứng thật) và bài 43, 45:

| Đại lượng | Giới hạn | Nguồn | config |
|---|---|---|---|
| Điện áp module | 25 V | bài 1, 43, 45 | `supercap.V_mod` (đã có) |
| Dòng xung | 50 A | bài 1, 43, 45 | `supercap.I_burst` (đã có) + `gioi_han.toml` |
| Dòng liên tục | 10 A; độ dài xung 50 A không được nêu | bài 1 | `gioi_han.toml` (cảnh báo) |
| Điện áp dưới | V_max/2 | bài 44 Eq. 4 | `supercap.v_min_frac` (đã có) |

### 2.8 Các bộ DC/DC: chưa chọn mẫu

Không có datasheet; không đề xuất mẫu vì chưa đọc datasheet nào. Hiệu suất 0,95 (bài 13: > 95 %; bài 38: 95,76 %) đã ở `bus.eta_conv`. Giới hạn công suất định mức mỗi bộ = **SIÊU THAM SỐ**, phải ≥ công suất lớn nhất của nguồn nó nối: FC ≥ 500 W; ắc quy ≥ 26 cell × 70 A × điện áp cell (giới hạn bởi cell, không bởi bộ biến đổi trong mô hình hiện tại); SC ≥ 2 × 25 V × 50 A. Mô hình hiện coi DC/DC không giới hạn công suất (giới hạn nằm ở nguồn). Nhiệt độ: không.

### 2.9 Bình H2

| Đại lượng | Giới hạn | Nguồn | config |
|---|---|---|---|
| Lượng H2 | 500 g ở 5000 psi (Type III, 3,8 kg kể cả H2) | slide NRL 2019 tr.7 (không phải datasheet bình) | `gioi_han.toml` kiểm `m_h2` ≤ 0,5 kg |
| Áp suất ra (sau van giảm áp) | 0,55–0,65 bar cho H-500 | sổ tay H-500 V1.3 tr. PDF 15 | không |

## 3. Giới hạn tốc độ ga vật lý

- **Hiện tại:** 0,3 /s = tham số **phần mềm** PX4 `FW_THR_SLEW_MAX` (bài 43 Phụ lục K tr. in 226), không phải giới hạn vật lý.
- **ESC:** sổ tay JETI SPIN pro (tr. PDF 26, in 25) khuyên đặt thời gian tăng tốc ≥ 2 s cho outrunner lớn, ví dụ trong sổ tay hiểu "từ 0 đến 100 %". AXI 5345 là outrunner lớn → tốc độ ga phía ESC ≤ **0,5 /s**. Đây vẫn là một cài đặt của ESC (khuyến nghị của hãng để bảo vệ), nhưng gắn với phần cứng.
- **Động cơ – cánh quạt (kiểm chứng định lượng ở [results/toc_do_ga.md](../results/toc_do_ga.md)):** tích phân phương trình quay $J_{\text{rot}}\,d\Omega/dt = Q_m - Q_p$ trên toàn khoảng **SIÊU THAM SỐ** $J_{\text{rot}} \in [10^{-4}; 3,5\times 10^{-3}]\text{ kg}\cdot\text{m}^2$ cho thấy ngay cả khi kẹp dòng động cơ tại giới hạn datasheet 85 A, tốc độ tăng ga cơ học tương đương đạt **2,1–55,7 /s** (nhanh hơn 4–100 lần khuyến nghị 0,5 /s của ESC) → **quán tính cơ không phải nút cổ chai**, mà **ESC là nút cổ chai phần cứng** bảo vệ đồng bộ và ngăn xung dòng > 220 A.
- **Nguồn:** tốc độ tăng dòng FC ≤ 3,5–7 A/s (SIÊU THAM SỐ, mô hình đã có) nhưng ắc quy (2 × 70 A liên tục) và SC (50 A) cấp phần quá độ; giới hạn nguồn đã đi vào mô hình qua "ga bị cắt do nguồn" (biên độ công suất), không tạo thêm giới hạn tốc độ ga.
- **Kết luận:** giới hạn tốc độ ga = **SIÊU THAM SỐ [0,3; 0,5] /s** (`gioi_han.toml [ga] throttle_slew_khoang`): 0,3 = cài đặt PX4 đã bay (bài 43); 0,5 = khuyến nghị ESC cho outrunner lớn. Quét độ nhạy vòng kín trên `[0,3; 1,0] /s` ([scripts/nhay_toc_do_ga.py](../scripts/nhay_toc_do_ga.py)) đạt **0/36 lần HỎNG** datasheet; giá trị danh định giữ 0,3 để bảo toàn đối chiếu kết quả cũ.

## 4. Giới hạn đã mô hình hóa, kiểm tra tự động và phần còn mở

| Giới hạn | Cách xử lý |
|---|---|
| Dòng động cơ / ESC | thêm **tùy chọn** cắt ga theo dòng: `HybridUAV(..., gioi_han_dong=True)` hoặc `[mo_hinh] gioi_han_dong_dong_co = true`; mặc định tắt |
| Vòng quay cánh quạt, công suất động cơ, điện áp FC, dòng/điện áp cell, dòng SC, lượng H2 | **kiểm tra tự động sau khi chạy** (`sim/kiem_gioi_han.py`), đã gắn vào hầu hết script bay vòng kín (`run_check`, `T1`, `T2`, `T4`, `thu_gio`, `thu_gio_do`, `thu_gio_p2`, `thu_gio_tan_cao`, `so_sanh_y_tuong`, `kiem_nhiem_vu_chuan`, `nhay_toc_do_ga`, `kiem_tra_h500_eta`, `kiem_tra_nhiet_va_gioi_han`, `chan_doan_kp_theta`, `ai_sinh_du_lieu`, `ai_so_sanh`, `ai_chon_C_rieng`, `ai_v3_chay`, `so_sanh_bo_linh_kien`, `bang_chung_gioi_han`, `chung_minh_hong`, và `so_sanh_phuong_phap` qua `sim/duong_bay.py`: 4160 chuyến đủ giới hạn, không chuyến nào vượt mức hỏng). Chưa gắn: `do_ben_giu_do_cao`, `doi_chung_gioi_han`, `so_sanh_giu_do_cao`, `ham_mo_ta_T3` |
| Nhiệt độ (stack H-500, cell A123, động cơ AXI, ESC) | **mô hình nhiệt tập trung bậc nhất** ở [sim/nhiet.py](../sim/nhiet.py) (`HybridUAV(..., mo_hinh_nhiet=True)` hoặc hậu kiểm `mo_phong_nhiet_tu_log(L)`), kiểm tra ở mức `canh_bao` trong `config/gioi_han.toml` (vì `R_th, C_th` là siêu tham số); kết quả 4 kịch bản ở [results/nhiet.md](../results/nhiet.md) |
| Mô men bản lề servo, áp suất H2, nhiệt DC/DC và siêu tụ | chưa mô hình hóa (chưa có hệ số mô men bản lề và datasheet nhiệt DC/DC, Yunasko); ghi rõ để biết |

## 5. Nguồn mới cần thêm vào LITERATURE.md

| Mã đề xuất | Tài liệu | Nơi lấy | Đã đọc |
|---|---|---|---|
| AXI 5345/20 | Model Motors, trang sản phẩm "AXI 5345/20 HD GOLD LINE V3" | modelmotors.cz/product/detail/463/ (bản lưu 7/10/2026) | toàn trang |
| APC RPM | Landing Products / APC Propellers, "APC Propeller Speed Specification", Rev 5, 23/3/2022, 1 trang | apcprop.com/wp-content/uploads/2022/03/APC-Propeller-RPM-Limits-rev5.pdf | toàn văn |
| JETI SPIN | JETI model, sổ tay "SPIN PRO CZ/EN/DE" (48 trang) | jetimodel.com/uloz/5b108db9-3a62-49f2-9409-7840fc39f84f.pdf | phần tiếng Anh (bảng thông số, menu) |
| Volz DA 26 | Volz Servos, "DA 26 Technical Specification, DA 26-30-5024", Rev B, 27 trang | unmannedsystemstechnology.com/wp-content/uploads/2016/01/DA-26-Datasheet.pdf | tr. 1–5 (thông số) |
| H-500 V1.3 | Horizon, "Manual_FCS-C500_V1.3_EN" (36 trang) | fuelcellstore.com/manuals/horiozon-educational-500watt-user-manual.pdf | toàn văn (bản văn bản) |

A123 2009, H-500 V1.1, NRL 2019, bài 1, 13, 38, 43, 44 đã có trong LITERATURE.md.

## 6. Kết quả kiểm tra nhiệm vụ chuẩn

Tạo bởi `python3 scripts/kiem_nhiem_vu_chuan.py` (đầy đủ ở [results/gioi_han.md](../results/gioi_han.md)): nhiệm vụ chuẩn của `sim/kich_ban.py` (cấu hình bảo thủ mới **21,80 kg, 30 A, `C_Dδe·|δe|`**, EMS chia tần số tạm thời, không gió), 5 lần chạy.

| lần chạy | mất kiểm soát (s) | HỎNG | cảnh báo | i_m max (A) | Omega max (rad/s) | P_mot max (W) | i_fc max (A) | v_fc min (V) | i_b cell max/min (A) | v_b cell min/max (V) | |i_sc| max (A) | H2 (g) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| danh định | - | 0 | 1 | 32.5 | 659 | 1441 | 30.0 | 16.04 | 12.0 / 0.0 | 3.214 / 3.362 | 14.5 | 1.50 |
| servo chậm 75 độ/s, trễ 0,07 s | - | 0 | 1 | 32.5 | 659 | 1441 | 30.0 | 16.04 | 12.0 / 0.0 | 3.214 / 3.362 | 15.1 | 1.50 |
| servo nhanh 235 độ/s, trễ 0,03 s | - | 0 | 1 | 32.5 | 656 | 1441 | 30.0 | 16.04 | 12.0 / 0.0 | 3.214 / 3.362 | 14.5 | 1.50 |
| tốc độ ga 0,5 /s (ESC) | - | 0 | 1 | 32.5 | 659 | 1441 | 30.0 | 16.04 | 12.0 / 0.0 | 3.214 / 3.362 | 14.5 | 1.50 |
| danh định + giới hạn dòng động cơ 85 A bật | - | 0 | 1 | 32.5 | 659 | 1441 | 30.0 | 16.04 | 12.0 / 0.0 | 3.214 / 3.362 | 14.5 | 1.50 |

**Kết luận:**
- **Không lần chạy nào vượt giới hạn mức "hỏng"**: dòng động cơ lớn nhất 32,5 A (< 85 A), vòng quay 659 rad/s ≈ 6290 vòng/phút (< 7500 của APC), công suất động cơ 1441 W (< 3870 W), dòng/điện áp cell A123, dòng SC (< 50 A), lượng H2 (1,50 g / 500 g) đều trong giới hạn. Giới hạn dòng động cơ tùy chọn (85 A) không bao giờ tác động ở nhiệm vụ này (kết quả trùng lần danh định).
- **Cảnh báo 1 (đã xử lý bảo thủ):** sau khi hạ mặc định `fuel_cell.i_max_stack = 30 A` (theo V1.3 tr. PDF 32; siêu tham số `[30; 42] A`), cảnh báo `i_fc > 30 A` biến mất (`i_fc max = 30,0 A`, `v_fc min = 16,04 V`). Tuy vậy, ở cấu hình 21,80 kg và 30 A, một stack H-500 (tối đa 461,9 W / 438,9 W bus) không đủ duy trì bay bằng một mình ở mọi tốc độ (cần ắc quy bù liên tục).
- **Cảnh báo 2 (duy nhất còn lại):** dòng SC vượt 10 A (dòng liên tục, bài 1) tổng `1,73–2,49 s`, đoạn dài nhất `1,73–1,88 s`, đỉnh `14,5–15,1 A`: nằm trong mức xung 50 A, nhưng độ dài xung cho phép không có nguồn.
- **Kiểm tra nhiệt độ (mô hình `sim/nhiet.py`, [results/nhiet.md](../results/nhiet.md)):** ở điều kiện danh định ($25\,^\circ\mathrm{C}$), cả 4 linh kiện đều dưới giới hạn; ở đầu trên nhiệt độ môi trường ($30\,^\circ\mathrm{C}$) kèm tản nhiệt kém ($R_{\text{th,fc}} = 0,085\text{ K/W}$), stack H-500 có nguy cơ vượt ngưỡng ngắt $65\,^\circ\mathrm{C}$ khi chạy sát dòng tối đa kéo dài. Động cơ, ESC và cell A123 còn biên nhiệt rất rộng.
- Còn mở (chưa mô hình hóa): mô men bản lề servo, áp suất H2, nhiệt DC/DC và siêu tụ.
