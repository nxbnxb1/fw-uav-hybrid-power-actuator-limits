"""Công cụ kiểm toán tự động cho repo (Issue #1 — kiểm tra tài liệu, script, nguồn và cấu hình).

Kiểm tra 4 hạng mục:
    1. Mọi link Markdown nội bộ `[...](...)` trong `README.md` và `docs/*.md` có tồn tại đích hay không.
    2. Kiểm kê tất cả các script trong `scripts/*.py`: đã gắn `sim.kiem_gioi_han` chưa, đã đăng ký
       trong `scripts/ci.py` (`THI_NGHIEM`) chưa, có khai báo `SEEDS` không.
    3. Đối chiếu nguồn mới ghi nhận ở `docs/GIOI_HAN.md` mục 5 (5 datasheet/sổ tay) và
       `docs/AI_DU_DOAN.md` mục 5 (4 bài đã đọc toàn văn + kiểm soát bài chưa đọc toàn văn Marque 2024)
       với `docs/LITERATURE.md`.
    4. Parse toàn bộ `config/*.toml` bằng `tomllib` và kiểm tra mọi mục `[[kiem]]` trong
       `config/gioi_han.toml` đều có trường `nguon` không rỗng.

Cách chạy:
    python scripts/kiem_toan_repo.py            # in báo cáo kiểm toán dạng Markdown (mã thoát 0)
    python scripts/kiem_toan_repo.py --json     # xuất kết quả dạng JSON
    python scripts/kiem_toan_repo.py --de-quy   # quét link thêm ở docs/bao_cao/*.md và docs/tom_tat/*.md
    python scripts/kiem_toan_repo.py --nghiem   # mã thoát 1 nếu có link gãy, lỗi TOML hoặc nguồn chưa đồng bộ
"""
import argparse
import ast
import glob
import json
import os
import re
import sys
from urllib.parse import unquote

try:
    import tomllib
except ModuleNotFoundError:
    import tomli as tomllib

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

# Các script tiện ích / hạ tầng trong scripts/ (không phải script thí nghiệm chạy mô phỏng hay phân tích).
SCRIPT_HA_TANG = {
    "ci.py": "điều phối kiểm tra và thí nghiệm CI",
    "kiem_toan_repo.py": "công cụ kiểm toán repo",
    "lay_gio_do.py": "tải chuỗi gió đo thật về data/gio_do/",
    "so_hoa_h500.py": "số hóa và khớp đường đặc tính H-500",
}

# Tập nguồn mới cần đối chiếu với docs/LITERATURE.md (đúng theo docs/GIOI_HAN.md mục 5 và docs/AI_DU_DOAN.md mục 5).
# Mỗi mục: (mã đề xuất, tài liệu nguồn ghi nhận, trạng thái đọc toàn văn, danh sách từ khóa nhận diện đặc trưng).
NGUON_GIOI_HAN_MUC5 = [
    (
        "AXI 5345/20",
        "docs/GIOI_HAN.md mục 5",
        True,
        ("AXI 5345/20", "modelmotors.cz/product/detail/463"),
    ),
    (
        "APC RPM",
        "docs/GIOI_HAN.md mục 5",
        True,
        ("APC Propeller Speed Specification", "APC-Propeller-RPM-Limits", "APC RPM"),
    ),
    (
        "JETI SPIN",
        "docs/GIOI_HAN.md mục 5",
        True,
        ("SPIN PRO CZ/EN/DE", "JETI SPIN", "jetimodel.com"),
    ),
    (
        "Volz DA 26",
        "docs/GIOI_HAN.md mục 5",
        True,
        ("DA 26-30-5024", "Volz DA 26", "DA-26-Datasheet"),
    ),
    (
        "H-500 V1.3",
        "docs/GIOI_HAN.md mục 5",
        True,
        ("FCS-C500_V1.3", "H-500 V1.3", "V1.3_EN"),
    ),
]

NGUON_AI_DU_DOAN_MUC5 = [
    (
        "Osborne & Rysdyk",
        "docs/AI_DU_DOAN.md mục 5",
        True,
        ("Waypoint guidance for small UAVs in wind", "Osborne, R. Rysdyk", "Osborne & Rysdyk"),
    ),
    (
        "Lim et al.",
        "docs/AI_DU_DOAN.md mục 5",
        True,
        ("Reference governors based on offline training of regression neural networks", "C. Y. Lim, H. Ossareh"),
    ),
    (
        "Ayubirad & Ossareh 2025",
        "docs/AI_DU_DOAN.md mục 5",
        True,
        ("2410.03894", "Ayubirad"),
    ),
    (
        "Srikanthan et al. 2025",
        "docs/AI_DU_DOAN.md mục 5",
        True,
        ("2505.10228", "Quad-LCD", "Srikanthan"),
    ),
    (
        "Marque et al. 2024 (CHƯA đọc toàn văn — không được đưa vào phần đã đọc)",
        "docs/AI_DU_DOAN.md mục 5",
        False,
        ("hal-04844569", "Marque, D. Delahaye"),
    ),
]

SCHEME_NGOAI = ("http://", "https://", "mailto:", "ftp://", "tel:", "data:")


def _duong_tuong_doi(path):
    return os.path.relpath(path, ROOT).replace("\\", "/")


# ======================================================================================
# 1. KIỂM TRA LINK MARKDOWN NỘI BỘ
# ======================================================================================

def _che_inline_code(dong):
    """Thay thế các đoạn inline code (`...` hoặc ``...``) bằng khoảng trắng để tránh bắt nhầm link trong ví dụ code."""
    out = list(dong)
    i, n = 0, len(dong)
    while i < n:
        if dong[i] == "`":
            j = i
            while j < n and dong[j] == "`":
                j += 1
            ticks = j - i
            ket = dong.find("`" * ticks, j)
            if ket != -1:
                for k in range(i, ket + ticks):
                    out[k] = " "
                i = ket + ticks
                continue
        i += 1
    return "".join(out)


def _trich_link_trong_dong(dong):
    """Trích xuất tất cả các link Markdown `[nhãn](đích)` (kể cả ảnh `![nhãn](đích)`) trong một dòng.
    Xử lý được ngoặc vuông lồng (ví dụ badge `[![...](img)](url)`) và ngoặc đơn lồng 1 mức trong đích."""
    sach = _che_inline_code(dong)
    links = []
    i, n = 0, len(sach)
    while i < n:
        if sach[i] == "[":
            la_anh = i > 0 and sach[i - 1] == "!"
            # Tìm dấu ']' đóng khớp mức ngoặc vuông
            muc_vuong = 1
            j = i + 1
            while j < n and muc_vuong > 0:
                if sach[j] == "\\" and j + 1 < n:
                    j += 2
                    continue
                if sach[j] == "[":
                    muc_vuong += 1
                elif sach[j] == "]":
                    muc_vuong -= 1
                j += 1
            if muc_vuong == 0 and j < n and sach[j] == "(":
                nhan = sach[i + 1 : j - 1]
                # Nếu bên trong nhãn lại chứa badge ảnh `![...](...)`, phần duyệt tiếp theo sẽ bắt luôn phần trong
                k = j + 1
                muc_tron = 1
                while k < n and muc_tron > 0:
                    if sach[k] == "\\" and k + 1 < n:
                        k += 2
                        continue
                    if sach[k] == "(":
                        muc_tron += 1
                    elif sach[k] == ")":
                        muc_tron -= 1
                    k += 1
                if muc_tron == 0:
                    dich_tho = sach[j + 1 : k - 1].strip()
                    links.append((la_anh, nhan, dich_tho))
                    # Vẫn cho phép duyệt bên trong nhãn nếu nhãn chứa ảnh lồng nhau
                    if "[" in nhan:
                        i += 1
                    else:
                        i = k
                    continue
        i += 1
    return links


def _chuan_hoa_dich(dich_tho):
    """Tách phần đường dẫn sạch từ đích link Markdown. Trả về None nếu là link ngoài hoặc chỉ là neo `#...`."""
    if not dich_tho:
        return None
    s = dich_tho.strip()
    if s.startswith("<") and ">" in s:
        s = s[1 : s.index(">")].strip()
    else:
        # Bỏ phần tiêu đề tùy chọn dạng: path/to/file.md "tiêu đề" hoặc 'tiêu đề'
        m = re.match(r'^(\S+)\s+["\'].*["\']\s*$', s)
        if m:
            s = m.group(1)
    if not s or s.startswith("#"):
        return None
    thap = s.lower()
    if any(thap.startswith(sc) for sc in SCHEME_NGOAI):
        return None
    # Tách phần neo nội bộ (#muc-nao-do)
    duong = s.split("#", 1)[0].strip()
    if not duong:
        return None
    return unquote(duong)


def kiem_tra_link_markdown(de_quy=False):
    """Quét mọi link nội bộ trong README.md và docs/*.md (mở rộng docs/**/*.md nếu de_quy=True)."""
    ds_file = []
    readme = os.path.join(ROOT, "README.md")
    if os.path.isfile(readme):
        ds_file.append(readme)
    if de_quy:
        for goc, _, files in os.walk(os.path.join(ROOT, "docs")):
            for ten in sorted(files):
                if ten.endswith(".md"):
                    ds_file.append(os.path.join(goc, ten))
    else:
        ds_file.extend(sorted(glob.glob(os.path.join(ROOT, "docs", "*.md"))))

    tong_link_noi_bo = 0
    link_gay = []
    theo_file = {}

    for path in ds_file:
        rel_src = _duong_tuong_doi(path)
        so_link_file = 0
        so_gay_file = 0
        trong_code = False
        dau_code = None
        with open(path, encoding="utf-8") as f:
            for so_dong, dong in enumerate(f, 1):
                strip = dong.lstrip()
                m_fence = re.match(r"^(`{3,}|~{3,})", strip)
                if m_fence:
                    ky_hieu = m_fence.group(1)
                    if not trong_code:
                        trong_code = True
                        dau_code = ky_hieu[0] * len(ky_hieu)
                    elif strip.startswith(dau_code):
                        trong_code = False
                        dau_code = None
                    continue
                if trong_code:
                    continue

                for la_anh, nhan, dich_tho in _trich_link_trong_dong(dong):
                    duong = _chuan_hoa_dich(dich_tho)
                    if duong is None:
                        continue
                    tong_link_noi_bo += 1
                    so_link_file += 1
                    if duong.startswith("/"):
                        dich_abs = os.path.normpath(os.path.join(ROOT, duong.lstrip("/")))
                    else:
                        dich_abs = os.path.normpath(os.path.join(os.path.dirname(path), duong))
                    if not os.path.exists(dich_abs):
                        so_gay_file += 1
                        link_gay.append(
                            dict(
                                file=rel_src,
                                dong=so_dong,
                                la_anh=la_anh,
                                nhan=nhan.strip(),
                                dich=dich_tho,
                                quy_doi=_duong_tuong_doi(dich_abs),
                            )
                        )
        theo_file[rel_src] = dict(tong=so_link_file, gay=so_gay_file)

    return dict(
        pham_vi="README.md và docs/**/*.md" if de_quy else "README.md và docs/*.md",
        so_file=len(ds_file),
        tong_link_noi_bo=tong_link_noi_bo,
        so_link_gay=len(link_gay),
        link_gay=link_gay,
        theo_file=theo_file,
    )


# ======================================================================================
# 2. KIỂM KÊ CÁC SCRIPT TRONG scripts/*.py
# ======================================================================================

def _doc_thi_nghiem_ci():
    """Đọc tĩnh danh sách THI_NGHIEM từ scripts/ci.py bằng AST (không import/chạy ci.py)."""
    ci_path = os.path.join(ROOT, "scripts", "ci.py")
    dang_ky = {}
    if not os.path.isfile(ci_path):
        return dang_ky
    with open(ci_path, encoding="utf-8") as f:
        cay = ast.parse(f.read(), filename=ci_path)
    for node in cay.body:
        if isinstance(node, ast.Assign) and any(getattr(t, "id", None) == "THI_NGHIEM" for t in node.targets):
            try:
                gia_tri = ast.literal_eval(node.value)
            except (ValueError, SyntaxError):
                continue
            for ten_muc, lenh in gia_tri:
                if lenh and isinstance(lenh[0], str) and lenh[0].startswith("scripts/"):
                    dang_ky[lenh[0].replace("\\", "/")] = ten_muc
    return dang_ky


def _sim_modules_co_kiem_gioi_han():
    """Quét sim/*.py bằng AST để tìm các module nội bộ đã import `sim.kiem_gioi_han` (cả import tương đối)."""
    co = set()
    for p in sorted(glob.glob(os.path.join(ROOT, "sim", "*.py"))):
        ten_mod = os.path.splitext(os.path.basename(p))[0]
        if ten_mod == "kiem_gioi_han":
            continue
        try:
            with open(p, encoding="utf-8") as f:
                cay = ast.parse(f.read(), filename=p)
        except SyntaxError:
            continue
        for node in ast.walk(cay):
            if isinstance(node, ast.Import):
                if any(a.name == "sim.kiem_gioi_han" for a in node.names):
                    co.add(ten_mod)
            elif isinstance(node, ast.ImportFrom):
                mod = node.module or ""
                names = [a.name for a in node.names]
                if (
                    mod == "sim.kiem_gioi_han"
                    or (node.level >= 1 and mod == "kiem_gioi_han")
                    or (mod in ("sim", "") and "kiem_gioi_han" in names)
                ):
                    co.add(ten_mod)
    return co


def _doc_gia_tri_tinh(val_node):
    try:
        return ast.literal_eval(val_node)
    except (ValueError, SyntaxError):
        return ast.unparse(val_node)


def _trich_cac_gan_cap_module(node):
    """Trích các cặp (tên_biến, giá_trị) từ phép gán cấp module, gồm cả tuple unpacking đơn giản (A, B = 0, 1)."""
    cap = []
    if isinstance(node, ast.Assign):
        for t in node.targets:
            if isinstance(t, ast.Name):
                cap.append((t.id, _doc_gia_tri_tinh(node.value)))
            elif isinstance(t, (ast.Tuple, ast.List)) and isinstance(node.value, (ast.Tuple, ast.List)):
                if len(t.elts) == len(node.value.elts):
                    for te, ve in zip(t.elts, node.value.elts):
                        if isinstance(te, ast.Name):
                            cap.append((te.id, _doc_gia_tri_tinh(ve)))
    elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name) and node.value is not None:
        cap.append((node.target.id, _doc_gia_tri_tinh(node.value)))
    return cap


def _phan_tich_mot_script(path):
    """Phân tích AST của một file scripts/*.py để tìm import `sim.kiem_gioi_han`, khai báo `SEEDS`,
    các biến SEED khác, việc dùng bộ sinh gió/ngẫu nhiên và các module nội bộ nó import.
    Nếu file có lỗi cú pháp (SyntaxError), không dừng chương trình mà ghi nhận lỗi để báo cáo."""
    with open(path, encoding="utf-8") as f:
        src = f.read()
    try:
        cay = ast.parse(src, filename=path)
    except SyntaxError as exc:
        return dict(
            loi_cu_phap=f"SyntaxError dòng {exc.lineno}: {exc.msg}",
            gan_kiem_gioi_han=bool(re.search(r"\bsim\.kiem_gioi_han\b", src)),
            chi_tiet_kgh=[],
            co_seeds=bool(re.search(r"(?m)^SEEDS\s*=", src)),
            gia_tri_seeds=None,
            bien_seed_khac={},
            dung_ngau_nhien=False,
            import_scripts=set(),
            import_sim=set(),
        )

    gan_kiem_gioi_han = False
    chi_tiet_kgh = []
    import_scripts = set()
    import_sim = set()
    dung_ngau_nhien = False

    for node in ast.walk(cay):
        if isinstance(node, ast.Import):
            for alias in node.names:
                if alias.name == "sim.kiem_gioi_han":
                    gan_kiem_gioi_han = True
                    chi_tiet_kgh.append(f"import {alias.name}")
                elif alias.name == "random":
                    dung_ngau_nhien = True
                elif alias.name.startswith("sim."):
                    import_sim.add(alias.name.split(".", 1)[1].split(".")[0])
                else:
                    import_scripts.add(alias.name)
        elif isinstance(node, ast.ImportFrom):
            mod = node.module or ""
            names = [a.name for a in node.names]
            if mod == "sim.kiem_gioi_han" or (mod == "sim" and "kiem_gioi_han" in names):
                gan_kiem_gioi_han = True
                chi_tiet_kgh.append(f"from {mod} import {', '.join(names)}")
            if mod == "random" or (mod.startswith("numpy") and "random" in names):
                dung_ngau_nhien = True
            if mod == "sim.gio" and "Gio" in names:
                dung_ngau_nhien = True
            if mod == "sim.monte_carlo":
                dung_ngau_nhien = True
            if mod == "sim":
                import_sim.update(names)
            elif mod.startswith("sim."):
                import_sim.add(mod.split(".", 1)[1].split(".")[0])
            elif mod:
                import_scripts.add(mod.split(".")[0])
        elif isinstance(node, ast.Call):
            fn = node.func
            ten_ham = fn.id if isinstance(fn, ast.Name) else (fn.attr if isinstance(fn, ast.Attribute) else "")
            if ten_ham in ("Gio", "default_rng", "Sobol", "RandomState", "seed", "permutation", "rand", "randn"):
                dung_ngau_nhien = True
            elif isinstance(fn, ast.Attribute) and isinstance(fn.value, ast.Attribute) and fn.value.attr == "random":
                dung_ngau_nhien = True

    co_seeds = False
    gia_tri_seeds = None
    bien_seed_khac = {}

    for node in cay.body:
        for ten, gt in _trich_cac_gan_cap_module(node):
            if ten == "SEEDS":
                co_seeds = True
                gia_tri_seeds = gt
            elif "SEED" in ten.upper():
                bien_seed_khac[ten] = gt

    return dict(
        loi_cu_phap=None,
        gan_kiem_gioi_han=gan_kiem_gioi_han,
        chi_tiet_kgh=chi_tiet_kgh,
        co_seeds=co_seeds,
        gia_tri_seeds=gia_tri_seeds,
        bien_seed_khac=bien_seed_khac,
        dung_ngau_nhien=dung_ngau_nhien,
        import_scripts=import_scripts,
        import_sim=import_sim,
    )


def kiem_ke_scripts():
    """Kiểm kê tất cả file scripts/*.py."""
    ci_map = _doc_thi_nghiem_ci()
    sim_kgh = _sim_modules_co_kiem_gioi_han()
    ds_path = sorted(glob.glob(os.path.join(ROOT, "scripts", "*.py")))

    # Đọc trước để biết script CI nào import script khác (ví dụ ai_chay.py import ai_huan_luyen, ai_so_sanh)
    phan_tich = {}
    for p in ds_path:
        phan_tich[os.path.basename(p)] = _phan_tich_mot_script(p)

    goi_gian_tiep_tu_ci = {}
    for rel_ci, ten_muc in ci_map.items():
        base_ci = os.path.basename(rel_ci)
        if base_ci in phan_tich:
            for mod in phan_tich[base_ci]["import_scripts"]:
                ten_file = f"{mod}.py"
                if ten_file in phan_tich and ten_file != base_ci:
                    goi_gian_tiep_tu_ci[ten_file] = (ten_muc, base_ci)

    ket_qua = []
    for p in ds_path:
        ten_file = os.path.basename(p)
        rel = _duong_tuong_doi(p)
        pt = phan_tich[ten_file]
        la_ha_tang = ten_file in SCRIPT_HA_TANG
        muc_ci = ci_map.get(rel)
        gian_tiep_ci = goi_gian_tiep_tu_ci.get(ten_file)

        # Kiểm tra gắn sim.kiem_gioi_han gián tiếp qua module sim/* hoặc script khác nó gọi
        kgh_gian_tiep = []
        if not pt["gan_kiem_gioi_han"]:
            for mod_sim in sorted(pt["import_sim"]):
                if mod_sim in sim_kgh:
                    kgh_gian_tiep.append(f"sim/{mod_sim}.py")
            for mod_sc in sorted(pt["import_scripts"]):
                sc_file = f"{mod_sc}.py"
                if sc_file in phan_tich and phan_tich[sc_file]["gan_kiem_gioi_han"]:
                    kgh_gian_tiep.append(f"scripts/{sc_file}")

        ket_qua.append(
            dict(
                file=rel,
                ten=ten_file,
                loai="hạ tầng / tiện ích" if la_ha_tang else "thí nghiệm",
                mo_ta_ha_tang=SCRIPT_HA_TANG.get(ten_file, ""),
                loi_cu_phap=pt["loi_cu_phap"],
                gan_kiem_gioi_han=pt["gan_kiem_gioi_han"],
                kgh_gian_tiep=kgh_gian_tiep,
                chi_tiet_kgh=pt["chi_tiet_kgh"],
                dang_ky_ci=muc_ci is not None,
                muc_ci=muc_ci,
                ci_gian_tiep=f"{gian_tiep_ci[0]} (qua {gian_tiep_ci[1]})" if gian_tiep_ci else None,
                co_seeds=pt["co_seeds"],
                gia_tri_seeds=pt["gia_tri_seeds"],
                bien_seed_khac=pt["bien_seed_khac"],
                dung_ngau_nhien=pt["dung_ngau_nhien"],
            )
        )

    thi_nghiem = [r for r in ket_qua if r["loai"] == "thí nghiệm"]
    loi_cu_phap = [r for r in ket_qua if r["loi_cu_phap"]]
    return dict(
        tong_script=len(ket_qua),
        so_script_thi_nghiem=len(thi_nghiem),
        so_script_ha_tang=len(ket_qua) - len(thi_nghiem),
        so_loi_cu_phap=len(loi_cu_phap),
        so_gan_kiem_gioi_han=sum(r["gan_kiem_gioi_han"] for r in thi_nghiem),
        so_kgh_gian_tiep=sum((not r["gan_kiem_gioi_han"]) and bool(r["kgh_gian_tiep"]) for r in thi_nghiem),
        so_dang_ky_ci_truc_tiep=sum(r["dang_ky_ci"] for r in thi_nghiem),
        so_ci_gian_tiep=sum((not r["dang_ky_ci"]) and bool(r["ci_gian_tiep"]) for r in thi_nghiem),
        so_co_seeds=sum(r["co_seeds"] for r in thi_nghiem),
        danh_sach=ket_qua,
    )


# ======================================================================================
# 3. ĐỐI CHIẾU NGUỒN TÀI LIỆU VỚI docs/LITERATURE.md
# ======================================================================================

def _tach_muc_literature(noi_dung):
    """Tách docs/LITERATURE.md thành hai phần: phần đã đọc toàn văn và phần mục 9 (Cần tải).
    Đồng thời tìm số thứ tự tài liệu lớn nhất đang có trong toàn bộ file."""
    cac_muc = re.split(r"(?m)^(?=##\s+\d+\.)", noi_dung)
    da_doc = []
    can_tai = []
    for khoi in cac_muc:
        if re.match(r"^##\s+9\.\s", khoi):
            can_tai.append(khoi)
        else:
            da_doc.append(khoi)

    so_lon_nhat = 0
    for m in re.finditer(r"(?m)^\|\s*(\d+)\s*\|", noi_dung):
        so_lon_nhat = max(so_lon_nhat, int(m.group(1)))

    return "\n".join(da_doc), "\n".join(can_tai), so_lon_nhat


def _trich_dong_bang_muc5(md_path):
    """Đọc các dòng bảng trong mục `## 5.` của một file markdown để xác nhận sự hiện diện trong file nguồn."""
    if not os.path.isfile(md_path):
        return []
    with open(md_path, encoding="utf-8") as f:
        txt = f.read()
    m = re.search(r"(?ms)^##\s+5\..*?(?=^##\s+6\.|\Z)", txt)
    if not m:
        return []
    dong_bang = []
    for line in m.group(0).splitlines():
        if line.strip().startswith("|") and not re.match(r"^\|\s*-+", line.strip()):
            cot = [c.strip() for c in line.strip().strip("|").split("|")]
            if cot:
                dong_bang.append(cot)
    # Bỏ hàng tiêu đề đầu tiên
    return dong_bang[1:] if len(dong_bang) > 1 else []


def kiem_tra_nguon_literature():
    """Đối chiếu các nguồn mới ở docs/GIOI_HAN.md mục 5 và docs/AI_DU_DOAN.md mục 5 với docs/LITERATURE.md."""
    lit_path = os.path.join(ROOT, "docs", "LITERATURE.md")
    with open(lit_path, encoding="utf-8") as f:
        lit_txt = f.read()
    da_doc_txt, can_tai_txt, so_lon_nhat = _tach_muc_literature(lit_txt)
    da_doc_lower = da_doc_txt.lower()
    can_tai_lower = can_tai_txt.lower()

    bang_gh = _trich_dong_bang_muc5(os.path.join(ROOT, "docs", "GIOI_HAN.md"))
    bang_ai = _trich_dong_bang_muc5(os.path.join(ROOT, "docs", "AI_DU_DOAN.md"))

    tat_ca = NGUON_GIOI_HAN_MUC5 + NGUON_AI_DU_DOAN_MUC5
    ket_qua = []
    for ma, nguon_goc, da_doc_toan_van, tu_khoa in tat_ca:
        khop_da_doc = [k for k in tu_khoa if k.lower() in da_doc_lower]
        khop_can_tai = [k for k in tu_khoa if k.lower() in can_tai_lower]
        co_trong_da_doc = bool(khop_da_doc)
        co_trong_can_tai = bool(khop_can_tai)
        if da_doc_toan_van:
            hop_le = co_trong_da_doc
            trang_thai = "đã có" if co_trong_da_doc else "CHƯA CÓ"
        else:
            # Nguồn chưa đọc toàn văn: KHÔNG được nằm ở phần đã đọc của LITERATURE.md
            hop_le = not co_trong_da_doc
            trang_thai = (
                "VI PHẠM (có trong phần đã đọc dù chưa đọc toàn văn)"
                if co_trong_da_doc
                else ("đúng quy tắc (chỉ ở mục 9 Cần tải)" if co_trong_can_tai else "đúng quy tắc (chưa đưa vào phần đã đọc)")
            )
        ket_qua.append(
            dict(
                ma=ma,
                nguon_goc=nguon_goc,
                da_doc_toan_van=da_doc_toan_van,
                co_trong_da_doc=co_trong_da_doc,
                co_trong_can_tai=co_trong_can_tai,
                hop_le=hop_le,
                trang_thai=trang_thai,
            )
        )

    can_them = [r for r in ket_qua if r["da_doc_toan_van"]]
    chua_co = [r for r in can_them if not r["co_trong_da_doc"]]
    vi_pham_chua_doc = [r for r in ket_qua if (not r["da_doc_toan_van"]) and r["co_trong_da_doc"]]
    return dict(
        so_tai_lieu_lon_nhat_hien_tai=so_lon_nhat,
        so_tiep_theo_de_xuat=so_lon_nhat + 1,
        so_dong_bang_gioi_han_muc5=len(bang_gh),
        so_dong_bang_ai_muc5=len(bang_ai),
        tong_can_them=len(can_them),
        da_co=len(can_them) - len(chua_co),
        chua_co=len(chua_co),
        vi_pham_chua_doc=len(vi_pham_chua_doc),
        chi_tiet=ket_qua,
    )


# ======================================================================================
# 4. KIỂM TRA CÁC FILE CẤU HÌNH config/*.toml
# ======================================================================================

def kiem_tra_config_toml():
    """Parse tất cả file config/*.toml bằng tomllib và kiểm tra mọi mục [[kiem]] trong config/gioi_han.toml."""
    ds_toml = sorted(glob.glob(os.path.join(ROOT, "config", "*.toml")))
    cac_file = []
    so_loi_parse = 0
    kiem_gioi_han = None

    for path in ds_toml:
        rel = _duong_tuong_doi(path)
        try:
            with open(path, "rb") as f:
                data = tomllib.load(f)
            cac_file.append(
                dict(
                    file=rel,
                    hop_le=True,
                    loi=None,
                    cac_muc=list(data.keys()),
                )
            )
        except Exception as exc:
            so_loi_parse += 1
            cac_file.append(dict(file=rel, hop_le=False, loi=str(exc), cac_muc=[]))
            continue

        if os.path.basename(path) == "gioi_han.toml":
            ds_kiem = data.get("kiem", [])
            thieu_nguon = []
            loi_luoc_do = []
            so_hong = 0
            so_canh_bao = 0
            for idx, muc in enumerate(ds_kiem, 1):
                ten = muc.get("ten", f"(mục #{idx} không tên)")
                nguon = muc.get("nguon")
                if not isinstance(nguon, str) or not nguon.strip():
                    thieu_nguon.append(dict(thu_tu=idx, ten=ten, khoa=muc.get("khoa")))
                if "khoa" not in muc or not str(muc["khoa"]).strip():
                    loi_luoc_do.append(f"Mục #{idx} ({ten}): thiếu `khoa`")
                if muc.get("tren") is None and muc.get("duoi") is None:
                    loi_luoc_do.append(f"Mục #{idx} ({ten}): thiếu cả `tren` và `duoi`")
                m_val = muc.get("muc")
                if m_val == "hong":
                    so_hong += 1
                elif m_val == "canh_bao":
                    so_canh_bao += 1
                else:
                    loi_luoc_do.append(f"Mục #{idx} ({ten}): `muc` không hợp lệ ({m_val!r})")

            kiem_gioi_han = dict(
                tong_muc_kiem=len(ds_kiem),
                so_muc_hong=so_hong,
                so_muc_canh_bao=so_canh_bao,
                so_co_nguon=len(ds_kiem) - len(thieu_nguon),
                thieu_nguon=thieu_nguon,
                loi_luoc_do=loi_luoc_do,
            )

    return dict(
        tong_file=len(ds_toml),
        so_hop_le=len(ds_toml) - so_loi_parse,
        so_loi_parse=so_loi_parse,
        cac_file=cac_file,
        gioi_han_toml=kiem_gioi_han,
    )


# ======================================================================================
# ĐỊNH DẠNG BÁO CÁO MARKDOWN
# ======================================================================================

def _fmt_seeds(r):
    if r.get("loi_cu_phap"):
        return f"**LỖI CÚ PHÁP**: `{r['loi_cu_phap']}`"
    if r["co_seeds"]:
        gt = r["gia_tri_seeds"]
        if isinstance(gt, (list, tuple)):
            if len(gt) <= 6:
                return f"có (`{gt}`)"
            return f"có ({len(gt)} phần tử: `{gt[0]}..{gt[-1]}`)"
        return f"có (`{gt}`)"
    if r["bien_seed_khac"]:
        khac = ", ".join(f"{k}={v}" for k, v in r["bien_seed_khac"].items())
        return f"không (có `{khac}`)"
    return "không (dùng ngẫu nhiên)" if r["dung_ngau_nhien"] else "không (tất định)"


def tao_bao_cao_markdown(kq):
    """Định dạng toàn bộ kết quả kiểm toán thành bảng Markdown rõ ràng, đọc được ngay."""
    lk = kq["link_markdown"]
    sc = kq["scripts"]
    ng = kq["nguon_literature"]
    cf = kq["config_toml"]
    gh = cf["gioi_han_toml"]

    md = [
        "# Báo cáo kiểm toán tự động repo (`scripts/kiem_toan_repo.py`)",
        "",
        "## Tóm tắt nhanh",
        "",
        "| Hạng mục kiểm toán | Kết quả | Trạng thái |",
        "|---|---|---|",
        f"| 1. Link Markdown nội bộ ({lk['pham_vi']}) | {lk['tong_link_noi_bo']} link trên {lk['so_file']} file; **{lk['so_link_gay']} link gãy** | {'ĐẠT' if lk['so_link_gay'] == 0 else 'CẦN SỬA'} |",
        f"| 2. Script thí nghiệm (`scripts/*.py`) | {sc['so_script_thi_nghiem']} thí nghiệm (+{sc['so_script_ha_tang']} hạ tầng); gắn `sim.kiem_gioi_han`: **{sc['so_gan_kiem_gioi_han']} trực tiếp** (+{sc['so_kgh_gian_tiep']} gián tiếp) / {sc['so_script_thi_nghiem']}; đăng ký `ci.py` trực tiếp: **{sc['so_dang_ky_ci_truc_tiep']}** (+{sc['so_ci_gian_tiep']} gián tiếp); khai báo `SEEDS`: **{sc['so_co_seeds']}/{sc['so_script_thi_nghiem']}**"
        + (f"; **lỗi cú pháp: {sc['so_loi_cu_phap']}**" if sc["so_loi_cu_phap"] else "")
        + f" | {'CẦN SỬA' if sc['so_loi_cu_phap'] else 'THEO DÕI'} |",
        f"| 3. Đối chiếu nguồn vào `docs/LITERATURE.md` | Đã đọc toàn văn cần thêm: **{ng['da_co']}/{ng['tong_can_them']}** đã có (**{ng['chua_co']} chưa đưa vào**); bài chưa đọc (Marque 2024): {'tuân thủ' if ng['vi_pham_chua_doc'] == 0 else 'VI PHẠM'} | {'ĐẠT' if ng['chua_co'] == 0 and ng['vi_pham_chua_doc'] == 0 else 'CẦN BỔ SUNG'} |",
        f"| 4. Cấu hình `config/*.toml` | Parse `tomllib` hợp lệ: **{cf['so_hop_le']}/{cf['tong_file']}**; `[[kiem]]` trong `config/gioi_han.toml` có `nguon`: **{gh['so_co_nguon']}/{gh['tong_muc_kiem']}** ({gh['so_muc_hong']} mức `hong`, {gh['so_muc_canh_bao']} mức `canh_bao`) | {'ĐẠT' if cf['so_loi_parse'] == 0 and not gh['thieu_nguon'] and not gh['loi_luoc_do'] else 'LỖI'} |",
        "",
        "## 1. Kiểm tra link Markdown nội bộ",
        "",
        f"- Phạm vi: `{lk['pham_vi']}` ({lk['so_file']} file, tổng cộng {lk['tong_link_noi_bo']} link nội bộ).",
    ]
    if lk["so_link_gay"] == 0:
        md.append("- **Không phát hiện link nội bộ bị gãy nào (0 link gãy).**")
    else:
        md += [
            f"- **Phát hiện {lk['so_link_gay']} link nội bộ bị gãy:**",
            "",
            "| File nguồn | Dòng | Loại | Nhãn | Đích ghi trong file | Đường dẫn quy đổi |",
            "|---|---|---|---|---|---|",
        ]
        for g in lk["link_gay"]:
            loai = "ảnh" if g["la_anh"] else "link"
            md.append(f"| `{g['file']}` | {g['dong']} | {loai} | {g['nhan']} | `{g['dich']}` | `{g['quy_doi']}` |")

    md += [
        "",
        "Chi tiết số link nội bộ theo từng file:",
        "",
        "| File | Tổng link nội bộ | Link gãy |",
        "|---|---|---|",
    ]
    for f_rel, info in lk["theo_file"].items():
        md.append(f"| `{f_rel}` | {info['tong']} | {info['gay']} |")

    md += [
        "",
        "## 2. Kiểm kê các script trong `scripts/*.py`",
        "",
        f"Tổng số file: **{sc['tong_script']}** ({sc['so_script_thi_nghiem']} script thí nghiệm, {sc['so_script_ha_tang']} công cụ hạ tầng/tiện ích).",
        "",
        "| Script | Loại | Gắn `sim.kiem_gioi_han` | Đăng ký `scripts/ci.py` (`THI_NGHIEM`) | Khai báo `SEEDS` |",
        "|---|---|---|---|---|",
    ]
    for r in sc["danh_sach"]:
        if r["gan_kiem_gioi_han"]:
            kgh = "có"
        elif r["kgh_gian_tiep"]:
            kgh = "gián tiếp (" + ", ".join(f"`{x}`" for x in r["kgh_gian_tiep"]) + ")"
        else:
            kgh = "không"
        if r["dang_ky_ci"]:
            ci_str = f"có (`{r['muc_ci']}`)"
        elif r["ci_gian_tiep"]:
            ci_str = f"gián tiếp: `{r['ci_gian_tiep']}`"
        else:
            ci_str = "không"
        loai_str = r["loai"] if not r["mo_ta_ha_tang"] else f"{r['loai']} ({r['mo_ta_ha_tang']})"
        md.append(f"| `{r['file']}` | {loai_str} | {kgh} | {ci_str} | {_fmt_seeds(r)} |")

    md += [
        "",
        "## 3. Đối chiếu nguồn mới với `docs/LITERATURE.md`",
        "",
        f"- Số thứ tự tài liệu lớn nhất đang có/đặt sẵn trong `docs/LITERATURE.md`: **{ng['so_tai_lieu_lon_nhat_hien_tai']}** (mục 9 đặt sẵn tới 150 → số bài báo tiếp theo đề xuất bắt đầu từ **{ng['so_tiep_theo_de_xuat']}**).",
        f"- Số dòng đọc được từ bảng `docs/GIOI_HAN.md` mục 5: **{ng['so_dong_bang_gioi_han_muc5']}**; bảng `docs/AI_DU_DOAN.md` mục 5: **{ng['so_dong_bang_ai_muc5']}** (gồm 4 bài đã đọc toàn văn + 1 bài chưa đọc toàn văn).",
        "",
        "| Mã / Nguồn | Nguồn ghi nhận | Đã đọc toàn văn | Trạng thái trong `docs/LITERATURE.md` |",
        "|---|---|---|---|",
    ]
    for r in ng["chi_tiet"]:
        dd = "có" if r["da_doc_toan_van"] else "**chưa** (cấm trích dẫn)"
        md.append(f"| {r['ma']} | `{r['nguon_goc']}` | {dd} | {r['trang_thai']} |")

    md += [
        "",
        "## 4. Kiểm tra các file cấu hình `config/*.toml`",
        "",
        "| File cấu hình | Parse `tomllib` | Các mục cấp cao |",
        "|---|---|---|",
    ]
    for f_info in cf["cac_file"]:
        if f_info["hop_le"]:
            muc_str = ", ".join(f"`{m}`" for m in f_info["cac_muc"])
            md.append(f"| `{f_info['file']}` | hợp lệ | {muc_str} |")
        else:
            md.append(f"| `{f_info['file']}` | **LỖI**: `{f_info['loi']}` | — |")

    if gh is not None:
        md += [
            "",
            f"- `config/gioi_han.toml`: tổng cộng **{gh['tong_muc_kiem']}** mục `[[kiem]]` "
            f"({gh['so_muc_hong']} mức `hong`, {gh['so_muc_canh_bao']} mức `canh_bao`).",
            f"- Số mục có trường `nguon` hợp lệ: **{gh['so_co_nguon']}/{gh['tong_muc_kiem']}**.",
        ]
        if gh["thieu_nguon"]:
            md.append("- **Mục thiếu `nguon`:** " + ", ".join(f"#{x['thu_tu']} {x['ten']}" for x in gh["thieu_nguon"]))
        if gh["loi_luoc_do"]:
            md.append("- **Lỗi lược đồ `[[kiem]]`:** " + "; ".join(gh["loi_luoc_do"]))

    return "\n".join(md)


def chay_kiem_toan(de_quy=False):
    return dict(
        link_markdown=kiem_tra_link_markdown(de_quy=de_quy),
        scripts=kiem_ke_scripts(),
        nguon_literature=kiem_tra_nguon_literature(),
        config_toml=kiem_tra_config_toml(),
    )


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="Kiểm toán tự động liên kết, script, nguồn tài liệu và cấu hình TOML.")
    ap.add_argument("--json", action="store_true", help="xuất kết quả dạng JSON thay vì Markdown")
    ap.add_argument("--de-quy", action="store_true", help="quét thêm link trong docs/bao_cao/ và docs/tom_tat/")
    ap.add_argument(
        "--nghiem",
        action="store_true",
        help="trả về mã thoát 1 nếu có link gãy, lỗi TOML, thiếu nguon hoặc nguồn đã đọc chưa đưa vào LITERATURE.md",
    )
    args = ap.parse_args()

    kq = chay_kiem_toan(de_quy=args.de_quy)
    if args.json:
        print(json.dumps(kq, ensure_ascii=False, indent=2))
    else:
        print(tao_bao_cao_markdown(kq))

    if args.nghiem:
        gh = kq["config_toml"]["gioi_han_toml"]
        co_loi = (
            kq["link_markdown"]["so_link_gay"] > 0
            or kq["scripts"]["so_loi_cu_phap"] > 0
            or kq["config_toml"]["so_loi_parse"] > 0
            or (gh is not None and (bool(gh["thieu_nguon"]) or bool(gh["loi_luoc_do"])))
            or kq["nguon_literature"]["chua_co"] > 0
            or kq["nguon_literature"]["vi_pham_chua_doc"] > 0
        )
        return 1 if co_loi else 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
