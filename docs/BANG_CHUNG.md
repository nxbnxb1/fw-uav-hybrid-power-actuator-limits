# Bằng chứng: giới hạn linh kiện làm phương pháp thông thường thất bại

Ngày 22/12/2026. Script [bang_chung_gioi_han.py](../scripts/bang_chung_gioi_han.py), số liệu [results/bang_chung/](../results/bang_chung/). Bộ lái: LQI ([GIU_DO_CAO.md](GIU_DO_CAO.md)), 16,65 kg, 25 m/s. Mỗi chuyến bay lại trên **đúng chuỗi gió đó** khi bỏ từng giới hạn.

Thất bại (đặt trước): lệch độ cao quá 20 m, sai hướng quá 15° ở 5 s cuối, góc tấn ngoài bao bay quá 0,5 s, hoặc mất kiểm soát.

## 1. Chuyến ngắn 90 s: trần ga

Bộ A, 10 chuỗi gió mỗi ô. Khả năng leo ổn định ở ga tối đa: 3,76 m/s khi bay thẳng, 3,55 khi nghiêng 30°, 3,15 khi nghiêng 45° ([kha_nang.md](../results/bang_chung/kha_nang.md)).

| Nhiệm vụ | Vừa sức khi không gió? | Gió vừa | Gió mạnh |
|---|---|---|---|
| Nghiêng 45°, không leo | có | 0/10 | 0/10 |
| Leo 3 m/s | có | 1/10 | 2/10 |
| Nghiêng 30° + leo 3 m/s | có | 1/10 | 2/10 |
| Nghiêng 45° + leo 3 m/s | có, sát mức tối đa | 2/10 | 4/10 |
| Leo 4,5 m/s | không | 2/10 | — |
| Nghiêng 45° + leo 4,5 m/s | không | 4/10 | — |

18 chuyến thất bại, trong đó 12/80 ở nhiệm vụ vừa sức. Số chuyến hết thất bại khi bỏ:

| Bỏ giới hạn | Nhiệm vụ vừa sức (12) | Nhiệm vụ quá sức (6) |
|---|---|---|
| Trần ga | **12** | **6** |
| Công suất nguồn | 0 | 0 |
| Góc và tốc độ cánh lái | 1 | 2 |
| Tất cả | 12 | 6 |

Bỏ hết giới hạn: 0/100 thất bại. **Ở chuyến ngắn, ắc quy còn đầy, trần ga là nguyên nhân; nguồn không gây hại.** Cánh lái độ cao có chạm giới hạn tới 17,6 s nhưng ít khi tự nó gây thất bại. Riêng việc bỏ giới hạn cánh lái còn làm một số chuyến khác thất bại vì góc tấn quá lớn.

## 2. Chuyến dài 600 s: nguồn

Ba lần leo và hạ 180 m với 3 m/s, có đổi hướng; gió vừa. Mỗi ô một lần không gió và 3 chuỗi gió. Ắc quy giữ dự trữ 30 %. EMS bài 44, pin nhiên liệu chạy tối đa để nạp lại khi ắc quy vơi.

| Ắc quy lúc bắt đầu | 80 % | 50 % | 40 % | 33 % |
|---|---|---|---|---|
| Bộ A (800 W) | 0/4 | 0/4 | 1/4 | **4/4** |
| Bộ B (500 W) | 0/4 | **4/4** | **4/4** | **4/4** |

**Cả 17 chuyến thất bại đều hết khi chỉ bỏ giới hạn nguồn.** Lệch độ cao lớn nhất 222 m, tốc độ có lúc tụt còn 12,6 m/s. Ngay cả khi không gió, bộ B vẫn thất bại từ mức 50 %.

**Nguy cơ có trước khá lâu:** với bộ B bắt đầu ở 50 %, thất bại chỉ xảy ra sau 247–429 s, dù nhiệm vụ và mức ắc quy đã biết từ đầu. Đây là loại thất bại mà một bộ dự đoán có thể thấy trước.

## 3. Kết luận được và chưa được

**Được:** với LQI và mô hình này, mọi thất bại quan sát được ở trên cần có giới hạn linh kiện mới xảy ra. Chuyến ngắn là do trần ga, chuyến dài là do nguồn.

**Chưa được:**
- Mới một bộ lái, chưa phải các phương pháp B1–B4 của [KE_HOACH.md](KE_HOACH.md); chưa có dẫn đường theo tọa độ.
- LQI không ưu tiên tốc độ và không chặn góc tấn khi ga chạm trần. Bộ lái có bảo vệ có thể thất bại ít hơn, hoặc theo kiểu khác.
- Không chuyến nào mất kiểm soát theo định nghĩa của mô phỏng (góc chúc ngóc quá 80°). Phải viết là "không giữ được độ cao", không viết là "rơi".
- Mức dự trữ 30 %, chu kỳ leo hạ và ngưỡng 20 m do nhóm đặt.
- Cánh lái chưa phải nguyên nhân chính ở nhiệm vụ nào. Đề tài không nên hứa quá về giới hạn cánh lái.
