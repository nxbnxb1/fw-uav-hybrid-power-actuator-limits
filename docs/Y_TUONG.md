# Kiểm định ý tưởng (Issue #1 mục 5)

Mỗi ý tưởng một file trong [y_tuong/](../y_tuong/README.md), đổi đúng một thứ so với bộ mốc (BM Ch. 6, ωn = 9, EMS tạm chia theo tần số), chạy trên **cùng** các chuỗi gió (BM vừa, MIL vừa × 10 seed + không gió), so sánh ghép cặp Wilcoxon, hiệu chỉnh Holm (khung của Issue #1 mục 4). GitHub Actions chạy lại mọi ý tưởng ở mỗi lần đẩy. Kết quả chi tiết: [results/y_tuong/](../results/y_tuong/TONG_HOP.md). Ý tưởng không hiệu quả vẫn giữ file và kết quả.

Lệnh của nhiệm vụ: lệnh bậc `lenh_chuan` (khi PR #7 được gộp, khung tự đổi sang lệnh dốc `lenh_doc`). Ý tưởng nắn lệnh (lập quỹ đạo) vẫn được chấm theo lệnh gốc của nhiệm vụ (`y_tuong/_chung.danh_gia_theo_nhiem_vu`), để không ý tưởng nào tự đổi đề. Khung có thêm 5 chỉ tiêu cho cánh liệng và đoạn rẽ (`sim/so_sanh.chi_tieu_them`).

## Vòng 1 (17/12/2026)

| Ý tưởng | Đổi gì | Kết quả (20 cặp chuỗi gió) | Đánh giá |
|---|---|---|---|
| [ems_ac_quy_bu_fc](../results/y_tuong/ems_ac_quy_bu_fc.md) | EMS: ắc quy bù ngay phần pin nhiên liệu không cấp được | Ga bị nguồn cắt 34,5 → **0 s** (20/20 cặp); thời gian ga ở giới hạn tốc độ −12 s; RMS sai số độ cao, tốc độ giảm; đổi lại SOC cuối thấp hơn 0,004 | **Hiệu quả rõ.** Nguyên nhân cắt ga khi leo là EMS tạm để siêu tụ gánh tới cạn, không phải thiếu nguồn: ắc quy dư sức. Nên đưa vào phương án EMS mốc (PR #7) |
| [re_cong_dan](../results/y_tuong/re_cong_dan.md) | Lập quỹ đạo: lệnh hướng quay đều ≤ 10,8 °/s (φ_ref 30°) thay bậc 90° | Cánh liệng ở giới hạn góc 0,3 → **0 s** (20/20), giới hạn tốc độ cánh liệng cũng hết; thời gian rẽ, độ cao không khác rõ | **Hiệu quả, nhỏ.** Bỏ được bão hòa cánh liệng mà không mất gì. Bản không AI của "rẽ từ trước" (mục 6) |
| [lap_lich_px4](../results/y_tuong/lap_lich_px4.md) | Hệ số chúc ngóc nhân (25/V)² kiểu PX4, giữ ωn = 9 | RMS sai số tốc độ tốt hơn chút; dao động độ cao, |lệnh de|, thời gian cánh lái độ cao ở giới hạn góc, thời gian rẽ **xấu hơn** | **Không hiệu quả.** Phân tích tuyến tính hứa dự trữ pha 51° → 68° ở 30 m/s, nhưng hệ số nhỏ đi ở tốc độ cao làm vòng mềm hơn, trong gió lệch nhiều hơn |
| [lenh_toc_do_doc](../results/y_tuong/lenh_toc_do_doc.md) | Lập quỹ đạo: lệnh tốc độ dốc 0,3 m/s² thay bậc 25 → 30 m/s | Ga ở giới hạn tốc độ, ga bị cắt: không đổi; RMS sai số tốc độ xấu hơn (theo lệnh bậc), SOC tốt hơn chút | **Không hiệu quả.** Ga chạm giới hạn tốc độ chủ yếu do gió tần cao (Issue #1 mục 3, docs/GIO_DO.md), không do bước lệnh tốc độ |
| [doi_chung_wn15](../results/y_tuong/doi_chung_wn15.md) | Đối chứng dương (ωn = 15) | Xấu hơn rõ ở nhiều chỉ tiêu, KY_VONG đạt | Khung hoạt động đúng |

Nhận xét chung: chỉ tiêu "thời gian ga ở giới hạn tốc độ" (khoảng 140/200 s của bộ mốc trong gió) gần như không đổi với ý tưởng lập quỹ đạo vì nó do gió tần cao chi phối (docs/GIO_DO.md). Chỉ ý tưởng về nguồn (EMS) làm nó giảm.

## Ý tưởng tiếp theo (chưa làm)

- Kết hợp EMS bù FC + rẽ đều (hai ý tưởng hiệu quả, kiểm tác động cộng dồn).
- Giới hạn tốc độ leo theo công suất khả dụng của nguồn (lập quỹ đạo độ cao theo nguồn); có ý nghĩa sau khi gộp lệnh dốc của PR #7.
- Ga có lọc thông thấp hoặc vùng chết với nhiễu gió tần cao, để giảm thời gian ga ở giới hạn tốc độ mà không mất bám tốc độ.
- Rẽ sớm theo dự đoán (Issue #1 mục 6, mô hình AI).
