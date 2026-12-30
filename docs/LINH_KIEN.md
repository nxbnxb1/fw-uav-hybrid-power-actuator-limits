# Bảng tham số linh kiện của bộ A và bộ B

Máy bay dùng trong các thí nghiệm từ 22/12/2026. Bộ A là bộ chính, bộ B để thử nguồn yếu; hai bộ chỉ khác pin nhiên liệu, bộ điều áp và bình H₂. Giá trị lấy từ [config/bo_linh_kien.toml](../config/bo_linh_kien.toml), [config/hybrid.toml](../config/hybrid.toml) và [config/aerosonde.toml](../config/aerosonde.toml). Nếu bảng này lệch với `config/` thì `config/` đúng. Trang nguồn của từng giới hạn ở [GIOI_HAN.md](GIOI_HAN.md).

Cột "Nguồn": **hãng** = datasheet hoặc trang của hãng; **bài** = bài báo, sách trong [LITERATURE.md](LITERATURE.md); **giả định** = nhóm tự đặt, kèm khoảng siêu tham số nếu có.

## 1. Phần khác nhau giữa hai bộ

| Tham số | Bộ A | Bộ B | Nguồn |
|---|---|---|---|
| Pin nhiên liệu | IE-SOAR 800 W | Aerostak 500 W | hãng |
| Công suất tối đa | 800 W | 500 W | hãng |
| Công suất tới bus (sau DC/DC 0,95) | 760 W | 475 W | tính |
| Điện áp ra | 44,4 V, không đổi | 42,8 V (0 A) xuống 28 V (500 W) | A: giả định, vì hãng cho công suất đã ổn áp; B: hãng, nối thẳng hai đầu |
| Dòng tối đa | 18,02 A | 17,86 A | tính từ công suất |
| Tốc độ tăng dòng | 2,70 A/s [1,8; 3,6] | 2,68 A/s [1,79; 3,57] | giả định, hãng không công bố |
| Khối lượng pin nhiên liệu | 1,45 kg | 1,58 kg | hãng |
| Bộ điều áp H₂ | 0,315 kg | 0,25 kg | hãng |
| Bình H₂ 3 L / 300 bar | 1,80 kg | 1,75 kg | hãng |
| Lượng H₂ | khoảng 60 g | khoảng 60 g | tính |
| **Tổng khối lượng máy bay** | **16,65 kg** | **16,67 kg** | tính |

## 2. Phần giống nhau

| Linh kiện | Tham số | Giá trị | Nguồn |
|---|---|---|---|
| **Khung Aerosonde** | Khối lượng (thân, servo, điện tử, động cơ) | 11 kg [8; 11] | giả định; 11 kg là số của BM |
| | Diện tích cánh / sải cánh / dây cung | 0,55 m² / 2,9 m / 0,19 m | bài (BM) |
| **Động cơ AXI 5345/20** (mẫu do BM chọn) | Hằng số tốc độ | 145 vòng/phút/V | bài (BM), khớp số của hãng |
| | Điện trở / dòng không tải | 42 mΩ / 1,5 A | bài (BM), khớp số của hãng |
| | Dòng tối đa | 85 A trong 60 s | hãng |
| | Công suất tối đa | 3870 W | hãng |
| **Cánh quạt APC 20x10E** (mẫu do BM chọn) | Đường kính | 0,508 m | bài (BM) |
| | Hệ số lực đẩy, mô men | xem `[motor]` trong [config/aerosonde.toml](../config/aerosonde.toml) | bài (BM) |
| | Vòng quay tối đa | 7500 vòng/phút | hãng |
| **Ga** | Khoảng | 0 đến 100 % | bài (BM) |
| | Tốc độ đổi ga | 30 %/s [30; 50] | bài 43; là cài đặt của bộ lái PX4 |
| **Cánh lái và servo** (chưa chọn mẫu) | Góc tối đa | ±27,5° [25; 30] | giả định, giữa khoảng từ hai bài báo |
| | Tốc độ quay | 178°/s [75; 235] | bài (Simmons 2023) |
| | Trễ | 0,046 s [0,03; 0,07] | bài (Simmons 2023) |
| **Ắc quy A123 26650**, 13 cell nối tiếp | Điện áp danh định / dung lượng | 42,9 V / 2,3 Ah (khoảng 99 Wh) | hãng |
| | Dòng xả liên tục / xung 10 s | 70 A / 120 A | hãng |
| | Dòng sạc / điện áp sạc mỗi cell | 4,6 A / 3,6 V | bài 19, 21, 22 / hãng |
| | Mức pin được dùng | 30 đến 90 %, bắt đầu 80 % | giả định; 90 % theo bài 37 |
| | Khối lượng | 0,91 kg | hãng (70 g mỗi cell) |
| **Siêu tụ Yunasko**, 2 module nối tiếp | Điện áp | 50 V, dùng xuống tới 25 V | bài 1, 43, 45 / bài 44 |
| | Điện dung / điện trở | 4,36 F / 0,142 Ω | bài 43 |
| | Dòng xung | 50 A | bài 1, 43, 45 |
| | Năng lượng dùng được | khoảng 4,1 kJ | tính |
| | Khối lượng | 0,56 kg | bài 1 |
| **DC/DC** (chưa chọn mẫu) | Hiệu suất | 0,95 | bài 13, 38 |
| | Khối lượng | 0,62 kg | bài 13 |
| **Thiết bị điện tử** | Công suất tiêu thụ | 20 W | giả định |

## 3. Lưu ý

- **Động cơ và cánh quạt:** mẫu và mọi hệ số tính lực đẩy, dòng điện đều lấy từ BM. Trang của hãng chỉ bổ sung các giới hạn mà BM không cho: 85 A, 3870 W, 7500 vòng/phút.
- **Giới hạn nằm trong mô phỏng:** công suất và tốc độ tăng dòng pin nhiên liệu, ga, cánh lái, ắc quy, siêu tụ.
- **Chỉ kiểm sau khi bay:** dòng và công suất động cơ, vòng quay cánh quạt, dòng xung ắc quy ([sim/kiem_gioi_han.py](../sim/kiem_gioi_han.py)).
- **Chưa chọn mẫu cụ thể:** servo, DC/DC, bộ điều tốc động cơ (ESC). Mẫu đề xuất cho servo và ESC ở [GIOI_HAN.md](GIOI_HAN.md) mục 2.3 và 2.4.
- Góc nghiêng 45° là giới hạn an toàn của bộ lái theo bài 37, không phải giới hạn linh kiện.
