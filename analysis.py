"""
analysis.py
===========
High-level analysis functions that combine motor model + soft-start results.
Generates summary metrics suitable for a report or presentation.
"""

import numpy as np
import pandas as pd

def torque_speed_analysis(motor, n_points=200):
    """Full torque-speed curve from stall to near-synchronous speed."""
    slip = np.linspace(0.01, 0.99, n_points)
    return motor.compute(slip)

def starting_current_reduction(motor, soft_starter):
    """Quantify how much soft-start reduces peak inrush current."""
    comparison  = soft_starter.compare_direct_start(motor)
    dol_peak    = comparison['dol_current'].max()
    soft_peak   = comparison['soft_current'].max()
    reduction   = (dol_peak - soft_peak) / dol_peak * 100
    return {
        'dol_peak_current_A':    round(dol_peak, 2),
        'soft_peak_current_A':   round(soft_peak, 2),
        'reduction_percent':     round(reduction, 2),
        'comparison':            comparison
    }

def efficiency_map(motor, n_voltage=5):
    """Efficiency across different voltage fractions (part-load analysis)."""
    slip      = np.linspace(0.01, 0.5, 100)
    v_fracs   = np.linspace(0.5, 1.0, n_voltage)
    results   = {}
    for vf in v_fracs:
        res = motor.compute(slip, voltage_fraction=vf)
        results[f'V={vf:.0%}'] = res
    return results

def generate_report(motor, soft_starter, inverter):
    """Print a formatted summary report to console."""
    rated = motor.rated_operating_point()
    inrush = starting_current_reduction(motor, soft_starter)
    waveforms = inverter.generate_waveforms()
    thd, _, _ = inverter.compute_thd(waveforms['V_line'])

    print("=" * 55)
    print("   MOTOR DRIVE SIMULATION — RESULTS SUMMARY")
    print("=" * 55)
    print(f"  Motor: {motor.V_rated}V, {motor.poles}-pole, {motor.freq}Hz")
    print(f"  Sync speed:        {motor.n_sync:.0f} RPM")
    print(f"  Rated torque:      {rated['torque'][0]:.1f} N·m  (at 5% slip)")
    print(f"  Rated current:     {rated['current'][0]:.2f} A")
    print(f"  Power factor:      {rated['power_factor'][0]:.3f}")
    print(f"  Efficiency:        {rated['efficiency'][0]:.1f}%")
    print("-" * 55)
    print(f"  DOL inrush current: {inrush['dol_peak_current_A']} A")
    print(f"  Soft-start peak:    {inrush['soft_peak_current_A']} A")
    print(f"  Inrush reduction:   {inrush['reduction_percent']}%")
    print("-" * 55)
    print(f"  Inverter THD:       {thd:.1f}%")
    print(f"  Carrier freq:       {inverter.carrier_freq} Hz")
    print(f"  Modulation index:   {inverter.modulation_index}")
    print("=" * 55)