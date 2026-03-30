"""
soft_start.py
=============
Implements V/f (Volts-per-Hertz) soft-start control for an induction motor.
Gradually ramps voltage and frequency to limit inrush current at startup.

Why V/f control?
    Keeping V/f constant maintains constant air-gap flux, preventing
    magnetic saturation and torque variations during startup.
"""

import numpy as np

class SoftStarter:
    def __init__(self, V_rated=400, f_rated=50,
                 ramp_time=5.0, V_boost=0.1, f_min=5.0):
        """
        Parameters
        ----------
        V_rated   : float - Rated line voltage (V)
        f_rated   : float - Rated frequency (Hz)
        ramp_time : float - Time to reach full voltage/freq (seconds)
        V_boost   : float - Initial voltage boost (fraction) to overcome Rs drop
        f_min     : float - Minimum starting frequency (Hz)
        """
        self.V_rated   = V_rated
        self.f_rated   = f_rated
        self.ramp_time = ramp_time
        self.V_boost   = V_boost
        self.f_min     = f_min

    def generate_profile(self, dt=0.01):
        """
        Generate time-series arrays for voltage and frequency during soft start.

        Returns
        -------
        dict with: time, voltage, frequency, vf_ratio, voltage_fraction
        """
        t = np.arange(0, self.ramp_time + dt, dt)

        # S-curve ramp (smoother than linear — less mechanical shock)
        # Uses a sigmoid-like function for smooth acceleration
        ramp = t / self.ramp_time
        s_curve = ramp**2 * (3 - 2 * ramp)   # Smooth step: 0 → 1

        # Frequency: ramps from f_min to f_rated
        frequency = self.f_min + (self.f_rated - self.f_min) * s_curve

        # Voltage: V/f constant + boost for stator resistance compensation
        vf_ratio   = self.V_rated / self.f_rated
        voltage    = vf_ratio * frequency + self.V_boost * self.V_rated
        voltage    = np.clip(voltage, 0, self.V_rated)

        return {
            'time':             t,
            'voltage':          voltage,
            'frequency':        frequency,
            'voltage_fraction': voltage / self.V_rated,
            'vf_ratio':         voltage / frequency
        }

    def compare_direct_start(self, motor, dt=0.01):
        """
        Compare soft-start vs direct-on-line (DOL) starting currents.
        Returns both profiles for plotting.
        """
        profile = self.generate_profile(dt)
        n_steps = len(profile['time'])

        # Soft-start: current at each time step using instantaneous V and f
        soft_current  = np.zeros(n_steps)
        soft_torque   = np.zeros(n_steps)

        # DOL: full voltage applied instantly, motor at standstill (slip=1)
        dol_result    = motor.compute(np.array([1.0]), voltage_fraction=1.0)
        dol_current   = np.full(n_steps, dol_result['current'][0])

        for i, (vf, freq) in enumerate(zip(profile['voltage_fraction'],
                                           profile['frequency'])):
            # At each step, motor is approximately at standstill (slip≈1)
            result          = motor.compute(np.array([0.95]), voltage_fraction=vf)
            soft_current[i] = result['current'][0]
            soft_torque[i]  = result['torque'][0]

        return {
            'time':         profile['time'],
            'soft_current': soft_current,
            'soft_torque':  soft_torque,
            'dol_current':  dol_current,
            'profile':      profile
        }