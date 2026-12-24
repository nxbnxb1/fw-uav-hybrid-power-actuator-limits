# Bằng chứng: giới hạn linh kiện làm phương pháp thông thường thất bại

Ngày 22/12/2026; chạy lại 23/12/2026 với bản LQI đã sửa lỗi gió ([GIU_DO_CAO.md](GIU_DO_CAO.md) mục 6), kết luận không đổi. Cùng ngày sửa công thức sạc ắc quy và cân bằng bus ([SOAT_PR23.md](SOAT_PR23.md) mục 2) rồi chạy lại lần nữa: số chuyến thất bại không đổi, độ lệch từng chuyến đổi không quá 0,3 m. **Khi đủ giới hạn, không chuyến nào trong 132 chuyến vượt mức hỏng theo datasheet** ở động cơ, cánh quạt, ắc quy và siêu tụ; pin nhiên liệu được mô hình chặn ở dòng định mức. Các chuyến đối chứng bỏ trần ga thì có vượt, chủ yếu tốc độ cánh quạt, vì đã giả định linh kiện mạnh hơn. Script [bang_chung_gioi_han.py](../scripts/bang_chung_gioi_han.py), số liệu [results/bang_chung/](../results/bang_chung/). Bộ lái: LQI ([GIU_DO_CAO.md](GIU_DO_CAO.md)), 16,65 kg, 25 m/s. Mỗi chuyến bay lại trên **đúng chuỗi gió đó** khi bỏ từng giới hạn.

Thất bại ([sim/cham_that_bai.py](../sim/cham_that_bai.py), đặt trước): lệch độ cao quá 20 m, sai hướng quá 15° ở 5 s cuối, góc tấn ngoài bao bay quá 0,5 s trong một cửa sổ 90 s, hoặc mất kiểm soát.

## 1. Chuyến ngắn 90 s: trần ga

Bộ A, 10 chuỗi gió mỗi ô. Khả năng leo ổn định ở ga tối đa: 3,76 m/s khi bay thẳng, 3,55 khi nghiêng 30°, 3,15 khi nghiêng 45° ([kha_nang.md](../results/bang_chung/kha_nang.md)).

| Nhiệm vụ | Vừa sức khi không gió? | Gió vừa | Gió mạnh |
|---|---|---|---|
| Nghiêng 45°, không leo | có | 0/10 | 0/10 |
| Leo 3 m/s | có | 2/10 | 2/10 |
| Nghiêng 30° + leo 3 m/s | có | 2/10 | 2/10 |
| Nghiêng 45° + leo 3 m/s | có, sát mức tối đa | 2/10 | 4/10 |
| Leo 4,5 m/s | không | 2/10 | — |
| Nghiêng 45° + leo 4,5 m/s | không | 5/10 | — |

21 chuyến thất bại, trong đó 14/80 ở nhiệm vụ vừa sức. Mười chuỗi gió được dùng lại ở mọi ô và 2 chuỗi gây 16/21 chuyến, nên không coi tỉ lệ này là xác suất thất bại. Số chuyến hết thất bại khi bỏ:

| Bỏ giới hạn | Nhiệm vụ vừa sức (14) | Nhiệm vụ quá sức (7) |
|---|---|---|
| Trần ga | **12** | **6** |
| Công suất nguồn | 0 | 0 |
| Góc và tốc độ cánh lái | 2 | 1 |
| Tất cả | 14 | 7 |

Bỏ hết giới hạn: 0/100 thất bại. **Ở chuyến ngắn, ắc quy còn đầy, trần ga là nguyên nhân chính; nguồn không gây hại.** Ba chuyến không hết thất bại khi chỉ bỏ trần ga: hai chuyến vừa nghiêng 45° vừa leo chỉ hết khi bỏ giới hạn **cánh lái**; một chuyến leo 3 m/s trong gió mạnh còn lệch 21 m, sát ngưỡng 20 m, và hết khi bỏ thêm tốc độ ga và nguồn. Cánh lái độ cao có chạm giới hạn tới 21,2 s nhưng ít khi tự nó gây thất bại. Bỏ riêng giới hạn cánh lái còn làm 3 chuyến khác thất bại, vì góc tấn quá lớn.

## 2. Chuyến dài 600 s: nguồn

Ba lần leo và hạ 180 m với 3 m/s, có đổi hướng; gió vừa. Mỗi ô một lần không gió và 3 chuỗi gió. Ắc quy giữ dự trữ 30 %. EMS bài 44, pin nhiên liệu chạy tối đa để nạp lại khi ắc quy vơi.

| Ắc quy lúc bắt đầu | 80 % | 50 % | 40 % | 33 % |
|---|---|---|---|---|
| Bộ A (800 W) | 0/4 | 0/4 | 1/4 | **4/4** |
| Bộ B (500 W) | 0/4 | **4/4** | **4/4** | **4/4** |

**Cả 17 chuyến thất bại đều hết khi chỉ bỏ giới hạn nguồn.** Lệch độ cao lớn nhất 303 m, tốc độ có lúc tụt còn 12,0 m/s. Ngay cả khi không gió, bộ B vẫn thất bại từ mức 50 %.

**Nguy cơ có trước khá lâu:** với bộ B bắt đầu ở 50 %, thất bại chỉ xảy ra sau 244–429 s, dù nhiệm vụ và mức ắc quy đã biết từ đầu. Đây là loại thất bại mà một bộ dự đoán có thể thấy trước.

## 3. Kết luận được và chưa được

**Được:** với LQI và mô hình này, mọi thất bại quan sát được ở trên cần có giới hạn linh kiện mới xảy ra. Chuyến ngắn chủ yếu do trần ga (18/21), chuyến dài do nguồn (17/17).

**Chưa được:**
- Trang này mới thử một bộ lái, bay theo lệnh, không theo đường có tọa độ và không có gió trung bình. Năm phương pháp B1–B4b bay trên đường có tọa độ, trong gió trung bình tới 10 m/s, ở [SO_SANH.md](SO_SANH.md).
- LQI không ưu tiên tốc độ và không chặn góc tấn khi ga chạm trần. Bộ lái có bảo vệ có thể thất bại ít hơn, hoặc theo kiểu khác.
- Không chuyến nào mất kiểm soát theo định nghĩa của mô phỏng (góc chúc ngóc quá 80°). Phải viết là "không giữ được độ cao", không viết là "rơi".
- Mức dự trữ 30 %, chu kỳ leo hạ và ngưỡng 20 m do nhóm đặt.
- Cánh lái mới là nguyên nhân của 2 chuyến, đều vừa nghiêng 45° vừa leo. Đề tài không nên hứa quá về giới hạn cánh lái.
