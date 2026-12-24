"""Kiểm tra tự động cho sim/kiem_gioi_han.py (log giả có/không vượt) và giới hạn dòng động cơ tùy chọn của mô hình.
Chạy:  python tests/test_kiem_gioi_han.py   (hoặc  pytest tests/)"""
import os
import sys
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from sim.kiem_gioi_han import kiem, kiem_tra, doc_bang, HongGioiHan, bao_cao


def _log(n=1000, dt=0.01, **ghi_de):
    """Log giả hợp lệ (mọi đại lượng điện, cơ và nhiệt trong giới hạn), ghi đè từng khóa bằng mảng."""
    L = dict(t=np.arange(n) * dt, i_m=np.full(n, 20.0), P_mot=np.full(n, 600.0), Omega=np.full(n, 500.0),
             i_fc=np.full(n, 25.0), v_fc=np.full(n, 15.0), i_b_cell=np.full(n, 5.0), v_b_cell=np.full(n, 3.3),
             i_sc=np.full(n, 2.0), v_sc=np.full(n, 45.0), m_h2=np.linspace(0, 0.002, n),
             T_fc=np.full(n, 50.0), T_bat=np.full(n, 28.0), T_mot=np.full(n, 45.0), T_esc=np.full(n, 40.0))
    L.update(ghi_de)
    return L


def test_bang_doc_duoc_va_co_nguon():
    bang, d = doc_bang()
    assert len(bang) >= 15 and "mo_hinh" in d
    for g in bang:
        assert g["nguon"] and g["muc"] in ("hong", "canh_bao") and ("tren" in g or "duoi" in g)


def test_dung_bang_gioi_han_khong_tinh_la_vuot():
    """Dòng siêu tụ bị mô hình chặn đúng 50 A, lệch cỡ sai số làm tròn, không phải là vượt; lệch thật thì phải bắt."""
    assert not [v for v in kiem(_log(i_sc=np.full(1000, 50.0 * (1 + 3e-16)))) if v["khoa"] == "i_sc" and v["muc"] == "hong"]
    assert [v for v in kiem(_log(i_sc=np.full(1000, 50.1))) if v["khoa"] == "i_sc" and v["muc"] == "hong"]


def test_log_hop_le_khong_vi_pham():
    ok, vp = kiem_tra(_log())
    assert ok and len(vp) == 0 and not vp.bo_qua
    assert bao_cao(vp) == "không vượt giới hạn nào"


def test_nguong_theo_dung_bo_linh_kien():
    """Pin nhiên liệu của bộ nào thì so với datasheet của bộ đó: 25 A vượt ở bộ A và B nhưng không vượt ở H-500; dòng tối đa đúng của A, B không bị báo."""
    from sim.bo_linh_kien import tao_uav
    hong = lambda bo, i, v: {x["khoa"] for x in kiem(_log(i_fc=np.full(1000, i), v_fc=np.full(1000, v)), bo=bo).hong}
    assert "i_fc" in hong("A", 25.0, 44.4) and "i_fc" in hong("B", 25.0, 30.0) and not hong("goc", 25.0, 15.0)
    assert not hong("A", 18.018, 44.4) and not hong("B", 17.857, 28.0) and "v_fc" in hong("B", 10.0, 27.0)
    for bo in ("A", "B"):
        m = tao_uav(bo, 11.0)
        m.reset(Va=24.0)
        assert m.bo == bo and not hong(bo, m.fc.i_max, m.fc.v_stack(m.fc.i_max))


def test_vuot_vong_quay_la_hong():
    om = np.full(1000, 500.0)
    om[300:350] = 800.0                                  # > 785,4 rad/s trong 0,5 s
    try:
        kiem_tra(_log(Omega=om))
        assert False, "phải ném HongGioiHan"
    except HongGioiHan as e:
        v = [x for x in e.vi_pham if x["khoa"] == "Omega"][0]
        assert v["gia_tri_xau_nhat"] == 800.0 and abs(v["thoi_gian_vuot_s"] - 0.5) < 1e-9
        assert abs(v["t_dau"] - 3.0) < 1e-9 and "HỎNG" in str(e)


def test_cho_phep_thoi_gian_xung_ac_quy():
    """70 A liên tục, xung đến 120 A được 10 s (A123): 9 s ở 100 A đạt, 11 s thì hỏng."""
    n = 2000
    i = np.full(n, 5.0)
    i[100:1000] = 100.0                                  # 9 s
    ok, vp = kiem_tra(_log(n, i_b_cell=i), nem_loi=False)
    assert ok, bao_cao(vp)
    i[100:1200] = 100.0                                  # 11 s
    ok, vp = kiem_tra(_log(n, i_b_cell=i), nem_loi=False)
    assert not ok and any(v["khoa"] == "i_b_cell" and v["chuoi_dai_nhat_s"] > 10 for v in vp.hong)


def test_gioi_han_duoi_va_tri_tuyet_doi():
    v = np.full(1000, 15.0)
    v[10] = 11.0                                         # FC dưới 12 V
    isc = np.full(1000, 2.0)
    isc[20:30] = -60.0                                   # |i_sc| > 50 A khi sạc
    ok, vp = kiem_tra(_log(v_fc=v, i_sc=isc), nem_loi=False)
    k = {(x["khoa"], x["muc"]) for x in vp}
    assert not ok and ("v_fc", "hong") in k and ("i_sc", "hong") in k and ("i_sc", "canh_bao") in k


def test_canh_bao_khong_lam_hong():
    i = np.full(1000, 20.0)
    i[0:100] = 32.0                                      # > 30 A (ngưỡng mâu thuẫn trong sổ tay) nhưng < 35 A
    ok, vp = kiem_tra(_log(i_fc=i))
    assert ok and len(vp) == 1 and vp[0]["muc"] == "canh_bao"


def test_khoa_thieu_bi_bo_qua():
    L = _log()
    del L["m_h2"]
    ok, vp = kiem_tra(L)
    assert ok and "m_h2" in vp.bo_qua


def test_gioi_han_dong_mo_hinh_tuy_chon():
    """Mặc định tắt: kết quả giống hệt; bật với i_m_max thấp: dòng động cơ bị chặn."""
    from sim.model import HybridUAV
    out = {}
    for ten, kw in (("mac_dinh", {}), ("tat", dict(gioi_han_dong=False)), ("bat", dict(gioi_han_dong=True, i_m_max=10.0))):
        m = HybridUAV(**kw)
        t0 = m.reset(Va=23.0)
        u = np.array(t0["u"], dtype=float)
        u[3] = 1.0
        ims, lim = [], []
        for _ in range(300):
            o = m.step(u, m.fc.i, 0.0)
            ims.append(m.aux["i_m"])
            lim.append(o["current_limited"])
        out[ten] = (np.array(ims), np.array(lim), m.x.copy())
    assert not out["mac_dinh"][1].any() and np.array_equal(out["mac_dinh"][2], out["tat"][2])
    assert out["bat"][1].any() and out["bat"][0].max() <= 10.0 + 1e-3


def test_canh_bao_nhiet_do():
    """Các khóa nhiệt trong config/gioi_han.toml: vượt 65 °C ở H-500 gây cảnh báo, không làm hỏng."""
    tfc = np.full(1000, 50.0)
    tfc[500:] = 68.0
    ok, vp = kiem_tra(_log(T_fc=tfc))
    assert ok and any(v["khoa"] == "T_fc" and v["muc"] == "canh_bao" for v in vp)


if __name__ == "__main__":
    for ten, f in list(globals().items()):
        if ten.startswith("test_"):
            f()
            print(ten, "đạt")
