"""Supercapacitor. PROVISIONAL: ideal capacitance C in series with a resistance R (the "immediate" branch
of the Zubieta-Bonert model, which is still to be read; see refs/README.md).

    dv/dt = -i / C            (i > 0 = discharge)
    v_term = v - R i

Limits (design, see docs/MODEL.md 3.4): v_min <= v <= v_max, |i| <= i_max.
Module values follow the supercapacitor flown on the triple-hybrid UAV of paper 1
(Yunasko 7 F / 25 V, 10 A continuous, 50 A burst); n_s modules in series.
"""
from dataclasses import dataclass
import numpy as np


@dataclass
class SupercapParams:
    C_mod: float = 7.0          # F per module, paper 1 Table 4
    V_mod: float = 25.0         # V per module, paper 1 Table 4
    R_mod: float = 0.02         # ohm per module, DESIGN (not given in paper 1)
    I_cont: float = 10.0        # A, paper 1 Table 4
    I_burst: float = 50.0       # A, paper 1 Table 4
    n_s: int = 2
    v_min_frac: float = 0.5     # DESIGN: v >= v_max/2 keeps 75 % of the energy usable


class Supercap:
    def __init__(self, prm: SupercapParams, soc_v0: float = 0.9):
        self.prm = prm
        self.C = prm.C_mod / prm.n_s
        self.R = prm.R_mod * prm.n_s
        self.v_max = prm.V_mod * prm.n_s
        self.v_min = prm.v_min_frac * self.v_max
        self.v = soc_v0 * self.v_max

    @property
    def energy_usable(self):
        return 0.5 * self.C * (self.v ** 2 - self.v_min ** 2)

    def current_for_power(self, p):
        disc = self.v ** 2 - 4.0 * self.R * p
        if disc < 0.0:
            return None
        return (self.v - np.sqrt(disc)) / (2.0 * self.R)

    def power_limits(self, dt, i_max=None):
        """Terminal power range [p_chg (<0), p_dis (>0)] allowed for the next step dt."""
        i_max = self.prm.I_burst if i_max is None else i_max
        i_dis = min(i_max, max(0.0, (self.v - self.v_min) * self.C / dt))
        i_chg = min(i_max, max(0.0, (self.v_max - self.v) * self.C / dt))
        p_dis = (self.v - self.R * i_dis) * i_dis
        p_chg = -(self.v + self.R * i_chg) * i_chg
        return p_chg, p_dis

    def step(self, i, dt):
        self.v = float(np.clip(self.v - i * dt / self.C, 0.0, self.v_max))
