"""PEM fuel-cell stacks: Spectronik FLY-150 (the stack flown in papers 1, 43, 45), n_par stacks, each on
its own unidirectional DC/DC converter.

Static polarization, paper 43 Eq. 4.1 and Table 4.2 (fit to 1-15 A constant-current steps, R^2 = 0.9942):
    V = V0 - B ln(I) - R I - m exp(n I),  V0 21.15 V, B 0.4704 V, R 0.3499 ohm, m -0.0475 V, n 0.0008469 1/A
    valid 1-15 A per stack (rated 150 W at 10 A / 15 V; about 220 W measured at 15 A).
Why not Amphlett et al. (papers 39-41)? Their fits are for pressurised Ballard stacks (3 atm, 35 psig,
p_O2 0.6-3.1 atm); the UAV stacks are air-breathing near 1 atm, outside the fitted range, and no Amphlett
coefficients exist for them. The measured FLY-150 curve is used instead (decision recorded in docs/MODEL.md).

Dynamics of the stack current (the EMS request is shaped by):
  (1) bound I_min..I_max per stack: I_min = 1 A (lower end of the fit, paper 43), I_max = 10 A rated (DESIGN:
      paper 43 shows up to 15 A is possible; rated current kept as the normal limit);
  (2) slope limit |dI/dt| <= didt_max per stack: needed to avoid reactant starvation (papers 12, 44);
      value scaled from 4 A/s for a 0.5 kW, 12.5 V (~40 A) PEMFC cited in paper 44, i.e. 0.1 x rated current
      per second -> 1 A/s for a 10 A stack (DESIGN scaling);
  (3) first-order lag tau = 1 s: gas-transport time scale 0.1-1 s (paper 12). Paper 43 measured FC/battery
      voltage response < 0.2 s, so this is conservative.
Not modelled: thermal transient (paper 41: lumped thermal ODE, time constant tens of minutes; it shifts the
curve slowly) and double-layer charging (ms).
Hydrogen: m_dot = N_cell M_H2 I_total / (2F) (Faraday).
"""
from dataclasses import dataclass
import numpy as np

F = 96485.0          # C/mol
M_H2 = 2.016e-3      # kg/mol


@dataclass
class FuelCellParams:
    V0: float = 21.15            # V, paper 43 Table 4.2
    B: float = 0.4704            # V, paper 43 Table 4.2
    R: float = 0.3499            # ohm, paper 43 Table 4.2
    m: float = -0.0475           # V, paper 43 Table 4.2
    n: float = 0.0008469         # 1/A, paper 43 Table 4.2
    n_cell: int = 25             # paper 43 p.74
    n_par: int = 4               # DESIGN
    i_min_stack: float = 1.0     # A, paper 43 fit range
    i_max_stack: float = 10.0    # A, rated (paper 43 Table 4.1)
    didt_max: float = 1.0        # A/s per stack, scaled from paper 44 (see above)
    tau: float = 1.0             # s, paper 12


class FuelCell:
    def __init__(self, prm: FuelCellParams, i0: float = None):
        self.prm = prm
        self.i = self.i_min if i0 is None else i0
        self.i_cmd = self.i
        self.m_h2 = 0.0

    def v_stack(self, i_total):
        p = self.prm
        I = max(i_total / p.n_par, 1e-3)
        return p.V0 - p.B * np.log(I) - p.R * I - p.m * np.exp(p.n * I)

    def power(self, i_total=None):
        i = self.i if i_total is None else i_total
        return self.v_stack(i) * i

    @property
    def i_max(self):
        return self.prm.i_max_stack * self.prm.n_par

    @property
    def i_min(self):
        return self.prm.i_min_stack * self.prm.n_par

    @property
    def p_max(self):
        return self.power(self.i_max)

    def current_for_power(self, p):
        ii = np.linspace(self.i_min, self.i_max, 600)
        pp = np.array([self.power(x) for x in ii])
        return float(np.interp(np.clip(p, pp[0], pp[-1]), pp, ii))

    def step(self, i_req, dt):
        p = self.prm
        i_req = float(np.clip(i_req, self.i_min, self.i_max))
        dmax = p.didt_max * p.n_par * dt
        self.i_cmd += float(np.clip(i_req - self.i_cmd, -dmax, dmax))
        self.i += (self.i_cmd - self.i) * min(dt / p.tau, 1.0)
        self.m_h2 += p.n_cell * M_H2 * self.i / (2.0 * F) * dt
