"""
pwm_inverter.py
===============
Sinusoidal Pulse Width Modulation (SPWM) inverter simulation.
Generates 3-phase PWM switching waveforms and computes Total Harmonic Distortion (THD).
"""

import numpy as np

class SPWMInverter:
    def __init__(self, V_dc=600, carrier_freq=2000, modulation_index=0.9):
        """
        Parameters
        ----------
        V_dc             : float - DC bus voltage (V)
        carrier_freq     : float - Triangular carrier frequency (Hz)
        modulation_index : float - Ma = V_ref_peak / V_carrier_peak (0 to 1)
        """
        self.V_dc             = V_dc
        self.carrier_freq     = carrier_freq
        self.modulation_index = modulation_index

    def generate_waveforms(self, fundamental_freq=50, duration=0.1, samples_per_cycle=1000):
        """
        Generate SPWM output voltage waveforms for all 3 phases.

        Returns dict with time, phase voltages, line voltage, carrier, references
        """
        fs  = fundamental_freq * samples_per_cycle
        t   = np.linspace(0, duration, int(fs * duration))

        # Triangular carrier wave
        carrier = (2 / np.pi) * np.arcsin(
            np.sin(2 * np.pi * self.carrier_freq * t))

        # 3-phase sinusoidal reference signals (120° apart)
        ref_a = self.modulation_index * np.sin(2 * np.pi * fundamental_freq * t)
        ref_b = self.modulation_index * np.sin(2 * np.pi * fundamental_freq * t - 2*np.pi/3)
        ref_c = self.modulation_index * np.sin(2 * np.pi * fundamental_freq * t + 2*np.pi/3)

        # Switching logic: compare reference to carrier
        Va = np.where(ref_a > carrier,  self.V_dc/2, -self.V_dc/2)
        Vb = np.where(ref_b > carrier,  self.V_dc/2, -self.V_dc/2)
        Vc = np.where(ref_c > carrier,  self.V_dc/2, -self.V_dc/2)

        # Line-to-line voltage (what the motor sees)
        V_line = Va - Vb

        return {
            'time':    t,
            'Va':      Va, 'Vb': Vb, 'Vc': Vc,
            'V_line':  V_line,
            'carrier': carrier,
            'ref_a':   ref_a, 'ref_b': ref_b, 'ref_c': ref_c
        }

    def compute_thd(self, waveform, fundamental_freq=50, fs=50000, n_harmonics=20):
        """
        Compute Total Harmonic Distortion (THD) of a voltage waveform.
        THD = sqrt(sum of harmonic powers) / fundamental power × 100%
        """
        N  = len(waveform)
        fft_vals = np.abs(np.fft.rfft(waveform)) / N * 2
        freqs    = np.fft.rfftfreq(N, d=1/fs)

        # Find fundamental amplitude
        fund_idx = np.argmin(np.abs(freqs - fundamental_freq))
        V1       = fft_vals[fund_idx]

        # Sum harmonic amplitudes (2nd through nth)
        harmonic_power = 0
        for h in range(2, n_harmonics + 1):
            h_idx = np.argmin(np.abs(freqs - h * fundamental_freq))
            harmonic_power += fft_vals[h_idx]**2

        thd = np.sqrt(harmonic_power) / V1 * 100
        return thd, fft_vals, freqs