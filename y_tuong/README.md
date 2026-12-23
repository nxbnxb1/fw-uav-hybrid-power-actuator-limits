# Ý tưởng: mỗi ý tưởng một file, tự kiểm chứng bằng GitHub Actions

Yêu cầu (Issue #1 mục 4): mỗi ý tưởng mới đều phải có thí nghiệm kiểm chứng chạy qua Actions, so với bộ mốc trên cùng chuỗi gió. Thư mục này làm việc đó tự động: đặt file ý tưởng vào đây là đủ, không phải sửa workflow hay script.

## Thêm một ý tưởng

1. Chép [`_mau.py`](_mau.py) thành `y_tuong/<ten_ngan>.py` (chữ thường, không dấu, không bắt đầu bằng `_`).
2. Điền `TEN`, `MO_TA` (đổi đúng một thứ so với bộ mốc, vì sao kỳ vọng tốt hơn), `NGUON` (bài trong [docs/LITERATURE.md](../docs/LITERATURE.md) hoặc "ý tưởng của nhóm" + lý do).
3. Viết hàm `chay(gio, lenh, Tend, dt)` trả về `(log, thông tin)` như [`sim/kich_ban.chay`](../sim/kich_ban.py):
   - đổi lệnh hoặc quỹ đạo: gọi `kich_ban.chay(..., lenh=lenh_moi)`;
   - đổi bộ điều khiển hoặc bộ quản lý năng lượng: viết vòng lặp riêng theo mẫu `kich_ban.chay`, giữ đủ các khóa trong `kich_ban.KEYS`.
4. Thử ở máy: `python scripts/so_sanh_y_tuong.py <ten_ngan> --nhanh` (3 seed, chỉ in ra), rồi `python -m pytest -q tests`.
5. Đẩy lên (nhánh riêng + pull request, hoặc main). Actions chạy so sánh đầy đủ và ghi `results/y_tuong/<ten_ngan>.md`, `.png`; bảng chung ở [`results/y_tuong/TONG_HOP.md`](../results/y_tuong/TONG_HOP.md).
6. Ý tưởng không hiệu quả vẫn giữ file và kết quả (nhóm cần biết cái gì không được), ghi lý do vào `docs/`.

## So sánh được làm thế nào

- **Bộ mốc** (`y_tuong.bo_moc`): mô hình đầy đủ, lái tự động BM Ch. 6 với ωn = 9 rad/s, EMS tạm chia theo tần số, giống [scripts/thu_gio.py](../scripts/thu_gio.py).
- **Cùng chuỗi gió**: mức BM vừa và MIL vừa × 10 seed (mức gió chưa chốt nên dùng cả hai), thêm một lần không gió. Cùng (mức, seed) thì bộ mốc và ý tưởng gặp đúng một chuỗi gió ([sim/gio.py](../sim/gio.py)).
- **Thống kê ghép cặp** ([sim/so_sanh.py](../sim/so_sanh.py)): chênh lệch ý tưởng − mốc trên từng cặp, kiểm định dấu-hạng Wilcoxon, hiệu chỉnh Holm cho nhiều chỉ tiêu. "Tốt hơn" / "xấu hơn" chỉ khi p (Holm) < 0,05.
- **Lần chạy thất bại** (mất kiểm soát, hoặc vượt mức hỏng theo datasheet) được tính vào tỉ lệ thất bại; chỉ tiêu liên tục chỉ so trên các cặp cùng hoàn thành.
- **`KY_VONG`** (tùy chọn): kết quả kỳ vọng của vài chỉ tiêu. Khác kỳ vọng thì Actions báo đỏ. Dùng cho đối chứng.

## Các file hiện có

| File | Là gì |
|---|---|
| [`doi_chung_wn15.py`](doi_chung_wn15.py) | **Đối chứng dương**, không phải ý tưởng: bộ mốc cũ ωn = 15 (đã biết tự dao động ở 30 m/s). Khung phải báo nó xấu hơn; không báo được thì khung có lỗi. |
| [`ems_ac_quy_bu_fc.py`](ems_ac_quy_bu_fc.py) | EMS: ắc quy bù phần pin nhiên liệu không cấp được |
| [`re_cong_dan.py`](re_cong_dan.py) | Lập quỹ đạo: rẽ đều với tốc độ quay hướng giới hạn |
| [`lap_lich_px4.py`](lap_lich_px4.py) | Lập lịch hệ số chúc ngóc (25/V)² kiểu PX4 |
| [`lenh_toc_do_doc.py`](lenh_toc_do_doc.py) | Lập quỹ đạo: lệnh tốc độ dốc |
| [`_mau.py`](_mau.py) | Mẫu (không chạy trong Actions vì bắt đầu bằng `_`). |
| [`_chung.py`](_chung.py) | Công cụ dùng chung: thay bộ lái tự động / EMS trong vòng lặp chuẩn, nắn lệnh, chấm theo lệnh gốc |

Tổng kết các vòng thử: [docs/Y_TUONG.md](../docs/Y_TUONG.md).
