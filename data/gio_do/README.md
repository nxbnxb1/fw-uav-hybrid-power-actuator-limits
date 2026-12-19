# Chuỗi gió đo thật dùng trong mô phỏng (Issue #1 mục 3)

## `mhkit_uWind_80m.csv`

| Mục | Nội dung |
|---|---|
| Cột | `t_s` (s), `u_m_s` (tốc độ gió ngang, m/s) |
| Mẫu | 30 000 mẫu, 50 Hz, 10 phút, không có giá trị thiếu |
| Độ cao | 80 m (theo tên cột `uWind_80m`) |
| Thời điểm | 01/03/2017 01:28 (cột `Timestamp` dạng ngày Excel; múi giờ không ghi) |
| Thống kê | U = 7,77 m/s, σ = 1,52 m/s sau khi trừ xu hướng tuyến tính (cường độ rối 20 %) |
| Nguồn | dữ liệu ví dụ của thư viện MHKiT, file `examples/data/loads/data_loads_example.csv` ở commit `6bad8fe4f2bd8a9bff66fb9607ed0900f09d0258` của https://github.com/MHKiT-Software/MHKiT-Python (sha256 file gốc `0fa93bf1…a2c9b98`, đầy đủ trong `scripts/lay_gio_do.py`) |
| Giấy phép | BSD 3-Clause (giấy phép của repo MHKiT: Alliance for Energy Innovation / NREL, Battelle / PNNL, NTESS / Sandia) |
| Tạo lại | `python scripts/lay_gio_do.py` (tải, kiểm sha256, chỉ giữ hai cột trên) |

**MHKiT chỉ ghi:** dữ liệu của một tua-bin gió trên đất liền, trích từ một cơ sở dữ liệu 331 file, mỗi file 10 phút lấy mẫu 50 Hz (sổ tay `examples/loads_example.ipynb`). **Không ghi** địa điểm, loại cảm biến, cột đo hay hướng gió.

**Giới hạn khi dùng** (chi tiết và số liệu ở [docs/GIO_DO.md](../../docs/GIO_DO.md)):
- Chỉ có **một kênh** (tốc độ gió ngang); không có gió đứng, mà gió đứng là kênh làm cánh lái độ cao chạm giới hạn nhiều nhất.
- Phổ dốc hơn nhiều so với −5/3 từ khoảng 0,1 Hz rồi phẳng ra trên 3 Hz: dấu hiệu cảm biến lọc mất tần cao (có thể là phong kế chén) cộng nhiễu, nên phần tần cao không đáng tin.
- Chỉ một đoạn 10 phút, gió vừa (7,8 m/s), không biết độ ổn định khí quyển.
