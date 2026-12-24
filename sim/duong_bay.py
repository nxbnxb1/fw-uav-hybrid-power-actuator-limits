"""Đường bay 3D có tọa độ P1–P5 và hàm bay một chuyến theo đường (docs/KE_HOACH.md mục 3, bước 2).

Năm đường bay (tính ở V_CHUAN = 24 m/s; đổi tốc độ V thì mọi bán kính nhân (V / 24)²):
  - P1 Khảo sát (≈ 46 km): 10 dải × 1,8 km, cách 80 m, thứ tự dải 1, 6, 2, 7, 3, 8, 4, 9, 5, 10 (R = 200 / 160 m), bay ở 150 m rồi 230 m.
  - P2 Dọc tuyến (≈ 40,5 km): 12 điểm bẻ góc 30–60°, cao 80–130 m, cung bo R = 200 m.
  - P3 Giao hàng khứ hồi (≈ 54 km): 120 → 300 → 120 → 80 m (chỉ leo, hạ trong 3 km sát đoạn 300 m), quay 180° R = 200 m rồi về.
  - P4 Bay vòng quan sát (≈ 71 km): một tâm (0, 0), R = 245 m (cao 120 m) → 325 m (150 m) → 165 m (120 m), mỗi bán kính 15 vòng,
    nối nhau bằng hai nửa vòng tròn tiếp xúc.
  - P5 Rẽ gắt (≈ 4,2 km): 6 góc 90° và 120° liên tiếp, vừa rẽ vừa leo hoặc hạ. Độ khó tăng theo gió và hai hệ số: k_R (mọi cung R = 140 m × k_R)
    và k_h (độ cao phải leo, hạ nhân k_h). goc_nghieng_can() và leo_can() cho góc nghiêng, tốc độ leo mà đường bay đòi hỏi trong gió đó.

Mọi đường là chuỗi trơn (liên tục cả vị trí lẫn hướng) gồm `DoanThang` và `CungTron`.
"""
from dataclasses import dataclass
import warnings

import numpy as np

from .cham_that_bai import cham
from .ems_moi import CascadeEMS
from .kiem_gioi_han import kiem, tom_tat_hong
from .mav import rot_v_to_b

V_CHUAN = 24.0
R_P5 = 140.0            # m, ở gió 10 m/s cần nghiêng 40° khi xuôi gió (docs/SOAT_PR23.md việc 1)
G = 9.81


def goc_nghieng_can(R, V=V_CHUAN, W=0.0):
    """Góc nghiêng [độ] để lượn đều bán kính R [m] lúc xuôi gió W [m/s], tốc độ không khí V: tanφ = (V + W)²/(gR)."""
    return float(np.degrees(np.arctan((V + W) ** 2 / (G * R))))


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
    GAN_NOI = 100.0         # m, đo lệch ngang: còn cách mối nối dưới mức này thì xét cả đoạn kề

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
        self._dung_bang()
        self.reset()

    def _dung_bang(self):
        """Bảng tham số các đoạn, để mau() tính nhiều điểm một lúc."""
        n = len(self.cac_doan)
        self._cung = np.array([d.loai == "cung" for d in self.cac_doan])
        self._goc, self._q = np.zeros((2, n)), np.zeros((2, n))
        self._k, self._ban_kinh, self._a0 = np.zeros(n), np.ones(n), np.zeros(n)
        for i, d in enumerate(self.cac_doan):
            if d.loai == "cung":
                self._goc[:, i], self._ban_kinh[i], self._a0[i], self._k[i] = d.tam, d.R, d.a_dau, d.lam / d.R
            else:
                self._goc[:, i], self._q[:, i] = d.a, d.q
        self._ha = np.array([d.h_a for d in self.cac_doan])
        self._hb = np.array([d.h_b for d in self.cac_doan])
        self._L = np.array([d.L for d in self.cac_doan])

    def mau(self, s):
        """Lấy mẫu đường tại mảng tọa độ cung s [m]: (xy (2, M), h (M,), t (2, M) tiếp tuyến ngang, dh_ds (M,), k (M,)).

        k là độ cong có dấu [1/m], dương khi rẽ phải. Ngoài [0, L_tong] thì kéo dài đoạn đầu, đoạn cuối, độ cao giữ nguyên."""
        s = np.atleast_1d(np.asarray(s, dtype=float))
        i = np.clip(np.searchsorted(self.s_tich_luy, s, side="right") - 1, 0, len(self.cac_doan) - 1)
        ds = s - self.s_tich_luy[i]
        cung, k = self._cung[i], self._k[i]
        goc = self._a0[i] + k * ds
        c, sn, lam = np.cos(goc), np.sin(goc), np.sign(k)
        xy = self._goc[:, i] + np.where(cung, self._ban_kinh[i] * np.array([c, sn]), ds * self._q[:, i])
        t = np.where(cung, lam * np.array([-sn, c]), self._q[:, i])
        frac = ds / self._L[i]
        doc = (self._hb[i] - self._ha[i]) / self._L[i]
        trong = (frac >= 0.0) & (frac <= 1.0)
        return xy, self._ha[i] + np.clip(frac, 0.0, 1.0) * (self._hb[i] - self._ha[i]), t, np.where(trong, doc, 0.0), k

    def tien_theo_gio(self, s0, t_luoi, Va, gio_ne=(0.0, 0.0), buoc=0.25):
        """Tọa độ cung tại các thời điểm t_luoi [s] khi bay đúng trên đường với tốc độ không khí Va trong gió đều gio_ne [m/s]:
        ds/dt = w_dọc + √(Va² − w_ngang²). Nhờ vậy điểm tham chiếu tiến theo tốc độ so với mặt đất, không phải theo 24 m/s."""
        t_luoi = np.asarray(t_luoi, dtype=float)
        n = max(int(np.ceil(t_luoi[-1] / buoc)), 1)
        h, s, S = t_luoi[-1] / n, float(s0), [float(s0)]
        wn, we = float(gio_ne[0]), float(gio_ne[1])
        for _ in range(n):
            t = self.mau(s)[2][:, 0]
            doc, ngang = t[0] * wn + t[1] * we, -t[1] * wn + t[0] * we
            s += h * max(doc + np.sqrt(max(Va * Va - ngang * ngang, 1.0)), 1.0)
            S.append(s)
        return np.interp(t_luoi, h * np.arange(n + 1), S)

    def chieu(self, p, s, lan=3):
        """Tọa độ cung của hình chiếu các điểm p (2, M) lên đường, tìm quanh giá trị đoán s (M,) bằng phép lặp Newton."""
        s = np.array(s, dtype=float)
        for _ in range(lan):
            xy, _, t, _, k = self.mau(s)
            r = p - xy
            e_n = -t[1] * r[0] + t[0] * r[1]
            s += np.clip((t[0] * r[0] + t[1] * r[1]) / np.maximum(1.0 - k * e_n, 0.3), -60.0, 60.0)
        return s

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
        """Lấy `(xy, h, t_vec, dh_ds, Va)` tại tọa độ cung toàn cục; ngoài [0, L_tong] thì kéo dài đoạn đầu, đoạn cuối."""
        xy, h, t, dh, _ = self.mau(s_toan_cuc)
        return xy[:, 0], float(h[0]), t[:, 0], float(dh[0]), self.Va

    def diem_cach(self, p, s, L1):
        """Điểm trên đường phía trước hình chiếu s và cách p đúng L1 [m]: đoạn L1 của bài [156]. Xa đường hơn L1 thì trả về hình chiếu."""
        p = np.asarray(p, dtype=float)
        xy = self.mau(s)[0][:, 0]
        d = float(np.hypot(*(xy - p)))
        if d >= L1:
            return xy
        lo, hi, z = float(s), float(s) + 2.0 * L1, float(s) + float(np.sqrt(L1 * L1 - d * d))
        for _ in range(8):
            xy, _, t, _, _ = self.mau(z)
            r = xy[:, 0] - p
            d = float(np.hypot(*r))
            if abs(d - L1) < 1e-3:
                break
            z = float(np.clip(z + (L1 - d) * d / max(float(t[:, 0] @ r), 0.2 * d), lo, hi))
        return xy[:, 0]

    def lech_duong_m(self, pn_arr, pe_arr, idx_arr=None, s_arr=None):
        """Đo sai lệch đường ngang [m] của quỹ đạo `(pn_arr, pe_arr)` so với đường bay.
        Nếu có `idx_arr` (chỉ số đoạn theo từng bước) thì đo tới đoạn đang bay và đoạn kề, để đúng cả trên đường tự cắt/nhiều vòng (P1, P3, P4); nếu có
        thêm `s_arr` (tọa độ cung theo từng bước) thì đoạn kề chỉ được xét khi còn cách mối nối dưới GAN_NOI. Thiếu điều kiện này thì ở P4 nửa vòng nối nằm
        giữa hai vòng làm lệch 45 m chỉ đo ra 8 m. Không có `idx_arr` thì lấy nhỏ nhất trên mọi đoạn."""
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
                if s_arr is not None:
                    s = np.asarray(s_arr, dtype=float)
                    mask &= (idx_arr == i_seg) | (s > self.s_tich_luy[i_seg] - self.GAN_NOI) & (s < self.s_tich_luy[i_seg + 1] + self.GAN_NOI)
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
        d_tan = R * np.tan(0.5 * dchi)
        con_lai = float(np.linalg.norm(pts[i][:2] - p_cur))      # phần cạnh vào chưa bị cung trước dùng
        if d_tan > min(con_lai, L_out) + 1e-9:
            raise ValueError(f"Góc thứ {i} ({np.degrees(dchi):.0f}°) không đủ chỗ cho cung R = {R:.0f} m: cần {d_tan:.0f} m mỗi phía, "
                             f"chỉ có {con_lai:.0f} m phía vào và {L_out:.0f} m phía ra")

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

    R = float(R_yeu_cau)
    if abs_dE < 2.0 * R:
        raise ValueError(f"Hai dải cách {abs_dE:.0f} m không đủ chỗ quay đầu với R = {R:.0f} m")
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
    """P4 Bay vòng quan sát (≈ 71 km): một tâm (0, 0), R = 245 (120 m) → 325 (150 m) → 165 m (120 m), mỗi bán kính so_vong vòng.

    Hai nửa vòng tròn R = 285 m (tâm lệch 40 m) và 245 m (tâm lệch 80 m) tiếp xúc với cả hai vòng kề, nên không gãy hướng;
    đổi độ cao trên hai nửa vòng này."""
    k_R = (float(Va) / V_CHUAN) ** 2
    R1, R2, R3 = 245.0 * k_R, 325.0 * k_R, 165.0 * k_R
    tam, vong, tay, dong = np.zeros(2), so_vong * 2.0 * np.pi, -0.5 * np.pi, 0.5 * np.pi
    doan = [
        CungTron(tam, R1, +1, tay, vong, 120.0, 120.0, Va),                                        # từ (0, −R1), bay về hướng Bắc
        CungTron(np.array([0.0, 0.5 * (R2 - R1)]), 0.5 * (R1 + R2), +1, tay, np.pi, 120.0, 150.0, Va),
        CungTron(tam, R2, +1, dong, vong, 150.0, 150.0, Va),                                       # từ (0, +R2), bay về hướng Nam
        CungTron(np.array([0.0, 0.5 * (R2 - R3)]), 0.5 * (R2 + R3), +1, dong, np.pi, 150.0, 120.0, Va),
        CungTron(tam, R3, +1, tay, vong, 120.0, 120.0, Va),
    ]
    return DuongBay("P4", "P4 Bay vòng quan sát (R 245/325/165 m)", doan, Va=Va,
                    mo_ta=f"một tâm, {so_vong} vòng ở mỗi bán kính 245 (120 m), 325 (150 m), 165 m (120 m).")


def _do_cao_deu(doan, h):
    """Đặt lại độ cao cho chuỗi đoạn của _noi_bo_cung: đổi đều theo quãng đường giữa các điểm h[0], h[1], ..., mốc ở giữa mỗi cung (cung tách đôi).
    Nội suy theo cạnh như _noi_bo_cung thì ở góc 120° độ dốc trên cung lớn gấp 1,66 lần trên đoạn thẳng, vì cung ngắn hơn hai cạnh nó thay."""
    ra = []
    for d in doan:
        if d.loai == "cung":
            n = 0.5 * d.goc_quay
            ra += [CungTron(d.tam, d.R, d.lam, d.a_dau, n, 0.0, 0.0, d.Va), CungTron(d.tam, d.R, d.lam, d.a_dau + d.lam * n, n, 0.0, 0.0, d.Va)]
        else:
            ra.append(d)
    s = np.concatenate([[0.0], np.cumsum([d.L for d in ra])])
    giua = [s[i + 1] for i, d in enumerate(ra[:-1]) if d.loai == "cung" and ra[i + 1].loai == "cung" and np.allclose(d.tam, ra[i + 1].tam)]
    for i, d in enumerate(ra):
        d.h_a, d.h_b = (float(np.interp(z, [0.0, *giua, s[-1]], h)) for z in (s[i], s[i + 1]))
    return ra


def tao_duong_P5(Va=V_CHUAN, k_R=1.0, k_h=1.0):
    """P5 Rẽ gắt (nhóm tự đặt): 6 góc 90° và 120° liên tiếp, vừa rẽ vừa leo hoặc hạ. Mọi cung cùng bán kính 140 m × k_R × (V/24)²;
    độ cao so với 120 m nhân k_h: khi không gió, k_h = 1 phải leo 1,6 m/s, k_h = 2 phải leo 3,2 m/s. Đoạn hạ không dốc hơn đoạn leo nên
    k_h chủ yếu thử khả năng leo: tới k_h = 2,5 máy bay hạ kịp ở mọi mức gió (ở 24 m/s hạ được nhiều nhất khoảng 5,1 m/s); ở k_h = 3 với gió từ 4 m/s, một cung
    hạ quá khả năng 4–19 % trong 2–3 s."""
    pts = [
        (0, 0, 0),
        (500, 0, 0),
        (500, 650, 35),         # rẽ phải 90°, vừa rẽ vừa leo
        (1150, 650, 70),        # rẽ trái 90°, leo tiếp
        (800, 1250, 90),        # rẽ phải 120°
        (1450, 1250, 55),       # rẽ trái 120°, hạ
        (1450, 400, 15),        # rẽ trái 90°
        (2300, 400, 0),         # rẽ phải 90° rồi bay thẳng
    ]
    doan = _noi_bo_cung(pts, R_P5 * float(k_R) * (float(Va) / V_CHUAN) ** 2, Va)
    return DuongBay("P5", f"P5 Rẽ gắt (k_R = {k_R:g}, k_h = {k_h:g})", _do_cao_deu(doan, [120.0 + float(k_h) * p[2] for p in pts]), Va=Va,
                    mo_ta="6 góc 90° và 120° liên tiếp, kết hợp leo và hạ.")


def leo_can(duong, gio_ne=(0.0, 0.0), buoc=5.0):
    """Tốc độ leo lớn nhất [m/s] mà đường bay đòi hỏi khi bay đúng trên đường với tốc độ không khí duong.Va trong gió đều gio_ne:
    độ dốc nhân tốc độ so với mặt đất."""
    _, _, t, dh, _ = duong.mau(np.arange(0.0, duong.L_tong, buoc))
    doc, ngang = t[0] * gio_ne[0] + t[1] * gio_ne[1], -t[1] * gio_ne[0] + t[0] * gio_ne[1]
    return float(np.max(dh * (doc + np.sqrt(duong.Va ** 2 - ngang ** 2))))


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
# Bay một chuyến theo đường
# ======================================================================================================================
GIOI_HAN = ("cánh lái độ cao", "cánh liệng", "cánh lái hướng", "tốc độ cánh lái độ cao", "tốc độ cánh liệng", "trần ga", "tốc độ ga",
            "nguồn cắt ga", "pin nhiên liệu tối đa", "ắc quy ở mức dự trữ")
V_THAP = 20.0           # m/s; dưới mức này bộ A 16,65 kg không giữ được bay bằng với cánh lái độ cao 27,5° (tính cân bằng). Chỉ ghi thời gian, không tính là thất bại
T_TRUOC = 30.0          # s, khoảng xét trước lúc hỏng khi ghi giới hạn nào đang bị chạm


def trang_thai_dau_co_gio(x_can_bang, Va, chi, gio_ned):
    """Trạng thái cân bằng bay bằng đặt vào gió đều: mũi chếch góc bù gió để vết bay trùng hướng chi, vận tốc so với mặt đất
    bằng vận tốc không khí cộng gió. Nhờ vậy gió không bật đột ngột lúc xuất phát."""
    x, w = np.array(x_can_bang, dtype=float), np.asarray(gio_ned, dtype=float)
    ngang = -np.sin(chi) * w[0] + np.cos(chi) * w[1]
    x[8] = chi - np.arcsin(np.clip(ngang / Va, -0.95, 0.95))
    x[3:6] = x[3:6] + rot_v_to_b(x[6], x[7], x[8]) @ w
    return x


def chay_duong_bay(uav, bo_dieu_khien, duong, gio=None, ems_cls=CascadeEMS, dt=0.01, t_max=None, soc0=None, giu_log=False):
    """Bay một chuyến theo `duong`. bo_dieu_khien: hàm tạo nhận (P, trạng thái cân bằng, giới hạn lệnh), trả về bộ điều khiển
    gọi được bằng (x, aux, dinfo, duong, dt) -> (u_cmd, extra); extra["dung"] = True khi bộ tối ưu tự dừng (B4b).

    Chấm bằng sim/cham_that_bai.py; chuyến hỏng vẫn được ghi đủ. Trả về dict số liệu; giu_log=True thì kèm "log"."""
    warnings.simplefilter("ignore")
    duong.reset()
    pn0, pe0, h0, chi0, va0 = duong.trang_thai_dau()
    t0 = uav.reset(Va=va0, h=h0, soc0=soc0)
    uav.x = trang_thai_dau_co_gio(t0["x"], va0, chi0, np.zeros(3) if gio is None else gio.wind_ned)
    uav.x[:3] = pn0, pe0, -h0

    P, nb = uav.P, uav.H["battery"]
    ap = bo_dieu_khien(P, t0, dict(phi_max=np.radians(P["phi_max_deg"]), theta_max=np.radians(P["theta_max_deg"])))
    ems = ems_cls(uav.pt)
    if t_max is None:
        t_max = 1.6 * duong.L_tong / va0 + 30.0
    N = int(round(t_max / dt))
    # Tính là chạm khi góc hoặc tốc độ THẬT tới sát giới hạn (0,1°; 98 % tốc độ; 0,002 ga), vì B4b tự giữ lệnh trong giới hạn nên cờ bão hòa của servo không bật
    dmax, ga_max, fc_max = np.radians(P["delta_max_deg"] - 0.1), float(P["throttle_max"]) - 0.002, float(uav.fc.i_max)
    r_canh, r_ga, d_cu = 0.98 * np.radians(P["rate_max_deg_s"]) * dt, 0.98 * P["throttle_slew"] * dt, np.array(t0["u"], dtype=float)
    soc_san = uav.pt.prm.soc_min + 1e-3
    khoa = ("pn", "pe", "h", "h_c", "Va", "alpha", "phi", "de", "da", "ga", "soc", "e_doan", "s", "short", "i_m", "P_mot", "Omega", "i_fc",
            "v_fc", "i_b_cell", "v_b_cell", "i_sc", "v_sc", "m_h2")
    L = {k: np.zeros(N) for k in khoa}
    idx = np.zeros(N, dtype=int)
    cham_gh = np.zeros((N, len(GIOI_HAN)), dtype=bool)
    n, mat_ks, bo_giai_dung = 0, False, False

    for k in range(N):
        dinfo = duong.cap_nhat(uav.x[0], uav.x[1])
        if duong.hoan_thanh or dinfo["dist"] > 1500.0:           # hết đường, hoặc đã lạc hẳn khỏi đường
            break
        i_fc_req, p_b_cmd = ems.update(uav.p_load_now(), dt)
        u_cmd, extra = ap(uav.x, uav.aux, dinfo, duong, dt)
        if extra.get("dung", False):
            bo_giai_dung = True
            break
        w, g = gio(k * dt) if gio is not None else (np.zeros(3), np.zeros(3))
        try:
            o = uav.step(u_cmd, i_fc_req, p_b_cmd, w, g)
        except RuntimeError:
            mat_ks = True
            break
        x, d = o["x"], o["delta"]
        for ten, v in zip(khoa, (x[0], x[1], -x[2], dinfo["h"], o["Va"], o["alpha"], x[6], d[0], d[1], d[3], o["soc"], dinfo["dist"],
                                 dinfo["s_toan_cuc"], o["short"], uav.aux["i_m"], o["P_motor"], uav.aux["Omega"], o["i_fc"],
                                 uav.fc.v_stack(uav.fc.i), o["i_b"] / nb["n_p"], uav.bat.voltage(o["i_b"]) / nb["n_s"], o["i_sc"],
                                 o["v_sc"], o["m_h2"])):
            L[ten][k] = v
        idx[k] = dinfo["idx"]
        ga = o["dt_after_slew"]                                     # ga trước khi nguồn cắt; khâu giới hạn tốc độ ga bắt đầu từ ga THẬT của bước trước
        nhanh, d_cu = np.abs(np.array([d[0], d[1], d[2], ga]) - d_cu), np.array(d, dtype=float)
        cham_gh[k] = (*(np.abs(d[:3]) >= dmax), nhanh[0] >= r_canh, nhanh[1] >= r_canh, ga >= ga_max, nhanh[3] >= r_ga, o["power_limited"],
                      o["i_fc"] >= fc_max - 1e-3, o["soc"] <= soc_san)
        n = k + 1
        if -x[2] <= 0.0 or abs(x[6]) > np.pi / 2:
            mat_ks = True
            break

    if n == 0:
        raise RuntimeError("chuyến bay dừng ngay ở bước đầu")
    L = {k: v[:n] for k, v in L.items()}
    L["t"] = np.arange(n) * dt
    cham_gh = cham_gh[:n]
    lech = duong.lech_duong_m(L["pn"], L["pe"], idx_arr=idx[:n], s_arr=L["s"])
    c = cham(L["t"], L["h"], L["h_c"], L["alpha"], (np.radians(P["alpha_min_deg"]), np.radians(P["alpha_max_deg"])), phi=L["phi"], mat_ks=mat_ks,
             lech_ngang=lech, bo_giai_dung=bo_giai_dung)
    vp = kiem({k: L[k] for k in ("t", "i_m", "Omega", "P_mot", "i_fc", "v_fc", "i_b_cell", "v_b_cell", "i_sc", "v_sc", "m_h2")}, bo=uav.bo)
    eh = np.abs(L["h"] - L["h_c"])
    truoc = np.zeros(len(GIOI_HAN)) if c["t_hong"] is None else np.sum(
        cham_gh[(L["t"] <= c["t_hong"]) & (L["t"] >= c["t_hong"] - T_TRUOC)], axis=0) * dt
    kq = dict(
        duong=duong.ma, that_bai=c["that_bai"], ly_do=c["ly_do"], t_hong=c["t_hong"],
        s_hong=None if c["t_hong"] is None else float(L["s"][min(int(round(c["t_hong"] / dt)), n - 1)]),
        hoan_thanh=bool(duong.hoan_thanh), hoan_thanh_pct=100.0 if duong.hoan_thanh else float(100.0 * L["s"][-1] / duong.L_tong), t_bay=float(L["t"][-1]),
        lech_rms=float(np.sqrt(np.mean(lech ** 2))), lech_p95=float(np.percentile(lech, 95)), lech_max=c["e_ngang"],
        eh_rms=float(np.sqrt(np.mean(eh ** 2))), eh_max=c["eh"], t_alpha=c["t_alpha"], alpha_max=float(np.degrees(np.max(L["alpha"]))),
        va_min=float(np.min(L["Va"])), va_max=float(np.max(L["Va"])), t_va_thap=float(np.sum(L["Va"] < V_THAP) * dt), phi_max=float(np.degrees(np.max(np.abs(L["phi"])))),
        t_cham={g: float(v) for g, v in zip(GIOI_HAN, np.sum(cham_gh, axis=0) * dt)}, t_cham_truoc_hong={g: float(v) for g, v in zip(GIOI_HAN, truoc)},
        t_thieu_nguon=float(np.sum(L["short"] > 1e-3) * dt), soc_min=float(np.min(L["soc"])), soc_cuoi=float(L["soc"][-1]), h2_g=float(L["m_h2"][-1] * 1e3),
        hong_datasheet=tom_tat_hong(vp), giai=dict(getattr(ap, "thong_ke", {})),
    )
    if giu_log:
        kq["log"] = dict(L, lech=lech, cham=cham_gh)
    return kq
