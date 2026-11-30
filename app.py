import numpy as np
import matplotlib.pyplot as plt
import streamlit as st

from simulation import (
    MATERIALS,
    PRESETS,
    bare_pipe_heat_loss,
    critical_radius,
    economic_profile,
    find_breakeven_radius,
    heat_loss_profile,
)

st.set_page_config(
    page_title="Cylindrical Insulation & Economic Analyzer",
    layout="wide",
)

st.title("Cylindrical Pipe Insulation & Techno-Economic Analyzer")
st.caption(
    "1D steady-state radial heat transfer model: Critical Radius, Thermal Penalty Zone, "
    "and Optimum Economic Thickness."
)

st.sidebar.header("Scenario Preset")
preset_name = st.sidebar.selectbox("Load engineering case", list(PRESETS.keys()))
p = PRESETS[preset_name]

st.sidebar.header("Geometry & Heat Transfer")
r1_mm = st.sidebar.number_input(
    "Bare Pipe Outer Radius r1 (mm)",
    min_value=0.5,
    max_value=300.0,
    value=float(p["r1_mm"]),
    step=0.5,
    key=f"r1_{preset_name}",
)

mat_options = list(MATERIALS.keys()) + ["Custom"]
default_mat_idx = mat_options.index(p["material"])
selected_mat = st.sidebar.selectbox(
    "Insulation Material",
    mat_options,
    index=default_mat_idx,
    key=f"mat_{preset_name}",
)

if selected_mat == "Custom":
    k = st.sidebar.number_input(
        "Thermal Conductivity k (W/m·K)",
        min_value=0.005,
        max_value=2.0,
        value=0.050,
        step=0.005,
    )
else:
    k = MATERIALS[selected_mat]
    st.sidebar.caption(f"k = {k:.3f} W/(m·K)")

h = st.sidebar.slider(
    "Ambient Convection Coeff. h (W/m²·K)",
    min_value=2.0,
    max_value=100.0,
    value=float(p["h"]),
    step=1.0,
    key=f"h_{preset_name}",
)

delta_T = st.sidebar.number_input(
    "Temperature Difference ΔT (K)",
    min_value=1.0,
    max_value=600.0,
    value=float(p["delta_T"]),
    step=5.0,
    key=f"dt_{preset_name}",
)

max_t_mm = st.sidebar.slider(
    "Max Thickness to Plot (mm)",
    min_value=20.0,
    max_value=300.0,
    value=float(p["max_t_mm"]),
    step=10.0,
    key=f"maxt_{preset_name}",
)

st.sidebar.header("Economic Parameters (INR)")
energy_rate = st.sidebar.number_input(
    "Thermal Energy Cost (₹ / kWh)",
    min_value=0.5,
    max_value=50.0,
    value=float(p["energy_rate"]),
    step=0.5,
    key=f"erate_{preset_name}",
)
mat_cost_m3 = st.sidebar.number_input(
    "Installed Insulation Cost (₹ / m³)",
    min_value=1000.0,
    max_value=200000.0,
    value=float(p["mat_cost_m3"]),
    step=1000.0,
    key=f"mcost_{preset_name}",
)
hours_yr = st.sidebar.number_input(
    "Operating Hours / Year",
    min_value=500,
    max_value=8760,
    value=int(p["hours_yr"]),
    step=250,
    key=f"hrs_{preset_name}",
)
life_yr = st.sidebar.number_input(
    "Insulation Service Life (Years)",
    min_value=1,
    max_value=25,
    value=int(p["life_yr"]),
    step=1,
    key=f"life_{preset_name}",
)

r1 = r1_mm / 1000.0
r_c = critical_radius(k, h)
r_c_mm = r_c * 1000.0
q_bare = bare_pipe_heat_loss(r1, h, delta_T)

t_array = np.linspace(0.0, max_t_mm / 1000.0, 600)
t_mm = t_array * 1000.0
q_per_l, r_ins, r_conv = heat_loss_profile(r1, t_array, k, h, delta_T)

r_eq = find_breakeven_radius(r1, k, h)
t_eq_mm = (r_eq - r1) * 1000.0 if r_eq is not None else None

energy_cost, ins_cost, total_cost, t_opt, min_cost = economic_profile(
    r1, t_array, q_per_l, energy_rate, hours_yr, mat_cost_m3, life_yr
)
t_opt_mm = t_opt * 1000.0

col1, col2, col3, col4 = st.columns(4)
col1.metric("Critical Radius (r_c)", f"{r_c_mm:.2f} mm")
col2.metric("Bare Pipe Radius (r1)", f"{r1_mm:.2f} mm")

if r1 < r_c:
    breakeven_label = f"{t_eq_mm:.2f} mm" if t_eq_mm is not None else "> 5000 mm (Unreachable)"
    col3.metric("Breakeven Thickness (t_eq)", breakeven_label)
else:
    col3.metric("Breakeven Thickness (t_eq)", "0.00 mm (Immediate Savings)")

col4.metric("Economic Optimum Thickness", f"{t_opt_mm:.1f} mm")

if r1 < r_c:
    st.warning(
        f"Heat Dissipation Regime (r1 < r_c): Adding insulation up to "
        f"{r_c_mm - r1_mm:.2f} mm increases heat loss. Heat savings only begin beyond "
        f"the breakeven thickness."
    )
else:
    st.info(
        "Insulation Regime (r1 >= r_c): Conduction resistance dominates immediately. "
        "Any added insulation reduces heat loss."
    )

tab1, tab2, tab3 = st.tabs([
    "1. Thermal Analysis (Q/L)",
    "2. Techno-Economic Optimum (INR)",
    "3. Governing Equations & Limitations",
])

with tab1:
    fig1, ax1 = plt.subplots(figsize=(9, 4.5))
    ax1.plot(t_mm, q_per_l, color="#1b4f72", linewidth=2.2, label="Insulated Pipe Heat Loss (Q/L)")
    ax1.axhline(q_bare, color="#566573", linestyle="--", linewidth=1.3, label=f"Bare Pipe Heat Loss ({q_bare:.1f} W/m)")

    if r1 < r_c:
        t_crit_mm = r_c_mm - r1_mm
        if t_crit_mm <= max_t_mm:
            q_max = float(heat_loss_profile(r1, np.array([t_crit_mm / 1000.0]), k, h, delta_T)[0][0])
            ax1.axvline(t_crit_mm, color="#b03a2e", linestyle=":", linewidth=1.8, label=f"Peak Loss at t = {t_crit_mm:.2f} mm (r2 = r_c)")
            ax1.scatter([t_crit_mm], [q_max], color="#b03a2e", zorder=5)

        penalty_limit = t_eq_mm if (t_eq_mm is not None and t_eq_mm <= max_t_mm) else max_t_mm
        mask = t_mm <= penalty_limit
        ax1.fill_between(
            t_mm[mask],
            q_bare,
            q_per_l[mask],
            color="#e74c3c",
            alpha=0.18,
            label="Thermal Penalty Zone (Q > Q_bare)",
        )

        if t_eq_mm is not None and t_eq_mm <= max_t_mm:
            ax1.axvline(t_eq_mm, color="#196f3d", linestyle="-.", linewidth=1.5, label=f"Breakeven Thickness ({t_eq_mm:.2f} mm)")

    ax1.set_xlabel("Insulation Thickness, t (mm)")
    ax1.set_ylabel("Heat Loss per Unit Length, Q/L (W/m)")
    ax1.set_title("Radial Heat Loss vs. Insulation Thickness")
    ax1.grid(True, linestyle="--", alpha=0.4)
    ax1.legend(loc="best", fontsize=9)
    st.pyplot(fig1)

with tab2:
    fig2, ax2 = plt.subplots(figsize=(9, 4.5))
    ax2.plot(t_mm, total_cost, color="#1b4f72", linewidth=2.4, label="Total Annual Cost")
    ax2.plot(t_mm, energy_cost, color="#b03a2e", linestyle="--", linewidth=1.5, label="Annual Heat Loss Cost")
    ax2.plot(t_mm, ins_cost, color="#196f3d", linestyle=":", linewidth=1.6, label="Annualized Insulation Cost")

    ax2.axvline(t_opt_mm, color="#2c3e50", linestyle="-.", linewidth=1.4, label=f"Optimum Thickness: {t_opt_mm:.1f} mm")
    ax2.scatter([t_opt_mm], [min_cost], color="#1b4f72", zorder=5)

    ax2.set_xlabel("Insulation Thickness, t (mm)")
    ax2.set_ylabel("Annual Cost per Metre of Pipe (₹ / m·yr)")
    ax2.set_title("Economic Thickness Optimization")
    ax2.grid(True, linestyle="--", alpha=0.4)
    ax2.legend(loc="best", fontsize=9)
    st.pyplot(fig2)

    bare_annual_cost = float(energy_cost[0])
    net_savings = bare_annual_cost - min_cost
    st.markdown(
        f"**Economic Summary (per metre of pipe):** Bare pipe loses **₹{bare_annual_cost:,.0f}/year**. "
        f"At the optimum thickness of **{t_opt_mm:.1f} mm**, total annualized cost drops to "
        f"**₹{min_cost:,.0f}/year**, yielding net savings of **₹{net_savings:,.0f}/m·year**."
    )

with tab3:
    st.subheader("Governing Equations")
    st.latex(r"R'_{total} = R'_{cond} + R'_{conv} = \frac{\ln(r_2 / r_1)}{2\pi k} + \frac{1}{2\pi r_2 h}")
    st.latex(r"\frac{Q}{L} = \frac{\Delta T}{R'_{total}}, \qquad \frac{dR'_{total}}{dr_2} = 0 \implies r_c = \frac{k}{h}")
    st.latex(r"\text{Breakeven Condition } (r_1 < r_c): \quad \ln\!\left(\frac{r_{eq}}{r_1}\right) + \frac{r_c}{r_{eq}} - \frac{r_c}{r_1} = 0")

    st.subheader("Key Model Assumptions & Engineering Limitations")
    st.markdown(
        """
        1. **Steady-State, 1D Radial Conduction:** Axial heat transfer along the pipe length and transient startup/shutdown effects are neglected.
        2. **Constant Transport Properties:** Thermal conductivity $k$ is held constant. In high-temperature steam systems, $k(T)$ rises with mean insulation temperature.
        3. **Negligible Pipe-Wall & Internal Resistance:** Valid for metallic pipes (high $k_{wall}$) carrying condensing steam or turbulent liquids ($h_{internal} \gg h_{ambient}$).
        4. **Radiation Neglected:** Only convective heat loss ($h$) is modeled at the outer surface. Above ~150°C surface temperature, radiative loss becomes significant unless low-emissivity aluminum cladding is installed.
        5. **Straight-Line Annualization:** Capital cost is annualized via simple division by service life rather than a discounted Capital Recovery Factor (CRF).
        """
    )