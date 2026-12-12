"""Hybrid power system: fuel cell + battery + supercapacitor on a regulated DC bus (fully active topology).

    FC   --unidirectional DC/DC--+
    Batt --bidirectional DC/DC---+--- DC bus (V_bus) --- ESC --- motor (BM propulsion model)
    SC   --bidirectional DC/DC---+                    +-- avionics

Bus balance (averaged converters, constant efficiency eta; same form as papers 13, 22, 38):
    eta P_fc + eta^{+-1} P_b + eta^{+-1} P_sc = P_load,   exponent +1 when the source discharges, -1 when it charges.
Fully active topology: papers 11 and 13 (DESIGN choice of this study, see docs/MODEL.md 3.1).

The SC converter holds the bus: the SC takes whatever the FC and battery do not supply, within its limits.
If the three sources together cannot supply the load, the motor gets less power: the throttle actually applied is
reduced until the load fits (power-limited throttle). This is how a power-source limit becomes a thrust limit.

The baseline energy management below (frequency split) is a placeholder for comparison only.
"""
from dataclasses import dataclass
import numpy as np
from .battery import Battery
from .fuel_cell import FuelCell
from .supercap import Supercap


@dataclass
class PowertrainParams:
    V_bus: float = 44.4          # V, regulated bus = BM V_max so that the BM motor model is unchanged
    eta_conv: float = 0.95       # DC/DC efficiency, papers 13 (> 95 %) and 38 (95.76 %)
    p_avionics: float = 20.0     # W, DESIGN
    i_bat_dis_max_C: float = 10.0   # C-rate, DESIGN
    i_bat_chg_max_C: float = 2.0    # C-rate, papers 19, 21, 22 (2C charge)
    soc_min: float = 0.3         # DESIGN (paper 13 keeps a 30 % reserve)
    soc_max: float = 0.9         # DESIGN (paper 37: 0.4-0.9)


class Powertrain:
    def __init__(self, prm: PowertrainParams, fc: FuelCell, bat: Battery, sc: Supercap):
        self.prm, self.fc, self.bat, self.sc = prm, fc, bat, sc

    def bat_power_limits(self):
        Q = self.bat.c["Q"]
        i_dis = self.prm.i_bat_dis_max_C * Q if self.bat.soc > self.prm.soc_min else 0.0
        i_chg = self.prm.i_bat_chg_max_C * Q if self.bat.soc < self.prm.soc_max else 0.0
        v0 = self.bat.voltage(0.0)
        R = self.bat.c["R"]
        return -(v0 + R * i_chg) * i_chg, (v0 - R * i_dis) * i_dis

    def bus_power_available(self, dt, p_bat_cmd):
        """Largest bus-side power the sources can deliver during the next step."""
        e = self.prm.eta_conv
        p_fc = self.fc.power()
        pb_lo, pb_hi = self.bat_power_limits()
        p_b = min(max(p_bat_cmd, pb_lo), pb_hi)
        _, p_sc_hi = self.sc.power_limits(dt)
        p_b_bus = e * p_b if p_b >= 0 else p_b / e
        return e * p_fc + p_b_bus + e * p_sc_hi, p_b

    def step(self, p_load, i_fc_req, p_bat_cmd, dt):
        """Advance one step. p_load = bus-side load (W). Returns dict of source powers and the SC shortfall
        (> 0 means the load could not be met; the caller must have limited the throttle beforehand)."""
        e = self.prm.eta_conv
        pb_lo, pb_hi = self.bat_power_limits()
        p_b = float(np.clip(p_bat_cmd, pb_lo, pb_hi))
        p_fc = self.fc.power()
        p_b_bus = e * p_b if p_b >= 0 else p_b / e
        p_sc_bus = p_load - e * p_fc - p_b_bus                    # SC holds the bus
        p_sc = p_sc_bus / e if p_sc_bus >= 0 else p_sc_bus * e    # terminal power of the SC
        p_chg, p_dis = self.sc.power_limits(dt)
        short = 0.0
        if p_sc > p_dis:
            short, p_sc = p_sc - p_dis, p_dis
        if p_sc < p_chg:                                         # SC full: dump surplus by reducing battery power
            p_b += (p_sc - p_chg) * (e if p_b >= 0 else 1 / e) / e
            p_b = max(p_b, pb_lo)
            p_sc = p_chg
        i_b = self.bat.current_for_power(p_b) or 0.0
        i_sc = self.sc.current_for_power(p_sc) or 0.0
        self.bat.step(i_b, dt)
        self.sc.step(i_sc, dt)
        self.fc.step(i_fc_req, dt)
        return dict(p_fc=p_fc, p_b=p_b, p_sc=p_sc, i_fc=self.fc.i, i_b=i_b, i_sc=i_sc, short=short,
                    soc=self.bat.soc, v_sc=self.sc.v, m_h2=self.fc.m_h2)


class FrequencySplitEMS:
    """Baseline EMS (placeholder): FC follows a slow low-pass of the load, battery a faster one, SC the rest.
    A SOC term and an SC-voltage term restore the storage levels. DESIGN, not taken from a read source."""

    def __init__(self, pt: Powertrain, tau_fc=20.0, tau_b=2.0, k_soc=400.0, soc_ref=0.6, k_vsc=20.0):
        self.pt, self.tau_fc, self.tau_b = pt, tau_fc, tau_b
        self.k_soc, self.soc_ref, self.k_vsc = k_soc, soc_ref, k_vsc
        self.lp_fc = None
        self.lp_b = None

    def update(self, p_load, dt):
        if self.lp_fc is None:
            self.lp_fc = self.lp_b = p_load
        self.lp_fc += dt / self.tau_fc * (p_load - self.lp_fc)
        self.lp_b += dt / self.tau_b * (p_load - self.lp_b)
        e = self.pt.prm.eta_conv
        p_fc_ref = self.lp_fc / e + self.k_soc * (self.soc_ref - self.pt.bat.soc)
        i_fc_req = self.pt.fc.current_for_power(p_fc_ref)
        v_ref = 0.9 * self.pt.sc.v_max
        p_b_cmd = (self.lp_b - self.lp_fc) / e + self.k_vsc * (v_ref - self.pt.sc.v)
        return i_fc_req, p_b_cmd
