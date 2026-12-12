# Model of the fixed-wing UAV with fuel cell + battery + supercapacitor

Status labels: **standard** = taken from a primary source read in full; **provisional** = a working form until the primary source listed in [refs/README.md](../refs/README.md) is read; **design** = a choice of this study.

## 1. Why these models

The 22 papers in the local folder (verdicts: [LITERATURE.md](LITERATURE.md)) model the aircraft as a point mass (3-DOF) and the power sources with static or Rint models. A point-mass model has no control surfaces, so it cannot show surface deflection or rate saturation, which is the subject of this study. The aircraft model is therefore the 6-DOF model of Beard & McLain [BM], the standard textbook model for small fixed-wing UAVs, with its published Aerosonde parameter set and its electric motor + propeller model (the motor current links flight and power system).

| Block | Model | Status | Source |
|---|---|---|---|
| Rigid body, 12 states | Euler-angle 6-DOF, BM Eqs. 3.13–3.16 | standard | BM Ch. 3 |
| Aerodynamics | nonlinear C_L (sigmoid blend to flat plate), quadratic C_D, linear moments | standard | BM Eqs. 4.9–4.11, 4.24–4.26 |
| Airframe parameters | Aerosonde, BM Tables E.1, E.2 | standard | BM App. E |
| Propulsion | DC motor + propeller C_T(J), C_Q(J); V_in = V_bus·δ_t | standard | BM Eqs. 4.17–4.22 |
| Motor current | i_m = (V_in − K_V Ω)/R | derived from BM Eq. 4.19 | — |
| Wind | steady + Dryden gusts | standard (not yet switched on in the check) | BM Sec. 4.4 |
| Surface actuators | deflection limit, rate limit, first-order lag | **design** values | BM has no actuator model |
| Battery | Tremblay–Dessaint Li-ion | standard | [TD] |
| Fuel cell | measured polarization curve + current bound + slope limit + first-order lag | **provisional** | papers 2, 11, 12, 13, 37 |
| Supercapacitor | ideal C + series R, voltage window | **provisional** | paper 1 (module data) |
| Converters / bus | fully active, averaged, constant efficiency | design (form used in papers 13, 22, 38) | papers 11, 13 |

## 2. Aircraft

### 2.1 Equations
State x = (p_n, p_e, p_d, u, v, w, φ, θ, ψ, p, q, r), input (δ_e, δ_a, δ_r, δ_t). Code: [sim/mav.py](../sim/mav.py). Each line of code cites the BM equation it implements.

### 2.2 Choices made where the BM draft is ambiguous
- **Euler angles, not quaternions.** BM recommends quaternions for simulation. The missions here keep |θ| far below 90°; the code stops if |θ| > 80°.
- **Elevator drag term.** BM Eq. 4.7 writes C_Dδe·|δ_e|, while Eq. 4.25 and Eqs. 5.4–5.6 write C_Dδe·δ_e. Eq. 4.25 (the one used in the full model) is implemented.
- **Coefficients.** BM Table E.2 and the authors' code differ in C_Yβ (−0.83 / −0.98) and C_np (−0.069 / +0.069). The book values are used. Both sets give a stable short period and Dutch roll and a slightly unstable spiral at 25 m/s (checked by linearisation).
- **Errata in the draft** that matter for code (found when reading): Eq. 5.39 should have −Γ₄Q_p (as Eq. 5.12); BM App. F Python input order (δ_t, δ_e, δ_a, δ_r) differs from Eq. 5.18.

### 2.3 Propulsion and electrical load
BM Algorithm 1: V_in = V_bus δ_t → Ω_p from the torque balance (Eq. 4.21) → T_p, Q_p. The motor input power V_in·i_m is the load on the DC bus (ESC assumed lossless; design). BM uses V_max = 44.4 V (12 Li-ion cells); here the regulated bus is held at 44.4 V so that the published motor model and its trim are unchanged.

Trim (from `scripts/run_check.py`): at 25 m/s, δ_t = 0.774, motor power 382 W; at 30 m/s, δ_t = 0.925, 611 W; level flight at 35 m/s cannot be trimmed (δ_t would exceed 1).

### 2.4 Actuator limits (design)
BM gives no deflection limits, no rate limits and no servo dynamics; only 0 ≤ δ_t ≤ 1. Until a source is read, the study uses |δ| ≤ 25°, |δ̇| ≤ 60°/s, servo lag 0.05 s (config `[actuators]`). These are the quantities the study is about, so they will be varied, not fixed.

## 3. Power system

### 3.1 Topology (design)
Fully active: FC through a unidirectional DC/DC, battery and SC through bidirectional DC/DCs, regulated bus. Chosen because (paper 11) it decouples each source and lets the energy management set each power, and paper 13 shows it in flight. The SC converter holds the bus balance. Code: [sim/powertrain.py](../sim/powertrain.py).

### 3.2 Fuel cell (provisional)
Measured polarization curve of a 200 W UAV stack (papers 2, 13), three stacks in parallel. Dynamic limits: power window (paper 13), current slope limit (needed according to papers 12 and 37; value design), lag ≈ 2 s (paper 11). H₂ consumption by Faraday's law. To be replaced by the Amphlett-type model once the original is read.

### 3.3 Battery (standard)
Tremblay–Dessaint with the paper's Li-ion cell (Table 1), 13s2p. Valid for SOC 100–20 % (TD). Code: [sim/battery.py](../sim/battery.py).

### 3.4 Supercapacitor (provisional)
Ideal capacitor + series resistance; module data of the SC flown in paper 1. To be replaced by the Zubieta–Bonert model once read.

### 3.5 How power limits reach the flight controller
When the sources together cannot deliver the motor power, the applied throttle is reduced to the largest value that fits (power-limited throttle). A power-source limit thus becomes a thrust limit, next to the surface limits.

## 4. Check (`python scripts/run_check.py`)
Mission: 25 m/s at 100 m → climb to 200 m (t = 20 s) → 30 m/s (t = 100 s) → 90° turn (t = 140 s). Baseline: BM Ch. 6 loop closure with anti-windup (BM App. C) + yaw damper; frequency-split energy management (placeholder). Result in [results/check.txt](../results/check.txt) and [results/check.png](../results/check.png): all commands reached; the elevator and aileron touch their limits briefly at the climb and turn steps; the FC current is slope-limited and the battery and SC cover the transients.

## 5. Not yet done
- FC and SC models from their primary sources (refs/README.md).
- Dryden gusts in the mission; actuator limits from a source; FC degradation model.
- The study's own controller (the baseline above is only for comparison).
