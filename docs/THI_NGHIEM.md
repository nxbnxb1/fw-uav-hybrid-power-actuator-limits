# Thí nghiệm chứng minh: chạm giới hạn cơ cấu chấp hành gây hại

Luận điểm của nhóm: khi bộ điều khiển phản hồi không biết trước giới hạn mà xuất lệnh vượt giới hạn, tín hiệu thật khác tín hiệu bộ điều khiển "nghĩ", dẫn tới suy giảm chất lượng, dao động, mất độ cao, ra ngoài bao bay hoặc vi phạm giới hạn nguồn; lập quỹ đạo và dự đoán để không chạm giới hạn tránh được điều này mà vẫn giữ chất lượng.

Mã chung: [sim/kich_ban.py](../sim/kich_ban.py) (nhiệm vụ, chỉ tiêu). Bộ điều khiển mốc: BM Ch. 6 có chống bão hòa tích phân ([sim/autopilot.py](../sim/autopilot.py)).

## T1: cùng bộ điều khiển, thêm dần từng giới hạn ([scripts/thi_nghiem_T1.py](../scripts/thi_nghiem_T1.py))

Biến thể: V0 lý tưởng → V1 +góc 27,5° → V2 +tốc độ 178 °/s → V3 +trễ 0,046 s → V4 +tốc độ ga 0,3/s → V5 +nguồn cắt ga.

Kết quả lần chạy đầu (bộ mốc ω_n = 15 rad/s, nhiệm vụ chuẩn):
- Dao động tự duy trì chỉ xuất hiện khi thêm **trễ** (V3), không phải khi thêm giới hạn góc hay tốc độ (V1, V2 gần như trùng V0).
- Chạy thêm "chỉ trễ, không giới hạn": dao động lớn dần không chặn (lệnh cánh lái tới hàng trăm độ). Phân tích tần số: vòng góc chúc ngóc có dự trữ pha −1°, dự trữ biên độ −0,1 dB ở 30 m/s (19°, 3,1 dB ở 25 m/s).
- **Kết luận:** dao động trong scripts/run_check.py là do bộ mốc chỉnh quá gắt so với trễ servo, giới hạn chỉ chặn biên độ. Không dùng làm bằng chứng.

Với ω_n = 9 rad/s (dự trữ ≥ 51°, ≥ 6,8 dB trong 22,3–30 m/s ở trễ 0,046 s): nhiệm vụ chuẩn gần như không chạm giới hạn cánh lái (0,03 s ở giới hạn tốc độ); chỉ có ga bị nguồn cắt 37,6 s khi leo.

Thử nhanh quét lệnh (ω_n = 9, 80 s, chưa có gió): giảm lệnh tốc độ từ 25 xuống 22 m/s làm cánh lái độ cao nằm ở giới hạn khoảng 41–44 s và máy bay mất khoảng 66 m độ cao (trim ở 22 m/s cần −28,2°, vượt 27,5°); lệnh leo 100–200 m ở 25 m/s làm ga bị nguồn cắt 37–51 s.

**Chưa chốt:** cách chỉnh bộ mốc (ω_n cố định theo dự trữ ổn định, hay lập lịch hệ số theo tốc độ; với trễ 0,07 s ở đầu khoảng siêu tham số, không có ω_n cố định nào đạt cả 45° và 6 dB ở 30 m/s), và mức gió giật. T1 sẽ chạy lại sau khi chốt.

Bổ sung 13/12/2026: so sánh hệ số cố định với lập lịch kiểu PX4 trên lưới tốc độ × trễ ở [results/du_tru_on_dinh.md](../results/du_tru_on_dinh.md) (tạo bởi [scripts/du_tru_on_dinh.py](../scripts/du_tru_on_dinh.py)); phương án bộ mốc ở [PHUONG_AN_DIEU_KHIEN.md](PHUONG_AN_DIEU_KHIEN.md).
