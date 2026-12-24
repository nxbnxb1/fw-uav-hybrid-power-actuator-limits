# Kiểm định ý tưởng (Issue #1 mục 5)

Mỗi ý tưởng một file trong [y_tuong/](../y_tuong/README.md), đổi đúng một thứ so với bộ mốc (BM Ch. 6, ωn = 9, EMS tạm chia theo tần số), chạy trên **cùng** các chuỗi gió (BM vừa, MIL vừa × 10 seed + không gió), so sánh ghép cặp Wilcoxon, hiệu chỉnh Holm (khung của Issue #1 mục 4). GitHub Actions chạy lại mọi ý tưởng ở mỗi lần đẩy. Kết quả chi tiết: [results/y_tuong/](../results/y_tuong/TONG_HOP.md). Ý tưởng không hiệu quả vẫn giữ file và kết quả.

**Số trong hai bảng dưới là của cấu hình trước lần đổi ngày 22/12/2026 (H-500, tối đa 35 A, 20,72 kg).** Bản chạy lại trên cấu hình mặc định hiện tại (21,80 kg, 30 A) ở [results/y_tuong/](../results/y_tuong/) cho số khác: ở bộ mốc, ga bị nguồn cắt 75,5 s thay vì 29,5 s. Cả hai đều chưa phải bộ A 16,65 kg; phải chạy lại trước khi dùng kết luận ([SOAT_PR23.md](SOAT_PR23.md)). Từ 24/12/2026 cột tỉ lệ thất bại trong `TONG_HOP.md` chấm bằng cách chung của nhóm ([sim/cham_that_bai.py](../sim/cham_that_bai.py)), có ngưỡng lệch độ cao 20 m.

Lệnh của nhiệm vụ: lệnh dốc `lenh_doc` (từ khi gộp PR #7 ngày 19/12/2026; trước đó là lệnh bậc `lenh_chuan`). Ý tưởng nắn lệnh (lập quỹ đạo) vẫn được chấm theo lệnh gốc của nhiệm vụ (`y_tuong/_chung.danh_gia_theo_nhiem_vu`), để không ý tưởng nào tự đổi đề. Khung có thêm 5 chỉ tiêu cho cánh liệng và đoạn rẽ (`sim/so_sanh.chi_tieu_them`).

## Vòng 1 (17/12/2026)

Số trong bảng cập nhật 22/12/2026 theo lần chạy Actions với lệnh dốc `lenh_doc`; bản 17/12 dùng lệnh bậc nên số khác.

| Ý tưởng | Đổi gì | Kết quả (20 cặp chuỗi gió) | Đánh giá |
|---|---|---|---|
| [ems_ac_quy_bu_fc](../results/y_tuong/ems_ac_quy_bu_fc.md) | EMS: ắc quy bù ngay phần pin nhiên liệu không cấp được | Ga bị nguồn cắt 29,5 → **0 s** (19/20 cặp tốt hơn, 1 cặp bằng); thời gian ga ở giới hạn tốc độ −11 s; RMS sai số độ cao, tốc độ giảm; đổi lại SOC cuối thấp hơn 0,004 | **Hiệu quả rõ.** Nguyên nhân cắt ga khi leo là EMS tạm để siêu tụ gánh tới cạn, không phải thiếu nguồn: ắc quy dư sức. Nên đưa vào phương án EMS mốc (PR #7) |
| [re_cong_dan](../results/y_tuong/re_cong_dan.md) | Lập quỹ đạo: lệnh hướng quay đều ≤ 10,8 °/s (φ_ref 30°) thay bậc 90° | Cánh liệng ở giới hạn góc 0,3 → **0 s** (20/20), giới hạn tốc độ cánh liệng cũng hết; thời gian rẽ, độ cao không khác rõ | **Hiệu quả, nhỏ.** Bỏ được bão hòa cánh liệng mà không mất gì. Bản không AI của "rẽ từ trước" (mục 6) |
| [lap_lich_px4](../results/y_tuong/lap_lich_px4.md) | Hệ số chúc ngóc nhân (25/V)² kiểu PX4, giữ ωn = 9 | RMS sai số tốc độ tốt hơn chút; RMS sai số độ cao (4,98 → 8,71 m), dao động độ cao, |lệnh de|, thời gian cánh lái độ cao ở giới hạn góc, thời gian rẽ **xấu hơn** | **Không hiệu quả.** Phân tích tuyến tính hứa dự trữ pha 51° → 68° ở 30 m/s, nhưng hệ số nhỏ đi ở tốc độ cao làm vòng mềm hơn, trong gió lệch nhiều hơn |
| [lenh_toc_do_doc](../results/y_tuong/lenh_toc_do_doc.md) | Lập quỹ đạo: lệnh tốc độ dốc 0,3 m/s² thay bậc 25 → 30 m/s | Ga ở giới hạn tốc độ −0,4 s, ga bị cắt −1,2 s, SOC +0,0004 (có ý nghĩa thống kê nhưng rất nhỏ); RMS sai số tốc độ xấu hơn (1,62 → 1,82 m/s, theo lệnh bậc) | **Gần như không hiệu quả.** Ga chạm giới hạn tốc độ chủ yếu do gió tần cao (Issue #1 mục 3, docs/GIO_DO.md), không do bước lệnh tốc độ |
| [doi_chung_wn15](../results/y_tuong/doi_chung_wn15.md) | Đối chứng dương (ωn = 15) | Xấu hơn rõ ở nhiều chỉ tiêu, KY_VONG đạt | Khung hoạt động đúng |

Nhận xét chung Vòng 1: chỉ tiêu "thời gian ga ở giới hạn tốc độ" (khoảng 140/200 s của bộ mốc trong gió) gần như không đổi với ý tưởng lập quỹ đạo vì nó do gió tần cao chi phối (docs/GIO_DO.md). Trong Vòng 1, chỉ ý tưởng về nguồn (EMS) làm nó giảm đáng kể.

## Vòng 2 (21/12/2026 — lệnh dốc `lenh_doc`, 20 cặp `bm_vua`/`mil_vua` × 10 seed)

Toàn bộ 7 ý tưởng mới đều đạt **20/20 cặp hợp lệ**, **0 lần mất kiểm soát** và **0 lần HỎNG datasheet** (`sim/kiem_gioi_han.py`). Bảng tổng hợp: [results/y_tuong/TONG_HOP.md](../results/y_tuong/TONG_HOP.md).

| Ý tưởng | Đổi gì | Kết quả (20 cặp chuỗi gió, Wilcoxon–Holm p < 0,05) | Đánh giá |
|---|---|---|---|
| [ems_va_re_deu](../results/y_tuong/ems_va_re_deu.md) | Ghép EMS ắc quy bù FC + rẽ đều χ̇ ≤ 10,8 °/s (φ_ref = 30°) | **7 tốt / 2 xấu:** ga bị nguồn cắt 29,5 → **0 s**; tốc độ ga −10,9 s; góc cánh lái độ cao 3,68 → 2,29 s; góc & tốc độ cánh liệng → **0 s** (20/20); RMS độ cao & tốc độ giảm; đổi lại SOC −0,0041 và dao động công suất đoạn ổn định +43 W | **Hiệu quả cộng dồn rõ nhất.** Gom trọn lợi ích cả hai ý tưởng Vòng 1 mà không xung đột |
| [ems_ba_vong_p1](../results/y_tuong/ems_ba_vong_p1.md) | EMS ba vòng lồng nhau P1 (bài 44, Thounthong 2009) | **5 tốt / 2 xấu:** ga bị nguồn cắt 29,5 → **0 s**; tốc độ ga −11,1 s; góc cánh lái độ cao 3,68 → 2,31 s; RMS độ cao & tốc độ giảm; đổi lại H₂ +0,049 g và SOC −0,0042 | **Hiệu quả rõ (ứng viên EMS mốc).** Đúng kiến trúc bài báo (3 vòng SC → ắc quy → FC), chạy mượt hơn EMS tạm |
| [ems_ecms_p3](../results/y_tuong/ems_ecms_p3.md) | EMS cực tiểu hóa H₂ tương đương ECMS có phạt SOC P3 (bài 38, Guo et al. 2025) | **6 tốt / 1 xấu:** ga bị nguồn cắt 29,5 → **0 s**; tốc độ ga −11,1 s; góc cánh lái độ cao 3,68 → 2,31 s; RMS độ cao & tốc độ giảm; **H₂ giảm một nửa (1,70 → 0,833 g, 20/20)**; đổi lại SOC 0,719 → 0,662 | **Hiệu quả rõ (đánh đổi H₂/SOC có chủ đích).** Vì SOC đầu 0,8 > 0,6 (`soc_mid`), hệ số phạt chủ động xả bớt pin để giảm tải FC khỏi vùng bão hòa 35 A |
| [governor_lenh](../results/y_tuong/governor_lenh.md) | Reference Governor K4 (bài 102): co bước lệnh theo biên cánh lái (75 %) & nguồn (85 %) | **5 tốt / 1 xấu:** bỏ sạch bão hòa góc & tốc độ cánh liệng (**0 s**, 20/20), giảm thời gian rẽ 7,95 → 6,21 s (20/20), giảm góc cánh lái độ cao (3,68 → 3,55 s) và tốc độ ga (−0,72 s); đổi lại RMS độ cao +0,94 m | **Hiệu quả, cân bằng.** Giữ nguyên bộ lái & EMS mốc nhưng bỏ được bão hòa cánh liệng và làm mềm khi chạm biên |
| [ga_loc_thong_thap](../results/y_tuong/ga_loc_thong_thap.md) | Lọc thông thấp bậc một (τ = 0,6 s, f_c ≈ 0,27 Hz) trên sai số tốc độ vào PI ga | **3 tốt / 4 xấu:** giảm mạnh thời gian ga ở giới hạn tốc độ (**138 → 38,8 s**, −72 %, 20/20), giảm dao động công suất (−97 W) và H₂ (−0,0026 g); đổi lại trễ pha làm ga bị nguồn cắt tăng (29,5 → 38,5 s), góc cánh lái độ cao +0,32 s, SOC −0,0019 | **Đánh đổi hai mặt.** Xác nhận lọc ga cắt triệt để bão hòa tốc độ ga do gió 1–3 Hz; nên ghép cùng EMS bù FC thay vì EMS tạm |
| [leo_theo_cong_suat](../results/y_tuong/leo_theo_cong_suat.md) | Giới hạn tốc độ leo theo công suất bus khả dụng & điện áp siêu tụ | **3 tốt / 2 xấu:** giảm một nửa ga bị nguồn cắt (29,5 → 15,4 s), giảm góc cánh lái độ cao (3,68 → 2,51 s) và tốc độ ga (−4,8 s); đổi lại leo chậm hơn nên RMS độ cao theo lệnh gốc tăng 4,98 → 11,4 m | **Đánh đổi rõ.** Hữu ích khi bắt buộc dùng EMS yếu, nhưng kém hơn hẳn việc sửa EMS (đưa cắt ga về 0 s mà vẫn leo đúng tốc độ) |
| [dieu_khien_tecs](../results/y_tuong/dieu_khien_tecs.md) | Điều khiển dọc TECS tổng năng lượng (Lambregts, bài 107), dùng đạo hàm lọc tốc độ khí `Va` | **5 tốt / 11 xấu trong gió:** không gió chạy tốt (dao động `q` 7,42 → 0,24 °/s, cắt ga 18,2 → 6,0 s), nhưng trong gió Dryden đạo hàm `V̇` từ `Va` khuếch đại nhiễu tần cao làm ga bão hòa 198/200 s, kích hoạt nhánh ưu tiên tốc độ và tụt độ cao nặng (RMS h = 339 m) | **Không hiệu quả (phát hiện quan trọng).** Cho thấy TECS bản giản lược lấy `V̇` từ tốc độ khí sụp đổ dưới gió Dryden tần cao; TECS thật (PX4/ArduPilot) phải ước lượng gia tốc quán tính từ IMU/EKF |

## Ý tưởng tiếp theo (chưa làm)

- Ghép EMS mốc (`ems_ba_vong_p1` hoặc `ems_ac_quy_bu_fc`) + `ga_loc_thong_thap` + `re_cong_dan` để vừa triệt tiêu cắt ga nguồn, vừa giảm 72 % bão hòa tốc độ ga, vừa bỏ bão hòa cánh liệng.
- TECS cải tiến dùng gia tốc dọc quán tính (không vi phân trực tiếp tốc độ khí `Va` nhiễu gió) để kiểm lại so với bộ mốc trong gió.
- Mở rộng AI rẽ trước sang bộ điều khiển dọc–ngang kết hợp (chọn đồng thời cung bo `φ_eq` và tốc độ leo giới hạn theo nguồn, xem [AI_DU_DOAN.md](AI_DU_DOAN.md) mục 7–8).
