# Thí nghiệm chạy liên tục bằng GitHub Actions (Issue #1 mục 4)

## Chạy gì, khi nào

Workflow [`.github/workflows/thi_nghiem.yml`](../.github/workflows/thi_nghiem.yml) ("Kiểm tra và thí nghiệm") chạy khi:
- đẩy lên `main` (trừ khi chỉ sửa `docs/`, `refs/`, `tools/`, `README.md`);
- mở hoặc cập nhật một pull request;
- chạy tay: tab **Actions** → **Kiểm tra và thí nghiệm** → **Run workflow**.

Mỗi mục trong danh sách `THI_NGHIEM` của [`scripts/ci.py`](../scripts/ci.py) chạy song song ở **một máy riêng**, cài đúng phiên bản thư viện ghim ở [`requirements.txt`](../requirements.txt) (Python 3.13). Job `gop` gộp kết quả các máy, so với bản đã commit và ghi `results/CI.md`:

| Mục | Lệnh | Ghi ra |
|---|---|---|
| `kiem_tra` | `python -m pytest -q tests` | kiểm tra tự động (mô hình, gió, khung so sánh ý tưởng) |
| `run_check` | `scripts/run_check.py` | `results/check.*` |
| `du_tru_on_dinh` | `scripts/du_tru_on_dinh.py` | `results/du_tru_on_dinh.md` |
| `T1` | `scripts/thi_nghiem_T1.py` | `results/T1.*` |
| `thu_gio` | `scripts/thu_gio.py` | `results/gio.*` |
| `gio_do` | `scripts/thu_gio_do.py` | `results/gio_do*` (gió đo thật so với Dryden, Issue #1 mục 3) |
| `y_tuong` | `scripts/so_sanh_y_tuong.py` | `results/y_tuong/` (mọi ý tưởng so với bộ mốc, xem dưới) |
| `chung_minh_hong` | `scripts/chung_minh_hong.py` | `results/chung_minh_hong*` (thử 6 trục điều kiện khó, có đối chứng bỏ giới hạn) |
| `so_sanh` | `scripts/so_sanh_phuong_phap.py tong_hop` | `results/so_sanh_phuong_phap.md` và bốn hình: viết lại báo cáo từ các chuyến bay đã lưu ở `results/so_sanh/`. Bản thân các chuyến bay (khoảng 160 máy) quá nặng để bay lại mỗi lần đẩy, nên chạy qua `.thu_nhe`; `tests/test_so_sanh_tong_hop.py` bay lại ba chuyến để kiểm số đã lưu còn khớp code |
| `ai` | `scripts/ai_chay.py` | `results/ai/`, `results/ai/v2/` (huấn luyện mô hình AI dự đoán khó khi rẽ, vòng 1 và vòng 2, so sánh có/không AI; Issue #1 mục 6) |

Một lần chạy mất khoảng 20–30 phút, bằng mục lâu nhất. Mỗi mục bị ngắt sau 60 phút. Repo công khai nên Actions không tính phí.

## Kết quả nằm ở đâu

- **Trang lần chạy** (tab Actions, bấm vào lần chạy): bảng tóm tắt từng mục, seed, thời gian, file kết quả nào khớp hay đổi so với bản đã commit, nhật ký lỗi nếu có.
- **Artifacts** của lần chạy (`ket-qua-<số>`): toàn bộ `results/` vừa chạy và `.ci_log/` (nhật ký từng mục, `CI.md`, `ci.json`), giữ 90 ngày. Pull request xem kết quả ở đây.
- **Trên `main`**: nếu số liệu trong `results/` đổi so với bản đã commit, Actions tự commit `results/` (tên `github-actions[bot]`), kèm:
  - [`results/CI.md`](../results/CI.md): commit code đã tạo ra kết quả, đường dẫn lần chạy, phiên bản Python và thư viện, seed của từng thí nghiệm, trạng thái từng file;
  - `results/ci.json`: cùng nội dung dạng máy đọc, thêm `pip freeze` đầy đủ.
- Các file kết quả mới (`results/y_tuong/*.md`) có khối **Tái lập** ở cuối: commit code, seed, mức gió, lệnh, phiên bản thư viện ([`sim/tai_lap.py`](../sim/tai_lap.py)).

Quy ước để không tạo commit thừa:
- Chỉ commit khi **số liệu** (file `.md`, `.txt`, `.csv`, `.json`) đổi. Dòng thông tin tái lập luôn đổi (commit, thời điểm) được gắn dấu `<!-- tl -->` (không hiện khi xem trên GitHub) và không tính khi so.
- **Hình chỉ được commit cùng số liệu**: số liệu không đổi thì hình vẽ lại bị bỏ.
- Vì vậy `results/CI.md` ghi commit **gần nhất làm số liệu đổi**; các lần chạy sau chỉ xác nhận tái lập (xem ở tab Actions).
- Khi lần chạy xong mà `main` đã có code, dữ liệu hoặc kết quả mới hơn thì lần chạy đó không commit (vẫn xanh); lần chạy của bản mới nhất sẽ commit.
- Pull request không bao giờ được commit tự động; chỉ báo trên trang lần chạy là số liệu có khớp code của PR không.

## Mỗi ý tưởng mới phải chạy qua Actions

Đặt file ý tưởng vào [`y_tuong/`](../y_tuong/README.md) là đủ: `scripts/so_sanh_y_tuong.py` tự tìm mọi file, chạy ý tưởng và bộ mốc trên **cùng** các chuỗi gió (BM vừa, MIL vừa × 10 seed, thêm một lần không gió), so sánh ghép cặp (Wilcoxon, hiệu chỉnh Holm, [`sim/so_sanh.py`](../sim/so_sanh.py)), ghi `results/y_tuong/<tên>.md` + hình và bảng chung [`results/y_tuong/TONG_HOP.md`](../results/y_tuong/TONG_HOP.md). Hướng dẫn chi tiết và mẫu: [y_tuong/README.md](../y_tuong/README.md).

Tự động theo các PR khác khi được gộp:
- có `sim/kiem_gioi_han.py` (PR #9, mục 1): mỗi lần chạy được kiểm giới hạn datasheet; lần chạy HỎNG được tính vào tỉ lệ thất bại; chỉ tiêu liên tục tính trên các cặp cùng hoàn thành;
- có `kich_ban.lenh_doc` (PR #7, mục 2): so sánh dùng lệnh độ cao dốc khả thi thay cho lệnh bậc.

## Thêm một thí nghiệm (không phải ý tưởng)

1. Viết `scripts/<tên>.py`, ghi kết quả vào `results/` như các script hiện có. Dùng gió ngẫu nhiên thì khai báo `SEEDS = [...]` (danh sách số viết thẳng) ở đầu file: `ci.py` đọc biến này để ghi seed vào `results/CI.md`.
2. Thêm một dòng `("tên", ["scripts/<tên>.py"])` vào `THI_NGHIEM` trong `scripts/ci.py`; workflow tự thêm một máy cho mục này.
3. Thí nghiệm rất lâu (Monte Carlo lớn, hàng giờ) thì không đưa vào danh sách chạy mỗi lần đẩy; tách workflow riêng chạy tay.

## Chạy ở máy

```
pip install -r requirements.txt
python -m pytest -q tests          # kiểm tra tự động
python scripts/ci.py               # mọi mục cùng lúc trên một máy; chạy tay không hoàn lại file nào
python scripts/ci.py thu_gio       # chỉ một mục
```

Actions chia mỗi mục một máy. Dồn cả 10 mục vào một máy 4 nhân thì rất lâu (đo lúc còn 9 mục: khoảng 40–60 phút) và `y_tuong` có thể quá giới hạn 60 phút, nên chạy từng mục.

## Chạy nhanh một thí nghiệm trên nhánh

Đẩy nhánh `thu/<tên>` có file `.thu_nhe`, mỗi dòng một lệnh python, ví dụ `scripts/bang_chung_gioi_han.py dai A 33`. Workflow [`thu_nhe.yml`](../.github/workflows/thu_nhe.yml) chạy mỗi dòng ở một máy, tối đa 150 phút, rồi commit `results/` vào chính nhánh đó. Các dòng không được ghi chung file. Xóa `.thu_nhe` trước khi mở pull request.

## Nhật ký

**23/12/2026, tách mỗi mục ra một máy:** trước đó 9 mục chạy chung một máy 4 nhân. Lần chạy trên `main` ngày 23/12 (#35) đỏ vì `y_tuong` bị ngắt ở giới hạn 60 phút; 8 mục kia đạt và khớp bản đã commit. Không mất số liệu nào: lần chạy của PR #24 (#34, cùng code) đạt 9/9 mục. Sau khi tách, cả lần chạy mất 18 phút (#38) đến 30 phút (#36), bằng mục lâu nhất (`y_tuong`); kiểm tra tự động từ 21 phút còn khoảng 1–2 phút.

**17/12/2026, kiểm tái lập trước khi đưa lên** (môi trường ghim, máy Linux 2 nhân):
- Cùng máy chạy hai lần: số liệu và hình giống hệt từng bit.
- So với `results/` đang có trên `main` (tạo ở máy khác, phiên bản thư viện khác): `gio.md` (ωn = 9) và `du_tru_on_dinh.md` khớp từng chữ số. `T1.md` (cột V3–V5) và `check.txt` lệch ở chữ số thứ 2–3, ví dụ |lệnh de| lớn nhất cột V4 130,84 → 140,79 độ, dao động công suất cột V4 426,81 → 406,17 W.
- Nguyên nhân: các lần chạy này dùng bộ mốc cũ ωn = 15 đang tự dao động ([THI_NGHIEM.md](THI_NGHIEM.md)), nên sai số làm tròn khác nhau giữa hai môi trường (phiên bản thư viện, hệ điều hành) bị khuếch đại. Bản ωn = 9 ổn định nên không bị.
- Hệ quả: số liệu ở chế độ tự dao động chỉ nên báo cáo kèm khoảng qua nhiều seed, không so chữ số lẻ. Lần chạy Actions đầu tiên trên `main` sẽ commit lại `T1.md`, `check.txt` bằng môi trường ghim (PR #7 cũng chạy lại hai file này với ωn = 9).
- Workflow đặt `OPENBLAS_CORETYPE=Haswell` để mọi máy chạy của GitHub (Intel hay AMD) dùng cùng nhân tính toán OpenBLAS.

**17/12/2026, lần chạy Actions đầu tiên** ([PR #10](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/pull/10), 5,5 phút, 6/6 mục đạt):
- Máy chạy của GitHub cho `T1.md`, `check.txt` và `results/y_tuong/*.md` **giống hệt từng byte** bản chạy ở máy làm việc, kể cả 20 chuỗi gió có ωn = 15. Vậy với môi trường ghim, kết quả tái lập được giữa các máy; chênh lệch so với bản đang có trên `main` là do môi trường khác, không phải ngẫu nhiên giữa các lần chạy.
- Hình (`.png`) khác nhau từng byte giữa hai máy dù số liệu giống hệt (khác ở khâu vẽ), nên quy ước "hình chỉ được commit cùng số liệu" là cần thiết.

**Đối chứng dương** ([results/y_tuong/doi_chung_wn15.md](../results/y_tuong/doi_chung_wn15.md)): khung so sánh phát hiện bộ mốc cũ ωn = 15 xấu hơn rõ ở 12 chỉ tiêu trên 20/20 cặp chuỗi gió (số ngày 17/12 với lệnh bậc; file hiện nay dùng lệnh dốc nên số khác; dao động q đỉnh-đỉnh 30 → 181 độ/s, thời gian ở giới hạn góc cánh lái 4,6 → 113 s). Riêng RMS sai số độ cao lại "tốt hơn" (31,2 → 26,7 m) vì chỉ tiêu này bị bước lệnh 100 m chi phối: bộ điều khiển gắt hơn leo nhanh hơn dù dao động. Đây thêm một lý do đổi sang lệnh dốc khả thi (PR #7).
