"""Một cách chấm "thất bại" dùng chung cho mọi thí nghiệm bay (docs/SOAT_PR23.md việc 3).

Các ngưỡng đặt trước khi chạy thí nghiệm. Một chuyến bay THẤT BẠI khi có ít nhất một lý do:

    mất kiểm soát   mô phỏng phải dừng (góc chúc ngóc quá 80°), lật quá 90° hoặc chạm đất
    độ cao          lệch độ cao so với lệnh hoặc so với đường bay quá E_H
    góc tấn         góc tấn ngoài bao bay quá T_ALPHA trong một cửa sổ CUA_SO bất kì
    lệch ngang      lệch ngang so với đường bay quá E_NGANG (chỉ bài bay theo đường có tọa độ)
    hướng           sai hướng quá E_CHI trong 5 s cuối (chỉ bài bay theo lệnh hướng)
    bộ giải         bộ tối ưu của phương pháp tự dừng (chỉ B4b: 10 lần giải liên tiếp không ra nghiệm, như bài [98])

Góc tấn tính theo cửa sổ 90 s chứ không cộng cả chuyến, để chuyến 50 phút không bị chấm chặt hơn chuyến 90 s: 90 s là
thời gian một chuyến ngắn ở docs/BANG_CHUNG.md, nên chuyến ngắn được chấm y như trước.

Thiếu nguồn, ga bị cắt, chạm giới hạn cánh lái KHÔNG phải lý do thất bại: đó là nguyên nhân cần tìm, được ghi riêng. Vượt mức
hỏng theo datasheet (sim/kiem_gioi_han.py) cũng ghi riêng vì đó là lần mô phỏng không hợp lệ, không phải kết quả bay.
"""
import numpy as np

E_H = 20.0          # m, giả định của nhóm
E_NGANG = 40.0      # m, giả định của nhóm: nửa khoảng cách hai dải khảo sát của P1 (80 m)
E_CHI = 15.0        # độ, giả định của nhóm
T_ALPHA = 0.5       # s, giả định của nhóm
CUA_SO = 90.0       # s
PHI_LAT = 90.0      # độ

LY_DO = ("mất kiểm soát", "bộ giải", "độ cao", "lệch ngang", "góc tấn", "hướng")


def thoi_gian_trong_cua_so(mask, dt, cua_so=CUA_SO):
    """Mảng: tổng thời gian [s] mask đúng trong cua_so giây gần nhất, tính tới từng thời điểm."""
    c = np.concatenate([[0.0], np.cumsum(np.asarray(mask, dtype=float))])
    n = int(round(cua_so / dt))
    return (c[1:] - c[np.maximum(np.arange(1, len(c)) - n, 0)]) * dt


def cham(t, h, h_c, alpha, bao_alpha, phi=None, mat_ks=False, lech_ngang=None, sai_huong_cuoi=None, bo_giai_dung=False):
    """Chấm một chuyến bay. t [s] cách đều; h, h_c, lech_ngang [m]; alpha, bao_alpha, phi [rad]; sai_huong_cuoi [độ].

    Trả về dict: that_bai, ly_do (theo thứ tự LY_DO), t_hong (lúc lý do đầu tiên xảy ra, None nếu đạt), eh, e_ngang, t_alpha."""
    t = np.asarray(t, dtype=float)
    dt = float(t[1] - t[0]) if len(t) > 1 else 0.01
    eh = np.abs(np.asarray(h, dtype=float) - np.asarray(h_c, dtype=float))
    a = np.asarray(alpha, dtype=float)
    ta = thoi_gian_trong_cua_so((a > bao_alpha[1]) | (a < bao_alpha[0]), dt)
    xay_ra = {}

    def them(ten, mask):
        if np.any(mask):
            xay_ra[ten] = float(t[int(np.argmax(mask))])
    if mat_ks:
        xay_ra["mất kiểm soát"] = float(t[-1])
    them("mất kiểm soát", np.asarray(h) <= 0.0)
    if phi is not None:
        them("mất kiểm soát", np.abs(np.asarray(phi)) > np.radians(PHI_LAT))
    if bo_giai_dung:
        xay_ra["bộ giải"] = float(t[-1])
    them("độ cao", eh > E_H)
    if lech_ngang is not None:
        them("lệch ngang", np.asarray(lech_ngang) > E_NGANG)
    them("góc tấn", ta > T_ALPHA)
    if sai_huong_cuoi is not None and sai_huong_cuoi > E_CHI:
        xay_ra["hướng"] = float(t[-1])
    return dict(that_bai=bool(xay_ra), ly_do=[k for k in LY_DO if k in xay_ra], t_hong=min(xay_ra.values()) if xay_ra else None,
                eh=float(np.max(eh)), e_ngang=None if lech_ngang is None else float(np.max(lech_ngang)), t_alpha=float(np.max(ta)))
