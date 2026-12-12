"""Control-surface actuator: command -> deflection limit -> rate limit -> first-order servo lag.
BM has no actuator model (surfaces act instantly); limits and lag here are DESIGN values (config [actuators])."""
import numpy as np


class Surfaces:
    def __init__(self, delta_max, rate_max, tau, d0=np.zeros(3)):
        self.dmax, self.rmax, self.tau = delta_max, rate_max, tau
        self.d = np.array(d0, dtype=float)      # actual deflection (e, a, r)
        self.sat_pos = np.zeros(3, bool)
        self.sat_rate = np.zeros(3, bool)

    def step(self, cmd, dt):
        c = np.clip(cmd, -self.dmax, self.dmax)
        self.sat_pos = np.abs(cmd) > self.dmax
        rate = (c - self.d) / self.tau
        self.sat_rate = np.abs(rate) > self.rmax
        rate = np.clip(rate, -self.rmax, self.rmax)
        self.d = self.d + rate * dt
        return self.d.copy()
