# Gió đo thật: tìm dữ liệu, phát lại trong mô phỏng, so với Dryden (Issue #1 mục 3)

Làm ngày 17/12/2026, tiếp theo khảo sát [GIO.md](GIO.md) (15/12) và PR #4 (σ, L là siêu tham số có khoảng, phương án P2). Ở đây làm phương án **P5** (phát lại chuỗi gió đo) và **P3** (khớp Dryden từ dữ liệu đo) của GIO.md mục C, trên chuỗi đo duy nhất lấy được tự động.

## Trả lời hai ô của mục 3

1. **Kiểm lại và bổ sung khảo sát.** Đã đọc lại GIO.md: bảng A (70 bài) và bảng B (12 nguồn mới) khớp với thống kê và kết luận. Kết luận giữ nguyên: bài điều khiển UAV cánh bằng thường dùng Dryden kèm gió đều (theo BM hoặc JSBSim), mức "nhẹ/vừa", hầu như không ghi σ, L, độ cao; không bài nào phát lại gió đo cho UAV cánh bằng. Bổ sung ở đây: (a) các bộ dữ liệu đo cao tần công khai mới tìm thấy và tình trạng truy cập (mục 1); (b) kết quả phát lại một chuỗi gió đo và so với Dryden (mục 3), đúng khoảng trống "W-d" mà GIO.md nêu.
2. **Gió thực đo.** **Làm được một phần:** phát lại và khớp Dryden cho **kênh dọc** từ một chuỗi đo 80 m, 50 Hz. **Chưa làm được kênh đứng** (kênh làm cánh lái độ cao chạm giới hạn nhiều nhất) vì chưa lấy được dữ liệu gió đứng cao tần công khai qua mạng của máy làm việc hoặc GitHub Actions. Mục 4 ghi cách làm tiếp; code đã sẵn để nhận thêm kênh v, w.

## 1. Tìm dữ liệu đo cao tần (17/12)

| Nguồn | Đo gì | Độ cao | Tần số | Giấy phép | Lấy được tự động? | Ghi chú |
|---|---|---|---|---|---|---|
| Dữ liệu ví dụ MHKiT (`data_loads_example.csv`) | tốc độ gió ngang | 80 m | 50 Hz, 10 phút | BSD 3-Clause | **Có** (GitHub) | **Đang dùng**; không rõ địa điểm, cảm biến ([data/gio_do/README.md](../data/gio_do/README.md)) |
| Cột đo NWTC M4/M5 135 m (NREL) | cột khí tượng đo gió vào tua-bin | tới 135 m | chưa kiểm | công khai, theo báo cáo NREL/TP-5000-72091 (chỉ đọc đoạn tóm tắt) | Không: máy chủ nrel.gov không truy cập được từ máy làm việc | Cần kiểm loại cảm biến, tần số; có thể tải tay qua trình duyệt |
| Tháp BAO 300 m, phong kế siêu âm mọi tầng (XPIA) | phong kế siêu âm | tới 300 m | "tần cao" ở bản 00 (chưa kiểm số) | CC BY, doi:10.21947/1328878 | Không: dữ liệu ở a2e.energy.gov, cần tài khoản | Chỉ đọc trang mô tả trên OEDI |
| WFIP2, trạm ANL 80 m (Physics site-12) | phong kế siêu âm, có thành phần gió đứng | 80 m | chưa kiểm | CC BY | Không: a2e.energy.gov, cần tài khoản | Chỉ đọc trang mô tả |
| Dữ liệu bay X8 của [67] (Loughborough) | gió ước lượng bằng bộ quan sát khi bay | bay thấp | theo nhật ký | CC BY-NC 4.0 | Tải được (figshare), **không đọc được** | File `.mat` lưu đối tượng MATLAB (timeseries), scipy không mở; gió là ước lượng băng thông thấp |
| FESSTVaL MASC-3 [140] | UAS | 90–580 m | 100 Hz (chỉ công bố σ theo đoạn) | CC BY 4.0 | — | Không có chuỗi (đã ghi trong GIO.md) |

## 2. Cách làm ([sim/gio_do.py](../sim/gio_do.py), [scripts/thu_gio_do.py](../scripts/thu_gio_do.py))

- **Phát lại** (giả thiết Taylor "đóng băng"): chuỗi đo ở một điểm với gió trung bình U là ảnh của trường gió trôi qua với tốc độ U. Máy bay bay với tốc độ khí V đi qua cùng cấu trúc nhanh hơn V/U lần, nên ở thời điểm t gặp giá trị đo ở t·V/U. Chỉ dùng phần dao động (trừ xu hướng tuyến tính) đặt vào trục thân x, như kênh u của Dryden. Chuỗi 10 phút ứng với 4,66 km, máy bay 25 m/s đi hết trong 187 s; phần còn lại phát bản đảo chiều thời gian (không có bước nhảy). Phát cả chiều xuôi và chiều ngược để có hai mẫu.
- **Khớp Dryden** kênh dọc theo hai cách: thang tích phân (L = U·T, T là tích phân hàm tự tương quan tới lần đầu cắt 0) và khớp phổ (bình phương tối thiểu trên log phổ Welch, dải 0,005–0,1 Hz). Phổ Dryden dọc ở điểm cố định: S(f) = 4σ²(L/U) / [1 + (2πfL/U)²] (đổi từ MIL-F-8785C [113], nhóm tự đổi; kiểm bằng tích phân trong tests/test_gio_do.py).
- **So sánh**: bộ mốc (BM Ch. 6, ωn = 9) bay nhiệm vụ chuẩn chịu (a) hai chuỗi đo, (b) 30 chuỗi Dryden với tham số khớp, chỉ kênh dọc trong mọi trường hợp. Chuỗi đo nằm ngoài dải 5–95 % của Dryden ở chỉ tiêu nào thì Dryden bỏ sót điều gì đó của chuỗi đo ở chỉ tiêu đó.
- **Kiểm giả thuyết tần cao**: thêm một bộ 30 chuỗi Dryden (khớp phổ) cho qua bộ lọc thông thấp bậc một có tần số cắt khớp với phần tần cao của phổ đo.

## 3. Kết quả ([results/gio_do.md](../results/gio_do.md), hình [phổ](../results/gio_do_pho.png), [diễn biến](../results/gio_do.png))

**Chuỗi đo:**
- U = 7,77 m/s, σu = 1,52 m/s (cường độ rối 20 %). Phân bố gần Gauss: độ lệch 0,29, độ nhọn dư 0,06, đúng như [138] ghi cho kênh dọc.
- Lu = 68 m (thang tích phân) hoặc 98 m (khớp phổ). Nhỏ hơn nhiều so với Lu = 200 m của BM và 263 m của MIL-F-8785C ở 100 m (tính bằng sim/gio.tham_so_mil), nhưng nằm trong khoảng 36–1033 m của PR #4.
- **Phổ** khớp Dryden tới khoảng 0,3 Hz ở điểm đo (khoảng 1 Hz với máy bay). Trên đó phổ đo dốc hơn hẳn và thấp hơn Dryden 3 lần ở 1 Hz. Trên 3 Hz phổ phẳng ra và có các đỉnh hẹp, là dấu hiệu nhiễu hoặc dao động kết cấu, không phải gió.
- Lọc thông thấp bậc một khớp được phần này với f_c = 0,82 Hz ở điểm đo (2,6 Hz với máy bay). Nếu nguyên nhân là phong kế chén thì hằng số quãng đường d = U/(2πf_c) ≈ 1,5 m, cỡ thường gặp của phong kế chén. Vì vậy **chưa biết phần tần cao thấp là do gió thật hay do cảm biến**.

**Vòng kín** (bộ mốc, chỉ kênh dọc; trung vị [5–95 %] của 30 chuỗi Dryden). Số cập nhật 22/12/2026 theo lần chạy Actions với lệnh độ cao dốc `lenh_doc`; bản 17/12 dùng lệnh bậc nên số khác:

| Chỉ tiêu | Gió đo (xuôi / ngược) | Dryden khớp phổ | Dryden khớp phổ + lọc thông thấp |
|---|---|---|---|
| Thời gian ở giới hạn tốc độ ga (s) | **73,9 / 72,7** | 136 [131–141] | 29,9 [17,5–47,3] |
| Thời gian ga bị nguồn cắt (s) | 22,0 / 18,9 | 16,4 [3,63–33,9] | 18,7 [4,73–37,4] |
| RMS sai số tốc độ (m/s) | 1,49 / 1,28 | 1,21 [1,08–1,44] | 1,18 [1,04–1,41] |
| Dao động q đỉnh-đỉnh, đoạn ổn định (độ/s) | 9,79 / 11,9 | 12,2 [10,1–15,0] | 11,3 [9,18–14,5] |
| Mất kiểm soát (số lần) | 0 / 2 | 0 / 30 | 0 / 30 |

- **Phát hiện chính:** thời gian ga nằm ở giới hạn tốc độ (0,3 /s) **phụ thuộc gần như hoàn toàn vào năng lượng gió ở tần 1–3 Hz** (với máy bay). Dryden không lọc cho 136–153 s; cùng Dryden đó bỏ phần trên 2,6 Hz chỉ còn 30 s; gió đo nằm giữa (73–74 s), ngoài dải của cả hai. Các chỉ tiêu khác (dao động q, công suất, ga bị nguồn cắt, SOC) của gió đo phần lớn nằm trong dải Dryden, hoặc chỉ lệch ở một trong hai chiều phát (nghĩa là do biến động của một mẫu).
- **Hệ quả cho nhóm:** mọi kết luận dựa trên "thời gian ở giới hạn tốc độ ga" (ví dụ T1, results/gio.md: ga ở giới hạn khoảng 135/200 s) **phụ thuộc vào mô hình gió ở tần cao**, phần mà Dryden (độ dốc −2 thay vì −5/3) và dữ liệu đo này đều không chắc. Cùng lúc, giới hạn tốc độ ga 0,3 /s cũng là siêu tham số (PR #9: [0,3; 0,5] /s). Nên báo cáo chỉ tiêu này kèm độ nhạy theo cả hai, hoặc dùng thêm chỉ tiêu ít nhạy tần cao hơn (ví dụ thời gian ga bị nguồn cắt, thứ hầu như không đổi giữa các mô hình gió trên).
- Kênh dọc với σ, L khớp: Dryden mô tả được phần lớn tác động lên vòng kín, trừ phần tần cao. Kết quả này **chưa nói gì về kênh đứng**.

## 4. Làm tiếp (đề xuất, chờ nhóm chọn)

1. **Lấy dữ liệu phong kế siêu âm 3 chiều ở khoảng 100 m** (BAO, WFIP2, hoặc NWTC nếu đúng là phong kế siêu âm). Cần một người tải tay vì máy làm việc không vào được nrel.gov, a2e cần tài khoản. Đặt vào `data/gio_do/` cùng định dạng (`t_s,u_m_s,v_m_s,w_m_s`). `sim/gio_do.phat_lai` đã nhận v, w; cần thêm khớp phổ kênh đứng (dạng Dryden khác kênh dọc) và chạy lại `scripts/thu_gio_do.py`.
2. **Coi năng lượng gió tần cao là siêu tham số** (ví dụ tần số cắt hoặc độ dốc phổ trên 1 Hz). Báo cáo chỉ tiêu ga theo khoảng này, như PR #4 đã làm với σ, L.
3. Nếu có nhật ký bay thật của nhóm (PX4/ArduPilot), khớp Dryden theo P3 bằng cùng code `khop_dryden`.

## Mức chắc chắn

- Chắc: các con số tính từ chuỗi đo và mô phỏng (do code trong repo tạo ra, tái lập được).
- Chưa chắc: nguồn gốc và cảm biến của chuỗi đo (MHKiT không ghi); giải thích "phong kế chén" chỉ là giả thuyết khớp số. Một chuỗi 10 phút, một kênh, một điều kiện khí quyển: chỉ là kiểm chứng ban đầu, không đủ để khái quát.
