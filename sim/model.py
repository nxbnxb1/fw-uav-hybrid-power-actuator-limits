"""Mô hình động học đầy đủ đã chốt (docs/LUA_CHON.md, bảng "Đã chốt"): một lớp HybridUAV gom

    máy bay 6 bậc tự do BM (Aerosonde, khối lượng gồm hệ nguồn: lựa chọn I2, góc Euler: H1)
  + servo cánh lái: giới hạn góc, trễ thuần, giới hạn tốc độ (B1)
  + ga: 0..1, giới hạn tốc độ thay đổi (C2), giới hạn theo công suất nguồn
  + hệ nguồn chủ động hoàn toàn (E1): pin nhiên liệu Horizon H-500, ắc quy Tremblay-Dessaint, siêu tụ
  + bao bay (F1): chỉ trả về để bộ điều khiển dùng làm ràng buộc; mô hình không tự chặn trạng thái.

Đầu vào mỗi bước (do bộ điều khiển đặt):
    u_cmd = (de, da, dr, dt) lệnh cánh lái [rad] và lệnh ga [-];
    i_fc_req = dòng pin nhiên liệu yêu cầu [A];  p_b_cmd = công suất ắc quy yêu cầu [W, > 0 là xả].
Siêu tham số được đặt qua `overrides`, ví dụ {"actuators.rate_max_deg_s": 75.0, "fuel_cell.didt_max": 7.0,
"mass.k_J": 1.0}; khóa là "<mục trong file config>.<tên>". Khoảng của từng siêu tham số: SIEU_THAM_SO bên dưới.

Ví dụ:
    m = HybridUAV()
    m.reset(Va=25.0)
    out = m.step(u_cmd, i_fc_req, p_b_cmd)
"""
import os
import numpy as np

from .mav import inertia_terms, with_mass, rk4, forces_moments
from .trim import trim
from .actuators import Surfaces, Throttle
from .battery import Battery, BatteryParams
from .fuel_cell import FuelCell, FuelCellParams
from .supercap import Supercap, SupercapParams
from .powertrain import Powertrain, PowertrainParams
from .nhiet import MoHinhNhiet, NhietParams

try:
    import tomllib
except ModuleNotFoundError:
    import tomli as tomllib

CONFIG_DIR = os.path.join(os.path.dirname(__file__), "..", "config")

# Siêu tham số (khóa override, khoảng, giá trị chạy thử). Lý do của từng đầu khoảng ghi trong config và docs/LUA_CHON.md.
SIEU_THAM_SO = {
    "actuators.delta_max_deg": (25.0, 30.0, 27.5),
    "actuators.rate_max_deg_s": (75.0, 235.0, 178.0),
    "actuators.delay_servo": (0.03, 0.07, 0.046),
    "fuel_cell.i_max_stack": (30.0, 42.0, 30.0),
    "fuel_cell.didt_max": (3.5, 7.0, 5.25),
    "fuel_cell.p_bop_frac": (0.02, 0.06, 0.04),
    "mass.m_fc_stack": (2.52, 3.37, 3.37),
    "mass.m_fc_ctrl": (0.40, 0.627, 0.627),
    "mass.k_J": (1.0, 1.98, 1.49),
}


def _load(name, overrides):
    with open(os.path.join(CONFIG_DIR, name), "rb") as f:
        d = tomllib.load(f)
    for key, val in overrides.items():
        sec, k = key.split(".", 1)
        if sec in d:
            if k not in d[sec]:
                raise KeyError(f"không có tham số {key} trong {name}")
            d[sec][k] = val
    return d


class HybridUAV:
    def __init__(self, dt=0.01, overrides=None, gioi_han_nguon=True, gioi_han_dong=None, i_m_max=None,
                 mo_hinh_nhiet=False, nhiet_params=None):
        """gioi_han_nguon=False chỉ dùng cho thí nghiệm đối chứng (T1): ga không bị cắt theo công suất nguồn
        (phần tải nguồn không cấp được vẫn được ghi ở khóa 'short' của kết quả step).
        gioi_han_dong: TÙY CHỌN cắt ga để dòng động cơ i_m <= i_m_max (AXI 5345/20 85 A/60 s, docs/GIOI_HAN.md 2.1).
        None = theo config/gioi_han.toml [mo_hinh] (mặc định tắt, kết quả cũ không đổi); i_m_max None = lấy từ file đó.
        mo_hinh_nhiet: TÙY CHỌN bật mô hình nhiệt bậc nhất (sim/nhiet.py) cho động cơ, ESC, stack FC và cell ắc quy
        (mặc định tắt để không đổi kết quả cũ; khi bật, step() trả thêm khóa T_mot, T_esc, T_fc, T_bat)."""
        overrides = dict(overrides or {})
        self.gioi_han_nguon = gioi_han_nguon
        known = {sec for f in ("aerosonde.toml", "hybrid.toml") for sec in _load(f, {})}
        for key in overrides:
            if key.split(".", 1)[0] not in known:
                raise KeyError(f"không có mục {key.split('.', 1)[0]} trong config")
        A = _load("aerosonde.toml", overrides)
        H = _load("hybrid.toml", overrides)
        P = {}
        for sec in A.values():
            P.update(sec)
        P["AR"] = P["b"] ** 2 / P["S"]
        P = inertia_terms(P)
        Mm, b, s = H["mass"], H["battery"], H["supercap"]
        self.m_add = (Mm["m_fc_stack"] + Mm["m_fc_ctrl"] + Mm["m_h2_tank"] + Mm["m_cell"] * b["n_s"] * b["n_p"]
                      + Mm["m_sc_module"] * s["n_s"] + Mm["m_dcdc"])
        self.P = with_mass(P, self.m_add, Mm["k_J"])                       # lựa chọn I2
        self.H, self.dt = H, dt
        self.bo = "goc"                            # tên bộ linh kiện, để kiem_gioi_han xét đúng datasheet; tao_uav đặt lại
        self.bus = H["bus"]
        mh = {}
        f_gh = os.path.join(CONFIG_DIR, "gioi_han.toml")
        if os.path.exists(f_gh):
            with open(f_gh, "rb") as f:
                mh = tomllib.load(f).get("mo_hinh", {})
        self.gioi_han_dong = bool(mh.get("gioi_han_dong_dong_co", False)) if gioi_han_dong is None else bool(gioi_han_dong)
        self.i_m_max = float(i_m_max if i_m_max is not None else mh.get("i_m_max", 85.0))
        self.mo_hinh_nhiet = bool(mo_hinh_nhiet)
        self._nhiet_params = nhiet_params
        self.nhiet = None

    # ---------------------------------------------------------------------------------------------
    def reset(self, Va=25.0, h=100.0, soc0=None, v_sc0=0.9):
        """Đặt máy bay ở trạng thái trim bay bằng; FC cấp công suất trim; trả về kết quả trim."""
        P, H, dt = self.P, self.H, self.dt
        b = H["battery"]
        self.bat = Battery(BatteryParams(b["E0"], b["R"], b["K"], b["A"], b["B"], b["Q"], b["n_s"], b["n_p"]),
                           soc0=b["soc0"] if soc0 is None else soc0)
        self.fc = FuelCell(FuelCellParams(**H["fuel_cell"]))
        self.sc = Supercap(SupercapParams(**H["supercap"]), v_sc0)
        self.pt = Powertrain(PowertrainParams(V_bus=self.bus["V_bus"], eta_conv=self.bus["eta_conv"],
                                              p_avionics=self.bus["p_avionics"], i_bat_dis_max_C=b["i_dis_max_C"],
                                              i_bat_chg_max_C=b["i_chg_max_C"], soc_min=b["soc_min"],
                                              soc_max=b["soc_max"], v_bat_chg_max=b["v_chg_max_cell"] * b["n_s"]),
                             self.fc, self.bat, self.sc)
        t0 = trim(P, Va)
        dmax = np.radians(P["delta_max_deg"])
        t0["within_limits"] = bool(np.all(np.abs(t0["u"][:3]) <= dmax) and P["throttle_min"] <= t0["u"][3] <= P["throttle_max"])
        if not t0["within_limits"]:
            import warnings
            warnings.warn(f"trim ở {Va} m/s cần cánh lái/ga vượt giới hạn (de = {np.degrees(t0['u'][0]):.1f} độ); "
                          "máy bay không giữ được bay bằng ở tốc độ này")
        self.trim = t0
        self.x = t0["x"].copy()
        self.x[2] = -h
        self.aux = t0["aux"]
        self.fc.i = self.fc.i_cmd = self.fc.current_for_power(self.p_load_now() / self.bus["eta_conv"])
        self.act = Surfaces(np.radians(P["delta_max_deg"]), np.radians(P["rate_max_deg_s"]), P["delay_servo"], dt,
                            t0["u"][:3])
        self.thr = Throttle(P["throttle_slew"], P["throttle_min"], P["throttle_max"], dt, t0["u"][3])
        self.nhiet = MoHinhNhiet(self._nhiet_params or NhietParams.tu_uav(self)) if self.mo_hinh_nhiet else None
        self.t = 0.0
        return t0

    def p_motor_now(self):
        """Công suất điện vào động cơ ở bước vừa rồi [W]."""
        return self.aux["V_in"] * max(self.aux["i_m"], 0.0)

    def p_load_now(self):
        """Tải trên bus ở bước vừa rồi [W] (động cơ + thiết bị điện tử)."""
        return self.p_motor_now() + self.bus["p_avionics"]

    # ---------------------------------------------------------------------------------------------
    def step(self, u_cmd, i_fc_req, p_b_cmd, wind_ned=np.zeros(3), gust_body=np.zeros(3)):
        P, bus, dt, pt = self.P, self.bus, self.dt, self.pt
        x = self.x
        d_surf = self.act.step(np.asarray(u_cmd[:3], dtype=float))
        dth_cmd = self.thr.step(u_cmd[3])
        dth = dth_cmd

        # Ga bị giới hạn công suất: mức ga lớn nhất mà động cơ + thiết bị điện tử vừa với khả năng cấp của nguồn.
        p_avail, _ = pt.bus_power_available(dt, p_b_cmd)
        e = bus["eta_conv"]
        p_avail = min(p_avail, sum(pt.bat_power_limits()[1:]) * e + e * self.fc.power() + e * self.sc.power_limits(dt)[1])

        def p_motor(d):
            _, a_ = forces_moments(P, x, (d_surf[0], d_surf[1], d_surf[2], d), bus["V_bus"], wind_ned, gust_body)
            return a_["V_in"] * max(a_["i_m"], 0.0)
        power_limited = self.gioi_han_nguon and p_motor(dth) + bus["p_avionics"] > p_avail
        if power_limited:
            lo, hi = 0.0, dth
            for _ in range(30):
                mid = 0.5 * (lo + hi)
                lo, hi = (mid, hi) if p_motor(mid) + bus["p_avionics"] <= p_avail else (lo, mid)
            dth = lo

        # TÙY CHỌN: ga bị giới hạn theo dòng động cơ (mặc định tắt).
        def i_motor(d):
            return forces_moments(P, x, (d_surf[0], d_surf[1], d_surf[2], d), bus["V_bus"], wind_ned, gust_body)[1]["i_m"]
        current_limited = self.gioi_han_dong and i_motor(dth) > self.i_m_max
        if current_limited:
            lo, hi = 0.0, dth
            for _ in range(30):
                mid = 0.5 * (lo + hi)
                lo, hi = (mid, hi) if i_motor(mid) <= self.i_m_max else (lo, mid)
            dth = lo
        self.thr.d = dth                                  # ga thực tế là trạng thái của khâu giới hạn tốc độ ga

        delta = (d_surf[0], d_surf[1], d_surf[2], dth)
        _, aux = forces_moments(P, x, delta, bus["V_bus"], wind_ned, gust_body)
        p_load = aux["V_in"] * aux["i_m"] + bus["p_avionics"]
        r = pt.step(p_load, i_fc_req, p_b_cmd, dt)
        self.x = rk4(P, x, delta, bus["V_bus"], dt, wind_ned, gust_body)
        if abs(self.x[7]) > np.radians(80):
            raise RuntimeError("|theta| > 80 độ: ra ngoài vùng dùng được của góc Euler (MODEL.md 2.2)")
        self.aux = aux
        self.t += dt
        ra = dict(t=self.t, x=self.x.copy(), delta=np.array(delta), dt_after_slew=dth_cmd,
                  power_limited=power_limited, current_limited=current_limited, sat_pos=self.act.sat_pos.copy(), sat_rate=self.act.sat_rate.copy(),
                  sat_rate_throttle=self.thr.sat_rate, Va=aux["Va"], alpha=aux["alpha"], P_motor=p_load - bus["p_avionics"],
                  **r)
        if self.nhiet is not None:
            nb = self.H["battery"]
            ra.update(self.nhiet.step(aux["i_m"], aux["V_in"], p_load - bus["p_avionics"],
                                      r["i_fc"], self.fc.v_stack(self.fc.i), r["i_b"] / nb["n_p"], dt))
        return ra

    # ---------------------------------------------------------------------------------------------
    def constraints(self):
        """Mọi giới hạn của mô hình, để bộ điều khiển dùng làm ràng buộc (đơn vị SI, góc rad)."""
        P, fc, sc, pt = self.P, self.fc, self.sc, self.pt
        dmax, rmax = np.radians(P["delta_max_deg"]), np.radians(P["rate_max_deg_s"])
        return {
            "delta_surface": (-dmax, dmax),                     # B1, cả ba cánh lái
            "delta_surface_rate": (-rmax, rmax),                # B1
            "servo_delay_s": P["delay_servo"],                  # B1
            "throttle": (P["throttle_min"], P["throttle_max"]),  # BM tr.55
            "throttle_rate": (-P["throttle_slew"], P["throttle_slew"]),  # C2
            "alpha": (np.radians(P["alpha_min_deg"]), np.radians(P["alpha_max_deg"])),  # F1
            "phi": (-np.radians(P["phi_max_deg"]), np.radians(P["phi_max_deg"])),       # F1
            "theta": (-np.radians(P["theta_max_deg"]), np.radians(P["theta_max_deg"])),  # F1
            "i_fc": (fc.i_min, fc.i_max),                       # sổ tay H-500
            "i_fc_rate": (-fc.prm.didt_max * fc.prm.n_par, fc.prm.didt_max * fc.prm.n_par),
            "soc": (pt.prm.soc_min, pt.prm.soc_max),
            "p_battery": pt.bat_power_limits(),                 # (sạc, xả) ở trạng thái hiện tại
            "v_sc": (sc.v_min, sc.v_max),
            "i_sc": (-sc.prm.I_burst, sc.prm.I_burst),
        }
