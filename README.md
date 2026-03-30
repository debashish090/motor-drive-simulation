# 3-Phase Induction Motor Drive Simulation

A complete Python simulation of a variable-frequency drive (VFD) system for a 3-phase induction motor, covering motor modelling, V/f soft-start control, SPWM inverter analysis, and an interactive results dashboard.

## What this simulates

- **Motor model** — Per-phase equivalent circuit of an induction motor. Computes torque, speed, stator current, power factor, and efficiency across the full slip range.
- **V/f soft-start controller** — S-curve voltage and frequency ramp to limit inrush current at startup. Compared against direct-on-line (DOL) starting.
- **SPWM inverter** — 3-phase sinusoidal PWM switching waveform generation and Total Harmonic Distortion (THD) analysis via FFT.
- **Interactive dashboard** — Plotly-based browser dashboard with all results in one view.

## Results preview

![Torque-Speed Curve](results/torque_speed.png)
![Soft Start Comparison](results/soft_start.png)
![PWM Waveforms](results/pwm_waveforms.png)

## How to run
```bash
git clone https://github.com/YOUR_USERNAME/motor-drive-simulation
cd motor-drive-simulation
pip install -r requirements.txt

# Run full simulation (generates plots in results/)
python main.py

# Launch interactive browser dashboard
python dashboard.py
```

## Project structure
```
motor-drive-simulation/
├── main.py           # Entry point — runs full pipeline
├── motor_model.py    # Induction motor equivalent circuit
├── soft_start.py     # V/f control + soft-start profile
├── pwm_inverter.py   # SPWM generation + THD analysis
├── analysis.py       # High-level analysis functions
├── plots.py          # Matplotlib visualisations
├── dashboard.py      # Interactive Plotly dashboard
├── requirements.txt
└── results/          # Auto-generated output folder
```

## Theory

The motor model uses the IEEE standard per-phase equivalent circuit. Electromagnetic torque is derived from air-gap power:
```
T = (3 / ωs) × |I₂|² × (R₂ / s)
```

V/f control maintains constant air-gap flux by keeping the voltage-to-frequency ratio constant, preventing magnetic saturation during startup.

THD is computed using the FFT of the PWM output voltage:
```
THD = √(ΣVₙ²) / V₁ × 100%
```

## Tools used

- Python 3.10+
- NumPy — numerical computation
- Matplotlib — static visualisations
- Plotly — interactive dashboard
- SciPy — signal processing (FFT)

## Author
Debasish Bordoloi
3rd Year Electrical Engineering Student  ,  AEC
Interests: Power Electronics · Control Systems · Electrical Machines