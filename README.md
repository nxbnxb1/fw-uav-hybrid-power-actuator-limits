# UAV cánh bằng dùng pin nhiên liệu + ắc quy + siêu tụ, có xét giới hạn cơ cấu chấp hành

[![Kiểm tra và thí nghiệm](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/actions/workflows/thi_nghiem.yml/badge.svg)](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/actions/workflows/thi_nghiem.yml)

## Ý tưởng
Điều khiển tối ưu UAV cánh bằng dùng nguồn lai pin nhiên liệu (FC) + ắc quy + siêu tụ (SC), sao cho trong suốt chuyến bay mọi cơ cấu chấp hành (góc lệch và tốc độ lệch của cánh lái, ga/lực đẩy, công suất – dòng – tốc độ biến thiên dòng của từng nguồn) đều không rơi vào bão hòa, để việc điều khiển luôn mượt và chuyến bay hoàn thành.

**Mục đích, câu hỏi nghiên cứu, giả thuyết, phạm vi và cách chứng minh: [docs/MUC_DICH.md](docs/MUC_DICH.md).** Tóm gọn: lập kế hoạch và dự đoán để không chạm giới hạn cơ cấu chấp hành mà vẫn đạt hiệu suất bay; chứng minh bằng (A) thí nghiệm cho thấy chạm giới hạn gây hại và (B) so sánh, ablation bộ điều khiển của nhóm.

Tiến độ: đã chốt và cài mô hình; đã chạy T1; đã đọc tài liệu và đưa phương án kiến trúc bộ điều khiển, bộ mốc, ablation; chờ nhóm chọn.

## Nội dung repo
| Đường dẫn | Nội dung |
|---|---|
| [docs/MUC_DICH.md](docs/MUC_DICH.md) | Mục đích, câu hỏi nghiên cứu, giả thuyết, phạm vi, cách chứng minh |
| [docs/PHUONG_AN_DIEU_KHIEN.md](docs/PHUONG_AN_DIEU_KHIEN.md) | Phương án kiến trúc bộ điều khiển, bộ mốc, thí nghiệm và ablation (chờ chọn) |
| [docs/GIO.md](docs/GIO.md) | Các nghiên cứu khác mô hình gió thế nào, gió đo thật, phương án gió cho nhóm |
| [docs/MODEL.md](docs/MODEL.md) | Lý do chọn mô hình, phương trình theo nguồn, trạng thái từng khối (chuẩn / thiết kế) |
| [docs/LUA_CHON.md](docs/LUA_CHON.md) | Các phương án có nguồn để nhóm chốt mô hình động học |
| [docs/LITERATURE.md](docs/LITERATURE.md) | Các bài đã đọc toàn văn, dùng gì từ mỗi bài, bài nào không dùng và vì sao |
| [refs/README.md](refs/README.md) | Danh mục nguồn (không kèm PDF) |
| [config/](config) | Tham số Aerosonde (BM Phụ lục E) và tham số hệ nguồn lai, mỗi giá trị ghi nguồn |
| [sim/](sim) | Máy bay 6 bậc tự do, động cơ – cánh quạt, cơ cấu chấp hành, ắc quy, pin nhiên liệu, siêu tụ, hệ nguồn, cân bằng (trim), lái tự động mốc |
| [scripts/run_check.py](scripts/run_check.py) | Bảng trim và nhiệm vụ bay kiểm tra vòng kín |
| [results/](results) | Kết quả của `run_check.py` |

## Chạy
```
pip install -r requirements.txt  # phiên bản ghim, giống GitHub Actions
python scripts/run_check.py      # nhiệm vụ mẫu, ghi results/
python -m pytest -q tests        # kiểm tra tự động
python scripts/ci.py             # kiểm tra + mọi thí nghiệm, như GitHub Actions
```
GitHub Actions chạy `scripts/ci.py` ở mỗi lần đẩy lên `main` và mỗi pull request, tự commit `results/` khi số liệu đổi (kèm commit, seed, phiên bản thư viện ở `results/CI.md`). Mỗi ý tưởng mới đặt vào [y_tuong/](y_tuong/README.md) được tự động so với bộ mốc trên cùng chuỗi gió. Chi tiết: [docs/CI.md](docs/CI.md).
Dùng mô hình trong code của bộ điều khiển: `from sim.model import HybridUAV` (xem [docs/MODEL.md](docs/MODEL.md) mục 4).

## Nguyên tắc
- Tài liệu chỉ được trích dẫn sau khi đã đọc toàn văn, và chỉ cho đúng nội dung có trong đó.
- Mọi giá trị cấu hình đều ghi nguồn và lý do; giá trị chưa chọn được là siêu tham số có khoảng và lý do (xem dưới).
- Mọi kết quả trong repo đều do code trong repo tạo ra.

## Nguồn chính
- R. W. Beard, T. W. McLain, *Small Unmanned Aircraft: Theory and Practice*, Princeton University Press 2012; bản thảo cập nhật của tác giả (2/10/2025).
- O. Tremblay, L.-A. Dessaint, World Electric Vehicle Journal 3 (2009) 289–298, doi:10.3390/wevj3020289.
- A. T. Y. Gong, luận án tiến sĩ, University of Sydney 2018, hdl:2123/18912 (đặc tính pin nhiên liệu, tham số siêu tụ).
- L. Zubieta, R. Bonert, IEEE Trans. Ind. Appl. 36 (2000) 199–205 (mô hình siêu tụ).
- P. Thounthong, S. Raël, B. Davat, J. Power Sources 193 (2009) 376–385 (giới hạn của các nguồn trong hệ lai).

## Quy tắc chọn mô hình và tham số
- Mọi lựa chọn (dạng mô hình, cấu hình, giá trị tham số) phải có **nguồn đã đọc toàn văn** và **lý do** vì sao hợp với bài toán này. Không chọn bừa, không lấy giá trị "cho chạy được".
- Khi các nguồn không đủ để chọn một giá trị, giá trị đó là **siêu tham số**: ghi khoảng giá trị, lý do của từng đầu khoảng (lấy từ nguồn), và kết quả phải khảo sát trên cả khoảng.
- Giá trị quy đổi từ hệ khác (khác cỡ, khác loại) phải ghi cách quy đổi và coi là giả thiết của nhóm.
- Các lựa chọn đang chờ chốt và đã chốt: [docs/LUA_CHON.md](docs/LUA_CHON.md). Trong `config/`, mỗi giá trị ghi nguồn + lý do, hoặc ghi `SIÊU THAM SỐ [min, max]` kèm lý do của khoảng.

## Quy ước làm việc chung
- Viết commit, tài liệu và chú thích bằng tiếng Việt có dấu.
- `git pull --rebase` trước khi push; không force-push, không sửa lại các commit đã đẩy lên.
- Thêm tài liệu mới: đánh số tiếp theo số cuối trong [docs/LITERATURE.md](docs/LITERATURE.md), ghi DOI, chỉ trích dẫn sau khi đã đọc toàn văn.
- Thêm hay đổi một giá trị trong `config/`: ghi nguồn (số bài, số phương trình/bảng) và lý do, theo quy tắc ở trên.

## Làm việc nhóm

Toàn bộ công việc nằm trên repo này, không giữ bản riêng ở máy:
- `tools/dich_bai/`: công cụ dịch bài báo sang tiếng Việt giữ bố cục (hướng dẫn trong [HUONG_DAN.md](tools/dich_bai/HUONG_DAN.md)).
- `refs/oa/`: các bài truy cập mở được phép phân phối lại. Bài có bản quyền: chỉ ghi DOI trong [docs/LITERATURE.md](docs/LITERATURE.md).
- `docs/LUAN_DIEM.md`: các câu luận điểm của đề tài, mỗi câu kèm 10–20 trích dẫn và ý phản bác; `docs/SU_CO.md`: các vụ thực tế; `docs/THI_NGHIEM.md`: thí nghiệm chứng minh.
- `docs/tom_tat/`: tóm tắt chi tiết từng bài đã đọc (thông tin bài, mô hình, thông số, kết quả, lỗi phát hiện), thay cho PDF không được đăng công khai.
- Trước khi đẩy: `git pull --rebase`; không force-push.
