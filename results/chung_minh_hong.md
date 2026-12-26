# Thử ba bộ lái thông thường khi từng điều kiện khó dần (tạo bởi scripts/chung_minh_hong.py)

Bộ A 16,65 kg, 25 m/s; trục nguồn dùng bộ B 16,67 kg. Mỗi mức 3 chuỗi gió, ba bộ lái bay trên cùng chuỗi gió. Thất bại: lệch độ cao quá 20 m, lệch đường quá 40 m (trục rẽ), sai hướng quá 15° ở 5 s cuối (các trục khác), góc tấn ngoài bao bay quá 0,5 s trong 90 s, hoặc mất kiểm soát ([sim/cham_that_bai.py](../sim/cham_that_bai.py)). Đây là phép thử phụ; bằng chứng chính ở [docs/BANG_CHUNG.md](../docs/BANG_CHUNG.md) và [so_sanh_phuong_phap.md](so_sanh_phuong_phap.md).

## 1. Bỏ giới hạn nào thì hết thất bại

Mỗi chuyến thất bại được bay lại trên đúng chuỗi gió đó khi bỏ từng giới hạn; điều kiện đang thử giữ nguyên. Số trong bảng là số chuyến hết thất bại.

| Trục | Thất bại / số chuyến | Bỏ nguồn | Bỏ trần ga | Bỏ cánh lái | Bỏ ga, tốc độ ga, nguồn | Bỏ tất cả | Trễ servo về 0,046 s |
|---|---|---|---|---|---|---|---|
| Gió mạnh và giật | **21/48** | 0 | 1 | 0 | 2 | 2 | — |
| Rẽ gắt | **15/54** | 0 | 0 | 0 | 0 | 0 | — |
| Leo gắt | **4/63** | 0 | 4 | 1 | 4 | 4 | — |
| Trễ servo | **27/63** | 0 | 0 | 0 | 0 | 0 | 27 |
| Máy bay nặng hơn | **8/54** | 0 | 0 | 8 | 0 | 8 | — |
| Ắc quy vơi, nguồn yếu | **7/54** | 7 | 0 | 0 | 7 | 7 | — |

Tổng: 82/336 chuyến thất bại; bỏ hết giới hạn thì 21 chuyến hết thất bại, 61 chuyến vẫn thất bại vì lý do cũ, 0 chuyến thất bại vì lý do khác. Số tổng này phụ thuộc vào các mức do nhóm chọn, không phải xác suất thất bại.

Bỏ riêng từng giới hạn hay bỏ hết (góc và tốc độ cánh lái, ga, nguồn; trễ servo vẫn 0,046 s) đều vẫn thất bại: rẽ gắt 15 chuyến (lệch ngang); gió mạnh và giật 6 chuyến (hướng); gió mạnh và giật 5 chuyến (góc tấn); gió mạnh và giật 5 chuyến (góc tấn + hướng); gió mạnh và giật 2 chuyến (mất kiểm soát + góc tấn + hướng); gió mạnh và giật 1 chuyến (độ cao + góc tấn + hướng).

Ở trục trễ servo, trễ đang thử cũng là một giới hạn linh kiện mà cột “bỏ tất cả” không bỏ: 27 chuyến ở đó vẫn thất bại; cột cuối cho biết kết quả khi đưa trễ về mức thật.

![Tỉ lệ thất bại theo mức khó](chung_minh_hong.png)

## 2. Chi tiết từng mức

### Gió mạnh và giật

Bay bằng 25 m/s trong gió rối k × mức MIL vừa, cộng hai xung giật 1 − cos biên độ 2k m/s (một theo phương đứng, một theo phương dọc thân). Mỗi chuyến 50 s.

| Mức (× mức MIL vừa) | BM ngang + LQI dọc | PX4 L1 + LQI dọc | MPC tuyến tính không ràng buộc |
|---|---|---|---|
| 0 | 0/1 | 0/1 | 0/1 |
| 1 | 0/3 | 0/3 | 0/3 |
| 2 | 0/3 | 2/3 (hướng 2) | 0/3 |
| 2,5 | 1/3 (góc tấn 1) | 2/3 (hướng 2) | 0/3 |
| 3 | 2/3 (góc tấn 2, hướng 1) | 3/3 (hướng 2, góc tấn 2) | 2/3 (độ cao 2, góc tấn 2) |
| 4 | 3/3 (độ cao 3, góc tấn 3, hướng 3, mất kiểm soát 1) | 3/3 (góc tấn 3, hướng 3, mất kiểm soát 1, độ cao 2) | 3/3 (góc tấn 3, hướng 2, độ cao 2) |

### Rẽ gắt

Hai cung 90° ngược chiều nối bằng đoạn thẳng 180 m, bán kính R nhỏ dần, gió mức MIL vừa, không có gió trung bình. Mỗi chuyến 55 s.

| Mức (m) | Bay đều cần gì | BM ngang + LQI dọc | PX4 L1 + LQI dọc | MPC tuyến tính không ràng buộc |
|---|---|---|---|---|
| 200 | nghiêng 17,7°, cánh lái -16,1° | 0/3 | 0/3 | 2/3 (lệch ngang 2) |
| 140 | nghiêng 24,5°, cánh lái -17,5° | 0/3 | 0/3 | 3/3 (lệch ngang 3) |
| 100 | nghiêng 32,5°, cánh lái -19,9° | 0/3 | 0/3 | 2/3 (lệch ngang 2) |
| 80 | nghiêng 38,5°, cánh lái -22,4° | 1/3 (lệch ngang 1) | 0/3 | 2/3 (lệch ngang 2) |
| 65 | nghiêng 44,4°, cánh lái -25,7° | 1/3 (lệch ngang 1) | 0/3 | 1/3 (lệch ngang 1) |
| 50 | nghiêng 51,9°, cánh lái -31,6° (**quá sức**) | 2/3 (lệch ngang 2) | 0/3 | 1/3 (độ cao 1, lệch ngang 1) |

### Leo gắt

Leo liên tục 40 s, gió mức MIL nhẹ. Bộ A leo ổn định được nhiều nhất 3,76 m/s ở 25 m/s (results/bang_chung/kha_nang.md). Mỗi chuyến 50 s.

| Mức (m/s) | Bay đều cần gì | BM ngang + LQI dọc | PX4 L1 + LQI dọc | MPC tuyến tính không ràng buộc |
|---|---|---|---|---|
| 1,5 | 39,9 % tốc độ leo tối đa | 0/3 | 0/3 | 0/3 |
| 2,5 | 66,6 % tốc độ leo tối đa | 0/3 | 0/3 | 0/3 |
| 3 | 79,9 % tốc độ leo tối đa | 0/3 | 0/3 | 0/3 |
| 3,5 | 93,2 % tốc độ leo tối đa | 0/3 | 0/3 | 0/3 |
| 4 | 106,5 % tốc độ leo tối đa (**quá sức**) | 0/3 | 0/3 | 0/3 |
| 4,5 | 119,8 % tốc độ leo tối đa (**quá sức**) | 0/3 | 0/3 | 0/3 |
| 5 | 133,1 % tốc độ leo tối đa (**quá sức**) | 3/3 (độ cao 2, hướng 2) | 0/3 | 1/3 (độ cao 1) |

### Trễ servo

Leo 30 m, tăng tốc 2 m/s rồi đổi hướng 45°, gió mức MIL nhẹ. Khoảng thật của trễ servo trong config là 0,03–0,07 s; các mức trên 0,07 s xấu hơn linh kiện thật. Mỗi chuyến 50 s.

| Mức (s) | BM ngang + LQI dọc | PX4 L1 + LQI dọc | MPC tuyến tính không ràng buộc |
|---|---|---|---|
| 0,046 | 0/3 | 0/3 | 0/3 |
| 0,08 | 0/3 | 0/3 | 0/3 |
| 0,12 | 0/3 | 0/3 | 0/3 |
| 0,16 | 0/3 | 0/3 | 0/3 |
| 0,22 | 3/3 (hướng 3) | 3/3 (hướng 3) | 3/3 (góc tấn 3, hướng 3) |
| 0,3 | 3/3 (góc tấn 3, hướng 3) | 3/3 (mất kiểm soát 2, góc tấn 3, hướng 3) | 3/3 (mất kiểm soát 1, góc tấn 3, hướng 3) |
| 0,4 | 3/3 (mất kiểm soát 3, độ cao 2, góc tấn 3, hướng 3) | 3/3 (độ cao 3, góc tấn 3, hướng 3) | 3/3 (góc tấn 3, hướng 3, mất kiểm soát 1) |

### Máy bay nặng hơn

Cùng nhiệm vụ như trục trễ servo, thêm tải lên bộ A. Mỗi chuyến 50 s.

| Mức (kg thêm) | Bay đều cần gì | BM ngang + LQI dọc | PX4 L1 + LQI dọc | MPC tuyến tính không ràng buộc |
|---|---|---|---|---|
| 0 | cánh lái -14,7° khi bay bằng | 0/3 | 0/3 | 0/3 |
| 3 | cánh lái -18,7° khi bay bằng | 0/3 | 0/3 | 0/3 |
| 6 | cánh lái -22,7° khi bay bằng | 0/3 | 0/3 | 0/3 |
| 8 | cánh lái -25,3° khi bay bằng | 0/3 | 0/3 | 0/3 |
| 10 | cánh lái -28,0° khi bay bằng (**quá sức**) | 0/3 | 0/3 | 0/3 |
| 12 | cánh lái -30,6° khi bay bằng (**quá sức**) | 3/3 (độ cao 3) | 3/3 (độ cao 3) | 2/3 (độ cao 2) |

### Ắc quy vơi, nguồn yếu

Bộ B (500 W, dòng tối đa đúng brochure 17,86 A): leo 75 m với 1,5 m/s rồi tăng lên 28 m/s, gió mức MIL nhẹ. Ắc quy không được xả dưới 30 %. Mỗi chuyến 100 s.

| Mức (% ắc quy lúc đầu) | BM ngang + LQI dọc | PX4 L1 + LQI dọc | MPC tuyến tính không ràng buộc |
|---|---|---|---|
| 80 | 0/3 | 0/3 | 0/3 |
| 50 | 0/3 | 0/3 | 0/3 |
| 40 | 0/3 | 0/3 | 0/3 |
| 35 | 0/3 | 0/3 | 0/3 |
| 33 | 0/3 | 0/3 | 0/3 |
| 31 | 3/3 (độ cao 3) | 2/3 (độ cao 2) | 2/3 (độ cao 2) |

Vượt mức hỏng theo datasheet khi đủ giới hạn ([sim/kiem_gioi_han.py](../sim/kiem_gioi_han.py)): không chuyến nào.

## Tái lập

- Code: commit [`befb410`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/befb410fdd1be38b9947e2d4427a54cf3f42638b) <!-- tl -->
- Chạy lúc 2026-12-26 07:48 UTC, [lần chạy GitHub Actions](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/actions/runs/51916573390) <!-- tl -->
- Seed chuỗi gió: 1, 2, 3
- EMS: CascadeEMS (bài 44) cho mọi chuyến
- Python 3.13.18; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2, daqp 0.12.1 (ghim ở requirements.txt)
