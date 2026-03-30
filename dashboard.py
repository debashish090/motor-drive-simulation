"""
dashboard.py
============
Interactive Plotly dashboard — the project's visual centrepiece.
Run this file directly to launch the interactive simulation in your browser.
No server needed — opens as a standalone HTML file.
"""

import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import plotly.io as pio

from motor_model  import InductionMotor
from soft_start   import SoftStarter
from pwm_inverter import SPWMInverter
from analysis     import torque_speed_analysis, starting_current_reduction
import os

os.makedirs('results', exist_ok=True)

def build_dashboard():
    motor        = InductionMotor()
    soft_starter = SoftStarter(ramp_time=5.0)
    inverter     = SPWMInverter()

    ts_results  = torque_speed_analysis(motor)
    inrush_data = starting_current_reduction(motor, soft_starter)
    waveforms   = inverter.generate_waveforms(duration=0.06)
    thd, fft_v, freqs = inverter.compute_thd(waveforms['V_line'])

    fig = make_subplots(
        rows=3, cols=2,
        subplot_titles=[
            'Torque-Speed Curve',
            'Starting Current: Soft-Start vs DOL',
            'Efficiency & Power Factor vs Speed',
            'Voltage & Frequency Ramp Profile',
            'SPWM Line Voltage Waveform',
            'Harmonic Spectrum (FFT)'
        ],
        vertical_spacing=0.10,
        horizontal_spacing=0.08
    )

    # 1. Torque-speed curve
    fig.add_trace(go.Scatter(
        x=ts_results['speed_rpm'], y=ts_results['torque'],
        name='Torque (N·m)', line=dict(color='#2563eb', width=2.5),
        hovertemplate='Speed: %{x:.0f} RPM<br>Torque: %{y:.2f} N·m<extra></extra>'
    ), row=1, col=1)

    # 2. Starting current comparison
    comp = inrush_data['comparison']
    fig.add_trace(go.Scatter(
        x=comp['time'], y=comp['dol_current'],
        name='DOL current', line=dict(color='#dc2626', width=2, dash='dash')
    ), row=1, col=2)
    fig.add_trace(go.Scatter(
        x=comp['time'], y=comp['soft_current'],
        name='Soft-start current', line=dict(color='#2563eb', width=2.5)
    ), row=1, col=2)

    # 3. Efficiency & PF
    fig.add_trace(go.Scatter(
        x=ts_results['speed_rpm'], y=ts_results['efficiency'],
        name='Efficiency (%)', line=dict(color='#16a34a', width=2)
    ), row=2, col=1)
    fig.add_trace(go.Scatter(
        x=ts_results['speed_rpm'], y=ts_results['power_factor'] * 100,
        name='Power Factor ×100', line=dict(color='#9333ea', width=2, dash='dot')
    ), row=2, col=1)

    # 4. V/f ramp
    profile = comp['profile']
    fig.add_trace(go.Scatter(
        x=profile['time'], y=profile['voltage'],
        name='Voltage (V)', line=dict(color='#d97706', width=2)
    ), row=2, col=2)
    fig.add_trace(go.Scatter(
        x=profile['time'], y=profile['frequency'] * 10,
        name='Freq ×10 (Hz)', line=dict(color='#059669', width=2, dash='dot')
    ), row=2, col=2)

    # 5. PWM waveform
    mask = waveforms['time'] < 0.04
    fig.add_trace(go.Scatter(
        x=waveforms['time'][mask]*1000, y=waveforms['V_line'][mask],
        name='V_line', line=dict(color='#7c3aed', width=1),
        hovertemplate='t: %{x:.2f} ms<br>V: %{y:.0f} V<extra></extra>'
    ), row=3, col=1)

    # 6. FFT spectrum
    mask_f = freqs < 2500
    fig.add_trace(go.Bar(
        x=freqs[mask_f], y=fft_v[mask_f],
        name=f'FFT (THD={thd:.1f}%)',
        marker_color='#0891b2'
    ), row=3, col=2)

    fig.update_layout(
        title=dict(
            text='3-Phase Induction Motor Drive — Interactive Simulation Dashboard',
            font=dict(size=16)
        ),
        height=950,
        template='plotly_white',
        legend=dict(orientation='h', y=-0.05),
        hovermode='x unified'
    )

    # Axis labels
    fig.update_xaxes(title_text='Speed (RPM)', row=1, col=1)
    fig.update_yaxes(title_text='Torque (N·m)', row=1, col=1)
    fig.update_xaxes(title_text='Time (s)', row=1, col=2)
    fig.update_yaxes(title_text='Current (A)', row=1, col=2)
    fig.update_xaxes(title_text='Speed (RPM)', row=2, col=1)
    fig.update_xaxes(title_text='Time (s)', row=2, col=2)
    fig.update_xaxes(title_text='Time (ms)', row=3, col=1)
    fig.update_yaxes(title_text='Voltage (V)', row=3, col=1)
    fig.update_xaxes(title_text='Frequency (Hz)', row=3, col=2)
    fig.update_yaxes(title_text='Amplitude (V)', row=3, col=2)

    output_path = 'results/dashboard.html'
    pio.write_html(fig, output_path, auto_open=True)
    print(f"\n  Interactive dashboard saved: {output_path}")
    print("  (Opening in your browser...)")
    return fig

if __name__ == '__main__':
    build_dashboard()