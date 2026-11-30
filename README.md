# Cylindrical Pipe Insulation & Techno-Economic Analyzer

An interactive thermal simulation and engineering tool modeling 1D steady-state radial heat transfer through cylindrical insulation systems. Built using Python, NumPy, Matplotlib, and Streamlit.

## Overview
In cylindrical geometries, insulating thin pipes or wires can counterintuitively **increase** total heat loss because the increase in outer convective surface area dominates over conduction resistance until the outer radius exceeds the critical radius ($r_c = k/h$). 

This tool models:
1. **Critical Radius & Regime Detection:** Evaluates whether a pipe operates in the heat dissipation regime ($r_1 < r_c$) or insulation regime ($r_1 \ge r_c$).
2. **Thermal Penalty Zone & Breakeven Solver:** Uses a custom Bisection Method numerical solver to find the exact breakeven insulation thickness ($r_{eq}$) where insulated heat loss drops back down to bare-pipe levels.
3. **Techno-Economic Optimization:** Balances annualized capital cost of insulation (₹/m³) against operational energy loss cost (₹/kWh) to identify the Optimum Economic Thickness.
## Live Demo
[Launch Live Simulator](https://pipe-insulation-analyzer.streamlit.app)
## Governing Equations
- **Conduction Resistance:** $R'_{cond} = \frac{\ln(r_2/r_1)}{2\pi k}$
- **Convection Resistance:** $R'_{conv} = \frac{1}{2\pi r_2 h}$
- **Critical Radius:** $r_c = \frac{k}{h}$
- **Breakeven Condition ($r_1 < r_c$):** $\ln(r_2/r_1) + \frac{r_c}{r_2} - \frac{r_c}{r_1} = 0$

## Key Engineering Assumptions & Limitations
1. **Steady-state 1D radial heat conduction:** Axial heat conduction and transient startup effects are neglected.
2. **Constant transport properties:** $k$ and $h$ are held constant across radial temperature profiles.
3. **Negligible pipe-wall resistance:** Metallic tube resistance is negligible compared to insulation resistance ($k_{metal} \gg k_{ins}$).
4. **Radiation heat transfer neglected:** Convective boundary condition modeled at outer boundary.

## Local Installation
```bash
pip install -r requirements.txt
streamlit run app.py
