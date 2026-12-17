"""Lấy chuỗi gió đo thật dùng ở sim/gio_do.py (Issue #1 mục 3) và ghi data/gio_do/mhkit_uWind_80m.csv.

Nguồn: dữ liệu ví dụ của thư viện MHKiT (Sandia, NREL, PNNL; giấy phép BSD 3-Clause), file
examples/data/loads/data_loads_example.csv ở commit MHKIT_COMMIT của https://github.com/MHKiT-Software/MHKiT-Python.
MHKiT mô tả: tua-bin gió trên đất liền, mỗi file 10 phút lấy mẫu 50 Hz. Chỉ dùng cột uWind_80m (tốc độ gió ngang
ở 80 m). Chi tiết, giới hạn của dữ liệu: data/gio_do/README.md, docs/GIO_DO.md.

    python scripts/lay_gio_do.py        # tải lại, kiểm sha256, ghi lại file CSV (kết quả phải giống file đã commit)
"""
import csv
import hashlib
import io
import os
import urllib.request

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
MHKIT_COMMIT = "6bad8fe4f2bd8a9bff66fb9607ed0900f09d0258"
URL = ("https://raw.githubusercontent.com/MHKiT-Software/MHKiT-Python/"
       f"{MHKIT_COMMIT}/examples/data/loads/data_loads_example.csv")
SHA256 = "0fa93bf1dc96a293cb427274a7c34227750d6824c08990cd49cec56dba2c9b98"
RA = os.path.join(ROOT, "data", "gio_do", "mhkit_uWind_80m.csv")

if __name__ == "__main__":
    goc = urllib.request.urlopen(URL, timeout=60).read()
    h = hashlib.sha256(goc).hexdigest()
    if h != SHA256:
        raise SystemExit(f"sha256 khác: {h} (mong đợi {SHA256})")
    r = csv.DictReader(io.StringIO(goc.decode("utf-8")))
    os.makedirs(os.path.dirname(RA), exist_ok=True)
    with open(RA, "w", encoding="utf-8", newline="\n") as f:
        f.write("t_s,u_m_s\n")
        for d in r:
            f.write(f"{float(d['Time']):.2f},{float(d['uWind_80m']):.5f}\n")
    print("đã ghi", RA)
