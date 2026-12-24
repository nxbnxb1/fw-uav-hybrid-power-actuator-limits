# Thí nghiệm chứng minh: chạm giới hạn cơ cấu chấp hành gây hại

Luận điểm của nhóm: khi bộ điều khiển phản hồi không biết trước giới hạn mà xuất lệnh vượt giới hạn, tín hiệu thật khác tín hiệu bộ điều khiển "nghĩ", dẫn tới suy giảm chất lượng, dao động, mất độ cao, ra ngoài bao bay hoặc vi phạm giới hạn nguồn; lập quỹ đạo và dự đoán để không chạm giới hạn tránh được điều này mà vẫn giữ chất lượng.

Mã chung: [sim/kich_ban.py](../sim/kich_ban.py) (nhiệm vụ, chỉ tiêu). Bộ điều khiển mốc: BM Ch. 6 có chống bão hòa tích phân ([sim/autopilot.py](../sim/autopilot.py)).

## T1: cùng bộ điều khiển, thêm dần từng giới hạn ([scripts/thi_nghiem_T1.py](../scripts/thi_nghiem_T1.py))

Biến thể: V0 lý tưởng → V1 +góc 27,5° → V2 +tốc độ 178 °/s → V3 +trễ 0,046 s → V4 +tốc độ ga 0,3/s → V5 +nguồn cắt ga.

Kết quả lần chạy đầu (bộ mốc ω_n = 15 rad/s, nhiệm vụ chuẩn; [results/T1_wn15.md](../results/T1_wn15.md), [results/check_wn15.txt](../results/check_wn15.txt), **không còn dùng**):
- Dao động tự duy trì chỉ xuất hiện khi thêm **trễ** (V3), không phải khi thêm giới hạn góc hay tốc độ (V1, V2 gần như trùng V0).
- Chạy thêm "chỉ trễ, không giới hạn": dao động lớn dần không chặn (lệnh cánh lái tới hàng trăm độ). Phân tích tần số: vòng góc chúc ngóc có dự trữ pha −1°, dự trữ biên độ −0,1 dB ở 30 m/s (19°, 3,1 dB ở 25 m/s).
- **Kết luận:** dao động trong scripts/run_check.py là do bộ mốc chỉnh quá gắt so với trễ servo, giới hạn chỉ chặn biên độ. Không dùng làm bằng chứng.

Với ω_n = 9 rad/s (dự trữ ≥ 51°, ≥ 6,8 dB trong 22,3–30 m/s ở trễ 0,046 s): nhiệm vụ chuẩn gần như không chạm giới hạn cánh lái (0,03 s ở giới hạn tốc độ); chỉ có ga bị nguồn cắt 37,6 s khi leo.

Thử nhanh quét lệnh (ω_n = 9, 80 s, chưa có gió): giảm lệnh tốc độ từ 25 xuống 22 m/s làm cánh lái độ cao nằm ở giới hạn khoảng 41–44 s và máy bay mất khoảng 66 m độ cao (trim ở 22 m/s cần −28,2°, vượt 27,5°); lệnh leo 100–200 m ở 25 m/s làm ga bị nguồn cắt 37–51 s.

**Kết quả hiện hành (ω_n = 9 rad/s, không gió; [results/T1.md](../results/T1.md), [results/check.txt](../results/check.txt)).** Chạy `python scripts/thi_nghiem_T1.py` (mặc định ω_n = 9; `--wn 15` tái tạo bản cũ vào file `_wn15`). Với cả lệnh bậc và lệnh dốc, V0–V5 không có dao động tự duy trì (dao động độ cao đỉnh-đỉnh đoạn 110–140 s: 1,73–1,94 m với lệnh bậc, 1,66–2,01 m với lệnh dốc), không chạm giới hạn góc cánh lái độ cao, ≤ 0,03 s ở giới hạn tốc độ. Khác biệt lớn nhất giữa các biến thể nằm ở V5 (nguồn cắt ga): 37,57 s với lệnh bậc, 18,17 s với lệnh dốc; phần lớn do bộ quản lý năng lượng tạm (xem [PHUONG_AN_EMS.md](PHUONG_AN_EMS.md) mục 1). Như vậy với bộ mốc ổn định và không gió, nhiệm vụ chuẩn **chưa** cho bằng chứng chạm giới hạn cánh lái gây hại; cần lệnh hung hăng hơn (T2) hoặc gió (T4).

**Chỉ tiêu sai số.** Lệnh bậc 100 m làm RMS sai số độ cao ≈ 26 m ngay cả ở V0 lý tưởng (máy bay không thể leo 100 m tức thời), nên chỉ tiêu này không phản ánh giới hạn. Đã thêm lệnh dốc `lenh_doc` trong [sim/kich_ban.py](../sim/kich_ban.py) (giữ `lenh_chuan`): độ cao tăng 1,5 m/s, SIÊU THAM SỐ khoảng 1,0–2,0 m/s, bằng một nửa tốc độ leo lớn nhất 3,01 m/s ở 25 m/s với ga = 1 ([results/kha_nang_leo.md](../results/kha_nang_leo.md), tạo bởi [scripts/kha_nang_leo.py](../scripts/kha_nang_leo.py)); tốc độ và hướng giữ bậc để đoạn 110–140 s vẫn có lệnh không đổi.

| RMS sai số độ cao (m) | V0 | V3 +trễ | V5 +nguồn |
|---|---|---|---|
| (a) chạy lệnh bậc, chấm so với lệnh bậc (cách cũ) | 25,76 | 25,80 | 26,75 |
| (b) chạy lệnh bậc, chấm so với lệnh dốc | 15,36 | 15,32 | 10,70 |
| (c) chạy lệnh dốc, chấm so với lệnh dốc | 0,81 | 0,90 | 0,93 |

Đề xuất dùng (c) làm chỉ tiêu chính của T1–T4; (b) vẫn 10–15 m vì máy bay bay theo lệnh bậc khác quỹ đạo dốc, nên chỉ đổi cách chấm mà giữ lệnh bậc là không đủ. Bảng đầy đủ (cả RMS tốc độ: 0,73–0,99 m/s bậc, 0,61–0,70 m/s dốc) ở results/T1.md.

**Chưa chốt:** cách chỉnh bộ mốc (ω_n cố định theo dự trữ ổn định, hay lập lịch hệ số theo tốc độ; với trễ 0,07 s ở đầu khoảng siêu tham số, không có ω_n cố định nào đạt cả 45° và 6 dB ở 30 m/s), mức gió giật và EMS mốc. T1 sẽ chạy lại lần nữa sau khi chốt.

Bổ sung 13/12/2026: so sánh hệ số cố định với lập lịch kiểu PX4 trên lưới tốc độ × trễ ở [results/du_tru_on_dinh.md](../results/du_tru_on_dinh.md) (tạo bởi [scripts/du_tru_on_dinh.py](../scripts/du_tru_on_dinh.py)); phương án bộ mốc ở [PHUONG_AN_DIEU_KHIEN.md](PHUONG_AN_DIEU_KHIEN.md).

## Nhật ký vòng thử

### Vòng 17/12/2026 (Issue #1 mục 2, nhánh `huy/sua-mo-hinh-muc-2`)
- **Đã thử:** (1) chạy lại scripts/run_check.py và T1 với ω_n = 9 rad/s, giữ bản ω_n = 15 dưới tên `_wn15`; (2) thêm lệnh dốc khả thi và so ba cách chấm sai số độ cao; (3) đọc tóm tắt bài 11, 12, 13, 22, 38, 44 để viết [PHUONG_AN_EMS.md](PHUONG_AN_EMS.md).
- **Kết quả:** với ω_n = 9, kiểm tra không còn chạm giới hạn góc cánh lái độ cao (cũ 86,15 s) và góc tấn không ra ngoài bao bay (cũ 2,03 s); T1 không còn dao động tự duy trì ở V3–V5. RMS sai số độ cao giảm từ 25,76–26,75 m (lệnh bậc) xuống 0,81–0,93 m (lệnh dốc). Ga vẫn bị nguồn cắt 18,17 s ngay cả với lệnh dốc 1,5 m/s (cần 850 W), do EMS tạm.
- **Sửa tiếp:** nhóm chốt EMS mốc (đề xuất P1, bài 44) rồi cài dạng tùy chọn và chạy lại T1; chốt mức gió và chạy T1 có gió; dùng lệnh dốc (c) cho T2–T4; kiểm tra lại tốc độ leo khi đổi EMS (giới hạn công suất có thể thấp hơn trim ga = 1).

### Vòng 21/12/2026 (hoàn thiện các ô còn lại của Issue #1, nhánh `huy/hoan-thien-issue-1`)
- **Đã thử:**
  1. Gắn tự động `sim.kiem_gioi_han.kiem` vào toàn bộ các script thí nghiệm vòng kín (`run_check`, `thi_nghiem_T1`, `thu_gio`, `thu_gio_do`, `thu_gio_p2`, `thi_nghiem_T2`, `sim/monte_carlo.py`, `thi_nghiem_T4`, `ai_so_sanh`, `ai_chon_C_rieng`, `ai_v3_chay`, `nhay_toc_do_ga`, `thu_gio_tan_cao`, `chan_doan_kp_theta`, `kiem_tra_nhiet_va_gioi_han`).
  2. Xây dựng mô hình nhiệt bậc nhất (`sim/nhiet.py`, 4 quy tắc nhiệt `[[kiem]]` trong `config/gioi_han.toml`) và chạy 4 kịch bản nhiệt ([results/nhiet.md](../results/nhiet.md)).
  3. Khảo sát vật lý tốc độ thay đổi ga ([scripts/nhay_toc_do_ga.py](../scripts/nhay_toc_do_ga.py), [results/toc_do_ga.md](../results/toc_do_ga.md)): chứng minh nút thắt thực là ESC JETI SPIN (`0,5 /s`), không phải quán tính cơ khí cánh quạt (`2,1–55,7 /s`), với 0/36 lần HỎNG trên `[0,3; 1,0] /s`.
  4. Chẩn đoán định lượng lỗi đảo dấu `kp_θ` ([scripts/chan_doan_kp_theta.py](../scripts/chan_doan_kp_theta.py), [results/chan_doan_kp_theta.md](../results/chan_doan_kp_theta.md)) và bổ sung tùy chọn tự bảo vệ `tu_bao_ve_wn=True` trong `sim/autopilot.py`.
  5. Kiểm chứng công thức H-500 và hệ số `η` ([scripts/kiem_tra_h500_eta.py](../scripts/kiem_tra_h500_eta.py), [results/kiem_tra_h500_eta.md](../results/kiem_tra_h500_eta.md)), sửa `docs/MODEL.md` §2.4, sửa `reset()` thiếu `p_avionics` và lỗi đơn điệu `FuelCell` khi `i_max_stack > 35,21 A`.
  6. Khảo sát gió tần cao × tốc độ ga ([scripts/thu_gio_tan_cao.py](../scripts/thu_gio_tan_cao.py), [results/gio_tan_cao.md](../results/gio_tan_cao.md)): 0/50 lần HỎNG.
  7. Cài đặt 3 phương án EMS bài báo (`sim/ems_moi.py`: P1 bài 44, P2 bài 13, P3 bài 38) và mở rộng kiểm định ghép cặp thêm 7 ý tưởng trong `y_tuong/` (xem [Y_TUONG.md](Y_TUONG.md) và [bao_cao/2026-12-21.md](bao_cao/2026-12-21.md)).
- **Kết quả:** 0 lần HỎNG datasheet trên toàn bộ các kịch bản chuẩn và quét tham số; H-500 là linh kiện duy nhất có nguy cơ quá nhiệt 65 °C ở đầu xấu siêu tham số nhiệt (`T_amb = 30 °C`, `R_th_fc = 0,085 K/W`, vượt ở `102,69 s`).

### Vòng 22/12/2026 (bổ sung Issue #1 ngày 21/12: tham số bảo thủ & chứng minh bộ thông thường HỎNG, nhánh `huy/tham-so-bao-thu-va-chung-minh-hong`)
- **Tham số bảo thủ ([LUA_CHON.md](LUA_CHON.md) mục L):** sửa dấu lực cản `C_Dδe·|δe|` (`cd_de_abs = true`, BM Eq. 4.7), cập nhật khối lượng H-500 theo sổ tay V1.3 mới hơn (`3,37 kg` stack + `0,627 kg` bộ điều khiển → máy bay `21,80 kg`, `k_J = 1,49`; V1.1 làm cận dưới siêu tham số), hạ giới hạn dòng H-500 mặc định xuống `30 A` (tr. PDF 32; siêu tham số `[30; 42] A`).
- **Chứng minh Luận điểm A ([scripts/chung_minh_hong.py](../scripts/chung_minh_hong.py), [results/chung_minh_hong.md](../results/chung_minh_hong.md)):** xây dựng 3 bộ điều khiển thông thường chuẩn hóa trong [sim/bo_dieu_khien_chuan.py](../sim/bo_dieu_khien_chuan.py) (`BM Ch. 6 ωn = 9`, `kiểu PX4 TECS + L1 + lập lịch (25/V)²`, và `MPC tuyến tính chân trời hữu hạn không ràng buộc`), quét độc lập 6 trục điều kiện khó (gió mạnh + giật `1 − cos`, rẽ chữ Z liên tiếp, leo gắt, trễ servo lớn, tăng khối lượng, nguồn sát trần) trên 5 seed gió (588 lượt mô phỏng), chấm theo 5 tiêu chí HỎNG định nghĩa trước (không loại lần bay hỏng khỏi thống kê).
- **Kết quả:** cả 3 bộ điều khiển đều đạt 0 % hỏng ở điều kiện nhẹ/danh định nhưng **đều hỏng tới 100 % trên cả 6/6 trục** khi đẩy điều kiện khó lên: gió mạnh (`1,5–2,0× mil_vua`), rẽ chữ Z (`60°` cho BM/MPC, `90°` cho PX4 L1), leo gắt (`2,0–2,5 m/s`), trễ servo (`0,16 s` BM, `0,22 s` PX4, `0,22–0,30 s` MPC), tải nặng (`+4…+6 kg` BM, `+6…+8 kg` PX4/MPC), nguồn sát trần (`15 A / SOC₀ 0,315` cho cả 3 bộ). Đã đăng ký `chung_minh_hong` vào [scripts/ci.py](../scripts/ci.py) để chạy tự động trên GitHub Actions. (Kết quả này thuộc bản cũ H-500, 21,80 kg, đã được thay bằng bản 336 lượt trên bộ A 16,65 kg; file kết quả hiện tại không còn các số này.)

Các bản nháp sau đã gộp vào `main` ngày 19/12/2026: T2 đường liều–đáp ứng ([results/T2.md](../results/T2.md)), T3 hàm mô tả vòng chúc ngóc ([results/T3.md](../results/T3.md)), T4 khung Monte Carlo ([results/T4.md](../results/T4.md), mới chạy thử 16 mẫu), gió P2 với σ, L của Dryden là siêu tham số ([results/gio_p2.md](../results/gio_p2.md)), dư lượng cánh lái độ cao và cỡ pin nhiên liệu ([results/du_luong_canh_lai.md](../results/du_luong_canh_lai.md)).

### Vòng 22/12/2026 (chọn bộ linh kiện, nhánh `thu/bo-linh-kien`)
- **Đã thử:** bộ A, B với hai khối lượng và bộ cũ, 3 bài bay × 3 mức khó × 4 điều kiện gió ([results/bo_linh_kien.md](../results/bo_linh_kien.md)); rồi bay lại bộ A ở hai mức khó và bỏ từng giới hạn ([results/doi_chung_gioi_han.md](../results/doi_chung_gioi_han.md)).
- **Kết quả:** chọn bộ A, 16,65 kg. Trong 13 lần thất bại của A ở hai mức khó, bỏ hết giới hạn linh kiện chỉ hết 2 lần (do trần ga); 11 lần còn lại do vòng độ cao của bộ lái BM.
- **Sửa tiếp:** thay hoặc sửa vòng độ cao trước khi so các phương pháp; mọi khẳng định "giới hạn gây thất bại" phải có đối chứng bỏ giới hạn; thử nguồn bằng chuyến bay dài, ắc quy vơi. Chi tiết: [KE_HOACH.md](KE_HOACH.md) mục 1.

### Vòng 22/12/2026 (giữ độ cao, nhánh `thu/giu-do-cao`)
- **Đã thử:** BM hiện tại, BM + bù khi rẽ, thêm tích phân, ba bản TECS, LQI ([GIU_DO_CAO.md](GIU_DO_CAO.md), [results/giu_do_cao/](../results/giu_do_cao/)); chạy lại hai phép chọn linh kiện trên mô hình lực cản mới.
- **Kết quả:** nguyên nhân chính làm tụt độ cao là không bù khi rẽ. LQI và BM + bù khi rẽ không thất bại lần nào khi bỏ hết giới hạn linh kiện. Bản có tích phân dao động nên loại.
- **Sửa tiếp:** thử LQI khi mô hình sai lệch và ở tốc độ khác; tách xem giới hạn nào gây ra 5/24 lần thất bại của BM + bù khi rẽ.

### Vòng 22/12/2026 (độ bền của LQI và đối chứng từng giới hạn, nhánh `thu/do-ben`)
- **Đã thử:** mô hình sai lệch, tốc độ 22/28/30 m/s, hạ độ cao, bỏ lần lượt từng giới hạn với 10 chuỗi gió ([GIU_DO_CAO.md](GIU_DO_CAO.md) mục 5).
- **Kết quả:** LQI không thất bại lần nào khi bỏ hết giới hạn (0/178). Đủ giới hạn thì thất bại 6/22 ở hai bài khó nhất, cả 6 hết khi bỏ trần ga và nguồn. BM + bù khi rẽ không bền ở 22 m/s và khi mô hình sai lệch.
- **Sửa tiếp:** tách trần ga với nguồn; thử nhiệm vụ nằm trong khả năng leo; bay dài với ắc quy vơi.

### Vòng 22/12/2026 (bằng chứng có đối chứng, nhánh `thu/bang-chung`)
- **Đã thử:** nhiệm vụ vừa sức và quá sức, hai mức gió, tách trần ga với nguồn; bay dài 600 s với ắc quy bắt đầu ở 80/50/40/33 %, bộ A và B ([BANG_CHUNG.md](BANG_CHUNG.md)).
- **Kết quả:** chuyến ngắn 18 lần thất bại, đều hết khi bỏ trần ga; chuyến dài 17 lần, đều hết khi bỏ giới hạn nguồn. Bỏ hết giới hạn: 0 lần. (Số của vòng LQI cũ; số mới ở vòng 23/12.)
- **Sửa tiếp:** lặp lại với các phương pháp B1–B4; thêm bảo vệ tốc độ và góc tấn cho vòng dùng chung rồi thử lại.

### Vòng 22/12/2026 (sửa 3 điểm chứng minh hỏng + Bước 2–3 đường bay 3D P1–P5 & so sánh 5 phương pháp với vòng dọc chính `DocLQI`, nhánh `huy/buoc-2-3-duong-bay-va-so-sanh`)
- **Sửa 3 điểm `chung_minh_hong` (Issue #1 `#7940828900` & chốt `DocLQI` `#7941062084`):** chuyển sang Bộ A `16,65 kg` (`tao_uav("A", 11.0)` + `CascadeEMS`; Bộ B `16,67 kg` bay `100 s` ở trục nguồn yếu), thay phần dọc của `BoLaiBM` và `BoLaiPX4` bằng vòng dọc dùng chung `DocLQI` ([sim/bo_dieu_khien_chuan.py](../sim/bo_dieu_khien_chuan.py)), thay góc nhọn `R = 0` bằng đường chữ Z cung tròn C¹ bán kính hữu hạn `R ∈ [50; 200] m` (`DuongCungZ`), và chạy **đối chứng bỏ giới hạn linh kiện** cho mọi ca HỎNG trên đúng chuỗi gió đó. Kết quả ([results/chung_minh_hong.md](../results/chung_minh_hong.md)): `95/336` ca HỎNG, trong đó **`68/95` (`71,6 %`)** hết hỏng khi bỏ giới hạn (`1/1` leo gắt `5,0 m/s`, `21/21` trễ servo `0,22–0,40 s`, `7/7` tải nặng `+12 kg`, `36/36` nguồn sát trần Bộ B; `3/27` gió mạnh `2,0–4,0× mil_vua`; `0/3` cung tròn rất hẹp `R = 50–65 m` — tách rạch ròi nguyên nhân không phải do giới hạn).
- **Bước 2 — Đường bay 3D `P1–P5` và thống kê không loại ca thất bại:** cài [sim/duong_bay.py](../sim/duong_bay.py) cho 5 đường bay có tọa độ `P1–P5` (tỉ lệ bán kính `(V/24)²`, đo lệch đường ngang `[m]`, nhận máy bay bất kỳ từ `tao_uav(...)`, ghi nhận giới hạn chạm trước và diễn biến sau chạm); sửa [sim/so_sanh.py](../sim/so_sanh.py), [scripts/so_sanh_y_tuong.py](../scripts/so_sanh_y_tuong.py), [sim/monte_carlo.py](../sim/monte_carlo.py) và [scripts/thi_nghiem_T4.py](../scripts/thi_nghiem_T4.py) để không loại lần bay mất kiểm soát / vi phạm datasheet khỏi thống kê (gộp vào tỉ lệ thất bại kèm kiểm định McNemar / bootstrap CI).
- **Bước 3 — 5 phương pháp bám quỹ đạo `B1, B3, B2, B4a, B4b`:** cài [sim/phuong_phap_so_sanh.py](../sim/phuong_phap_so_sanh.py) (`B1` [156] L1, `B3` [91] bão hòa lồng nhau bản sửa vòng tròn có gió & độ cao, `B2` [67] tối ưu + quan sát gió HOSM, `B4a` [157] MPC mức lệnh sửa dấu phụ lục, `B4b` [98] NMPC một tầng tới cánh lái kèm trễ servo thật) ghép lên vòng dọc chính **`DocLQI`** (và chạy kèm vòng phụ `DocBMRe` có đối chứng), chạy [scripts/so_sanh_phuong_phap.py](../scripts/so_sanh_phuong_phap.py) → [results/so_sanh_phuong_phap.md](../results/so_sanh_phuong_phap.md). Trên `P1–P4` ở gió `4 m/s`, cả 5 phương pháp đều `bay ổn` (`RMS 0,2–6,8 m`); trên `P5` (`k_R = 1,2`), chỉ `B4b` `bay ổn` (`0,00 s` chạm cánh lái) còn `B1–B4a` `bay kém` (`4,1–29,5 s` chạm cánh lái). Khi quét gió `0–10 m/s` + kiểm độ bền `13,65 kg` + leo dài Bộ B `P3` (`120 → 300 m`, `SOC₀ = 0,312`, `200 s`), ghi nhận `59` ca thất bại với `12/59` (`20,3 %`) hết thất bại khi bỏ giới hạn — đặc biệt trên Bộ B `P3_leo`, **5/5 phương pháp thất bại** do nguồn cắt ga `42,8–72,4 s` (`eh = 29,2–61,8 m`, `SOC = 0,300`) và **5/5 đạt** (`eh = 2,0–3,1 m`) khi bỏ giới hạn nguồn. Chưa triển khai phần AI (Bước 4–6) theo chỉ đạo chờ trưởng nhóm rà soát Bước 3.
- **Đã soát ngày 23/12/2026:** các tỉ lệ ở vòng này chưa dùng làm bằng chứng được, và một phần số đã đổi sau khi sửa LQI; xem [SOAT_PR23.md](SOAT_PR23.md).

### Vòng 23/12/2026 (sửa LQI sai khi có gió trung bình, nhánh `thu/soat-pr23`)
- **Phát hiện khi soát PR #23:** ở gió trung bình 10 m/s, máy bay lệch độ cao hơn 200 m dù đã bỏ hết giới hạn linh kiện. Nguyên nhân là lỗi của vòng `DocLQI`: phản hồi vận tốc theo mặt đất thay vì theo không khí ([GIU_DO_CAO.md](GIU_DO_CAO.md) mục 6).
- **Đã thử:** hai cách sửa, chạy lại toàn bộ phép thử của [GIU_DO_CAO.md](GIU_DO_CAO.md) và [BANG_CHUNG.md](BANG_CHUNG.md), thêm phép thử gió đều và test tự động.
- **Kết quả:** bản sửa trừ gió đã lọc 5 s đạt mọi yêu cầu; bỏ hết giới hạn vẫn 0 lần thất bại. Kết luận về trần ga và nguồn giữ nguyên, số từng ô đổi ít. [results/so_sanh_phuong_phap.md](../results/so_sanh_phuong_phap.md) và [results/chung_minh_hong.md](../results/chung_minh_hong.md) cũng đã chạy lại: trên P5, B1 thất bại từ 2/3 còn 0/3 ở gió 7 m/s, từ 3/3 còn 1/3 ở 10 m/s.
- **Sửa tiếp:** dùng đường bay có bán kính tính cả gió; thêm bảo vệ góc tấn và tốc độ cho vòng dùng chung.

### Vòng 23/12/2026 (soát code PR #23, sửa mô hình ắc quy, nhánh `thu/sac-ac-quy`)
- **Đã thử:** đọc code theo 9 mảng, trong đó 5 mảng phương pháp đối chiếu với toàn văn bài gốc; chạy lại các chỗ nghi ngờ; kiểm datasheet cho mọi chuyến của [BANG_CHUNG.md](BANG_CHUNG.md) và cho đường P5; soát chéo chính báo cáo soát.
- **Kết quả:** danh sách phải sửa ở [SOAT_PR23.md](SOAT_PR23.md). Tìm ra công thức sạc ắc quy sai dấu (bản in của bài gốc in sai): điện áp sạc tính ra tới 3,95 V mỗi cell, trên mức 3,8 V của datasheet, ở 20/50 chuyến trên P5. Đã sửa công thức và cân bằng bus khi siêu tụ đầy, chạy lại: số chuyến thất bại không đổi, độ lệch từng chuyến đổi không quá 0,3 m.
- **Sửa tiếp:** theo ba đợt ở mục 3 của [SOAT_PR23.md](SOAT_PR23.md); chạy lại các ý tưởng ở [Y_TUONG.md](Y_TUONG.md) trên bộ A 16,65 kg.

### Vòng 24/12/2026 (bước 2 và 3: sửa đường bay, cài lại năm phương pháp, bay trọn P1–P5, nhánh `buoc-2-3`)
- **Đã sửa:** 12 việc ở mục 3 của [SOAT_PR23.md](SOAT_PR23.md), xem mục 7 ở đó. Trước khi bay lượt chính, code mới được soát chéo ba vòng và chỉnh lại tham số từ đầu ([danh sách phát hiện](../results/soat_buoc_3/PHAT_HIEN.md)).
- **Lỗi đáng nhớ:** (1) B3, B2, B4a lấy góc mũi làm hướng bay so với không khí, nên khi nghiêng hoặc gặp gió giật thì thấy một luồng gió không có thật; (2) B4b lọc gió 5 s trong khi bộ quan sát nhiễu của nó nhanh gấp 15 lần, nên mô hình dự đoán tưởng máy bay sắp rơi hoặc sắp vọt lên; (3) vòng giữ độ cao dùng chung không biết độ dốc của đường, xuống dốc thì lệch cao tới 60 m; (4) bộ tối ưu của B4b mắc kẹt ở ga 0, và khi kế hoạch dự đoán phân kỳ thì không tự dựng lại được. Cả bốn đều làm chuyến bay hỏng mà không liên quan tới giới hạn linh kiện. Hai lỗi sau chỉ lộ ra khi xem lại các chuyến "bỏ hết giới hạn mà vẫn hỏng" hoặc hỏng ở ô dễ.
- **Đã thử:** 28 mức khó của P5 × 20 chuỗi gió × 5 phương pháp; P1–P4 bay trọn ở 4 mức gió với bộ A, và ở 3 mức ắc quy với bộ B; thử độ bền với máy bay 13,65 kg và vòng dọc phụ. Mỗi chuyến hỏng, và một phần chuyến đạt, bay lại 6 lần, mỗi lần bỏ một nhóm giới hạn. Sau vòng soát cuối bay thêm ba phép: các chuyến rẽ gắt đã hỏng với trần góc nghiêng 50–65°; 613 chuyến đang đạt ở cùng 10 mức khó với trần 55°; và máy bay 13,65 kg trên đường dốc hơn. Kể cả chỉnh tham số là khoảng 19 000 chuyến, bay trên GitHub Actions.
- **Kết quả:** bốn đường bay kiểu nhiệm vụ thực tế với bộ A 0/240 chuyến hỏng. Leo dốc 295/1200 hỏng, chỉ bỏ trần ga thì 265 chuyến hết hỏng. Rẽ gắt 387/1600 hỏng, bỏ hết giới hạn linh kiện chỉ cứu được 76; nâng trần góc nghiêng từ 45° lên 55° thì số chuyến hỏng ở 10 mức khó có chuyến hỏng giảm từ 387 còn 223 trên 1000, nhưng trần càng cao thì càng nhiều chuyến tụt độ cao vì cánh lái đã hết góc từ khoảng 43°. Máy bay 13,65 kg trên đường dốc hơn 212/400 hỏng, 189 vì độ cao; chỉ bỏ trần ga thì 188/189 chuyến hết lệch độ cao, nhưng chỉ 122/212 chuyến hết hỏng. Bộ B với ắc quy đầu 40 %: 6/60 hỏng, cả sáu do nguồn. Bằng chứng cũ bay lại bằng code mới vẫn 21/100 và 17/32. Nhận xét ở [SO_SANH.md](SO_SANH.md).
- **Sửa tiếp:** bước 4, thử giới hạn trên của việc đổi quỹ đạo ở các ô leo dốc; mốc phải vượt là cách chỉ đổi sang phương pháp bám tốt nhất. Phép tính tĩnh "leo cần / leo được" là mốc của bộ dự đoán ở bước 5. 
- **Hình:** hình của 20 script cũ đã chuyển sang kiểu vẽ chung theo quy ước tạp chí ([scripts/kieu_hinh.py](../scripts/kieu_hinh.py)), chỉ đổi phần vẽ. Hình của thí nghiệm không chạy trong CI được vẽ lại trên đúng bản code đã tạo ra số liệu, nên số trong `results/` không đổi. Vài script trong số đó, nếu chạy bằng code hiện nay, sẽ ra số khác vì mô hình đã sửa.
