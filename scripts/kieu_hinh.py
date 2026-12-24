"""Kiểu vẽ hình chung của nhóm, theo quy ước chung của các bài tạp chí đã đọc (Hình 3, 4 của [98]; Hình 10 của [44]; Hình 6–11 của [67]; [91]; [155]; [160]):

- Khung kín bốn cạnh, vách chia quay vào trong ở cả bốn cạnh, lưới chấm mảnh.
- Chữ có chân, cỡ bằng chú thích hình (8 pt) khi in đúng bề rộng một cột 3,5 inch hoặc hai cột 7,16 inch của IEEE; luu() giữ đúng bề rộng đó.
- Các ô xếp chồng dùng chung trục thời gian; nhãn (a), (b) đặt ngay trên ô hoặc ở chỗ trống trong ô, không che đường vẽ; chú giải chung đặt trên cùng.
  Không có tiêu đề lớn, lời giải thích nằm ở chú thích dưới hình.
- Đường yêu cầu xám nét liền dày, giới hạn đỏ nét gạch, mỗi phương pháp một màu kèm một kiểu nét và một ký hiệu điểm để in đen trắng vẫn phân biệt được.
- Nhãn trục có đơn vị trong ngoặc; dấu thập phân là dấu phẩy.

Màu lấy từ bảng Okabe–Ito, dành cho người mù màu.
"""
COT1, COT2 = 3.5, 7.16                                          # inch: bề rộng một cột, hai cột
DEN, XAM, DO_GH, NEN_XAM = "#000000", "#6f6f6f", "#c00000", "#ececec"
TEN_NGAN = {"B1": "B1: dẫn đường L1", "B3": "B3: bão hòa lồng nhau", "B2": "B2: bám đường tối ưu", "B4a": "B4a: MPC mức lệnh", "B4b": "B4b: NMPC tới cánh lái"}
PHUONG_PHAP = {"B1": dict(color="#0072b2", ls="-", marker="o"), "B3": dict(color="#d55e00", ls=(0, (5, 1.6)), marker="s"), "B2": dict(color="#009e73", ls=(0, (5, 1.4, 1, 1.4)), marker="^"),
               "B4a": dict(color="#cc79a7", ls=(0, (2.2, 1.2)), marker="D"), "B4b": dict(color="#000000", ls=(0, (1, 1)), marker="v")}


# Cho hình không nói về năm phương pháp: đường thứ i lấy MAU[i], NET[i], KY_HIEU[i]
MAU = ["#0072b2", "#d55e00", "#009e73", "#cc79a7", "#000000", "#e69f00", "#56b4e9"]
NET = ["-", (0, (5, 1.6)), (0, (5, 1.4, 1, 1.4)), (0, (2.2, 1.2)), "-", (0, (1, 1)), (0, (8, 2))]
KY_HIEU = ["o", "s", "^", "D", "v", "P", "X"]


def ap_dung():
    """Đặt kiểu chung và trả về matplotlib.pyplot."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({
        "font.family": "serif", "font.serif": ["Liberation Serif", "Times New Roman", "Tinos", "DejaVu Serif"], "mathtext.fontset": "stix", "font.size": 8.0,
        "axes.labelsize": 8.0, "axes.titlesize": 8.0, "xtick.labelsize": 7.5, "ytick.labelsize": 7.5, "legend.fontsize": 7.5,
        "axes.linewidth": 0.6, "axes.edgecolor": DEN, "axes.axisbelow": True, "axes.labelpad": 2.5, "lines.linewidth": 1.0, "lines.markersize": 3.6,
        "axes.grid": True, "grid.color": "#b8b8b8", "grid.linewidth": 0.4, "grid.linestyle": ":",
        "xtick.direction": "in", "ytick.direction": "in", "xtick.top": True, "ytick.right": True, "xtick.major.size": 2.8, "ytick.major.size": 2.8,
        "xtick.major.width": 0.6, "ytick.major.width": 0.6, "xtick.major.pad": 2.5, "ytick.major.pad": 2.5,
        "legend.frameon": True, "legend.fancybox": False, "legend.edgecolor": DEN, "legend.framealpha": 1.0, "legend.borderpad": 0.35, "legend.handlelength": 2.4,
        "legend.labelspacing": 0.3, "legend.columnspacing": 1.2, "patch.linewidth": 0.5, "hatch.linewidth": 0.5, "figure.dpi": 300, "savefig.dpi": 300,
    })
    return plt


def dau_phay(*truc):
    """Dấu thập phân là dấu phẩy, dấu trừ dài."""
    from matplotlib.ticker import FuncFormatter
    for t in truc:
        t.set_major_formatter(FuncFormatter(lambda x, _: f"{x:g}".replace(".", ",").replace("-", "−")))


def nhan_tren(ax, chu):
    """Nhãn (a), (b)... kèm tên ô, ngay trên khung, sát lề trái."""
    ax.set_title(chu, loc="left", pad=3)


def nhan_trong(ax, chu, x=0.012, y=0.94, nen="white"):
    """Nhãn (a), (b)... trong khung, ở chỗ không có đường vẽ (người gọi tự chừa chỗ bằng giới hạn trục). Nền trắng che lưới; ô có tô nền thì đặt nen="none"."""
    ax.text(x, y, chu, transform=ax.transAxes, ha="left", va="top", zorder=5, bbox=dict(fc=nen, ec="none", pad=0.8))


def khung(leg):
    """Viền chú giải mảnh bằng viền trục."""
    leg.get_frame().set_linewidth(0.5)
    return leg


def luu(fig, path):
    """Cắt lề trắng nhưng giữ bề rộng file đúng bằng figsize đã đặt, để khi chèn vào bài thì cỡ chữ đúng 8 pt."""
    import matplotlib.pyplot as plt
    rong, le = fig.get_figwidth(), 0.03
    for _ in range(6):
        thieu = rong - 2 * le - fig.get_tightbbox(fig.canvas.get_renderer()).width
        if abs(thieu) < 0.01:
            break
        fig.set_figwidth(fig.get_figwidth() + thieu)
    fig.savefig(path, facecolor="white", bbox_inches="tight", pad_inches=le)
    plt.close(fig)
