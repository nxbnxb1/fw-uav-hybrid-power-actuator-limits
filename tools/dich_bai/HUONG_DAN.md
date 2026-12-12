# Dịch bài báo PDF sang tiếng Việt (giữ nguyên bố cục)

> **Trên repo:** thư mục này là bộ công cụ nhóm dùng để dịch bài (script chung, cấu hình riêng từng bài `pNN/config.json` và các bản script đã chỉnh).
> Không kèm PDF gốc, PDF dịch và bản dịch `trans_vi.json` của các bài có bản quyền: bản dịch là tác phẩm phái sinh, không được đăng công khai.
> Riêng bài 36 (CC BY 4.0) có kèm `p36/trans_vi.json` và bản dịch ở [refs/oa](../../refs/oa/).
> Muốn dịch lại một bài: tải PDF theo DOI trong [docs/LITERATURE.md](../../docs/LITERATURE.md), đặt vào thư mục làm việc cục bộ với cấu trúc `bản gốc/`, `bản vi/`, `_code/` (chép thư mục này vào `_code/`), rồi làm như dưới.

Cách nhờ Claude dịch bài mới: bỏ file PDF vào thư mục `UAV fixed wing` (hoặc `bản gốc/`) rồi nói
"dịch bài NN theo cách trong _code/HUONG_DAN.md". Claude giao mỗi bài cho một agent làm theo `AGENT_BRIEF.md`.

Kết quả: `bản vi/NN_vi.pdf`; bản gốc nằm ở `bản gốc/NN.pdf`.

## Cách làm
Giữ nguyên PDF gốc, chỉ xoá chữ ở các đoạn văn rồi vẽ bản dịch tiếng Việt vào đúng khung đó.
Hình, bảng, công thức, tài liệu tham khảo không bị đụng tới.

- `extract.py`: lấy các khối chữ cần dịch (kèm ký hiệu toán inline) → `src.json`
- dịch → `trans_vi.json` (mỗi khối một danh sách đoạn HTML)
- `render.py`: xoá chữ gốc của các khối đó, chèn tiếng Việt (font Times New Roman), nén font
- `dump_blocks.py`: liệt kê mọi khối chữ để chọn khối nào bỏ qua (`config.json` → `skip`)
- `compact.py`: nén lại một PDF đã render bằng bản script cũ (bản mới tự nén)
- `pNN/`: cấu hình + bản dịch + script đã chỉnh riêng cho từng bài (dùng làm mẫu cho bài cùng nhà xuất bản)

## Quy ước dịch
- Dịch: tên bài, tóm tắt, tiêu đề mục, thân bài, chú thích hình/bảng, kết luận, lời cảm ơn.
- Giữ nguyên: nội dung hình và bảng, công thức riêng dòng, tài liệu tham khảo, tác giả/đơn vị,
  từ khoá, danh mục ký hiệu dạng bảng, giả mã thuật toán.
- Giữ dấu chấm thập phân như bản gốc; giữ nguyên các từ viết tắt (UAV, MPC, SOC, ...).
