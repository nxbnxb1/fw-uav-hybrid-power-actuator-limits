"""Supercapacitor module: immediate branch of the Zubieta & Bonert model [paper 42, Fig. 2] with the
module values measured on the Yunasko 7 F / 25 V module in paper 43.

    dv_c/dt = -i / C          (i > 0 = discharge)
    v_term  = v_c - R_i i

Why this form:
- Paper 42 shows the immediate branch (R_i, C_i0 + C_i1 v) dominates "in the time range of seconds";
  the delayed branch has tau ~ 80-100 s and the long-term branch ~ 18 min (Table I). The manoeuvre
  transients studied here are seconds long, so only the immediate branch is kept.
- Paper 43 (p.84) fitted a series R-C to discharge tests of exactly the module flown in papers 1 and 45:
  C = 8.71 F, R_i = 0.071 ohm, R^2 = 0.996. It found no need for a voltage-dependent C, so C_i1 = 0.
  Two modules: in series here (bus side of an active converter), C/2 and 2 R_i (DESIGN).
- Lower voltage limit v_max/2: paper 44 Eq. 4 ("traditionally" V_max/2) and the validity range of
  paper 42 (above 40-45 % of rated voltage).
- Current limits: paper 44 Eq. 4, linear derating within dv of the voltage limits; rating 50 A burst,
  10 A continuous (papers 1, 43, 45).
Not modelled: delayed/long-term branches and leakage (paper 42, > 1 min), temperature.
"""
from dataclasses import dataclass
import numpy as np


@dataclass
class SupercapParams:
    C_mod: float = 8.71         # F per module, paper 43 p.84 (fit; nominal 7 F)
    R_mod: float = 0.071        # ohm per module, paper 43 p.84
    V_mod: float = 25.0         # V per module, papers 1, 43, 45
    I_cont: float = 10.0        # A, papers 1, 43, 45
    I_burst: float = 50.0       # A, papers 1, 43, 45
    n_s: int = 2                # DESIGN
    v_min_frac: float = 0.5     # paper 44 Eq. 4
    dv_derate: float = 1.0      # V, DESIGN (paper 44 uses 0.5 V on a 30 V bank)


class Supercap:
    def __init__(self, prm: SupercapParams, soc_v0: float = 0.9):
        self.prm = prm
        self.C = prm.C_mod / prm.n_s
        self.R = prm.R_mod * prm.n_s
        self.v_max = prm.V_mod * prm.n_s
        self.v_min = prm.v_min_frac * self.v_max
        self.v = soc_v0 * self.v_max      # capacitor (open-circuit) voltage

    @property
    def energy_usable(self):
        return 0.5 * self.C * (self.v ** 2 - self.v_min ** 2)

    def current_for_power(self, p):
        disc = self.v ** 2 - 4.0 * self.R * p
        if disc < 0.0:
            return None
        return (self.v - np.sqrt(disc)) / (2.0 * self.R)

    def current_limits(self, i_max=None):
        """paper 44 Eq. 4: (i_chg <= 0, i_dis >= 0)."""
        i_max = self.prm.I_burst if i_max is None else i_max
        dv = self.prm.dv_derate
        i_dis = i_max * min(1.0, max(0.0, (self.v - self.v_min) / dv))
        i_chg = -i_max * min(1.0, max(0.0, (self.v_max - self.v) / dv))
        return i_chg, i_dis

    def power_limits(self, dt=None, i_max=None):
        """Terminal power range (p_chg <= 0, p_dis >= 0)."""
        i_chg, i_dis = self.current_limits(i_max)
        return (self.v - self.R * i_chg) * i_chg, (self.v - self.R * i_dis) * i_dis

    def step(self, i, dt):
        self.v = float(np.clip(self.v - i * dt / self.C, 0.0, self.v_max))
