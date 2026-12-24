"""Kiểm tra một lần mô phỏng có vượt giới hạn datasheet của linh kiện không (Issue #1 mục 1).

Bảng giới hạn: config/gioi_han.toml, mỗi mục [[kiem]] ghi nguồn (datasheet + trang) hoặc SIÊU THAM SỐ; bảng đọc được
cho người: docs/GIOI_HAN.md.

    from sim.kich_ban import chay
    from sim.kiem_gioi_han import kiem, kiem_tra
    L, info = chay(HybridUAV())
    vp = kiem(L)            # danh sách vi phạm (cả mức "hong" và "canh_bao")
    kiem_tra(L)             # ném HongGioiHan nếu có vi phạm mức "hong"

Một lần chạy có vi phạm mức "hong" là HỎNG: không được báo cáo như kết quả hợp lệ.
Vi phạm mức "canh_bao" (linh kiện chưa chọn mẫu, số nguồn mâu thuẫn, siêu tham số) chỉ được ghi kèm kết quả.
"""
import os
import numpy as np

try:
    import tomllib
except ModuleNotFoundError:
    import tomli as tomllib

FILE_GIOI_HAN = os.path.join(os.path.dirname(__file__), "..", "config", "gioi_han.toml")


class HongGioiHan(RuntimeError):
    """Lần chạy vượt giới hạn datasheet: HỎNG — không được báo cáo như kết quả hợp lệ."""

    def __init__(self, vi_pham):
        self.vi_pham = vi_pham
        super().__init__("HỎNG — không được báo cáo như kết quả hợp lệ:\n" + bao_cao(vi_pham))


def doc_bang(path=FILE_GIOI_HAN):
    """Đọc config/gioi_han.toml. Trả về (danh sách mục [[kiem]], toàn bộ dict config)."""
    with open(path, "rb") as f:
        d = tomllib.load(f)
    return d.get("kiem", []), d


def _chuoi_dai_nhat(mask, dt):
    """Độ dài (s) của đoạn liên tục dài nhất mà mask đúng."""
    best = run = 0
    for v in mask:
        run = run + 1 if v else 0
        best = max(best, run)
    return best * dt


def kiem(L, bang=None, bo="goc"):
    """L: log của sim.kich_ban.chay (dict mảng, có khóa 't'). bang: danh sách mục [[kiem]] (mặc định đọc file).
    bo: bộ linh kiện của máy bay (HybridUAV.bo: "goc", "A", "B"); mục có khóa bo chỉ được xét khi có tên bộ này.
    Trả về danh sách vi phạm, mỗi vi phạm là dict: ten, khoa, muc, gioi_han, don_vi, gia_tri_xau_nhat,
    thoi_gian_vuot_s (tổng), chuoi_dai_nhat_s, cho_phep_s, t_dau (lúc bắt đầu vượt), nguon.
    Khóa không có trong L thì bỏ qua (danh sách bỏ qua ở thuộc tính .bo_qua của kết quả)."""
    if bang is None:
        bang, _ = doc_bang()
    t = np.asarray(L["t"], dtype=float)
    dt = float(t[1] - t[0]) if t.size > 1 else 0.0
    out = DanhSachViPham()
    for g in bang:
        if "bo" in g and bo not in g["bo"]:
            continue                                   # giới hạn của linh kiện thuộc bộ khác
        k = g["khoa"]
        if k not in L:
            out.bo_qua.append(k)
            continue
        v = np.asarray(L[k], dtype=float)
        if g.get("tri_tuyet_doi", False):
            v = np.abs(v)
        ok = np.isfinite(v)
        tren, duoi = g.get("tren"), g.get("duoi")
        dung_sai = lambda gh: 1e-9 * max(abs(gh), 1.0)       # đại lượng bị mô hình chặn đúng ở giới hạn thì không tính là vượt
        tren_hon = ok & (v > tren + dung_sai(tren)) if tren is not None else np.zeros(v.shape, bool)
        duoi_hon = ok & (v < duoi - dung_sai(duoi)) if duoi is not None else np.zeros(v.shape, bool)
        vuot = tren_hon | duoi_hon
        if not vuot.any():
            continue
        chuoi = _chuoi_dai_nhat(vuot, dt)
        cho_phep = float(g.get("cho_phep_s", 0.0))
        if chuoi <= cho_phep + 1e-12 and cho_phep > 0:
            continue                                   # vượt nhưng trong thời gian hãng cho phép
        xau = []
        if tren_hon.any():
            xau.append(("tren", float(np.max(v[ok])), tren))
        if duoi_hon.any():
            xau.append(("duoi", float(np.min(v[ok])), duoi))
        for phia, gt, gh in xau:
            out.append(dict(ten=g["ten"], khoa=k, muc=g.get("muc", "hong"), phia=phia, gioi_han=gh,
                            don_vi=g.get("don_vi", ""), gia_tri_xau_nhat=gt,
                            thoi_gian_vuot_s=float(np.sum(vuot) * dt), chuoi_dai_nhat_s=chuoi, cho_phep_s=cho_phep,
                            t_dau=float(t[np.argmax(vuot)]), nguon=g.get("nguon", "")))
    return out


class DanhSachViPham(list):
    def __init__(self):
        super().__init__()
        self.bo_qua = []

    @property
    def hong(self):
        return [v for v in self if v["muc"] == "hong"]

    @property
    def canh_bao(self):
        return [v for v in self if v["muc"] != "hong"]


def tom_tat_hong(vi_pham):
    """Các vi phạm mức "hong" của một lần chạy, dạng gọn để ghi JSON (dùng với gop_hong)."""
    return [dict(ten=v["ten"], phia=v["phia"], don_vi=v["don_vi"], xau_nhat=float(v["gia_tri_xau_nhat"]),
                 giay=float(v["thoi_gian_vuot_s"])) for v in vi_pham.hong]


def gop_hong(cac_lan):
    """Một dòng chữ gộp tom_tat_hong của nhiều lần chạy: mỗi loại vượt bao nhiêu lần, xấu nhất, lâu nhất."""
    so = lambda x, n: f"{x:.{n}f}".replace(".", ",")
    g = {}
    for lan in cac_lan:
        for v in lan:
            g.setdefault((v["ten"], v["phia"], v["don_vi"]), []).append(v)
    return "; ".join(f"{ten} ({'quá mức trên' if phia == 'tren' else 'dưới mức tối thiểu'}): {len(q)}/{len(cac_lan)} chuyến, xấu nhất "
                     f"{so((max if phia == 'tren' else min)(v['xau_nhat'] for v in q), 2)} {dv}, lâu nhất {so(max(v['giay'] for v in q), 1)} s"
                     for (ten, phia, dv), q in g.items()) or "không chuyến nào"


def bao_cao(vi_pham):
    """Bảng markdown ngắn của danh sách vi phạm."""
    if not vi_pham:
        return "không vượt giới hạn nào"
    dong = ["| mức | đại lượng | xấu nhất | giới hạn | tổng thời gian vượt (s) | đoạn dài nhất (s) | bắt đầu (s) |",
            "|---|---|---|---|---|---|---|"]
    for v in vi_pham:
        dau = "≤" if v["phia"] == "tren" else "≥"
        muc = "HỎNG" if v["muc"] == "hong" else "cảnh báo"
        them = f" (được {v['cho_phep_s']:g} s)" if v["cho_phep_s"] > 0 else ""
        dong.append(f"| {muc} | {v['ten']} (`{v['khoa']}`) | "
                    f"{v['gia_tri_xau_nhat']:.4g} {v['don_vi']} | {dau} {v['gioi_han']:g} {v['don_vi']}{them} | "
                    f"{v['thoi_gian_vuot_s']:.2f} | {v['chuoi_dai_nhat_s']:.2f} | {v['t_dau']:.2f} |")
    return "\n".join(dong)


def kiem_tra(L, bang=None, nem_loi=True, bo="goc"):
    """Kiểm tra tiện dụng. Có vi phạm mức "hong": ném HongGioiHan (nem_loi=True) hoặc trả về (False, vi_pham).
    Không có: trả về (True, vi_pham) — vi_pham khi đó chỉ gồm cảnh báo."""
    vp = kiem(L, bang, bo)
    if vp.hong and nem_loi:
        raise HongGioiHan(vp)
    return (not vp.hong), vp
