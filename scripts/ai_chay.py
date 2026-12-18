"""Chạy nối tiếp huấn luyện vòng 1 và vòng 2 (scripts/ai_huan_luyen.py) rồi so sánh có/không AI (scripts/ai_so_sanh.py),
để so sánh luôn dùng đúng các mô hình vừa huấn luyện. Dùng trong GitHub Actions (scripts/ci.py). Dữ liệu huấn luyện
data/ai/re_goc.npz (vòng 1) và data/ai/re_goc_v2.npz (vòng 2) sinh riêng bằng scripts/ai_sinh_du_lieu.py (khoảng 25 phút
mỗi vòng trên 2 nhân, không chạy ở mỗi lần đẩy).

    python scripts/ai_chay.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import ai_huan_luyen
import ai_so_sanh

SEEDS = [900001, 900002]          # seed chuỗi gió của các kịch bản so sánh (như ai_so_sanh.SEEDS)

if __name__ == "__main__":
    ai_huan_luyen.main()
    ai_huan_luyen.main(vong2=True)
    ai_so_sanh.main()
