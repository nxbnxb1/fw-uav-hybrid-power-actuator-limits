"""PEM fuel-cell stack. PROVISIONAL until the original polarization model (Amphlett et al.) is read
(see refs/README.md and docs/MODEL.md section 3).

Static curve:  measured polarization points of a small UAV stack (Horizon Aeropak, 35 cells),
               linear interpolation; n_par identical stacks in parallel.
               Sources: paper 13 Fig. 10 (about 32.5 V at 0 A, 21.5 V at 10 A) and paper 2 Fig. 3
               (31-32 V near 0 A, about 21 V at 13-14 A).
Dynamics:      the stack current follows the EMS request through
                 (1) a bound I_min..I_max (I_min from the 50 W sustainment load of paper 13),
                 (2) a slope limit |dI/dt| <= didt_max   (current-rate limits: paper 37 Table 3, paper 12),
                 (3) a first-order lag tau             (about 2 s, paper 11 citing Nishizawa 2013).
               The double-layer RC of paper 13 (time constant ms) is far faster than the flight loop and is left out.
Hydrogen:      m_dot = N_cell * M_H2 * I / (2 F), I = total current of the n_par parallel stacks
               (Faraday; same form as papers 22 and 38).
"""
from dataclasses import dataclass, field
import numpy as np

F = 96485.0          # C/mol
M_H2 = 2.016e-3      # kg/mol


@dataclass
class FuelCellParams:
    i_pts: list = field(default_factory=lambda: [0.0, 10.0])      # A per stack
    v_pts: list = field(default_factory=lambda: [32.5, 21.5])     # V per stack
    n_cell: int = 35
    n_par: int = 1
    p_min_stack: float = 50.0     # W per stack, paper 13
    i_max_stack: float = 10.0     # A per stack, end of the measured curve
    didt_max: float = 0.5         # A/s per stack, DESIGN (see docs/MODEL.md 3.2)
    tau: float = 2.0              # s, paper 11


class FuelCell:
    def __init__(self, prm: FuelCellParams, i0: float = None):
        self.prm = prm
        self.i_cmd = 0.0                  # slope-limited command (total stack current)
        self.i = self.i_min if i0 is None else i0
        self.i_cmd = self.i
        self.m_h2 = 0.0

    def v_stack(self, i_total):
        p = self.prm
        return float(np.interp(i_total / p.n_par, p.i_pts, p.v_pts))

    def power(self, i_total=None):
        i = self.i if i_total is None else i_total
        return self.v_stack(i) * i

    @property
    def i_max(self):
        return self.prm.i_max_stack * self.prm.n_par

    @property
    def i_min(self):
        # smallest current with power >= p_min_stack per stack
        ii = np.linspace(0.0, self.prm.i_max_stack, 400)
        pp = np.interp(ii, self.prm.i_pts, self.prm.v_pts) * ii
        return float(ii[np.argmax(pp >= self.prm.p_min_stack)]) * self.prm.n_par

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
