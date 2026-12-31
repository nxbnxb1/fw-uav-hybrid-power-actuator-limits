# UAV cánh bằng dùng pin nhiên liệu + ắc quy + siêu tụ, có xét giới hạn cơ cấu chấp hành

[![Kiểm tra và thí nghiệm](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/actions/workflows/thi_nghiem.yml/badge.svg)](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/actions/workflows/thi_nghiem.yml)

## Ý tưởng
Điều khiển tối ưu UAV cánh bằng dùng nguồn lai pin nhiên liệu (FC) + ắc quy + siêu tụ (SC), sao cho trong suốt chuyến bay mọi cơ cấu chấp hành (góc lệch và tốc độ lệch của cánh lái, ga/lực đẩy, công suất – dòng – tốc độ biến thiên dòng của từng nguồn) đều không rơi vào bão hòa, để việc điều khiển luôn mượt và chuyến bay hoàn thành.

**Mục đích, câu hỏi nghiên cứu, giả thuyết, phạm vi và cách chứng minh: [docs/MUC_DICH.md](docs/MUC_DICH.md).** Tóm gọn: lập kế hoạch và dự đoán để không chạm giới hạn cơ cấu chấp hành mà vẫn đạt hiệu suất bay; chứng minh bằng (A) thí nghiệm cho thấy chạm giới hạn gây hại và (B) so sánh, ablation bộ điều khiển của nhóm.

Tiến độ: đã chốt mô hình và bộ linh kiện (Bộ A `16,65 kg` làm chính, `13,65 kg` kiểm độ bền, Bộ B `16,67 kg` thử nguồn yếu; [docs/KE_HOACH.md](docs/KE_HOACH.md)); đã khảo sát vòng giữ độ cao ([docs/GIU_DO_CAO.md](docs/GIU_DO_CAO.md)); đã có bằng chứng có đối chứng rằng trần ga và nguồn làm máy bay không giữ được độ cao ([docs/BANG_CHUNG.md](docs/BANG_CHUNG.md)); đã xong Bước 2 và 3: bay 5 đường bay `P1–P5` bằng 5 phương pháp bám đường thông thường lấy từ các bài báo, kèm đối chứng bỏ từng giới hạn ([docs/SO_SANH.md](docs/SO_SANH.md), số liệu ở [results/so_sanh_phuong_phap.md](results/so_sanh_phuong_phap.md)). Chưa bắt đầu Bước 4–6 (đoán trước giới hạn và đổi quỹ đạo).

## Nội dung repo
| Đường dẫn | Nội dung |
|---|---|
| [docs/MUC_DICH.md](docs/MUC_DICH.md) | Mục đích, câu hỏi nghiên cứu, giả thuyết, phạm vi, cách chứng minh |
| [docs/KE_HOACH.md](docs/KE_HOACH.md) | Kế hoạch và phương án linh kiện, 5 phương pháp so sánh, đường bay `P1–P5`, đổi quỹ đạo (đã duyệt 22/12/2026) |
| [docs/BANG_CHUNG.md](docs/BANG_CHUNG.md) | Bằng chứng có đối chứng: giới hạn nào làm phương pháp thông thường thất bại |
| [docs/SO_SANH.md](docs/SO_SANH.md) | So sánh 5 phương pháp bám đường thông thường: khi nào thất bại, giới hạn nào gây ra, ý nghĩa cho bước đổi quỹ đạo |
| [docs/SOAT_PR23.md](docs/SOAT_PR23.md) | Kết quả soát code đường bay và 5 phương pháp so sánh ngày 23/12, và đã sửa thế nào |
| [docs/GIU_DO_CAO.md](docs/GIU_DO_CAO.md) | Khảo sát, so sánh và độ bền của vòng giữ độ cao, tốc độ dùng chung (`LQI` chính, `BM + bù rẽ` phụ) |
| [docs/PHUONG_AN_DIEU_KHIEN.md](docs/PHUONG_AN_DIEU_KHIEN.md) | Phương án kiến trúc bộ điều khiển, bộ mốc, thí nghiệm và ablation (chờ chọn) |
| [docs/PHUONG_AN_EMS.md](docs/PHUONG_AN_EMS.md) | Phương án bộ quản lý năng lượng (EMS) mốc có nguồn (chờ chốt) |
| [docs/THI_NGHIEM.md](docs/THI_NGHIEM.md) | Thí nghiệm chứng minh (T1–T4), nhật ký các vòng thử |
| [docs/GIO.md](docs/GIO.md) | Các nghiên cứu khác mô hình gió thế nào, gió đo thật, phương án gió cho nhóm |
| [docs/GIO_DO.md](docs/GIO_DO.md) | Phát lại chuỗi gió đo thật 80 m, so với Dryden khớp từ chính chuỗi đó |
| [docs/BANG_LIEN_QUAN.md](docs/BANG_LIEN_QUAN.md) | Bảng so sánh các nghiên cứu liên quan theo sáu tiêu chí, kèm số trang làm căn cứ |
| [docs/TOC_DO.md](docs/TOC_DO.md) | Căn cứ chọn tốc độ bay 25 m/s, bay lại bằng chứng ở 22–27 m/s |
| [docs/LINH_KIEN.md](docs/LINH_KIEN.md) | Bảng tham số linh kiện của bộ A và bộ B, kèm nguồn |
| [docs/GIOI_HAN.md](docs/GIOI_HAN.md) | Giới hạn từng linh kiện theo datasheet, bộ kiểm vi phạm tự động |
| [docs/PHUONG_AN_QUA_TAI.md](docs/PHUONG_AN_QUA_TAI.md) | Phương án cho máy bay quá tải và nguồn sát trần (chờ chọn) |
| [docs/Y_TUONG.md](docs/Y_TUONG.md) | Các ý tưởng đã kiểm định so với bộ mốc, kể cả ý tưởng không hiệu quả |
| [docs/AI_DU_DOAN.md](docs/AI_DU_DOAN.md) | Mô hình AI dự đoán rẽ khó và bẻ lái từ trước |
| [docs/bao_cao/](docs/bao_cao) | Báo cáo ngắn theo ngày |
| [docs/MODEL.md](docs/MODEL.md) | Lý do chọn mô hình, phương trình theo nguồn, trạng thái từng khối (chuẩn / thiết kế) |
| [docs/LUA_CHON.md](docs/LUA_CHON.md) | Các phương án có nguồn để nhóm chốt mô hình động học |
| [docs/LITERATURE.md](docs/LITERATURE.md) | Các bài đã đọc toàn văn, dùng gì từ mỗi bài, bài nào không dùng và vì sao |
| [refs/README.md](refs/README.md) | Danh mục nguồn (không kèm PDF) |
| [config/](config) | Tham số Aerosonde (BM Phụ lục E) và tham số hệ nguồn lai, mỗi giá trị ghi nguồn |
| [sim/](sim) | Máy bay 6 bậc tự do, hệ nguồn lai & EMS, bộ linh kiện (`bo_linh_kien.py`), vòng dọc (`giu_do_cao.py`), đường bay 3D `P1–P5` (`duong_bay.py`), cách chấm thất bại chung (`cham_that_bai.py`), 5 phương pháp so sánh (`phuong_phap_so_sanh.py`; B1, B3, B2 ở `dan_duong.py`, B4a ở `mpc_157.py`, B4b ở `nmpc_98.py`), gió (`gio.py`), kiểm giới hạn datasheet (`kiem_gioi_han.py`), thống kê ghép cặp (`so_sanh.py`, `monte_carlo.py`) |
| [scripts/run_check.py](scripts/run_check.py) | Bảng trim và nhiệm vụ bay kiểm tra vòng kín |
| [scripts/chung_minh_hong.py](scripts/chung_minh_hong.py), [scripts/so_sanh_phuong_phap.py](scripts/so_sanh_phuong_phap.py) | Thử 6 trục điều kiện khó và so sánh 5 phương pháp `B1–B4b` trên `P1–P5` |
| [scripts/so_sanh_bo_sung.py](scripts/so_sanh_bo_sung.py), [scripts/so_sanh_vet_bay.py](scripts/so_sanh_vet_bay.py) | Các phép bay bổ sung (nâng trần góc nghiêng cho cả chuyến hỏng lẫn chuyến đạt; máy bay 13,65 kg trên đường dốc hơn); vết bay của hình ví dụ |
| [scripts/so_sanh_tong_hop.py](scripts/so_sanh_tong_hop.py), [scripts/kieu_hinh.py](scripts/kieu_hinh.py) | Viết báo cáo so sánh và vẽ hình; kiểu hình chung của nhóm theo quy ước tạp chí |
| [scripts/thi_nghiem_T1.py](scripts/thi_nghiem_T1.py), [scripts/kha_nang_leo.py](scripts/kha_nang_leo.py), [scripts/thu_gio.py](scripts/thu_gio.py) | Thí nghiệm T1 (lệnh bậc và dốc), khả năng leo (căn cứ tốc độ leo của lệnh dốc), thử gió |
| [results/](results) | Kết quả do scripts/ tạo; bản chính dùng bộ mốc ω_n = 9 rad/s, file hậu tố `_wn15` là bản cũ ω_n = 15 (không còn dùng) |

## Chạy
```
pip install -r requirements.txt  # phiên bản ghim, giống GitHub Actions
python scripts/run_check.py      # nhiệm vụ mẫu, ghi results/
python -m pytest -q tests        # kiểm tra tự động
python scripts/ci.py             # kiểm tra + mọi thí nghiệm, dồn trên một máy (xem docs/CI.md)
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
