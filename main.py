"""
main.py
=======
Entry point for the Motor Drive Simulation.
Run this to execute the full simulation pipeline and generate all outputs.

Usage:
    python main.py
"""

import numpy as np
from motor_model  import InductionMotor
from soft_start   import SoftStarter
from pwm_inverter import SPWMInverter
from analysis     import (torque_speed_analysis,
                          starting_current_reduction,
                          generate_report)
from plots        import plot_torque_speed, plot_soft_start, plot_pwm

def main():
    print("\n  Motor Drive Simulation")
    print("  ======================\n")

    # --- Initialise components ---
    motor = InductionMotor(
        V_rated=400, poles=4, freq=50,
        Rs=1.5, Rr=1.2, Xs=2.5, Xr=2.5, Xm=60
    )
    soft_starter = SoftStarter(
        V_rated=400, f_rated=50,
        ramp_time=5.0, V_boost=0.08
    )
    inverter = SPWMInverter(
        V_dc=600, carrier_freq=2000, modulation_index=0.9
    )

    # --- Run analyses ---
    print("  Running torque-speed analysis...")
    ts_results  = torque_speed_analysis(motor)

    print("  Running soft-start comparison...")
    inrush_data = starting_current_reduction(motor, soft_starter)

    print("  Generating PWM waveforms...")
    waveforms   = inverter.generate_waveforms(duration=0.1)
    thd, _, _   = inverter.compute_thd(waveforms['V_line'])

    # --- Generate static plots ---
    print("\n  Generating plots...")
    plot_torque_speed(ts_results, motor)
    plot_soft_start(inrush_data['comparison'])
    plot_pwm(waveforms, thd)

    # --- Print report ---
    print()
    generate_report(motor, soft_starter, inverter)

    print("\n  Done. Check the results/ folder for plots.")
    print("  Run dashboard.py for the interactive version.\n")

if __name__ == '__main__':
    main()
