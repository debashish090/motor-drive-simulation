"""
plots.py
========
All static matplotlib visualisations. Each function saves a PNG to results/.
"""

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import os

os.makedirs('results', exist_ok=True)

STYLE = {
    'figure.facecolor': 'white',
    'axes.facecolor':   '#f8f9fa',
    'axes.grid':        True,
    'grid.alpha':       0.4,
    'axes.spines.top':  False,
    'axes.spines.right':False,
    'font.family':      'sans-serif',
    'font.size':        11,
}
plt.rcParams.update(STYLE)

def plot_torque_speed(results, motor, filename='results/torque_speed.png'):
    fig, axes = plt.subplots(1, 3, figsize=(15, 5))
    fig.suptitle('Induction Motor — Torque-Speed Characteristics', fontsize=14, fontweight='bold')

    axes[0].plot(results['speed_rpm'], results['torque'], color='#2563eb', linewidth=2.5)
    axes[0].axvline(motor.n_sync, color='gray', linestyle='--', alpha=0.5, label='Sync speed')
    axes[0].set_xlabel('Speed (RPM)'), axes[0].set_ylabel('Torque (N·m)')
    axes[0].set_title('Torque vs Speed'), axes[0].legend()

    axes[1].plot(results['speed_rpm'], results['current'], color='#dc2626', linewidth=2.5)
    axes[1].set_xlabel('Speed (RPM)'), axes[1].set_ylabel('Stator Current (A)')
    axes[1].set_title('Current vs Speed')

    axes[2].plot(results['speed_rpm'], results['efficiency'], color='#16a34a', linewidth=2.5)
    axes[2].plot(results['speed_rpm'], results['power_factor']*100, color='#9333ea',
                 linewidth=2, linestyle='--', label='Power Factor ×100')
    axes[2].set_xlabel('Speed (RPM)'), axes[2].set_ylabel('%')
    axes[2].set_title('Efficiency & Power Factor'), axes[2].legend()

    plt.tight_layout()
    plt.savefig(filename, dpi=150, bbox_inches='tight')
    print(f"  Saved: {filename}")
    plt.close()

def plot_soft_start(comparison, filename='results/soft_start.png'):
    fig, axes = plt.subplots(2, 2, figsize=(13, 8))
    fig.suptitle('Soft-Start vs Direct-On-Line (DOL) Comparison', fontsize=14, fontweight='bold')
    t = comparison['time']

    axes[0,0].plot(t, comparison['dol_current'],  color='#dc2626', label='DOL', linewidth=2)
    axes[0,0].plot(t, comparison['soft_current'], color='#2563eb', label='Soft-start', linewidth=2)
    axes[0,0].set_title('Starting Current'), axes[0,0].set_ylabel('Current (A)')
    axes[0,0].legend()

    axes[0,1].plot(t, comparison['profile']['voltage'], color='#d97706', linewidth=2)
    axes[0,1].set_title('Voltage Ramp'), axes[0,1].set_ylabel('Voltage (V)')

    axes[1,0].plot(t, comparison['profile']['frequency'], color='#059669', linewidth=2)
    axes[1,0].set_title('Frequency Ramp'), axes[1,0].set_ylabel('Frequency (Hz)')
    axes[1,0].set_xlabel('Time (s)')

    axes[1,1].plot(t, comparison['soft_torque'], color='#7c3aed', linewidth=2)
    axes[1,1].set_title('Starting Torque (soft-start)'), axes[1,1].set_ylabel('Torque (N·m)')
    axes[1,1].set_xlabel('Time (s)')

    plt.tight_layout()
    plt.savefig(filename, dpi=150, bbox_inches='tight')
    print(f"  Saved: {filename}")
    plt.close()

def plot_pwm(waveforms, thd, filename='results/pwm_waveforms.png'):
    fig, axes = plt.subplots(3, 1, figsize=(13, 9))
    fig.suptitle(f'SPWM Inverter Waveforms  |  THD = {thd:.1f}%', fontsize=14, fontweight='bold')

    # Show only 2 cycles for clarity
    t = waveforms['time']
    mask = t < 0.04

    axes[0].plot(t[mask]*1000, waveforms['ref_a'][mask], color='#2563eb', linewidth=1.5, label='Phase A ref')
    axes[0].plot(t[mask]*1000, waveforms['carrier'][mask], color='#9ca3af', linewidth=0.8,
                 linestyle='--', label='Carrier')
    axes[0].set_ylabel('Modulation index'), axes[0].set_title('Reference vs Carrier'), axes[0].legend()

    axes[1].plot(t[mask]*1000, waveforms['Va'][mask], color='#2563eb', linewidth=1, label='Va')
    axes[1].plot(t[mask]*1000, waveforms['Vb'][mask], color='#dc2626', linewidth=1, label='Vb')
    axes[1].plot(t[mask]*1000, waveforms['Vc'][mask], color='#16a34a', linewidth=1, label='Vc')
    axes[1].set_ylabel('Phase Voltage (V)'), axes[1].set_title('3-Phase PWM Output'), axes[1].legend()

    axes[2].plot(t[mask]*1000, waveforms['V_line'][mask], color='#7c3aed', linewidth=1.2)
    axes[2].set_ylabel('Line Voltage (V)'), axes[2].set_title('Line-to-Line Voltage (V_ab)')
    axes[2].set_xlabel('Time (ms)')

    plt.tight_layout()
    plt.savefig(filename, dpi=150, bbox_inches='tight')
    print(f"  Saved: {filename}")
    plt.close()