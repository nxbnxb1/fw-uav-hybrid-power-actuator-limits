"""Tạo HybridUAV theo bộ linh kiện trong config/bo_linh_kien.toml (docs/KE_HOACH.md mục 1).

    from sim.bo_linh_kien import tao_uav
    m = tao_uav("A", khung=8.0)      # bộ A, khung 8 kg
    m = tao_uav("goc")               # bộ cũ của repo (H-500, 20,72 kg)
"""
import os

from .model import CONFIG_DIR, HybridUAV

try:
    import tomllib
except ModuleNotFoundError:
    import tomli as tomllib

M_BM = 11.0                                   # kg, BM Bảng E.1: mô men quán tính của BM ứng với khối lượng này


def ghi_de(bo, khung):
    """dict overrides của HybridUAV cho bộ `bo` với khối lượng khung [kg]."""
    with open(os.path.join(CONFIG_DIR, "bo_linh_kien.toml"), "rb") as f:
        d = tomllib.load(f)
    if bo not in d or bo == "chung":
        raise KeyError(f"không có bộ linh kiện {bo}")
    return {**d["chung"], **d[bo], "physical.mass": float(khung)}


def tao_uav(bo="A", khung=8.0, dt=0.01, them=None, **kw):
    """them: overrides thêm (siêu tham số), được ưu tiên hơn giá trị của bộ."""
    if bo == "goc":
        return HybridUAV(dt=dt, overrides=them, **kw)
    ov = ghi_de(bo, khung)
    m_tong = HybridUAV(dt=dt, overrides=ov).P["mass"]
    ov["mass.k_J"] = 0.5 * (1.0 + max(m_tong / M_BM, 1.0))      # giữa khoảng [1; m/11], quy tắc của hybrid.toml
    m = HybridUAV(dt=dt, overrides={**ov, **(them or {})}, **kw)
    m.bo = bo
    return m
