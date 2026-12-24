"""Thử ba bộ lái thông thường khi từng điều kiện khó dần (6 trục), kèm đối chứng bỏ từng giới hạn linh kiện.

Ba bộ lái ở sim/bo_dieu_khien_chuan.py: BM, PX4 (cả hai dùng vòng dọc LQI của docs/GIU_DO_CAO.md) và một MPC tuyến tính không ràng buộc.
Máy bay: bộ A 16,65 kg; riêng trục nguồn dùng bộ B 16,67 kg. Mỗi mức 3 chuỗi gió. Thất bại chấm bằng sim/cham_that_bai.py.

Chuyến nào thất bại thì bay lại trên đúng chuỗi gió đó, mỗi lần bỏ một giới hạn (NGAN ở scripts/bang_chung_gioi_han.py); điều kiện đang thử (trễ
servo, ắc quy lúc đầu, khối lượng) giữ nguyên. Trục trễ servo có thêm một lần đặt trễ về mức danh định 0,046 s.

Ghi results/chung_minh_hong.md và .png. Chạy tự động trong scripts/ci.py.
"""
import os
import sys
import time
import warnings
from collections import Counter
from multiprocessing import Pool

import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)
from scripts import kieu_hinh                                                          # noqa: E402
from scripts.bang_chung_gioi_han import NGAN, can_bang_re                              # noqa: E402
from sim.bo_dieu_khien_chuan import BO_DIEU_KHIEN, TEN_BO_DIEU_KHIEN, DuongCungZ        # noqa: E402
from sim.bo_linh_kien import tao_uav                                                   # noqa: E402
from sim.cham_that_bai import E_H, E_NGANG, T_ALPHA, cham                              # noqa: E402
from sim.ems_moi import CascadeEMS                                                     # noqa: E402
from sim.gio import Gio                                                                # noqa: E402
from sim.kiem_gioi_han import gop_hong, kiem, tom_tat_hong                             # noqa: E402
from sim.tai_lap import dong_md                                                        # noqa: E402

SEEDS = [1, 2, 3]
DT, VA0, H0, TRE = 0.01, 25.0, 100.0, 0.046
BO_LIST = ["BM", "PX4", "MPC_khong_rb"]
TRE_VE = "trễ servo về 0,046 s"
BAN = {**NGAN, TRE_VE: ({"actuators.delay_servo": TRE}, False)}
# mã, tên, đơn vị, các mức, thời gian bay [s], mô tả
TRUC = [
    ("gio", "Gió mạnh và giật", "× mức MIL vừa", [0.0, 1.0, 2.0, 2.5, 3.0, 4.0], 50.0,
     "Bay bằng 25 m/s trong gió rối k × mức MIL vừa, cộng hai xung giật 1 − cos biên độ 2k m/s (một theo phương đứng, một theo phương dọc thân)."),
    ("re", "Rẽ gắt", "m", [200.0, 140.0, 100.0, 80.0, 65.0, 50.0], 55.0,
     "Hai cung 90° ngược chiều nối bằng đoạn thẳng 180 m, bán kính R nhỏ dần, gió mức MIL vừa, không có gió trung bình."),
    ("leo", "Leo gắt", "m/s", [1.5, 2.5, 3.0, 3.5, 4.0, 4.5, 5.0], 50.0,
     "Leo liên tục 40 s, gió mức MIL nhẹ. Bộ A leo ổn định được nhiều nhất 3,76 m/s ở 25 m/s (results/bang_chung/kha_nang.md)."),
    ("tre", "Trễ servo", "s", [TRE, 0.08, 0.12, 0.16, 0.22, 0.30, 0.40], 50.0,
     "Leo 30 m, tăng tốc 2 m/s rồi đổi hướng 45°, gió mức MIL nhẹ. Khoảng thật của trễ servo trong config là 0,03–0,07 s; các mức trên 0,07 s xấu hơn linh kiện thật."),
    ("nang", "Máy bay nặng hơn", "kg thêm", [0.0, 3.0, 6.0, 8.0, 10.0, 12.0], 50.0, "Cùng nhiệm vụ như trục trễ servo, thêm tải lên bộ A."),
    ("nguon", "Ắc quy vơi, nguồn yếu", "% ắc quy lúc đầu", [80.0, 50.0, 40.0, 35.0, 33.0, 31.0], 100.0,
     "Bộ B (500 W, dòng tối đa đúng brochure 17,86 A): leo 75 m với 1,5 m/s rồi tăng lên 28 m/s, gió mức MIL nhẹ. Ắc quy không được xả dưới 30 %."),
]


def _ngan_gon(t):
    return dict(h=H0 + min(max(t - 6.0, 0.0) * 1.5, 30.0), Va=VA0 + (2.0 if t >= 30.0 else 0.0), chi=np.radians(45.0) if t >= 36.0 else 0.0)


def bay(v):
    """Một chuyến: v = (bộ lái, trục, mức, seed, bản giới hạn)."""
    warnings.simplefilter("ignore")
    bo, truc, muc, seed, ban = v
    T = next(t[4] for t in TRUC if t[0] == truc)
    ov, bo_nguon = BAN[ban]
    ov, linh_kien, khung, soc, duong = dict(ov), "A", 11.0, None, None
    gio = lambda k, **kw: Gio(k, Tend=T + 1.0, dt=DT, seed=seed, V=VA0, h_ref=H0, **kw)
    lenh, g = _ngan_gon, None
    if truc == "gio":
        lenh = lambda t: dict(h=H0, Va=VA0, chi=0.0)
        g = gio("khong") if muc == 0 else gio("mil_vua", k_sigma=muc).xung_1_cos(14.0, 2.0 * muc, 40.0, truc=2).xung_1_cos(30.0, -2.0 * muc, 40.0, truc=0)
    elif truc == "re":
        lenh, duong, g = (lambda t: dict(h=H0, Va=VA0, chi=0.0)), DuongCungZ(dchi_deg=90.0, R=muc, L1=200.0, L_giua=180.0), gio("mil_vua")
    elif truc == "leo":
        lenh = lambda t: dict(h=H0 + min(max(t - 6.0, 0.0), 40.0) * muc, Va=VA0, chi=0.0)
    elif truc == "tre":
        ov.setdefault("actuators.delay_servo", muc)
    elif truc == "nang":
        khung += muc
    else:
        linh_kien, soc = "B", muc / 100.0
        lenh = lambda t: dict(h=H0 + min(max(t - 6.0, 0.0) * 1.5, 75.0), Va=VA0 + (3.0 if t >= 62.0 else 0.0), chi=0.0)
    g = g or gio("mil_nhe")

    m = tao_uav(linh_kien, khung, dt=DT, them=ov, gioi_han_nguon=not bo_nguon)
    t0, P, nb = m.reset(Va=VA0, h=H0, soc0=soc), m.P, m.H["battery"]
    lim = dict(phi_max=np.radians(P["phi_max_deg"]), theta_max=np.radians(P["theta_max_deg"]))
    ap = BO_DIEU_KHIEN[bo](P, t0, lim, duong=duong)
    ems, N, mat_ks, n = CascadeEMS(m.pt), int(round(T / DT)), False, 0
    khoa = ("pn", "pe", "h", "h_c", "chi", "alpha", "phi", "i_m", "P_mot", "Omega", "i_fc", "v_fc", "i_b_cell", "v_b_cell", "i_sc", "v_sc", "m_h2", "cat", "tran", "canh")
    L = {k: np.zeros(N) for k in khoa}
    for k in range(N):
        c = lenh(k * DT)
        i_fc, p_b = ems.update(m.p_load_now(), DT)
        u, _ = ap(m.x, m.aux, c, DT)
        try:
            o = m.step(u, i_fc, p_b, *g(k * DT))
        except RuntimeError:
            mat_ks = True
            break
        x = o["x"]
        for a, b in zip(khoa, (x[0], x[1], -x[2], c["h"], x[8], o["alpha"], x[6], m.aux["i_m"], o["P_motor"], m.aux["Omega"], o["i_fc"], m.fc.v_stack(m.fc.i),
                               o["i_b"] / nb["n_p"], m.bat.voltage(o["i_b"]) / nb["n_s"], o["i_sc"], o["v_sc"], o["m_h2"], o["power_limited"],
                               o["dt_after_slew"] >= P["throttle_max"] - 1e-6, abs(o["delta"][0]) >= np.radians(P["delta_max_deg"]) - 1e-6)):
            L[a][k] = b
        n = k + 1
        if -x[2] <= 0.0:
            mat_ks = True
            break
    L = {k: a[:n] for k, a in L.items()}
    L["t"] = np.arange(n) * DT
    cuoi = L["chi"][-500:] - lenh(T)["chi"]
    r = cham(L["t"], L["h"], L["h_c"], L["alpha"], (np.radians(P["alpha_min_deg"]), np.radians(P["alpha_max_deg"])), phi=L["phi"], mat_ks=mat_ks,
             lech_ngang=None if duong is None else duong.lech_duong(np.column_stack([L["pn"], L["pe"]])),
             sai_huong_cuoi=None if duong is not None else float(np.degrees(np.max(np.abs(np.arctan2(np.sin(cuoi), np.cos(cuoi)))))))
    return dict(bo=bo, truc=truc, muc=muc, seed=seed, ban=ban, that_bai=r["that_bai"], ly_do=r["ly_do"], eh=r["eh"], e_ngang=r["e_ngang"],
                t_canh=float(np.sum(L["canh"]) * DT), t_tran=float(np.sum(L["tran"]) * DT), t_cat=float(np.sum(L["cat"]) * DT), hong_datasheet=tom_tat_hong(kiem(L, bo=linh_kien)))


def so(x):
    return f"{x:g}".replace(".", ",")


def can(ma, muc):
    """(mô tả, có quá sức không): bay đều đúng lệnh ở 25 m/s, không gió, thì cần gì. Chỉ cho ba trục có lệnh hoặc tải quyết định điều này."""
    f = lambda x: f"{x:.1f}".replace(".", ",")
    P = tao_uav("A", 11.0 + (muc if ma == "nang" else 0.0)).P
    if ma == "re":
        phi = float(np.degrees(np.arctan(VA0 ** 2 / (P["g"] * muc))))
        de = can_bang_re(P, VA0, phi, 0.0)["de"]
        return f"nghiêng {f(phi)}°, cánh lái {f(de)}°", phi > P["phi_max_deg"] or abs(de) > P["delta_max_deg"]
    if ma == "leo":
        t = muc / can_bang_re(P, VA0, 0.0)["leo"]
        return f"{f(100 * t)} % tốc độ leo tối đa", t > 1.0
    de = can_bang_re(P, VA0, 0.0, 0.0)["de"]
    return f"cánh lái {f(de)}° khi bay bằng", abs(de) > P["delta_max_deg"]


NHAN_TRUC = {"gio": "Cường độ gió (× mức MIL vừa)", "re": "Bán kính cung (m)", "leo": "Tốc độ leo yêu cầu (m/s)", "tre": "Trễ servo (s)", "nang": "Tải thêm (kg)", "nguon": "Ắc quy lúc đầu (%)"}


def ve(R, path):
    """Tỉ lệ thất bại theo mức khó, mỗi trục một ô, khó dần từ trái sang phải."""
    plt = kieu_hinh.ap_dung()
    fig, axs = plt.subplots(2, 3, figsize=(kieu_hinh.COT2, 3.6), sharey=True)
    fig.subplots_adjust(wspace=0.07, hspace=0.62)
    for n, (ax, (ma, ten, _, mucs, _, _)) in enumerate(zip(axs.flat, TRUC)):
        x = np.arange(len(mucs))
        for i, (bo, v) in enumerate(zip(BO_LIST, (kieu_hinh.PHUONG_PHAP[p] for p in ("B1", "B3", "B2")))):
            q = [[r for r in R if (r["bo"], r["truc"], r["muc"], r["ban"]) == (bo, ma, m, "đủ giới hạn")] for m in mucs]
            ax.plot(x + 0.08 * (i - 1), [100.0 * np.mean([r["that_bai"] for r in p]) for p in q], color=v["color"], ls=v["ls"], marker=v["marker"], mfc="white", mew=0.8, clip_on=False, zorder=3 + i,
                    label=TEN_BO_DIEU_KHIEN[bo])
        kieu_hinh.nhan_tren(ax, f"({'abcdef'[n]}) {ten}")
        ax.set_xticks(x, [so(m) for m in mucs])
        ax.set_xlim(-0.35, len(mucs) - 0.65)
        ax.set_xlabel(NHAN_TRUC[ma])
        ax.set_ylim(-5, 105)
        ax.set_yticks(range(0, 101, 25))
    axs[0, 0].set_ylabel("Thất bại (%)")
    axs[1, 0].set_ylabel("Thất bại (%)")
    kieu_hinh.khung(fig.legend(*axs[0, 0].get_legend_handles_labels(), loc="lower center", ncol=3, bbox_to_anchor=(0.512, 0.94)))
    kieu_hinh.luu(fig, path)


def bao_cao(R):
    goc = [r for r in R if r["ban"] == "đủ giới hạn"]
    dc = {(r["bo"], r["truc"], r["muc"], r["seed"], r["ban"]): r for r in R}
    hong = [r for r in goc if r["that_bai"]]
    het = lambda q, b: sum(not dc[(r["bo"], r["truc"], r["muc"], r["seed"], b)]["that_bai"] for r in q)
    md = ["# Thử ba bộ lái thông thường khi từng điều kiện khó dần (tạo bởi scripts/chung_minh_hong.py)", "",
          "Bộ A 16,65 kg, 25 m/s; trục nguồn dùng bộ B 16,67 kg. Mỗi mức 3 chuỗi gió, ba bộ lái bay trên cùng chuỗi gió. "
          f"Thất bại: lệch độ cao quá {so(E_H)} m, lệch đường quá {so(E_NGANG)} m (trục rẽ), sai hướng quá 15° ở 5 s cuối (các trục khác), góc tấn ngoài bao bay quá "
          f"{so(T_ALPHA)} s trong 90 s, hoặc mất kiểm soát ([sim/cham_that_bai.py](../sim/cham_that_bai.py)). Đây là phép thử phụ; bằng chứng chính ở "
          "[docs/BANG_CHUNG.md](../docs/BANG_CHUNG.md) và [so_sanh_phuong_phap.md](so_sanh_phuong_phap.md).", "",
          "## 1. Bỏ giới hạn nào thì hết thất bại", "",
          "Mỗi chuyến thất bại được bay lại trên đúng chuỗi gió đó khi bỏ từng giới hạn; điều kiện đang thử giữ nguyên. Số trong bảng là số chuyến hết thất bại.", "",
          "| Trục | Thất bại / số chuyến | Bỏ nguồn | Bỏ trần ga | Bỏ cánh lái | Bỏ ga, tốc độ ga, nguồn | Bỏ tất cả | Trễ servo về 0,046 s |", "|---|---|---|---|---|---|---|---|"]
    ten_ban = list(NGAN)[1:]
    for ma, ten, *_ in TRUC:
        q = [r for r in hong if r["truc"] == ma]
        md.append(f"| {ten} | **{len(q)}/{sum(r['truc'] == ma for r in goc)}** | " + " | ".join(str(het(q, b)) if q else "—" for b in ten_ban)
                  + f" | {het(q, TRE_VE) if ma == 'tre' and q else '—'} |")
    con = [(r, dc[(r["bo"], r["truc"], r["muc"], r["seed"], "bỏ hết")]) for r in hong]
    con = [(a, b) for a, b in con if b["that_bai"]]
    cu = [(a, b) for a, b in con if set(a["ly_do"]) & set(b["ly_do"])]
    md += ["", f"Tổng: {len(hong)}/{len(goc)} chuyến thất bại; bỏ hết giới hạn thì {len(hong) - len(con)} chuyến hết thất bại, {len(cu)} chuyến vẫn thất bại vì lý do cũ, "
           f"{len(con) - len(cu)} chuyến thất bại vì lý do khác. Số tổng này phụ thuộc vào các mức do nhóm chọn, không phải xác suất thất bại.", ""]
    rieng = lambda a: all(dc[(a["bo"], a["truc"], a["muc"], a["seed"], b)]["that_bai"] for b in ten_ban)
    khac = [(a, b) for a, b in con if a["truc"] != "tre" and rieng(a)]
    if khac:
        theo = Counter((next(t[1] for t in TRUC if t[0] == a["truc"]), " + ".join(b["ly_do"])) for a, b in khac)
        md += ["Bỏ riêng từng giới hạn hay bỏ hết (góc và tốc độ cánh lái, ga, nguồn; trễ servo vẫn 0,046 s) đều vẫn thất bại: "
               + "; ".join(f"{t.lower()} {n} chuyến ({l})" for (t, l), n in theo.most_common()) + ".", ""]
    doi = sum(a["truc"] != "tre" and not rieng(a) for a, _ in con)
    if doi:
        md += [f"{doi} chuyến hết thất bại khi bỏ riêng một giới hạn nhưng bỏ hết thì lại thất bại.", ""]
    tre = sum(a["truc"] == "tre" for a, _ in con)
    if tre:
        md += [f"Ở trục trễ servo, trễ đang thử cũng là một giới hạn linh kiện mà cột “bỏ tất cả” không bỏ: {tre} chuyến ở đó vẫn thất bại; cột cuối cho biết kết quả khi đưa trễ về mức thật.", ""]
    md += ["![Tỉ lệ thất bại theo mức khó](chung_minh_hong.png)", "", "## 2. Chi tiết từng mức", ""]
    for ma, ten, dv, mucs, T, mo_ta in TRUC:
        co = ma in ("re", "leo", "nang")
        md += [f"### {ten}", "", mo_ta + f" Mỗi chuyến {so(T)} s.", "", f"| Mức ({dv}) | " + ("Bay đều cần gì | " if co else "") + " | ".join(TEN_BO_DIEU_KHIEN[b] for b in BO_LIST) + " |",
               "|---|---|---|---|" + "---|" * co]
        for m in mucs:
            o = []
            if co:
                mt, qua = can(ma, m)
                o.append(mt + (" (**quá sức**)" if qua else ""))
            for b in BO_LIST:
                q = [r for r in goc if (r["bo"], r["truc"], r["muc"]) == (b, ma, m)]
                ld = Counter(z for r in q for z in r["ly_do"])
                o.append(f"{sum(r['that_bai'] for r in q)}/{len(q)}" + (f" ({', '.join(f'{k} {n}' for k, n in ld.items())})" if ld else ""))
            md.append(f"| {so(m)} | " + " | ".join(o) + " |")
        md.append("")
    md += ["Vượt mức hỏng theo datasheet khi đủ giới hạn ([sim/kiem_gioi_han.py](../sim/kiem_gioi_han.py)): " + gop_hong([r["hong_datasheet"] for r in goc]) + "."]
    return md


def main():
    t = time.time()
    viec = [(b, ma, m, s, "đủ giới hạn") for ma, _, _, mucs, _, _ in TRUC for m in mucs for s in (SEEDS[:1] if ma == "gio" and m == 0 else SEEDS) for b in BO_LIST]
    with Pool(os.cpu_count()) as p:
        R = p.map(bay, viec, chunksize=1)
        R += p.map(bay, [(r["bo"], r["truc"], r["muc"], r["seed"], b) for r in R if r["that_bai"] for b in [*list(NGAN)[1:], *([TRE_VE] if r["truc"] == "tre" else [])]],
                   chunksize=1)
    ve(R, os.path.join(ROOT, "results", "chung_minh_hong.png"))
    md = bao_cao(R) + dong_md(SEEDS, ["EMS: CascadeEMS (bài 44) cho mọi chuyến"])
    with open(os.path.join(ROOT, "results", "chung_minh_hong.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(md) + "\n")
    print("\n".join(md))
    print(f"{len(R)} chuyến, {time.time() - t:.0f} s")


if __name__ == "__main__":
    main()
