"""Đường bay 3D có tọa độ P1–P5 và bộ chạy mô phỏng tổng quát nhận máy bay bất kỳ (docs/KE_HOACH.md mục 3, Bước 2).

Năm đường bay chuẩn (tính ở V_chuan = 24 m/s; khi đổi tốc độ bay V mọi bán kính rẽ được nhân theo (V / 24)²):
  - P1 Khảo sát (≈ 46 km): 10 dải × 1,8 km, cách 80 m, thứ tự dải 1, 6, 2, 7, 3, 8, 4, 9, 5, 10 (R = 200 / 160 m),
    lượt 1 ở 150 m và lượt 2 ở 230 m.
  - P2 Dọc tuyến (≈ 40,5 km): 12 điểm bẻ góc 30–60°, cao 80–130 m, cung bo R = 200 m.
  - P3 Giao hàng khứ hồi (≈ 54 km): 120 → 300 → 120 → 80 m (chỉ leo/hạ trong 3 km sát đoạn 300 m), quay 180° R = 200 m về.
  - P4 Bay vòng quan sát (≈ 69 km): tâm (0, 0), R = 245 (120 m) → 325 (150 m) → 165 m (120 m), mỗi bán kính 15 vòng.
  - P5 Rẽ gắt thử giới hạn (≈ 6,5 km): rẽ chữ S / đảo chiều liên tiếp 90°–180° kết hợp leo/hạ để đẩy tới giới hạn
    cánh lái và nguồn trong thời gian ngắn (hỗ trợ hệ số co giãn bán kính `k_R`).

Mọi đường bay đều là chuỗi trơn C¹ gồm `DoanThang` (đoạn thẳng 3D) và `CungTron` (cung tròn / vòng xoắn 3D), đo được
chính xác sai lệch đường ngang [m] (`lech_duong_m`), điểm nhìn trước 3D (`diem_nhin_truoc`), quỹ đạo tham chiếu theo
thời gian cho MPC (`quy_dao_theo_thoi_gian`) và tương thích với bất kỳ máy bay nào tạo từ `sim.bo_linh_kien.tao_uav`.
"""
from dataclasses import dataclass
import warnings

import numpy as np

from .ems_moi import CascadeEMS
from .kiem_gioi_han import kiem, tom_tat_hong
from .mav import CL_CD

V_CHUAN = 24.0


def _boc_goc(a):
    return float(np.arctan2(np.sin(a), np.cos(a)))


@dataclass
class DoanThang:
    """Đoạn thẳng 3D từ điểm phẳng a=(pn, pe) tới b=(pn, pe) với độ cao tuyến tính h_a -> h_b và tốc độ Va."""
    a: np.ndarray
    b: np.ndarray
    h_a: float
    h_b: float
    Va: float

    def __post_init__(self):
        self.a = np.asarray(self.a, dtype=float)
        self.b = np.asarray(self.b, dtype=float)
        diff = self.b - self.a
        self.L = float(np.linalg.norm(diff))
        self.q = diff / max(self.L, 1e-12)
        self.chi = float(np.arctan2(self.q[1], self.q[0]))
        self.loai = "thang"

    def diem_tai(self, s):
        s = float(np.clip(s, 0.0, self.L))
        frac = s / max(self.L, 1e-12)
        xy = self.a + s * self.q
        h = self.h_a + frac * (self.h_b - self.h_a)
        dh_ds = (self.h_b - self.h_a) / max(self.L, 1e-12)
        return xy, float(h), self.q, float(dh_ds)

    def hinh_chieu(self, p):
        rel = p - self.a
        s_tho = float(rel @ self.q)
        s = float(np.clip(s_tho, 0.0, self.L))
        xy, h, t_vec, dh_ds = self.diem_tai(s)
        # Sai lệch ngang có dấu (phải của hướng đi là dương, đúng quy ước NED: -sin(chi)*dn + cos(chi)*de)
        e_py = float(-self.q[1] * rel[0] + self.q[0] * rel[1])
        dist = float(np.linalg.norm(p - xy))
        return dict(s=s, s_tho=s_tho, xy=xy, h=h, t_vec=t_vec, chi_q=self.chi, dh_ds=dh_ds,
                    e_ngang=e_py, dist=dist, loai="thang", Va=self.Va, doan=self)

    def da_qua(self, p):
        return float((p - self.b) @ self.q) >= 0.0


@dataclass
class CungTron:
    """Cung tròn (hoặc nhiều vòng tròn) 3D quanh tâm (cn, ce), bán kính R, chiều quay lam (+1 CW, -1 CCW),
    bắt đầu tại góc pha a_dau [rad], quét tổng góc goc_quay > 0 [rad] (có thể > 2π cho nhiều vòng P4)."""
    tam: np.ndarray
    R: float
    lam: int
    a_dau: float
    goc_quay: float
    h_a: float
    h_b: float
    Va: float

    def __post_init__(self):
        self.tam = np.asarray(self.tam, dtype=float)
        self.R = float(self.R)
        self.lam = 1 if int(self.lam) >= 0 else -1
        self.a_dau = float(self.a_dau)
        self.goc_quay = max(float(self.goc_quay), 1e-6)
        self.L = self.R * self.goc_quay
        self.loai = "cung"
        a_cuoi = self.a_dau + self.lam * self.goc_quay
        self.p_dau = self.tam + self.R * np.array([np.cos(self.a_dau), np.sin(self.a_dau)])
        self.p_cuoi = self.tam + self.R * np.array([np.cos(a_cuoi), np.sin(a_cuoi)])
        self.q_cuoi = self.lam * np.array([-np.sin(a_cuoi), np.cos(a_cuoi)])

    def diem_tai(self, s):
        s = float(np.clip(s, 0.0, self.L))
        ang = self.a_dau + self.lam * (s / self.R)
        xy = self.tam + self.R * np.array([np.cos(ang), np.sin(ang)])
        t_vec = self.lam * np.array([-np.sin(ang), np.cos(ang)])
        frac = s / max(self.L, 1e-12)
        h = self.h_a + frac * (self.h_b - self.h_a)
        dh_ds = (self.h_b - self.h_a) / max(self.L, 1e-12)
        return xy, float(h), t_vec, float(dh_ds)

    def hinh_chieu(self, p, goc_tich_luy=None):
        """Chiếu điểm phẳng p lên cung tròn; với nhiều vòng (goc_quay > 2π), dùng `goc_tich_luy` đã bám được."""
        rel = p - self.tam
        d_tam = max(float(np.linalg.norm(rel)), 1e-6)
        ang = float(np.arctan2(rel[1], rel[0]))
        if goc_tich_luy is None:
            da = _boc_goc(self.lam * (ang - self.a_dau))
            if da < -0.5 and self.goc_quay > np.pi:
                da += 2.0 * np.pi
            da = float(np.clip(da, 0.0, self.goc_quay))
        else:
            ang_ref = self.a_dau + self.lam * goc_tich_luy
            delta = _boc_goc(self.lam * (ang - ang_ref))
            da = float(np.clip(goc_tich_luy + delta, 0.0, self.goc_quay))
        s = da * self.R
        xy, h, t_vec, dh_ds = self.diem_tai(s)
        chi_q = float(np.arctan2(t_vec[1], t_vec[0]))
        # e_ngang > 0 khi lệch về bên phải chiều bay (với CW lam=+1: bên trong là phải -> R - d_tam; CCW: d_tam - R)
        e_ngang = float(-self.lam * (d_tam - self.R))
        dist = float(np.linalg.norm(p - xy))
        return dict(s=s, s_tho=s, goc_da_quet=da, xy=xy, h=h, t_vec=t_vec, chi_q=chi_q, dh_ds=dh_ds,
                    e_ngang=e_ngang, dist=dist, d_tam=d_tam, phi_orb=ang,
                    loai="cung", Va=self.Va, doan=self)


class DuongBay:
    """Đường bay 3D dạng chuỗi phần tử C¹ (`DoanThang`, `CungTron`) với đầy đủ truy vấn hình học và đo sai số [m]."""

    def __init__(self, ma, ten, cac_doan, Va=V_CHUAN, mo_ta=""):
        if not cac_doan:
            raise ValueError("Đường bay phải có ít nhất 1 đoạn")
        self.ma = str(ma)
        self.ten = str(ten)
        self.cac_doan = list(cac_doan)
        self.Va = float(Va)
        self.mo_ta = str(mo_ta)
        self.s_tich_luy = np.zeros(len(self.cac_doan) + 1, dtype=float)
        for i, d in enumerate(self.cac_doan):
            self.s_tich_luy[i + 1] = self.s_tich_luy[i] + d.L
        self.L_tong = float(self.s_tich_luy[-1])
        self.reset()

    def reset(self):
        self.idx = 0
        self._goc_cung = 0.0
        self.hoan_thanh = False

    def trang_thai_dau(self):
        """Trả về `(pn0, pe0, h0, chi0, Va0)` tại điểm xuất phát của đường bay."""
        xy, h, t_vec, _ = self.cac_doan[0].diem_tai(0.0)
        chi0 = float(np.arctan2(t_vec[1], t_vec[0]))
        return float(xy[0]), float(xy[1]), float(h), chi0, float(self.cac_doan[0].Va)

    def cap_nhat(self, pn, pe):
        """Cập nhật chỉ số đoạn hiện hành một cách tuần tự (không nhảy cóc trên đường tự cắt/song song),
        trả về dict hình chiếu `info` trên đoạn hiện hành."""
        p = np.array([float(pn), float(pe)])
        for _ in range(4):
            d = self.cac_doan[self.idx]
            if d.loai == "thang":
                if self.idx < len(self.cac_doan) - 1 and d.da_qua(p):
                    self.idx += 1
                    self._goc_cung = 0.0
                    continue
                info = d.hinh_chieu(p)
                if self.idx == len(self.cac_doan) - 1 and info["s_tho"] >= d.L - 1.0:
                    self.hoan_thanh = True
                break
            else:
                info = d.hinh_chieu(p, goc_tich_luy=self._goc_cung)
                self._goc_cung = info["goc_da_quet"]
                if self._goc_cung >= d.goc_quay - 0.12 and float((p - d.p_cuoi) @ d.q_cuoi) >= 0.0:
                    if self.idx < len(self.cac_doan) - 1:
                        self.idx += 1
                        self._goc_cung = 0.0
                        continue
                    self.hoan_thanh = True
                break
        info["idx"] = self.idx
        info["s_toan_cuc"] = float(self.s_tich_luy[self.idx] + info["s"])
        return info

    def diem_tai_s(self, s_toan_cuc):
        """Lấy `(xy, h, t_vec, dh_ds, Va)` tại tọa độ cung toàn cục `s ∈ [0, L_tong]`."""
        s = float(np.clip(s_toan_cuc, 0.0, self.L_tong))
        i = int(np.searchsorted(self.s_tich_luy, s, side="right")) - 1
        i = min(max(i, 0), len(self.cac_doan) - 1)
        s_loc = s - self.s_tich_luy[i]
        xy, h, t_vec, dh_ds = self.cac_doan[i].diem_tai(s_loc)
        return xy, h, t_vec, dh_ds, float(self.cac_doan[i].Va)

    def diem_nhin_truoc(self, s_toan_cuc, dist):
        """Điểm nhìn trước 3D cách `s_toan_cuc` một quãng `dist` dọc theo đường bay."""
        return self.diem_tai_s(float(s_toan_cuc) + float(dist))

    def quy_dao_theo_thoi_gian(self, s0, t_grid, Va_ref=None):
        """Sinh chuỗi điểm tham chiếu `(N, 6)` gồm `[pn, pe, h, chi, gamma, Va]` cho MPC trên lưới thời gian `t_grid`."""
        v = float(self.Va if Va_ref is None else Va_ref)
        t_grid = np.asarray(t_grid, dtype=float)
        out = np.zeros((len(t_grid), 6), dtype=float)
        for k, tk in enumerate(t_grid):
            xy, h, t_vec, dh_ds, va_seg = self.diem_tai_s(s0 + v * tk)
            chi = float(np.arctan2(t_vec[1], t_vec[0]))
            gam = float(np.arctan(dh_ds))
            out[k] = [xy[0], xy[1], h, chi, gam, va_seg]
        return out

    def lech_duong_m(self, pn_arr, pe_arr, idx_arr=None):
        """Đo sai lệch đường ngang [m] của quỹ đạo `(pn_arr, pe_arr)` so với đường bay.
        Nếu có `idx_arr` (chỉ số đoạn theo từng bước), đo theo cửa sổ cục bộ `[idx-1, idx+1]` để chính xác
        cả trên đường tự cắt/nhiều vòng (P1, P3, P4); nếu không có `idx_arr`, lấy nhỏ nhất trên mọi đoạn."""
        pn = np.asarray(pn_arr, dtype=float)
        pe = np.asarray(pe_arr, dtype=float)
        N = len(pn)
        if N == 0:
            return np.zeros(0, dtype=float)
        P = np.column_stack([pn, pe])
        n_d = len(self.cac_doan)
        if idx_arr is not None:
            idx_arr = np.asarray(idx_arr, dtype=int)
            out = np.full(N, np.inf, dtype=float)
            for i_seg in range(n_d):
                mask = np.abs(idx_arr - i_seg) <= 1
                if not np.any(mask):
                    continue
                out[mask] = np.minimum(out[mask], self._khoang_cach_doan(P[mask], self.cac_doan[i_seg]))
            return out
        out = np.full(N, np.inf, dtype=float)
        for d in self.cac_doan:
            out = np.minimum(out, self._khoang_cach_doan(P, d))
        return out

    @staticmethod
    def _khoang_cach_doan(P, d):
        if d.loai == "thang":
            s = np.clip((P - d.a) @ d.q, 0.0, d.L)
            return np.linalg.norm(P - (d.a + s[:, None] * d.q), axis=1)
        rel = P - d.tam
        if d.goc_quay >= 2.0 * np.pi - 1e-6:
            return np.abs(np.linalg.norm(rel, axis=1) - d.R)
        ang = np.arctan2(rel[:, 1], rel[:, 0])
        da = np.arctan2(np.sin(d.lam * (ang - d.a_dau)), np.cos(d.lam * (ang - d.a_dau)))
        if d.goc_quay > np.pi:
            da = np.where(da < 0.0, da + 2.0 * np.pi, da)
        da_c = np.clip(da, 0.0, d.goc_quay)
        ang_c = d.a_dau + d.lam * da_c
        pts = d.tam + d.R * np.column_stack([np.cos(ang_c), np.sin(ang_c)])
        return np.linalg.norm(P - pts, axis=1)

    def lay_mau_ve(self, buoc_m=20.0):
        """Lấy mẫu dày `(M, 3)` gồm `[pn, pe, h]` để vẽ quỹ đạo 3D/2D."""
        n_pts = max(20, int(np.ceil(self.L_tong / max(buoc_m, 1.0))) + 1)
        ss = np.linspace(0.0, self.L_tong, n_pts)
        pts = np.zeros((n_pts, 3), dtype=float)
        for k, s in enumerate(ss):
            xy, h, _, _, _ = self.diem_tai_s(s)
            pts[k] = [xy[0], xy[1], h]
        return pts


# ======================================================================================================================
# Bộ dựng đường trơn C¹ từ chuỗi điểm 3D (có bo cung tròn tiếp tuyến) và 5 đường bay chuẩn P1–P5
# ======================================================================================================================
def _noi_bo_cung(diem_3d, R_mac_dinh, Va):
    """Chuyển chuỗi điểm `[(pn, pe, h), ...]` thành danh sách `DoanThang` + `CungTron` trơn C¹ với cung bo bán kính R."""
    pts = [np.asarray(p, dtype=float) for p in diem_3d]
    n = len(pts)
    if n < 2:
        raise ValueError("Cần ít nhất 2 điểm")
    if isinstance(R_mac_dinh, (int, float)):
        Rs = [float(R_mac_dinh)] * n
    else:
        Rs = [float(r) for r in R_mac_dinh]

    # Tính các đoạn thẳng & cung bo tiếp tuyến tại từng đỉnh trong
    doan = []
    p_cur = pts[0][:2].copy()
    h_cur = float(pts[0][2])

    for i in range(1, n - 1):
        v_in = pts[i][:2] - pts[i - 1][:2]
        v_out = pts[i + 1][:2] - pts[i][:2]
        L_in, L_out = float(np.linalg.norm(v_in)), float(np.linalg.norm(v_out))
        if L_in < 1e-6 or L_out < 1e-6:
            continue
        q_in, q_out = v_in / L_in, v_out / L_out
        cross = float(q_in[0] * q_out[1] - q_in[1] * q_out[0])
        dot = float(np.clip(q_in @ q_out, -1.0, 1.0))
        dchi = float(np.arccos(dot))

        if dchi < 1e-3 or abs(cross) < 1e-6:
            # Gần thẳng hàng (chỉ đổi độ cao): nối thẳng tới đỉnh i
            if float(np.linalg.norm(pts[i][:2] - p_cur)) > 1e-3:
                doan.append(DoanThang(p_cur, pts[i][:2], h_cur, float(pts[i][2]), Va))
            p_cur = pts[i][:2].copy()
            h_cur = float(pts[i][2])
            continue

        lam = 1 if cross > 0.0 else -1                  # +1 rẽ phải (CW trong hệ N-E), -1 rẽ trái (CCW)
        R = float(Rs[i])
        # Rút ngắn bán kính nếu góc quá nhọn vượt quá 45% chiều dài cạnh kề để không chồng cung
        d_tan = R * np.tan(0.5 * dchi)
        max_tan = 0.45 * min(float(np.linalg.norm(pts[i][:2] - p_cur)), L_out)
        if d_tan > max_tan:
            d_tan = max_tan
            R = d_tan / max(np.tan(0.5 * dchi), 1e-6)

        t_in = pts[i][:2] - d_tan * q_in
        t_out = pts[i][:2] + d_tan * q_out
        # Nội suy độ cao tại t_in và t_out dọc theo hai cạnh gốc
        f_in = 1.0 - d_tan / max(L_in, 1e-9)
        h_in = float(pts[i - 1][2] + f_in * (pts[i][2] - pts[i - 1][2]))
        f_out = d_tan / max(L_out, 1e-9)
        h_out = float(pts[i][2] + f_out * (pts[i + 1][2] - pts[i][2]))

        if float(np.linalg.norm(t_in - p_cur)) > 1e-3:
            doan.append(DoanThang(p_cur, t_in, h_cur, h_in, Va))

        # Tâm cung nằm vuông góc về phía rẽ lam: pháp tuyến phải của q_in là (-q_in[1], q_in[0])
        n_phai = np.array([-q_in[1], q_in[0]])
        tam = t_in + (lam * R) * n_phai
        a_dau = float(np.arctan2(t_in[1] - tam[1], t_in[0] - tam[0]))
        doan.append(CungTron(tam, R, lam, a_dau, dchi, h_in, h_out, Va))
        p_cur = t_out
        h_cur = h_out

    if float(np.linalg.norm(pts[-1][:2] - p_cur)) > 1e-3:
        doan.append(DoanThang(p_cur, pts[-1][:2], h_cur, float(pts[-1][2]), Va))
    return doan


def _cung_quay_dau_180(p_dau, dir_n, e_dich, R_yeu_cau, h_a, h_b, Va):
    """Tạo chuỗi C¹ quay đầu 180° từ vị trí `p_dau = (N0, E0)` đang bay hướng Bắc (`dir_n=+1`) hoặc Nam (`dir_n=-1`)
    sang dải song song có tọa độ Đông `e_dich`, dùng đúng hai cung 90° bán kính `R_yeu_cau` + đoạn nối ngang (nếu `|ΔE| != 2R`).
    Khi `|ΔE| == 2R` (đúng như P1 ở V = 24 m/s: `400 m = 2×200 m` và `320 m = 2×160 m`), rút gọn thành đúng 1 nửa đường tròn."""
    N0, E0 = float(p_dau[0]), float(p_dau[1])
    dE = float(e_dich - E0)
    sgn_e = 1.0 if dE >= 0.0 else -1.0
    # Xác định chiều quay lam trong hệ (N, E):
    # - Bay Bắc (dir_n=+1), sang Đông (sgn_e=+1) -> rẽ phải (CW, lam=+1); sang Tây -> rẽ trái (CCW, lam=-1)
    # - Bay Nam (dir_n=-1), sang Tây (sgn_e=-1) -> rẽ phải (CW, lam=+1); sang Đông -> rẽ trái (CCW, lam=-1)
    lam = 1 if (dir_n * sgn_e > 0.0) else -1
    abs_dE = abs(dE)

    if abs(abs_dE - 2.0 * R_yeu_cau) < 1e-3:
        tam = np.array([N0, 0.5 * (E0 + e_dich)])
        a_dau = float(np.arctan2(E0 - tam[1], N0 - tam[0]))
        return [CungTron(tam, R_yeu_cau, lam, a_dau, np.pi, h_a, h_b, Va)]

    R = min(float(R_yeu_cau), 0.5 * abs_dE) if abs_dE < 2.0 * R_yeu_cau else float(R_yeu_cau)
    L_ngang = max(abs_dE - 2.0 * R, 0.0)
    # 90° cung 1 + đoạn thẳng ngang dài L_ngang + 90° cung 2
    L_tot = np.pi * R + L_ngang
    h_m1 = h_a + (0.5 * np.pi * R / L_tot) * (h_b - h_a)
    h_m2 = h_a + ((0.5 * np.pi * R + L_ngang) / L_tot) * (h_b - h_a)

    tam1 = np.array([N0, E0 + sgn_e * R])
    a1_dau = float(np.arctan2(E0 - tam1[1], N0 - tam1[0]))
    c1 = CungTron(tam1, R, lam, a1_dau, 0.5 * np.pi, h_a, h_m1, Va)

    p_m1 = np.array([N0 + dir_n * R, E0 + sgn_e * R])
    p_m2 = np.array([N0 + dir_n * R, e_dich - sgn_e * R])

    tam2 = np.array([N0, e_dich - sgn_e * R])
    a2_dau = float(np.arctan2(p_m2[1] - tam2[1], p_m2[0] - tam2[0]))
    c2 = CungTron(tam2, R, lam, a2_dau, 0.5 * np.pi, h_m2, h_b, Va)

    out = [c1]
    if L_ngang > 1e-3:
        out.append(DoanThang(p_m1, p_m2, h_m1, h_m2, Va))
    out.append(c2)
    return out


def tao_duong_P1(Va=V_CHUAN):
    """P1 Khảo sát (≈ 46 km ở 24 m/s): 10 dải × 1,8 km, cách 80 m, thứ tự 1,6,2,7,3,8,4,9,5,10, cao 150 m rồi 230 m."""
    k_R = (float(Va) / V_CHUAN) ** 2
    thu_tu = [1, 6, 2, 7, 3, 8, 4, 9, 5, 10]
    doan = []

    def them_luot(h_luot):
        for j, k_dai in enumerate(thu_tu):
            E = 80.0 * (k_dai - 1)
            bay_bac = (j % 2 == 0)
            p_a = np.array([0.0 if bay_bac else 1800.0, E])
            p_b = np.array([1800.0 if bay_bac else 0.0, E])
            doan.append(DoanThang(p_a, p_b, h_luot, h_luot, Va))
            if j < len(thu_tu) - 1:
                E_ke = 80.0 * (thu_tu[j + 1] - 1)
                R_goc = 200.0 if bay_bac else 160.0
                doan.extend(_cung_quay_dau_180(p_b, +1 if bay_bac else -1, E_ke, R_goc * k_R, h_luot, h_luot, Va))

    them_luot(150.0)
    # Chuyển từ cuối dải 10 (N=0, E=720, bay Nam, 150 m) về đầu dải 1 (N=0, E=0, bay Bắc, 230 m) bằng 2 cung 90° + đoạn ngang
    doan.extend(_cung_quay_dau_180(np.array([0.0, 720.0]), -1, 0.0, 200.0 * k_R, 150.0, 230.0, Va))
    them_luot(230.0)
    return DuongBay("P1", "P1 Khảo sát (10 dải × 2 lượt)", doan, Va=Va,
                    mo_ta="10 dải × 1,8 km, cách 80 m, thứ tự 1,6,2,7,3,8,4,9,5,10; cao 150 m rồi 230 m; R = 200/160 m.")


def tao_duong_P2(Va=V_CHUAN):
    """P2 Dọc tuyến (≈ 40,5 km): 12 điểm bẻ góc 30–60°, cao 80–130 m, cung bo R = 200 m × (V/24)²."""
    k_R = (float(Va) / V_CHUAN) ** 2
    pts = [
        (0, 0, 80), (5000, 0, 80), (8000, 1700, 80), (12000, 1700, 120),
        (13500, 3200, 120), (16500, 3200, 80), (18000, 5800, 80), (18000, 9800, 80),
        (20500, 12300, 130), (24500, 12300, 130), (27500, 14000, 80), (32500, 14000, 80),
    ]
    doan = _noi_bo_cung(pts, 200.0 * k_R, Va)
    return DuongBay("P2", "P2 Dọc tuyến (12 điểm)", doan, Va=Va,
                    mo_ta="12 điểm bẻ góc 30–60°, cao 80–130 m, R = 200 m (tỉ lệ (V/24)²).")


def tao_duong_P3(Va=V_CHUAN):
    """P3 Giao hàng khứ hồi (≈ 54 km): 120 → 300 → 120 → 80 m (chỉ leo/hạ trong 3 km sát đoạn 300 m), quay 180° về."""
    k_R = (float(Va) / V_CHUAN) ** 2
    R = 200.0 * k_R

    # Chia đoạn (4000,0)->(9000,3000) dài 5831 m để chỉ leo 120->300 m trong 3000 m cuối
    p_a, p_b = np.array([4000.0, 0.0]), np.array([9000.0, 3000.0])
    L_ab = float(np.linalg.norm(p_b - p_a))
    p_bat_dau_leo = p_a + ((L_ab - 3000.0) / L_ab) * (p_b - p_a)

    # Chia đoạn (15000,3000)->(20000,6000) dài 5831 m để chỉ hạ 300->120 m trong 3000 m đầu
    p_c, p_d = np.array([15000.0, 3000.0]), np.array([20000.0, 6000.0])
    L_cd = float(np.linalg.norm(p_d - p_c))
    p_het_ha = p_c + (3000.0 / L_cd) * (p_d - p_c)

    pts_di = [
        (0, 0, 120),
        (4000, 0, 120),
        (p_bat_dau_leo[0], p_bat_dau_leo[1], 120),
        (9000, 3000, 300),
        (15000, 3000, 300),
        (p_het_ha[0], p_het_ha[1], 120),
        (20000, 6000, 120),
        (24000, 6000, 120),
        (25500, 6000, 80),
    ]
    doan_di = _noi_bo_cung(pts_di, R, Va)
    # Quay đầu 180° bán kính R sang phía Đông 2R rồi bay về song song cách 2R (hoặc quay lại đúng tuyến về)
    e_ve = 6000.0 + 2.0 * R
    doan_quay = _cung_quay_dau_180(np.array([25500.0, 6000.0]), +1, e_ve, R, 80.0, 80.0, Va)

    # Tuyến về đối xứng theo chiều ngược lại (dịch ngang 2R chỉ ở đoạn đầu để nối trơn vào tuyến gốc)
    pts_ve = [
        (25500, e_ve, 80),
        (24000, e_ve, 120),
        (20000, 6000, 120),
        (p_het_ha[0], p_het_ha[1], 120),
        (15000, 3000, 300),
        (9000, 3000, 300),
        (p_bat_dau_leo[0], p_bat_dau_leo[1], 120),
        (4000, 0, 120),
        (0, 0, 120),
    ]
    doan_ve = _noi_bo_cung(pts_ve, R, Va)
    return DuongBay("P3", "P3 Giao hàng khứ hồi", doan_di + doan_quay + doan_ve, Va=Va,
                    mo_ta="120→300→120→80 m (leo/hạ 180 m trong 3 km ≈ 1,44 m/s), quay 180° R = 200 m rồi về.")


def tao_duong_P4(Va=V_CHUAN, so_vong=15):
    """P4 Bay vòng quan sát (≈ 69 km với 15 vòng/giai đoạn): R = 245 (120 m) → 325 (150 m) → 165 m (120 m)."""
    k_R = (float(Va) / V_CHUAN) ** 2
    R1, R2, R3 = 245.0 * k_R, 325.0 * k_R, 165.0 * k_R
    tam = np.array([0.0, 0.0])
    # Xuất phát tại (0, -R1) hướng Bắc (bay thuận chiều kim đồng hồ lam=+1, góc pha đầu = -π/2)
    doan = [
        CungTron(tam, R1, +1, -0.5 * np.pi, so_vong * 2.0 * np.pi, 120.0, 120.0, Va),
        # Chuyển mượt ra R2 và lên 150 m trên đoạn thẳng ngắn tiếp tuyến tại góc -π/2
        DoanThang(np.array([0.0, -R1]), np.array([400.0, -R2]), 120.0, 150.0, Va),
        CungTron(np.array([400.0, 0.0]), R2, +1, -0.5 * np.pi, so_vong * 2.0 * np.pi, 150.0, 150.0, Va),
        # Chuyển mượt vào R3 và hạ 120 m
        DoanThang(np.array([400.0, -R2]), np.array([800.0, -R3]), 150.0, 120.0, Va),
        CungTron(np.array([800.0, 0.0]), R3, +1, -0.5 * np.pi, so_vong * 2.0 * np.pi, 120.0, 120.0, Va),
    ]
    return DuongBay("P4", "P4 Bay vòng quan sát (R 245/325/165 m)", doan, Va=Va,
                    mo_ta=f"3 giai đoạn × {so_vong} vòng quanh R = 245 (120 m), 325 (150 m), 165 m (120 m).")


def tao_duong_P5(Va=V_CHUAN, k_R=1.0):
    """P5 Rẽ gắt thử giới hạn (≈ 5,5 km, thiết kế của nhóm theo KE_HOACH.md mục 3):
    chữ S gắt liên tiếp (±90°, ±120°) kết hợp leo/hạ độ cao với bán kính hẹp dần `R = (130, 100, 85, 75) * k_R * (V/24)²`."""
    scale = float(k_R) * (float(Va) / V_CHUAN) ** 2
    pts = [
        (0, 0, 120),
        (500, 0, 120),
        (500, 650, 155),        # rẽ phải 90°, vừa rẽ vừa leo
        (1150, 650, 190),       # rẽ trái 90° liên tiếp, tiếp tục leo
        (800, 1250, 210),       # rẽ phải 120° gắt sát đỉnh độ cao
        (1450, 1250, 160),      # rẽ trái 120° + hạ nhanh
        (1450, 400, 120),       # rẽ trái 90° quay về
        (2300, 400, 120),       # đoạn thẳng hồi phục cuối
    ]
    Rs = [130.0 * scale, 130.0 * scale, 100.0 * scale, 85.0 * scale, 80.0 * scale, 90.0 * scale, 100.0 * scale, 100.0 * scale]
    doan = _noi_bo_cung(pts, Rs, Va)
    return DuongBay("P5", f"P5 Rẽ gắt thử giới hạn (k_R={k_R:g})", doan, Va=Va,
                    mo_ta="Đường bay rẽ gắt liên tiếp 90°–120° kết hợp leo/hạ độ cao để thử tới giới hạn cánh lái và nguồn.")


DUONG_BAY = {
    "P1": tao_duong_P1,
    "P2": tao_duong_P2,
    "P3": tao_duong_P3,
    "P4": tao_duong_P4,
    "P5": tao_duong_P5,
}


def tao_duong_bay(ma, Va=V_CHUAN, **kw):
    """Khởi tạo đường bay chuẩn `P1`–`P5` theo mã."""
    if ma not in DUONG_BAY:
        raise KeyError(f"Không có đường bay '{ma}'; hợp lệ: {list(DUONG_BAY)}")
    return DUONG_BAY[ma](Va=Va, **kw)


# ======================================================================================================================
# Bộ chạy mô phỏng tổng quát trên đường bay 3D cho MỌI máy bay (`tao_uav(...)`) và MỌI phương pháp dẫn đường
# ======================================================================================================================
def chay_duong_bay(
    uav,
    bo_dieu_khien,
    duong,
    gio=None,
    ems_cls=CascadeEMS,
    dt=0.01,
    t_max=None,
    soc0=None,
    nguong_lech_ngang=60.0,
    nguong_lech_h=30.0,
    nguong_t_alpha=0.5,
    giu_log=False,
):
    """Chạy mô phỏng 6-DOF trên đường bay 3D `duong` với máy bay bất kỳ `uav` (`HybridUAV`) và bộ điều khiển
    `bo_dieu_khien(x, aux, duong_info, duong, dt) -> (u_cmd, extra)` (hoặc factory nhận `(P, t0, lim)`).

    Ghi nhận đầy đủ:
      - `that_bai`, `ly_do` (không bao giờ loại lần hỏng khỏi kết quả)
      - `lech_duong_rms_m`, `lech_duong_max_m`, `lech_h_max_m`
      - **`gioi_han_cham_truoc`**: tên giới hạn chạm đầu tiên và thời điểm chạm `t_cham_dau`
      - **`dien_bien_sau_cham`**: sai số đường/độ cao, thời gian ngoài bao bay, có mất kiểm soát sau khi chạm không
      - thời gian chạm từng giới hạn (góc/tốc độ cánh lái độ cao & liệng, tốc độ ga, cắt ga nguồn, FC tối đa, SOC min)
      - số bước lỗi bộ giải (`n_bo_giai_loi`) cho MPC/NMPC (≥ 10 liên tiếp tính thất bại theo bài 98)
    """
    warnings.simplefilter("ignore")
    duong.reset()
    pn0, pe0, h0, chi0, va0 = duong.trang_thai_dau()
    t0 = uav.reset(Va=va0, h=h0, soc0=soc0)
    # Đặt vị trí & hướng xuất phát đúng tại đầu đường bay (xoay giữ nguyên trạng thái trim trong hệ thân)
    uav.x[0] = pn0
    uav.x[1] = pe0
    uav.x[2] = -h0
    uav.x[8] = chi0

    P = uav.P
    lim = dict(phi_max=np.radians(P["phi_max_deg"]), theta_max=np.radians(P["theta_max_deg"]))
    la_lop_hoac_factory = isinstance(bo_dieu_khien, type) or (
        callable(bo_dieu_khien) and not hasattr(bo_dieu_khien, "la_bo_dieu_khien")
    )
    ap = bo_dieu_khien(P, t0, lim) if la_lop_hoac_factory else bo_dieu_khien
    ems = ems_cls(uav.pt)
    nb = uav.H["battery"]

    if t_max is None:
        t_max = min(max(duong.L_tong / max(va0, 10.0) * 1.35, 60.0), 4000.0)
    N = int(round(t_max / dt))

    t_arr = np.full(N, np.nan)
    pn_arr = np.full(N, np.nan)
    pe_arr = np.full(N, np.nan)
    h_arr = np.full(N, np.nan)
    hc_arr = np.full(N, np.nan)
    va_arr = np.full(N, np.nan)
    alpha_arr = np.full(N, np.nan)
    phi_arr = np.full(N, np.nan)
    de_arr = np.full(N, np.nan)
    da_arr = np.full(N, np.nan)
    dt_arr = np.full(N, np.nan)
    idx_arr = np.zeros(N, dtype=int)
    e_ngang_arr = np.full(N, np.nan)

    # Mảng phục vụ kiem_gioi_han & thống kê giới hạn
    short_arr = np.zeros(N)
    pwr_lim_arr = np.zeros(N)
    soc_arr = np.full(N, np.nan)
    vsc_arr = np.full(N, np.nan)
    im_arr = np.zeros(N)
    pmot_arr = np.zeros(N)
    om_arr = np.zeros(N)
    ifc_arr = np.zeros(N)
    vfc_arr = np.full(N, np.nan)
    ib_arr = np.zeros(N)
    vb_arr = np.full(N, np.nan)
    isc_arr = np.zeros(N)
    mh2_arr = np.zeros(N)
    vsc_arr = np.full(N, np.nan)

    t_sat_e = t_sat_a = t_rate_e = t_rate_a = t_rate_t = t_pwr = t_fc_max = 0.0
    t_cham_dau = None
    gioi_han_dau = "không chạm"
    n_solver_fail = 0
    solver_fail_consec = 0
    solver_failed_run = False
    t_mks = None
    k_last = 0
    fc_imax = float(uav.fc.i_max)

    for k in range(N):
        k_last = k
        t = k * dt
        dinfo = duong.cap_nhat(uav.x[0], uav.x[1])
        if duong.hoan_thanh and k > 50:
            break
        i_fc_req, p_b_cmd = ems.update(uav.p_load_now(), dt)
        u_cmd, extra = ap(uav.x, uav.aux, dinfo, duong, dt)
        if extra.get("solver_fail", False):
            n_solver_fail += 1
            solver_fail_consec += 1
            if solver_fail_consec >= 10:
                solver_failed_run = True
                break
        else:
            solver_fail_consec = 0

        w, g = gio(t) if gio is not None else (np.zeros(3), np.zeros(3))
        try:
            o = uav.step(u_cmd, i_fc_req, p_b_cmd, w, g)
        except RuntimeError:
            t_mks = t
            break

        x = o["x"]
        t_arr[k] = t
        pn_arr[k], pe_arr[k], h_arr[k] = x[0], x[1], -x[2]
        hc_arr[k] = dinfo["h"]
        va_arr[k] = o["Va"]
        alpha_arr[k] = o["alpha"]
        phi_arr[k] = x[6]
        de_arr[k], da_arr[k], dt_arr[k] = o["delta"][0], o["delta"][1], o["delta"][3]
        idx_arr[k] = dinfo["idx"]
        e_ngang_arr[k] = dinfo["dist"]

        short_arr[k] = o["short"]
        pwr_lim_arr[k] = float(o["power_limited"])
        soc_arr[k] = o["soc"]
        vsc_arr[k] = o["v_sc"]
        im_arr[k] = uav.aux["i_m"]
        pmot_arr[k] = o["P_motor"]
        om_arr[k] = uav.aux["Omega"]
        ifc_arr[k] = o["i_fc"]
        vfc_arr[k] = uav.fc.v_stack(uav.fc.i)
        ib_arr[k] = o["i_b"] / nb["n_p"]
        vb_arr[k] = uav.bat.voltage(o["i_b"]) / nb["n_s"]
        isc_arr[k] = o["i_sc"]
        mh2_arr[k] = o["m_h2"]
        vsc_arr[k] = o["v_sc"]

        se, sa = bool(o["sat_pos"][0]), bool(o["sat_pos"][1])
        re, ra = bool(o["sat_rate"][0]), bool(o["sat_rate"][1])
        rt, pl = bool(o["sat_rate_throttle"]), bool(o["power_limited"])
        fcm = bool(o["i_fc"] >= fc_imax - 0.1)
        t_sat_e += dt if se else 0.0
        t_sat_a += dt if sa else 0.0
        t_rate_e += dt if re else 0.0
        t_rate_a += dt if ra else 0.0
        t_rate_t += dt if rt else 0.0
        t_pwr += dt if pl else 0.0
        t_fc_max += dt if fcm else 0.0

        if t_cham_dau is None:
            for ten_gh, co in (
                ("góc cánh lái độ cao", se),
                ("góc cánh liệng", sa),
                ("tốc độ cánh lái độ cao", re),
                ("tốc độ cánh liệng", ra),
                ("cắt ga do nguồn", pl),
                ("tốc độ ga", rt),
                ("pin nhiên liệu tối đa", fcm),
            ):
                if co:
                    t_cham_dau = t
                    gioi_han_dau = ten_gh
                    break

        if -x[2] <= 0.0:
            t_mks = t
            k_last = k + 1
            break

    n = max(k_last if (t_mks is not None or duong.hoan_thanh or solver_failed_run) else N, 1)
    sl = slice(0, n)
    t_arr, pn_arr, pe_arr, h_arr, hc_arr = t_arr[sl], pn_arr[sl], pe_arr[sl], h_arr[sl], hc_arr[sl]
    va_arr, alpha_arr, phi_arr = va_arr[sl], alpha_arr[sl], phi_arr[sl]
    idx_arr, e_ngang_arr = idx_arr[sl], e_ngang_arr[sl]

    lech_m = duong.lech_duong_m(pn_arr, pe_arr, idx_arr=idx_arr)
    eh_arr = np.abs(h_arr - hc_arr)
    alpha_deg = np.degrees(alpha_arr)
    cl_max, _ = CL_CD(P, np.radians(P["alpha_max_deg"]))
    v_stall = float(np.sqrt(2.0 * P["mass"] * P["g"] / (P["rho"] * P["S"] * cl_max)))

    t_ngoai_alpha = float(np.sum((alpha_deg < P["alpha_min_deg"]) | (alpha_deg > P["alpha_max_deg"])) * dt)
    t_short = float(np.sum(short_arr[sl] > 1e-3) * dt)
    eh_max = float(np.nanmax(eh_arr))
    e_ngang_max = float(np.nanmax(lech_m))
    e_ngang_rms = float(np.sqrt(np.nanmean(lech_m ** 2)))
    va_min = float(np.nanmin(va_arr))
    phi_max = float(np.nanmax(np.abs(np.degrees(phi_arr))))
    soc_min = float(np.nanmin(soc_arr[sl]))

    L_ds = dict(t=t_arr, i_m=im_arr[sl], Omega=om_arr[sl], P_mot=pmot_arr[sl], i_fc=ifc_arr[sl],
                v_fc=vfc_arr[sl], i_b_cell=ib_arr[sl], v_b_cell=vb_arr[sl], i_sc=isc_arr[sl], v_sc=vsc_arr[sl], m_h2=mh2_arr[sl])
    vp = kiem(L_ds)
    n_ds_hong = len(vp.hong)
    ds_hong = tom_tat_hong(vp)

    ly_do = []
    if t_mks is not None or float(np.nanmin(h_arr)) <= 0.0 or phi_max > 75.0:
        ly_do.append("mat_kiem_soat")
    if solver_failed_run:
        ly_do.append("bo_giai_loi")
    if t_ngoai_alpha > nguong_t_alpha or float(np.nanmax(alpha_deg)) > 20.0 or va_min < v_stall:
        ly_do.append("ngoai_bao_bay")
    if eh_max > nguong_lech_h:
        ly_do.append("lech_do_cao")
    if e_ngang_max > nguong_lech_ngang:
        ly_do.append("lech_duong")
    if t_short > 0.05:
        ly_do.append("thieu_nguon")

    # Diễn biến sau thời điểm chạm giới hạn đầu tiên
    if t_cham_dau is not None:
        sau = t_arr >= t_cham_dau
        e_ngang_sau = float(np.nanmax(lech_m[sau])) if np.any(sau) else 0.0
        eh_sau = float(np.nanmax(eh_arr[sau])) if np.any(sau) else 0.0
    else:
        e_ngang_sau = eh_sau = 0.0

    # Phân loại 3 mức theo yêu cầu 22/12: bay ổn / bay kém / thất bại
    that_bai = bool(ly_do)
    if that_bai:
        xep_loai = "thất bại"
    elif e_ngang_max > 0.5 * nguong_lech_ngang or eh_max > 0.5 * nguong_lech_h or (t_sat_e + t_sat_a + t_pwr) > 2.0:
        xep_loai = "bay kém"
    else:
        xep_loai = "bay ổn"

    s_cuoi = float(duong.s_tich_luy[idx_arr[-1]]) if n > 0 else 0.0
    hoan_thanh_pct = 100.0 if duong.hoan_thanh else float(min(100.0 * s_cuoi / max(duong.L_tong, 1.0), 99.9))

    kq = dict(
        duong=duong.ma, that_bai=that_bai, xep_loai=xep_loai, ly_do=ly_do,
        t_mks=t_mks, hoan_thanh=duong.hoan_thanh, hoan_thanh_pct=hoan_thanh_pct,
        t_bay=float(t_arr[-1]) if n > 0 else 0.0,
        lech_duong_rms_m=e_ngang_rms, lech_duong_max_m=e_ngang_max,
        lech_h_rms_m=float(np.sqrt(np.nanmean(eh_arr ** 2))), lech_h_max_m=eh_max,
        va_min=va_min, v_stall=v_stall, alpha_max_deg=float(np.nanmax(alpha_deg)),
        t_ngoai_alpha=t_ngoai_alpha, phi_max_deg=phi_max,
        t_sat_e=t_sat_e, t_sat_a=t_sat_a, t_rate_e=t_rate_e, t_rate_a=t_rate_a,
        t_rate_t=t_rate_t, t_pwr_lim=t_pwr, t_fc_max=t_fc_max, t_short=t_short,
        soc_min=soc_min, h2_g=float(mh2_arr[n - 1] * 1e3),
        n_ds_hong=n_ds_hong, ds_hong=ds_hong, n_bo_giai_loi=n_solver_fail,
        gioi_han_cham_truoc=gioi_han_dau, t_cham_dau=t_cham_dau,
        e_ngang_sau_cham_m=e_ngang_sau, eh_sau_cham_m=eh_sau,
    )
    if giu_log:
        kq["log"] = dict(t=t_arr, pn=pn_arr, pe=pe_arr, h=h_arr, h_c=hc_arr, Va=va_arr,
                         alpha=alpha_arr, phi=phi_arr, de=de_arr[sl], da=da_arr[sl],
                         dt_app=dt_arr[sl], soc=soc_arr[sl], lech_m=lech_m)
    return kq
