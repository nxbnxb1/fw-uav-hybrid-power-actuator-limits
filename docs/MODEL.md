# Model of the fixed-wing UAV with fuel cell + battery + supercapacitor

Status labels: **standard** = taken from a primary source read in full; **design** = a choice of this study.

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
| Fuel cell | Spectronik FLY-150 measured polarization fit + current bound + slope limit + first-order lag | standard static curve; slope value scaled (design) | papers 43 (curve), 44 (slope), 12 (lag) |
| Supercapacitor | immediate branch of Zubieta–Bonert (series R–C), module values measured on the Yunasko 7 F module; current derating near voltage limits | standard | papers 42 (structure), 43 (values), 44 (limits) |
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

### 3.2 Fuel cell
Four Spectronik FLY-150 stacks (25 cells, 150 W rated at 10 A; the stack flown in papers 1, 43, 45), each on its own converter. Code: [sim/fuel_cell.py](../sim/fuel_cell.py).
- **Static curve:** V = V0 − B ln I − R I − m e^{nI}, fitted by paper 43 (Eq. 4.1, Table 4.2) to 1–15 A tests of this stack.
- **Why not the Amphlett model (papers 39–41):** its coefficients are fitted to pressurised Ballard stacks (3 atm; p_O2 0.6–3.1 atm). Air-breathing UAV stacks run near 1 atm, outside that range, and no Amphlett coefficients exist for them. Paper 41's only dynamic state is stack temperature (time constant tens of minutes): no electrochemical time constant, no ramp limit.
- **Current shaping:** bound 1–10 A per stack; slope limit 1 A/s per stack, i.e. 0.1 × rated current per second, scaled from the 4 A/s for a ~0.5 kW, 12.5 V stack cited in paper 44 (the scaling is a design step); lag 1 s, the gas-transport time scale of paper 12 (paper 43 measured < 0.2 s voltage response, so this is conservative). The slope limit protects against reactant starvation (papers 12, 44).
- **Degradation:** paper 46 rates (per cell: start–stop 13.79 µV/cycle, load change 0.4185 µV/cycle, idling 8.662 µV/h, high power 10.00 µV/h, k = 1.72) are in the config but not yet used: they come from a 10 kW bus stack, and the paper does not define a load-change cycle by amplitude or rate.

### 3.3 Battery (standard)
Tremblay–Dessaint with the paper's Li-ion cell (Table 1), 13s2p. Valid for SOC 100–20 % (TD). Code: [sim/battery.py](../sim/battery.py).

### 3.4 Supercapacitor
Two Yunasko 7 F / 25 V modules in series on a bidirectional converter. Code: [sim/supercap.py](../sim/supercap.py).
- **Structure:** paper 42 (Zubieta–Bonert) shows the immediate branch (R_i with C_i0 + C_i1 v) dominates over seconds; the delayed branch has τ ≈ 80–100 s and the long-term branch ≈ 18 min. Manoeuvre transients last seconds, so only the immediate branch is kept.
- **Values:** paper 43 fitted a series R–C to this exact module: C = 8.71 F, R_i = 0.071 Ω (R² = 0.996), no voltage dependence needed (C_i1 = 0). Paper 42's own Table I is for 2000-era 2.3 V cells and is not used.
- **Limits:** v ≥ v_max/2 (paper 44 Eq. 4; also the validity range of paper 42); current derated linearly near the voltage limits (paper 44 Eq. 4); 50 A burst.

### 3.5 How power limits reach the flight controller
When the sources together cannot deliver the motor power, the applied throttle is reduced to the largest value that fits (power-limited throttle). A power-source limit thus becomes a thrust limit, next to the surface limits.

## 4. Check (`python scripts/run_check.py`)
Mission: 25 m/s at 100 m → climb to 200 m (t = 20 s) → 30 m/s (t = 100 s) → 90° turn (t = 140 s). Baseline: BM Ch. 6 loop closure with anti-windup (BM App. C) + yaw damper; frequency-split energy management (placeholder). Result in [results/check.txt](../results/check.txt) and [results/check.png](../results/check.png): all commands reached; the elevator and aileron touch their limits briefly at the climb and turn steps; the FC current is slope-limited (1 A/s per stack) and the battery and SC cover the transients.

## 5. Not yet done
- FC degradation (paper 46) as a cost in the study's controller, with a defined load-change cycle.
- Dryden gusts in the mission; actuator limits from a source; FC degradation model.
- The study's own controller (the baseline above is only for comparison).
