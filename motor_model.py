"""
motor_model.py
==============
Steady-state equivalent circuit model of a 3-phase induction motor.
Computes torque, speed, current, and power factor across the full slip range.

Theory: Based on the IEEE per-phase equivalent circuit.
        Torque T = (3/ωs) * (|I2|² * R2/s)
"""

import numpy as np

class InductionMotor:
    def __init__(self, V_rated=400, poles=4, freq=50,
                 Rs=1.5, Rr=1.2, Xs=2.5, Xr=2.5, Xm=60, R_core=500):
        """
        Parameters
        ----------
        V_rated : float  - Line voltage (V)
        poles   : int    - Number of poles
        freq    : float  - Supply frequency (Hz)
        Rs      : float  - Stator resistance (Ω)
        Rr      : float  - Rotor resistance referred to stator (Ω)
        Xs      : float  - Stator leakage reactance (Ω)
        Xr      : float  - Rotor leakage reactance referred to stator (Ω)
        Xm      : float  - Magnetising reactance (Ω)
        R_core  : float  - Core loss resistance (Ω)
        """
        self.V_rated = V_rated
        self.poles   = poles
        self.freq    = freq
        self.Rs      = Rs
        self.Rr      = Rr
        self.Xs      = Xs
        self.Xr      = Xr
        self.Xm      = Xm
        self.R_core  = R_core

        self.V_phase  = V_rated / np.sqrt(3)          # Phase voltage
        self.omega_s  = 2 * np.pi * freq / (poles / 2) # Synchronous speed (rad/s)
        self.n_sync   = 120 * freq / poles              # Synchronous speed (RPM)

    def compute(self, slip_values, voltage_fraction=1.0):
        """
        Compute motor quantities for an array of slip values.

        Parameters
        ----------
        slip_values      : array  - Slip (0 to 1, where 0 = sync speed, 1 = stall)
        voltage_fraction : float  - Applied voltage as fraction of rated (for soft-start)

        Returns
        -------
        dict with arrays: torque, speed_rpm, current, power_factor, efficiency, input_power
        """
        V1 = self.V_phase * voltage_fraction
        s  = np.clip(slip_values, 1e-6, 1.0)   # Avoid division by zero at s=0

        # Per-phase equivalent circuit impedances
        Z_s    = complex(self.Rs, self.Xs)
        Z_m    = complex(self.R_core * self.Xm / np.sqrt(self.R_core**2 + self.Xm**2),
                         self.R_core**2 * self.Xm / (self.R_core**2 + self.Xm**2))

        torque      = np.zeros(len(s))
        speed_rpm   = np.zeros(len(s))
        current     = np.zeros(len(s))
        power_factor = np.zeros(len(s))
        efficiency  = np.zeros(len(s))
        input_power = np.zeros(len(s))

        for i, slip in enumerate(s):
            Z_r     = complex(self.Rr / slip, self.Xr)
            # Parallel combination of Zm and Zr
            Z_air   = (Z_m * Z_r) / (Z_m + Z_r)
            Z_total = Z_s + Z_air

            I1      = V1 / Z_total                   # Stator current (complex)
            I2      = I1 * Z_m / (Z_m + Z_r)         # Rotor current (complex)

            P_mech  = 3 * (abs(I2)**2) * self.Rr * (1 - slip) / slip
            P_air   = 3 * (abs(I2)**2) * self.Rr / slip   # Air-gap power

            T       = P_air / self.omega_s             # Electromagnetic torque

            P_in    = 3 * V1 * abs(I1) * np.cos(np.angle(I1))
            pf      = np.cos(np.angle(I1))
            eta     = P_mech / P_in if P_in > 0 else 0

            torque[i]       = T
            speed_rpm[i]    = self.n_sync * (1 - slip)
            current[i]      = abs(I1)
            power_factor[i] = pf
            efficiency[i]   = eta * 100
            input_power[i]  = P_in

        return {
            'torque':        torque,
            'speed_rpm':     speed_rpm,
            'current':       current,
            'power_factor':  power_factor,
            'efficiency':    efficiency,
            'input_power':   input_power,
            'slip':          s
        }

    def rated_operating_point(self):
        """Return quantities at rated slip (≈5%)."""
        return self.compute(np.array([0.05]))