# Thử gió P2: Dryden với σ, L là siêu tham số có khoảng (tạo bởi scripts/thu_gio_p2.py, BẢN NHÁP)

## Mục đích

Phương án P2 của docs/GIO.md mục C: thay vì một mức gió cố định, coi σ và L của Dryden là siêu tham số có khoảng lấy theo số đo trong tóm tắt [134], [139] ([140] chưa có số), rồi xem các chỉ tiêu chạm giới hạn cơ cấu chấp hành trên nhiệm vụ chuẩn đổi thế nào trên cả khoảng. Đây là phép khảo sát độ nhạy, chưa phải kết luận về gió thật.

## Cách chạy

Nhiệm vụ chuẩn (sim/kich_ban.py, 200 s), mô hình đầy đủ (HybridUAV, gioi_han_nguon=True), bộ mốc BM ωn = 9 như scripts/thu_gio.py. Bộ lọc Dryden V = 25 m/s, mức MIL tính tại h_ref = 100 m. Mỗi ca có gió chạy 3 seed (1, 2, 3); cùng seed thì cùng chuỗi nhiễu trắng ở mọi ca (ghép cặp). Ô bảng ghi trung vị [nhỏ nhất – lớn nhất] qua các seed.

- A. Quét σ: Gio("mil_nhe", k_sigma=k). Giữ dạng MIL tại h_ref (σu = σv = 1.380·σw theo [113] Hình 11; L của MIL) và đổi σw. Trục quét là σw: đầu dưới và mốc [134] khớp đúng σw của nguồn, còn σu, σv theo tỉ lệ MIL nên khác σu, σv của nguồn (xem C).
- B. Quét L ở σ mức vừa MIL (k = 2): bộ L của [134] (đầu dưới), của MIL tại h_ref (ca A, k = 2), của [139] (đầu trên).
- C. Nguyên bộ σ, L của [139] (100 m) và của [134], so với ca A cùng σw.

## Khoảng quét và nguồn từng đầu khoảng (sim/gio.khoang_p2)

| Đại lượng | Mốc | (u; v; w) | Nguồn | Nội dung theo tóm tắt, lý do |
|---|---|---|---|---|
| σ (m/s) | đầu dưới | 0.34; 0.30; 0.23 | [139] Bảng 4.3 (docs/tom_tat/139.md), độ cao 100 m | σ khớp phổ von Kármán từ chuyến bay 23 của UAV cánh bằng GustAV (7,52 kg), đoạn bay bằng 130 s ở 100 m trên cánh đồng gần Stouffville, gió trung bình 5,00 m/s; nhỏ nhất ở cả ba trục trong ba độ cao 50/75/100 m. Một chuyến bay, tác giả coi là sơ bộ; sai số hệ thống đo gió ~0,5 m/s cùng bậc với σ đo được (0,2–0,5 m/s). |
| σ (m/s) | mốc giữa (σ đo lớn nhất) | 0.96; 0.84; 0.57 | [134] §V-A (docs/tom_tat/134.md) | Dryden khớp vào phần dư (sau khi trừ trường gió trung bình mô hình hóa bằng quá trình Gauss) của gió ước lượng khi bay EasyGlider 1,35 kg; σ ĐÃ phóng để bao 99,99 % trường hợp xấu nhất, bài không đưa giá trị khớp gốc. Thang L nhỏ (10–36 m) phản ánh bay gần sườn núi. Là σ đo lớn nhất có trong các tóm tắt của repo. |
| σ (m/s) | đầu trên | 3.19; 3.19; 2.31 | SIÊU THAM SỐ, chưa có nguồn đo; tạm lấy mức "mạnh" MIL-F-8785C [113] (u20 = 45 kt) tại h_ref | Không tóm tắt nào trong repo có σ đo ở 100–200 m trong ngày gió mạnh: [139] là một ngày gió nhẹ, [134] đo sát sườn núi với máy bay 1,35 kg, [140] chưa có số. Đầu trên lấy tạm mức mạnh của mô hình tiêu chuẩn đang dùng ([113] §3.7.3.4, Hình 10, 11; u20 = 45 kt đọc trên Hình 9) để quét tới vùng chạm giới hạn cơ cấu chấp hành. Tóm tắt [139] (nhóm tính) cho σ khớp gấp 1,3–2,3 lần σ MIL cùng ngày, nhưng σ MIL đó tính từ U6m nội suy nghi vấn nên không dùng tỉ số này để nâng đầu trên. |
| σ (m/s) | chưa dùng | – | SIÊU THAM SỐ, chưa có nguồn ([140], docs/tom_tat/140.md) | Bộ dữ liệu FESSTVaL (MASC-3, 90–580 m trên mặt đất, 53 chuyến) có độ lệch chuẩn gió theo từng đoạn bay ~2,5 km, nhưng nhóm chỉ đọc trang mô tả, chưa tải dữ liệu nên tóm tắt không có số. Khi tải được, dùng σ ở 100–200 m của [140] để kiểm hoặc thay hai đầu khoảng σ. |
| L (m) | đầu dưới | 36; 20; 10 | [134] §V-A (docs/tom_tat/134.md) | Lu, Lv, Lw khớp cùng với σ ở trên; tóm tắt ghi thang nhỏ phản ánh bay gần sườn núi, rất khác MIL-F-8785C ở 100–200 m; bài không công bố phương pháp khớp và độ dài dữ liệu dùng để khớp. |
| L (m) | đầu trên | 655; 695; 1033 | [139] Bảng 4.3 (docs/tom_tat/139.md), độ cao 100 m | L khớp von Kármán ở 100 m, lớn nhất ở cả ba trục trong ba độ cao; Lw khớp lớn hơn nhiều lần MIL (Lw = h). L hàng trăm mét tương đương 6–30 s bay so với đoạn đo 100–130 s nên rất bất định (tác giả tự nhận không đủ dữ liệu). Dùng L của phổ von Kármán cho bộ lọc Dryden là giả thiết của nhóm. |
| L (m) | chưa dùng | – | SIÊU THAM SỐ, chưa có nguồn ([140], docs/tom_tat/140.md) | [140] không cho L: bản công khai chỉ có giá trị theo đoạn bay, không có chuỗi cao tần nên không khớp phổ được. |
| σ (m/s) / L (m) | tham chiếu mil_nhe tại 100 m | σ 1.06; 1.06; 0.77 / L 263; 263; 100 | [113] §3.7.3.4, Hình 9–11 (tom_tat/113.md) | σw = 0,1·u20, u20 = 15 kt đọc trên Hình 9 |
| σ (m/s) / L (m) | tham chiếu mil_vua tại 100 m | σ 2.13; 2.13; 1.54 / L 263; 263; 100 | [113] §3.7.3.4, Hình 9–11 (tom_tat/113.md) | σw = 0,1·u20, u20 = 30 kt đọc trên Hình 9 |
| σ (m/s) / L (m) | tham chiếu mil_manh tại 100 m | σ 3.19; 3.19; 2.31 / L 263; 263; 100 | [113] §3.7.3.4, Hình 9–11 (tom_tat/113.md) | σw = 0,1·u20, u20 = 45 kt đọc trên Hình 9 |

## Kết quả chính (số do script điền từ lần chạy này)

Tóm gọn:

1. Trong phần khoảng σ có số đo (σw = 0.23–0.57 m/s, [139] đến [134], dạng MIL), thời gian ở giới hạn góc cánh lái độ cao lớn nhất qua mọi seed là 0.06 s; thời gian ở giới hạn tốc độ ga (trung vị) 38.32–53.31 s, so với 38.07 s khi không gió.
2. Đi tiếp tới đầu trên (σw = 2.31 m/s, SIÊU THAM SỐ): giới hạn góc cánh lái 0.06 s (MIL nhẹ) → 2.72 s (MIL vừa) → 13.15 s; giới hạn tốc độ ga 72.84 → 134.16 → 161.37 s (trung vị, nhiệm vụ 200 s).
3. Đổi L ở σ mức vừa: L của [134] cho 38.45 s ở giới hạn góc cánh lái, so với 2.72 s (L MIL) và 0.04 s (L của [139]); con số của L [134] lớn hơn 13.15 s khi giữ L MIL và tăng σ lên đầu trên.
4. Nguyên bộ σ, L của [134] cho 1.82 s ở giới hạn góc cánh lái và 147.57 s ở giới hạn tốc độ ga, so với 0.00 s và 53.31 s của dạng MIL cùng σw; nguyên bộ [139] cho 36.43 s so với 38.32 s ở giới hạn tốc độ ga. Ở cùng σw, dùng σu, σv và L của nguồn thay cho dạng MIL làm kết quả đổi rõ (phần B cho thấy riêng L đã làm đổi), nên quét σ mà giữ L của MIL là chưa đủ: cần quét L cùng σ.
5. Thời gian ga bị nguồn cắt trên các ca quét σ nằm trong 0.00–54.73 s qua các seed; trung vị theo σ không đơn điệu. Cần nhiều seed hơn trước khi kết luận về chỉ tiêu này.

Chi tiết:

- Mất kiểm soát (mô phỏng dừng sớm): không ca nào.
- Ở giới hạn góc cánh lái độ cao (s): không gió 0.00; σw = 0.23 m/s ([139]) 0.00; σw = 0.57 ([134]) 0.00 [0.00–0.06]; MIL nhẹ 0.06 [0.00–0.43]; MIL vừa 2.72 [2.64–3.89]; σw = 2.31 (đầu trên) 13.15 [10.48–13.99]. Trung vị theo σ: tăng đơn điệu.
- Ở giới hạn tốc độ cánh lái độ cao (s): không gió 0.03; σw = 0.23 m/s ([139]) 0.00 [0.00–0.01]; σw = 0.57 ([134]) 0.02 [0.00–0.02]; MIL nhẹ 0.02 [0.00–0.05]; MIL vừa 0.02 [0.01–0.03]; σw = 2.31 (đầu trên) 0.00 [0.00–0.08]. Trung vị theo σ: không đơn điệu.
- Ở giới hạn tốc độ ga (s): không gió 38.07; σw = 0.23 m/s ([139]) 38.32 [34.19–39.42]; σw = 0.57 ([134]) 53.31 [44.47–57.51]; MIL nhẹ 72.84 [61.95–84.89]; MIL vừa 134.16 [121.00–134.34]; σw = 2.31 (đầu trên) 161.37 [153.66–162.01]. Trung vị theo σ: tăng đơn điệu.
- Ga bị nguồn cắt (s): không gió 37.57; σw = 0.23 m/s ([139]) 37.71 [33.62–38.85]; σw = 0.57 ([134]) 39.01 [29.65–43.35]; MIL nhẹ 38.58 [24.43–52.73]; MIL vừa 36.02 [5.02–43.60]; σw = 2.31 (đầu trên) 27.57 [0.00–43.20]. Trung vị theo σ: không đơn điệu.
- RMS sai số độ cao (m): không gió 26.75; σw = 0.23 m/s ([139]) 28.29 [26.56–28.40]; σw = 0.57 ([134]) 29.04 [25.78–30.66]; MIL nhẹ 29.61 [25.22–32.06]; MIL vừa 32.27 [22.48–36.41]; σw = 2.31 (đầu trên) 44.21 [22.03–50.13]. Trung vị theo σ: tăng đơn điệu.
- RMS sai số tốc độ (m/s): không gió 0.99; σw = 0.23 m/s ([139]) 1.02 [1.00–1.02]; σw = 0.57 ([134]) 1.13 [1.04–1.15]; MIL nhẹ 1.22 [1.15–1.25]; MIL vừa 1.71 [1.71–1.72]; σw = 2.31 (đầu trên) 2.45 [2.44–2.94]. Trung vị theo σ: tăng đơn điệu.
- Đổi L ở σ mức vừa, ở giới hạn góc cánh lái độ cao (s): L [134] 38.45; L MIL 2.72; L [139] 0.04 (trung vị).
- Đổi L ở σ mức vừa, ở giới hạn tốc độ cánh lái độ cao (s): L [134] 3.63; L MIL 0.02; L [139] 0.00 (trung vị).
- Đổi L ở σ mức vừa, ở giới hạn tốc độ ga (s): L [134] 184.25; L MIL 134.16; L [139] 98.01 (trung vị).
- Đổi L ở σ mức vừa, ga bị nguồn cắt (s): L [134] 21.96; L MIL 36.02; L [139] 44.89 (trung vị).
- Đổi L ở σ mức vừa, RMS sai số độ cao (m): L [134] 77.52; L MIL 32.27; L [139] 31.51 (trung vị).
- Đổi L ở σ mức vừa, RMS sai số tốc độ (m/s): L [134] 3.76; L MIL 1.71; L [139] 1.78 (trung vị).
- Nguyên bộ nguồn so với dạng MIL cùng σw, ở giới hạn góc cánh lái độ cao (s): [139] 0.00 so với 0.00; [134] 1.82 so với 0.00 (trung vị).
- Nguyên bộ nguồn so với dạng MIL cùng σw, ở giới hạn tốc độ cánh lái độ cao (s): [139] 0.00 so với 0.00; [134] 0.03 so với 0.02 (trung vị).
- Nguyên bộ nguồn so với dạng MIL cùng σw, ở giới hạn tốc độ ga (s): [139] 36.43 so với 38.32; [134] 147.57 so với 53.31 (trung vị).
- Nguyên bộ nguồn so với dạng MIL cùng σw, ga bị nguồn cắt (s): [139] 35.92 so với 37.71; [134] 30.00 so với 39.01 (trung vị).

## Giới hạn của bản nháp

- Ít seed (3 mỗi ca) nên khoảng [nhỏ nhất – lớn nhất] chỉ cho thấy độ phân tán, chưa phải khoảng tin cậy.
- Đầu trên của σ là SIÊU THAM SỐ chưa có nguồn đo (tạm bằng mức mạnh MIL); số đo σ trong các tóm tắt của repo chỉ tới σw = 0.57 m/s ([134], đã phóng). [140] có σ theo đoạn bay ở 90–580 m nhưng chưa tải nên chưa dùng.
- Nguồn đo yếu: [139] một chuyến bay một ngày, sai số đo cùng bậc σ; [134] sát sườn núi, máy bay 1,35 kg, không cho σ trước khi phóng. σ, L của [139] khớp phổ von Kármán, dùng cho Dryden là giả thiết của nhóm.
- Vẫn là Dryden Gauss, dừng; bộ lọc dùng V = 25 m/s và h_ref = 100 m cố định trong khi nhiệm vụ bay 100 → 200 m, 25 → 30 m/s (giới hạn chung của sim/gio.py). Chưa có gió đều, cắt gió, giật, gió phi Gauss (P4).
- Chỉ một bộ điều khiển (bộ mốc BM ωn = 9); chưa so thứ hạng bộ điều khiển trên khoảng σ, L.
- RMS sai số độ cao gồm cả bậc lệnh 100 → 200 m (không gió đã là 26.75 m), nên phản ánh gió kém hơn các chỉ tiêu thời gian ở giới hạn.
- Các chỉ tiêu tính bởi sim/kich_ban.chi_tieu; mô phỏng dừng sớm (mất kiểm soát) thì các chỉ tiêu thời gian bị cắt ngắn theo.

## Các ca chạy

| Mã | Phần | Ca | k_sigma (so với MIL nhẹ) | σu; σv; σw (m/s) | Lu; Lv; Lw (m) |
|---|---|---|---|---|---|
| khong | A | không gió | 0 | – | – |
| A_k0.2981 | A | đầu dưới [139] | 0.298 | 0.32; 0.32; 0.23 | 263; 263; 100 |
| A_k0.7387 | A | σw đo lớn nhất [134] | 0.739 | 0.79; 0.79; 0.57 | 263; 263; 100 |
| A_k1.0000 | A | MIL nhẹ | 1.000 | 1.06; 1.06; 0.77 | 263; 263; 100 |
| A_k1.5000 | A | k = 1.5 | 1.500 | 1.60; 1.60; 1.16 | 263; 263; 100 |
| A_k2.0000 | A | MIL vừa | 2.000 | 2.13; 2.13; 1.54 | 263; 263; 100 |
| A_k2.5000 | A | k = 2.5 | 2.500 | 2.66; 2.66; 1.93 | 263; 263; 100 |
| A_k3.0000 | A | đầu trên (MIL mạnh) | 3.000 | 3.19; 3.19; 2.31 | 263; 263; 100 |
| B_L134 | B | L của [134] | 2.000 | 2.13; 2.13; 1.54 | 36; 20; 10 |
| B_L139 | B | L của [139] | 2.000 | 2.13; 2.13; 1.54 | 655; 695; 1033 |
| C_139 | C | nguyên bộ [139] 100 m | 0.298 | 0.34; 0.30; 0.23 | 655; 695; 1033 |
| C_134 | C | nguyên bộ [134] | 0.739 | 0.96; 0.84; 0.57 | 36; 20; 10 |

## Bảng A: quét σ (dạng MIL tại h_ref, L của MIL)

| Chỉ tiêu | σw = 0.00 (không gió) | σw = 0.23 (đầu dưới [139]) | σw = 0.57 (σw đo lớn nhất [134]) | σw = 0.77 (MIL nhẹ) | σw = 1.16 (k = 1.5) | σw = 1.54 (MIL vừa) | σw = 1.93 (k = 2.5) | σw = 2.31 (đầu trên (MIL mạnh)) |
|---|---|---|---|---|---|---|---|---|
| mất kiểm soát (s) | - | - | - | - | - | - | - | - |
| RMS sai số độ cao (m) | 26.75 | 28.29 [26.56–28.40] | 29.04 [25.78–30.66] | 29.61 [25.22–32.06] | 30.98 [23.07–34.24] | 32.27 [22.48–36.41] | 36.30 [22.30–41.65] | 44.21 [22.03–50.13] |
| RMS sai số tốc độ (m/s) | 0.99 | 1.02 [1.00–1.02] | 1.13 [1.04–1.15] | 1.22 [1.15–1.25] | 1.43 [1.35–1.46] | 1.71 [1.71–1.72] | 2.14 [2.04–2.35] | 2.45 [2.44–2.94] |
| dao động độ cao đỉnh-đỉnh, đoạn ổn định (m) | 1.91 | 2.42 [2.02–2.47] | 3.41 [2.73–3.91] | 3.98 [2.93–4.13] | 5.54 [4.16–6.02] | 5.72 [5.23–6.19] | 8.01 [6.89–9.57] | 20.08 [17.76–30.98] |
| dao động q đỉnh-đỉnh, đoạn ổn định (độ/s) | 6.46 | 8.52 [8.06–8.54] | 13.45 [12.72–15.10] | 16.39 [14.83–17.27] | 20.61 [19.39–23.70] | 26.07 [24.90–30.19] | 30.24 [26.88–31.78] | 39.24 [32.97–52.60] |
| dao động công suất động cơ đỉnh-đỉnh, đoạn ổn định (W) | 156.35 | 415.35 [382.26–482.32] | 743.53 [633.30–792.43] | 932.98 [770.11–940.17] | 1182.07 [998.93–1225.21] | 1408.54 [1122.23–1422.08] | 1549.43 [1184.66–1670.72] | 1481.86 [1334.71–1781.89] |
| |de| lớn nhất (độ) | 25.89 | 25.58 [25.47–25.83] | 26.77 [26.46–27.50] | 27.50 [27.45–27.50] | 27.50 | 27.50 | 27.50 | 27.50 |
| |lệnh de| lớn nhất (độ) | 25.89 | 25.58 [25.47–25.91] | 26.77 [26.46–28.32] | 29.06 [27.45–29.59] | 29.06 [28.81–31.01] | 33.25 [31.24–34.03] | 35.50 [33.79–38.23] | 37.68 [36.02–41.03] |
| thời gian ở giới hạn góc cánh lái độ cao (s) | 0.00 | 0.00 | 0.00 [0.00–0.06] | 0.06 [0.00–0.43] | 0.59 [0.50–1.71] | 2.72 [2.64–3.89] | 7.44 [6.24–7.80] | 13.15 [10.48–13.99] |
| thời gian ở giới hạn tốc độ cánh lái độ cao (s) | 0.03 | 0.00 [0.00–0.01] | 0.02 [0.00–0.02] | 0.02 [0.00–0.05] | 0.03 [0.00–0.06] | 0.02 [0.01–0.03] | 0.00 [0.00–0.04] | 0.00 [0.00–0.08] |
| thời gian ở giới hạn tốc độ ga (s) | 38.07 | 38.32 [34.19–39.42] | 53.31 [44.47–57.51] | 72.84 [61.95–84.89] | 109.02 [97.38–117.12] | 134.16 [121.00–134.34] | 148.89 [140.04–151.43] | 161.37 [153.66–162.01] |
| thời gian ga bị cắt do nguồn (s) | 37.57 | 37.71 [33.62–38.85] | 39.01 [29.65–43.35] | 38.58 [24.43–52.73] | 36.65 [16.25–54.73] | 36.02 [5.02–43.60] | 29.08 [1.78–45.13] | 27.57 [0.00–43.20] |
| thời gian góc tấn ngoài bao bay (s) | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| |theta| lớn nhất (độ) | 16.53 | 17.03 [17.00–17.34] | 18.31 [17.48–19.33] | 19.00 [17.84–20.25] | 19.82 [18.25–21.70] | 20.33 [18.85–23.11] | 20.77 [19.70–24.59] | 21.40 [21.34–26.72] |
| thời gian nguồn không cấp đủ tải (s) | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| H2 đã dùng (g) | 1.71 | 1.70 [1.70–1.71] | 1.70 [1.68–1.74] | 1.70 [1.68–1.74] | 1.71 [1.67–1.73] | 1.69 [1.65–1.71] | 1.67 [1.62–1.71] | 1.64 [1.59–1.72] |
| SOC cuối | 0.72 | 0.72 [0.72–0.72] | 0.72 [0.71–0.73] | 0.72 [0.71–0.73] | 0.72 [0.71–0.73] | 0.73 [0.71–0.73] | 0.73 [0.70–0.74] | 0.73 [0.70–0.74] |

## Bảng B, C: đổi L ở σ mức vừa MIL; nguyên bộ σ, L của nguồn so với dạng MIL cùng σw

| Chỉ tiêu | L [134] | L MIL | L [139] | nguyên bộ [139] | dạng MIL σw = 0.23 | nguyên bộ [134] | dạng MIL σw = 0.57 |
|---|---|---|---|---|---|---|---|
| mất kiểm soát (s) | - | - | - | - | - | - | - |
| RMS sai số độ cao (m) | 77.52 [60.07–78.08] | 32.27 [22.48–36.41] | 31.51 [22.98–35.86] | 27.37 [26.83–27.45] | 28.29 [26.56–28.40] | 29.16 [28.25–30.19] | 29.04 [25.78–30.66] |
| RMS sai số tốc độ (m/s) | 3.76 [3.64–4.09] | 1.71 [1.71–1.72] | 1.78 [1.41–2.79] | 1.00 [0.99–1.02] | 1.02 [1.00–1.02] | 1.31 [1.27–1.36] | 1.13 [1.04–1.15] |
| dao động độ cao đỉnh-đỉnh, đoạn ổn định (m) | 61.21 [48.91–71.32] | 5.72 [5.23–6.19] | 8.58 [3.93–30.98] | 2.11 [1.91–2.16] | 2.42 [2.02–2.47] | 3.10 [2.67–3.17] | 3.41 [2.73–3.91] |
| dao động q đỉnh-đỉnh, đoạn ổn định (độ/s) | 72.20 [64.26–77.65] | 26.07 [24.90–30.19] | 18.03 [14.75–18.51] | 7.07 [6.90–7.64] | 8.52 [8.06–8.54] | 24.42 [21.63–28.34] | 13.45 [12.72–15.10] |
| dao động công suất động cơ đỉnh-đỉnh, đoạn ổn định (W) | 1392.90 [1367.69–1412.62] | 1408.54 [1122.23–1422.08] | 1020.44 [929.19–1167.35] | 386.51 [242.10–501.47] | 415.35 [382.26–482.32] | 1026.52 [964.49–1086.13] | 743.53 [633.30–792.43] |
| |de| lớn nhất (độ) | 27.50 | 27.50 | 27.50 [26.46–27.50] | 24.97 [24.89–25.01] | 25.58 [25.47–25.83] | 27.50 | 26.77 [26.46–27.50] |
| |lệnh de| lớn nhất (độ) | 48.42 [46.60–55.17] | 33.25 [31.24–34.03] | 27.57 [26.46–27.72] | 24.97 [24.89–25.01] | 25.58 [25.47–25.91] | 31.38 [30.67–32.13] | 26.77 [26.46–28.32] |
| thời gian ở giới hạn góc cánh lái độ cao (s) | 38.45 [38.15–40.85] | 2.72 [2.64–3.89] | 0.04 [0.00–0.06] | 0.00 | 0.00 | 1.82 [1.46–2.28] | 0.00 [0.00–0.06] |
| thời gian ở giới hạn tốc độ cánh lái độ cao (s) | 3.63 [3.07–4.55] | 0.02 [0.01–0.03] | 0.00 [0.00–0.04] | 0.00 | 0.00 [0.00–0.01] | 0.03 [0.01–0.07] | 0.02 [0.00–0.02] |
| thời gian ở giới hạn tốc độ ga (s) | 184.25 [183.96–185.79] | 134.16 [121.00–134.34] | 98.01 [85.99–128.22] | 36.43 [32.70–42.77] | 38.32 [34.19–39.42] | 147.57 [145.94–147.83] | 53.31 [44.47–57.51] |
| thời gian ga bị cắt do nguồn (s) | 21.96 [20.80–28.65] | 36.02 [5.02–43.60] | 44.89 [24.81–92.49] | 35.92 [31.96–42.25] | 37.71 [33.62–38.85] | 30.00 [28.80–34.66] | 39.01 [29.65–43.35] |
| thời gian góc tấn ngoài bao bay (s) | 0.41 [0.33–0.47] | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| |theta| lớn nhất (độ) | 26.57 [25.45–29.58] | 20.33 [18.85–23.11] | 17.83 [17.80–19.11] | 16.59 [16.57–16.63] | 17.03 [17.00–17.34] | 18.28 [18.20–18.41] | 18.31 [17.48–19.33] |
| thời gian nguồn không cấp đủ tải (s) | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| H2 đã dùng (g) | 1.63 [1.56–1.71] | 1.69 [1.65–1.71] | 1.53 [1.39–1.68] | 1.70 [1.70–1.72] | 1.70 [1.70–1.71] | 1.71 [1.70–1.72] | 1.70 [1.68–1.74] |
| SOC cuối | 0.73 [0.72–0.73] | 0.73 [0.71–0.73] | 0.73 [0.70–0.75] | 0.72 [0.72–0.73] | 0.72 [0.72–0.72] | 0.72 [0.72–0.72] | 0.72 [0.71–0.73] |
