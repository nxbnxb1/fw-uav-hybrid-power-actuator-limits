"""Li-ion battery: Tremblay & Dessaint (2009) dynamic model [TD], Li-Ion case (Sec. 2.3.2).

    discharge (i* >= 0): V = E0 - R i - K Q/(Q - it) (it + i*) + A exp(-B it)
    charge    (i* <  0): V = E0 - R i - K Q/(it - 0.1 Q) i* - K Q/(Q - it) it + A exp(-B it)

it = integral of i dt [Ah] (extracted charge), i > 0 = discharge, i* = current through a first-order
filter (time constant about 30 s, TD Sec. 3). Model limits as stated in TD Sec. 2.3.5:
0 <= V <= 2 E0 and 0 <= it <= Q.

A pack of n_s cells in series and n_p strings in parallel is built from cell parameters
(E0, A scale with n_s; R, K with n_s/n_p; Q with n_p; B with 1/n_p). This scaling is a design step
of this study, not part of TD.
"""
from dataclasses import dataclass
import numpy as np


@dataclass
class BatteryParams:
    E0: float      # V, cell constant voltage
    R: float       # ohm, cell internal resistance
    K: float       # V/Ah (polarisation constant) = ohm (polarisation resistance)
    A: float       # V, exponential zone amplitude
    B: float       # 1/Ah, exponential zone time-constant inverse
    Q: float       # Ah, cell maximum capacity
    n_s: int = 1
    n_p: int = 1
    tau_filter: float = 30.0   # s, TD Sec. 3

    def pack(self):
        s, p = self.n_s, self.n_p
        return dict(E0=self.E0 * s, R=self.R * s / p, K=self.K * s / p, A=self.A * s,
                    B=self.B / p, Q=self.Q * p)


class Battery:
    """State x = [it (Ah), i_star (A)]."""

    def __init__(self, prm: BatteryParams, soc0: float = 0.9):
        self.prm = prm
        self.c = prm.pack()
        self.it = (1.0 - soc0) * self.c["Q"]
        self.i_star = 0.0

    @property
    def soc(self):
        return 1.0 - self.it / self.c["Q"]

    def voltage(self, i, it=None, i_star=None):
        c = self.c
        it = self.it if it is None else it
        i_star = self.i_star if i_star is None else i_star
        Q = c["Q"]
        it_c = min(max(it, 0.0), 0.999 * Q)       # keep Q/(Q - it) finite
        expz = c["A"] * np.exp(-c["B"] * it_c)
        if i_star >= 0.0:
            v = c["E0"] - c["R"] * i - c["K"] * Q / (Q - it_c) * (it_c + i_star) + expz
        else:
            den = max(it_c - 0.1 * Q, 1e-3 * Q)   # TD Eq. 4 shift; guarded near full charge
            v = c["E0"] - c["R"] * i - c["K"] * Q / den * i_star - c["K"] * Q / (Q - it_c) * it_c + expz
        return float(np.clip(v, 0.0, 2.0 * c["E0"]))

    def current_for_power(self, p_term):
        """Terminal current that gives terminal power p_term (W, > 0 discharge).
        V(i) is affine in i for fixed state: V = V0 - R i  ->  R i^2 - V0 i + p = 0."""
        R = self.c["R"]
        v0 = self.voltage(0.0)
        disc = v0 * v0 - 4.0 * R * p_term
        if disc < 0.0:
            return None                      # power not deliverable at this state
        return (v0 - np.sqrt(disc)) / (2.0 * R)

    def max_discharge_power(self):
        v0 = self.voltage(0.0)
        return v0 * v0 / (4.0 * self.c["R"])

    def step(self, i, dt):
        self.it += i * dt / 3600.0
        self.it = min(max(self.it, 0.0), self.c["Q"])
        a = dt / self.prm.tau_filter
        self.i_star += min(a, 1.0) * (i - self.i_star)
