import math
import numpy as np

MATERIALS = {
    "Rockwool (Industrial Steam)": 0.045,
    "Glass Wool": 0.040,
    "Polyurethane Foam (PUF)": 0.026,
    "Calcium Silicate": 0.065,
    "PVC / Rubber Jacket": 0.160,
}

PRESETS = {
    "4-inch NPS Steam Line (Industrial Insulation)": {
        "r1_mm": 57.15,
        "material": "Rockwool (Industrial Steam)",
        "h": 12.0,
        "delta_T": 150.0,
        "max_t_mm": 160.0,
        "mat_cost_m3": 35000.0,
        "energy_rate": 5.5,
        "hours_yr": 8000,
        "life_yr": 5,
    },
    "16 mm Process Tube (Penalty Zone Demo)": {
        "r1_mm": 8.0,
        "material": "PVC / Rubber Jacket",
        "h": 10.0,
        "delta_T": 60.0,
        "max_t_mm": 80.0,
        "mat_cost_m3": 25000.0,
        "energy_rate": 6.0,
        "hours_yr": 8000,
        "life_yr": 5,
    },
    "3 mm Copper Wire (Heat Dissipation Case)": {
        "r1_mm": 1.5,
        "material": "PVC / Rubber Jacket",
        "h": 12.0,
        "delta_T": 40.0,
        "max_t_mm": 50.0,
        "mat_cost_m3": 20000.0,
        "energy_rate": 7.0,
        "hours_yr": 4000,
        "life_yr": 10,
    },
}

def critical_radius(k: float, h: float) -> float:
    return k / h

def bare_pipe_heat_loss(r1: float, h: float, delta_T: float) -> float:
    r_bare = 1.0 / (2.0 * np.pi * r1 * h)
    return delta_T / r_bare

def heat_loss_profile(r1: float, t_array: np.ndarray, k: float, h: float, delta_T: float):
    r2 = r1 + t_array
    r_ins = np.log(r2 / r1) / (2.0 * np.pi * k)
    r_conv = 1.0 / (2.0 * np.pi * r2 * h)
    r_total = r_ins + r_conv
    q_per_l = delta_T / r_total
    return q_per_l, r_ins, r_conv

def find_breakeven_radius(r1: float, k: float, h: float, max_radius: float = 5.0):
    r_c = k / h
    if r1 >= r_c:
        return None

    def g(r2: float) -> float:
        return math.log(r2 / r1) + (r_c / r2) - (r_c / r1)

    low = r_c
    high = r_c * 1.5

    while g(high) < 0.0:
        high *= 2.0
        if high > max_radius:
            return None

    for _ in range(60):
        mid = 0.5 * (low + high)
        if g(mid) < 0.0:
            low = mid
        else:
            high = mid

    return 0.5 * (low + high)

def economic_profile(
    r1: float,
    t_array: np.ndarray,
    q_per_l: np.ndarray,
    energy_rate: float,
    hours_yr: float,
    mat_cost_m3: float,
    life_yr: float,
):
    r2 = r1 + t_array
    annual_energy_cost = (q_per_l * hours_yr / 1000.0) * energy_rate
    vol_per_m = np.pi * (r2**2 - r1**2)
    annual_ins_cost = (vol_per_m * mat_cost_m3) / life_yr
    total_annual_cost = annual_energy_cost + annual_ins_cost

    opt_idx = int(np.argmin(total_annual_cost))
    t_opt = float(t_array[opt_idx])
    min_cost = float(total_annual_cost[opt_idx])

    return annual_energy_cost, annual_ins_cost, total_annual_cost, t_opt, min_cost