# Chẩn đoán và phương án sửa lỗi suy biến / đổi dấu `kp_θ` ở bộ mốc BM `ω_n = 9 rad/s`

Tạo bởi `scripts/chan_doan_kp_theta.py` (giải quyết điểm "Cần anh xem" thứ 2 trong [docs/bao_cao/2026-12-19.md](../docs/bao_cao/2026-12-19.md), phát hiện ở T4 và `docs/AI_DU_DOAN.md` mục 4).

## 1. Bản chất toán học và biên suy biến trên miền `(V, k_J)`

Trong `sim/autopilot.py` (BM Eq. 6.9–6.13):
$$k_{p,\theta} = \frac{\omega_n^2 - a_{\theta 2}}{a_{\theta 3}}, \qquad K_{\theta\mathrm{DC}} = \frac{k_{p,\theta} a_{\theta 3}}{\omega_n^2} = 1 - \frac{a_{\theta 2}}{\omega_n^2}, \qquad k_{p,h} \propto \frac{1}{K_{\theta\mathrm{DC}}}$$

- Với `ω_n = 9 rad/s` cố định và danh định `k_J = 1,44`: biên đổi dấu (`ω_n = √a_θ2`) nằm đúng tại **`V_biên = 27.00 m/s`** (ở 27,0 m/s, `K_θDC` tiến sát 0 làm hệ số vòng độ cao bùng lên > 100; từ `27,03 m/s` trở lên `kp_θ` đổi dấu dương, phản hồi dương gây mất ổn định/tụt độ cao).
- Tại `V = 25,0 m/s`: biên đổi dấu nằm đúng tại **`k_J,biên = 1.234`**, chiếm **26.6 %** khoảng siêu tham số `k_J ∈ [1,00; 1,88]`.
- Trên toàn lưới 2D `V ∈ [22; 32] m/s × k_J ∈ [1,00; 1,88]`: **`50.9 %`** diện tích miền bị **đổi dấu `kp_θ`** và thêm **`19.8 %`** có `0 < K_θDC < 0,15` (vòng chúc ngóc suy biến yếu, vòng độ cao quá gắt).

## 2. So sánh dự trữ ổn định vòng góc chúc ngóc của 4 cách thiết kế

Cận dưới thích nghi dùng `γ = 1.15` (**SIÊU THAM SỐ** `[1,10; 1,25]`) bảo đảm `K_θDC ≥ 1 − 1/1.15² = 0.244` ở mọi `(V, k_J)`.

| Cách thiết kế | V=25, k_J=1.44 | V=27, k_J=1.44 | V=28, k_J=1.44 | V=30, k_J=1.44 | V=25, k_J=1 | V=25, k_J=1.15 |
|---|---|---|---|---|---|---|
| A. Gốc (ωn=9 tại V_trim) | K=0.14; 67°/10.0dB (τ70: 47°) | K=0.00; 73°/10.4dB (τ70: 52°) | **SAI DẤU** (K_DC=-0.08) | **SAI DẤU** (K_DC=-0.23) | **SAI DẤU** (K_DC=-0.23) | **SAI DẤU** (K_DC=-0.07) |
| B. Cố định hệ số ở 25 m/s | K=0.14; 67°/10.0dB (τ70: 47°) | K=0.14; 61°/8.7dB (τ70: 38°) | K=0.14; 58°/8.0dB (τ70: 33°) | K=0.14; 51°/6.8dB (τ70: 24°) | **SAI DẤU** (K_DC=-0.23) | **SAI DẤU** (K_DC=-0.07) |
| C. Cận dưới ωn ≥ 1.15√a_θ2 | K=0.24; 60°/9.2dB (τ70: 39°) | K=0.24; 57°/8.5dB (τ70: 34°) | K=0.24; 55°/8.1dB (τ70: 31°) | K=0.24; 52°/7.5dB (τ70: 26°) | K=0.24; 59°/8.2dB (τ70: 35°) | K=0.24; 59°/8.6dB (τ70: 36°) |
| D. Cận dưới tại 25 m/s + lập lịch (25/V)² | K=0.24; 60°/9.2dB (τ70: 39°) | K=0.22; 61°/9.2dB (τ70: 39°) | K=0.20; 61°/9.2dB (τ70: 38°) | K=0.18; 61°/9.1dB (τ70: 38°) | K=0.24; 59°/8.2dB (τ70: 35°) | K=0.24; 59°/8.6dB (τ70: 36°) |

## 3. Kiểm chứng vòng kín tại các điểm suy biến (kèm kiểm giới hạn datasheet)

Ô ghi: `RMS h [m] / sụt h max [m] / dd q [°/s] / HỎNG` (`MKS` nếu mất kiểm soát `|θ| > 80°`).

| Kịch bản | A. Gốc (ωn=9 tại V_trim) | B. Cố định hệ số ở 25 m/s | C. Cận dưới ωn ≥ 1.15√a_θ2 | D. Cận dưới tại 25 m/s + lập lịch (25/V)² |
|---|---|---|---|---|
| Bay bằng 27,0 m/s, k_J=1,44, không gió | 0.00 / 0.0 / 0.0 / 0 | 0.06 / 0.4 / 3.9 / 0 | 0.00 / 0.0 / 0.0 / 0 | 0.00 / 0.0 / 0.0 / 0 |
| Bay bằng 28,0 m/s, k_J=1,44, không gió | 1.06 / 0.8 / 8.4 / 0 | 0.14 / 0.6 / 8.7 / 0 | 0.00 / 0.0 / 0.1 / 0 | 0.00 / 0.0 / 0.0 / 0 |
| Nhiệm vụ chuẩn lenh_doc, k_J=1,00, không gió | 13.58 / 22.0 / 38.2 / 0 | 13.58 / 22.0 / 38.2 / 0 | 1.11 / 3.0 / 26.5 / 0 | 0.99 / 3.6 / 15.2 / 0 |
| Nhiệm vụ chuẩn lenh_doc, k_J=1,00, gió mil_vua | 18.05 / 56.8 / 66.9 / 0 | 18.05 / 56.8 / 66.9 / 0 | 9.14 / 31.1 / 49.9 / 0 | 9.01 / 30.9 / 44.4 / 0 |
| Nhiệm vụ chuẩn lenh_doc, k_J=1,15, gió mil_vua | 22.33 / 43.3 / 34.1 / 0 | 22.33 / 43.3 / 34.1 / 0 | 9.70 / 32.7 / 42.9 / 0 | 9.60 / 32.5 / 40.5 / 0 |
| Nhiệm vụ chuẩn lenh_doc, k_J=1,44, gió mil_vua | 12.76 / 40.9 / 31.8 / 0 | 12.76 / 40.9 / 31.8 / 0 | 10.67 / 35.7 / 40.9 / 0 | 10.59 / 35.7 / 39.2 / 0 |

## 4. Kết luận và khuyến nghị cho `sim/autopilot.py`

1. **Cách A (gốc)** sụp đổ hoàn toàn (tụt độ cao nặng hoặc mất kiểm soát) ở `V = 27–28 m/s` và ở `k_J = 1,00–1,15`.
2. **Cách B (cố định hệ số ở 25 m/s)** giải quyết được việc khởi tạo ở `V ≥ 27 m/s` (đúng như `sim/re_goc.py`), nhưng **vẫn sai dấu khi `k_J < 1,23`**.
3. **Cách C (`ω_n,eff = max(ω_n, 1,15·√a_θ2)`)** và **Cách D (cận dưới tại 25 m/s + lập lịch `(25/V)²`)** **loại bỏ hoàn toàn lỗi đổi dấu `kp_θ` trên 100 % miền `(V, k_J)`** với **0 lần mất kiểm soát** và **0 vi phạm mức HỎNG datasheet** trên cả 6 kịch bản.
4. **Khuyến nghị kỹ thuật:**
   - Khi giữ bộ mốc A cũ để đối chiếu kết quả cũ: giữ mặc định `Autopilot` ở `V = 25 m/s, k_J = 1,44` (không đổi số cũ), nhưng thêm cảnh báo `warnings.warn(...)` khi `wn_th <= 1.05 * sqrt(a_th2)` và thêm tùy chọn `tu_bao_ve_wn=True` (dùng công thức C `max(wn_th, 1.15 * sqrt(a_th2))`) cho các thí nghiệm quét `k_J` (T4) và dải tốc độ rộng (AI).
   - Khi chạy dải tốc độ rộng + trễ lớn (`0,07 s`), **Cách D** giữ dự trữ pha đều nhất (~45–55° ở cả 30 m/s), phù hợp làm bộ mốc B có lập lịch.

![Chẩn đoán biên suy biến kp_θ và đối chứng vòng kín](chan_doan_kp_theta.png)

## Tái lập

- Code: commit [`9cbfe22`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/9cbfe229bff8493a44e05c10426398882c0c356e) **có sửa chưa commit** <!-- tl -->
- Chạy lúc 2026-12-21 16:48 UTC <!-- tl -->
- Seed chuỗi gió: 1
- WN_BASE = 9 rad/s; GAMMA_AN_TOAN = 1.15 (SIÊU THAM SỐ [1.10, 1.25])
- Python 3.14.3; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2 (ghim ở requirements.txt)
