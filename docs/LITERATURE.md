# Literature read for the model choice

Rule of this repository: a document is cited only after its full text was read, and only for what it actually contains.
Papers that turned out not to be relevant are listed here with the reason and are **not** cited elsewhere.

Numbers in the first column are the file numbers in the user's local folder (`bản gốc/<N>.pdf`). PDFs are not in this repository (copyright).
Read 2026-12-12 (all pages; equations checked against the page images).

## 1. Papers from the local folder

### Used

| # | Reference | Open access | What is used from it |
|---|---|---|---|
| 1 | A. Gong, J. L. Palmer, D. Verstraete, "Flight test of a fuel-cell/battery/supercapacitor triple hybrid UAV propulsion system", ICAS 2018 | free (icas.org) | Measured behaviour of a real FC/battery/SC fixed-wing UAV (6.5 kg Grob G109 model): passive bus; FC Spectronik FLY-150 (25 cells, 15–23 V, 150 W); SC Yunasko 7 F / 25 V (10 A continuous, 50 A burst); SC delivered up to 310 W and absorbed 100 W; FC current ramps slowly (≈1→10 A over ≈15–20 s, read off Fig. 12, not stated in the text). No equations. |
| 2 | D. Verstraete, J. R. Harvey, J. L. Palmer, "Hardware-in-the-loop simulation of fuel-cell-based hybrid-electrical UAV propulsion", ICAS 2012 | free (icas.org) | Measured FC transient behaviour (Aeropak 200 W, 35 cells, 32→21 V): FC lags power steps and the battery covers the difference; purge/short-circuit every 10 s; thermal/hydration settling 14–20 min; V–I hysteresis. |
| 11 | J. Mus et al., "A review of the impact of ambient conditions and degradation in hybrid fuel cell powered UAVs", J. Power Sources 624 (2024) 235571, doi:10.1016/j.jpowsour.2024.235571 | no | FC time constant ≈ 2 s in a direct hybrid (citing Nishizawa 2013); degradation grows with number and rate of load cycles, start–stop, very high/low power; passive / fully active / semi-active layouts; DC/DC failure is a main failure cause. |
| 12 | A. Gong, D. Verstraete, "Fuel cell propulsion in small fixed-wing UAVs: current status and research needs", Int. J. Hydrogen Energy 42 (2017) 21311–21333, doi:10.1016/j.ijhydene.2017.06.148 | no | PEMFC transient time scales: double layer µs–ms, gas transport 0.1–1 s, membrane hydration ≈10–25 s; "the dynamics of the load change have to be constrained or a fast-responding auxiliary power source can be added"; avoid cell voltage below ≈0.45 V; supercapacitors recommended for load levelling. |
| 13 | B. Lee, S. Kwon, P. Park, K. Kim, "Active power management system for an UAV powered by solar cells, a fuel cell, and batteries", IEEE TAES 50 (2014) 3167–3177, doi:10.1109/TAES.2014.130468 | no | Active bus (buck-boost converters > 95 %); FC power window 50–180 W; SOC window; FC model = polarization + double-layer RC (its Eq. 8 has a sign typo: must be dv_d/dt = I/C − v_d/τ); battery = Tremblay–Dessaint model (Table III). |
| 19 | W. Tian, L. Liu, X. Zhang, D. Yang, "Double-layer fuzzy adaptive NMPC coordinated control of energy management and trajectory tracking for hybrid electric fixed wing UAVs", Int. J. Hydrogen Energy 47 (2022) 39239–39254, doi:10.1016/j.ijhydene.2022.09.083 | no | Closest prior work to this study: NMPC with a Δu penalty coupling a point-mass fixed-wing model to a PV/FC/battery system; Aerosonde airframe; battery power limits from C-rates. No surface limits, no SC, no FC dynamics. |
| 21 | W. Tian, L. Liu, X. Zhang, J. Shao, "Flight trajectory and energy management coupled optimization for hybrid electric UAVs with adaptive SCP", Applied Energy 364 (2024) 123166, doi:10.1016/j.apenergy.2024.123166 | no | Prior work; numeric bounds (T 0–32 N, P_fc 0–600 W, P_b −500…1000 W, SOC 60–95 %). The authors state that FC response speed is ignored. Its SOC-derivative Eq. 12/14 is misprinted (the "U_oc −" term is missing). |
| 22 | W. Tian, L. Liu, X. Zhang, J. Shao, J. Ge, "Adaptive hierarchical energy management strategy for fuel cell/battery hybrid electric UAVs", Aerosp. Sci. Technol. 146 (2024) 108938, doi:10.1016/j.ast.2024.108938 | no | Prior work (point-mass model + Rint battery + constant-efficiency DC/DC, box bounds only). |
| 28 | E. Özbek et al., "Architecture design and performance analysis of a hybrid hydrogen fuel cell system for UAV", Int. J. Hydrogen Energy 46 (2021) 16453–16464, doi:10.1016/j.ijhydene.2020.12.216 | no | Measured evidence that power-source limits bind: a 250 W stack delivered only 160–170 W and its current saturated at 7.8 A; battery cut-off 3.4 V/cell. |
| 37 | Q. Gao, T. Lei, W. Yao, X. Zhang, X. Zhang, "A health-aware energy management strategy for fuel cell hybrid electric UAVs based on safe reinforcement learning", Energy 283 (2023) 129092, doi:10.1016/j.energy.2023.129092 | no | Only fixed-wing paper with a numeric FC current-rate limit (±40 A/s for an 8 kW, 0–200 A system) and flight-envelope limits (α −5…16°, bank ±45°, pitch ±20°); FC degradation-rate model (load change, start–stop, idling, high power; rates from Chen, Pei & Song 2015). |
| 38 | X. Guo et al., "Noise-adaptive multimode online energy management for PEMFC/battery hybrid UAVs", IEEE Trans. Transp. Electrif. 11 (2025) 2609–2618, doi:10.1109/TTE.2024.3422108 | no | Amphlett-type static polarization model written out in full (cites Amphlett et al. 1994); converter balance; ECMS with a ΔP_fc rate limit. Multirotor, so no flight model is taken from it. |

### Read, not used for the model

| # | Reference | Reason |
|---|---|---|
| 5 | Y. Achour et al., Aerospace Systems 8 (2025) 483–490, doi:10.1007/s42401-024-00285-2 | Static sizing only; unit errors (H2 mass factor, battery Ah). |
| 20 | W. Tian et al., Int. J. Hydrogen Energy 50 (2024) 1110–1121, doi:10.1016/j.ijhydene.2023.11.030 | Same model as 21/22 (one group); its V̇ drag term misses an m·g factor. Nothing new for the model. |
| 24 | M. Rostami, A. Farajollahi, P. Habibi, Sci. Rep. 16 (2026) 2534, doi:10.1038/s41598-025-32313-2 | Generic second-hand equations with many inconsistencies (units, H2 mass, optimiser name); no FC dynamics, no SC model. |
| 25 | M. Rostami, P. Habibi, A. Farajollahi, Sci. Rep. 16 (2026) 4196, doi:10.1038/s41598-025-34306-7 | Near copy of 24 plus a Lorenz "uncertainty" model with no physical basis. |
| 27 | B. G. Gang, S. Kwon, Int. J. Hydrogen Energy 43 (2018) 9787–9796 | Hardware paper, relay switching, no model. |
| 29 | Priyanshu et al., Int. J. Hydrogen Energy 240 (2026) 155341 | Static, segment-wise model with typos; ignores battery C-rate (take-off power infeasible). |
| 31 | E. Özbek et al., Energy 213 (2020) 118757 | Design experience, no model. |
| 32 | W. Tian et al., Energy 323 (2025) 135751 | Narrative review, no equations. |
| 34 | H. Liu et al., Int. J. Hydrogen Energy 47 (2022) 15236–15253 | Quadrotor. |
| 35 | Y. Yao et al., Energy 262 (2023) 125405 | Quadrotor. |
| 36 | H. Liu et al., Energy Sci. Eng. 10 (2022) 3987–4006 | Multirotor. |

### What none of the 22 papers provides

- a 6-DOF fixed-wing model with control-surface deflection and rate limits;
- a supercapacitor model;
- a primary (original) source for the FC or battery model — they cite each other or secondary works.

Hence the primary sources in section 2.

## 2. Primary sources

| Code | Reference | Open access | Status |
|---|---|---|---|
| BM | R. W. Beard, T. W. McLain, *Small Unmanned Aircraft: Theory and Practice*, Princeton University Press 2012; authors' updated draft `uavbook.pdf` (linked from github.com/byu-magicc/mavsim_public) | draft free from the authors | Chapters 1–6, 9, App. A, E, F, I read in full |
| TD | O. Tremblay, L.-A. Dessaint, "Experimental validation of a battery dynamic model for EV applications", World Electric Vehicle Journal 3 (2009) 289–298, doi:10.3390/wevj3020289 | yes (MDPI) | Read in full |
| Others | FC polarization, supercapacitor and converter originals | no | Requested from the user, see [refs/README.md](../refs/README.md) |
