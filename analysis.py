#
# Ideal Area ratio + Predicted Thrust  Comp Flow / Modern Manufacturing
# Thomas Michaelson 10/20/2026
# Takes a given inlet pressure, finds the exit Mach number and ideal area ratio,
# then predicts thrust of the resulting fixed-geometry nozzle at any pressure.
# Only needs numpy and matplotlib (no scipy).

import numpy as np
import matplotlib.pyplot as plt

# ------------------------------ Inputs ---------------------------------------
throat = 0.03937# throat radius, INCHES   CHANGE THIS NUMBER
pressure_guage = (80)# design pressure from the compressor, psig   CHANGE THIS NUMBER
p_e = 14.7              # ambient pressure at the exit, psia
T0 = 293.0              # stagnation (tank) temperature, K   CHANGE if measured
gamma = 1.4

p_0 = pressure_guage + p_e
p_0_minimum_guage = p_e * ((gamma + 1) / 2) ** (gamma / (gamma - 1)) - p_e

# ------------------------------ Constants ------------------------------------
PSI_TO_PA = 6894.757
IN_TO_M = 0.0254
R_AIR = 287.0           # J/(kg K)
N_TO_LBF = 1 / 4.44822


# ------------------------------ Design function ------------------------------
def calculate_nozzle_properties(p_0, p_e, gamma, throat):
    # Step 1: Exit Mach number for perfect expansion
    pressure_term = (p_0 / p_e) ** ((gamma - 1) / gamma) - 1
    M_e = ((2 / (gamma - 1)) * pressure_term) ** 0.5

    # Step 2: Ideal expansion area ratio (Ae / A*)
    mach_factor = 1 + ((gamma - 1) / 2) * (M_e ** 2)
    area_ratio = (1 / M_e) * ((2 / (gamma + 1)) * mach_factor) ** ((gamma + 1) / (2 * (gamma - 1)))

    exit_r = (throat ** 2 * area_ratio) ** 0.5
    return M_e, area_ratio, exit_r


# ------------------------------ Thrust functions -----------------------------
def area_ratio_from_mach(M, gamma):
    return (1 / M) * ((2 / (gamma + 1)) * (1 + (gamma - 1) / 2 * M ** 2)) ** ((gamma + 1) / (2 * (gamma - 1)))


def mach_from_area_ratio(target_ratio, gamma, tol=1e-10):
    """Supersonic exit Mach for a given A/A*, found by bisection (area ratio rises with M above 1)."""
    lo, hi = 1.0, 10.0
    while hi - lo > tol:
        mid = (lo + hi) / 2
        if area_ratio_from_mach(mid, gamma) < target_ratio:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def predicted_thrust(p0_gauge, throat_r, exit_r, p_atm=14.7, T0=293.0, gamma=1.4):
    """Ideal thrust of a fixed-geometry converging-diverging nozzle.
    p0_gauge in psig, radii in inches. Returns thrust (N), mass flow (kg/s),
    exit Mach, and exit pressure (psia). Geometry sets M_e; pressure sets mdot and p_e."""
    A_t = np.pi * (throat_r * IN_TO_M) ** 2
    A_e = np.pi * (exit_r * IN_TO_M) ** 2
    p0 = (p0_gauge + p_atm) * PSI_TO_PA
    p_a = p_atm * PSI_TO_PA

    # Choked mass flow (valid once the throat is choked)
    mdot = (A_t * p0 * np.sqrt(gamma / (R_AIR * T0))
            * (2 / (gamma + 1)) ** ((gamma + 1) / (2 * (gamma - 1))))

    # Exit Mach from geometry (supersonic branch)
    M_e = mach_from_area_ratio(A_e / A_t, gamma)

    T_e = T0 / (1 + (gamma - 1) / 2 * M_e ** 2)
    V_e = M_e * np.sqrt(gamma * R_AIR * T_e)
    p_exit = p0 / (1 + (gamma - 1) / 2 * M_e ** 2) ** (gamma / (gamma - 1))

    F = mdot * V_e + (p_exit - p_a) * A_e      # momentum + pressure thrust
    return F, mdot, M_e, p_exit / PSI_TO_PA


# ------------------------------ Design point ---------------------------------
exit_mach, ideal_area_ratio, exit_r = calculate_nozzle_properties(p_0, p_e, gamma, throat)

F_design, mdot_design, _, _ = predicted_thrust(pressure_guage, throat, exit_r, p_e, T0, gamma)

print(f"min pressure for gamma = {gamma} is: {p_0_minimum_guage:.3f} psig")
print(f"throat radius = {throat} in, exit radius = {exit_r:.3f} in")
print(f"Exit Mach Number (M_e): {exit_mach:.3f}")
print(f"Optimal Expansion Area Ratio (A_e/A*): {ideal_area_ratio:.3f}")
print(f"Predicted thrust at {pressure_guage} psig: {F_design:.2f} N "
      f"({F_design * N_TO_LBF:.2f} lbf, {F_design / 9.80665 * 1000:.0f} g on a scale)")
print(f"Predicted mass flow: {mdot_design * 1000:.2f} g/s")

# ==============================================================================
# Plot 1: Optimal area ratio vs. inlet gauge pressure 
# ==============================================================================
gauge_pressures = np.linspace(p_0_minimum_guage, 100, 200)
absolute_pressures = gauge_pressures + p_e
_, area_ratios, _ = calculate_nozzle_properties(absolute_pressures, p_e, gamma, throat)

plt.figure(figsize=(8, 5))
plt.plot(gauge_pressures, area_ratios, label=f"Air (γ = {gamma})", color="blue", lw=2)
plt.plot(pressure_guage, ideal_area_ratio, marker='o', color='crimson',
         label=f'Your Design Point ({pressure_guage} psi, {ideal_area_ratio:.2f})')
plt.title("Optimal Nozzle Area Ratio (A_e/A*) vs. Inlet Gauge Pressure", fontsize=12, fontweight='bold')
plt.xlabel("Inlet Gauge Pressure (psi)", fontsize=10)
plt.ylabel("Optimal Expansion Area Ratio (A_e / A*)", fontsize=10)
plt.xlim(p_0_minimum_guage, 100)
plt.grid(True, linestyle="--", alpha=0.6)
plt.legend()

# ==============================================================================
# Plot 2: Predicted thrust vs. area ratio (A_e/A*) at the fixed design pressure
# ==============================================================================
area_ratio_sweep = np.linspace(1.001, 3.0, 200)
exit_r_sweep = throat * np.sqrt(area_ratio_sweep)          # fixed throat, varying exit radius

results = [predicted_thrust(pressure_guage, throat, r, p_e, T0, gamma) for r in exit_r_sweep]
thrust = np.array([r[0] for r in results])
p_exit_psia = np.array([r[3] for r in results])

plt.figure(figsize=(8, 5))
plt.plot(area_ratio_sweep, thrust, color="blue", lw=2, label="Predicted (ideal, isentropic)")
plt.plot(ideal_area_ratio, F_design, marker='o', color='crimson',
         label=f'Ideal expansion ({ideal_area_ratio:.3f}, {F_design:.1f} N)')

# Shade where p_e/p_atm < 0.4: expect a shock/separation in the nozzle, model less trustworthy
unreliable = p_exit_psia / p_e < 0.4
if unreliable.any():
    plt.axvspan(area_ratio_sweep[unreliable][0], area_ratio_sweep[-1], color="gray", alpha=0.2,
                label="Overexpanded (p_e/p_atm < 0.4): model less reliable")

# Overlay your measurements here once you have them (area ratio = (r_exit / r_throat)**2):
# measured_AR = [1.0, 1.2, 1.356, 1.6, 2.0]
# measured_N  = [..., ..., ..., ..., ...]     # grams * 0.00980665 = N
# plt.plot(measured_AR, measured_N, 's', color='black', label='Measured')

plt.title(f"Predicted Thrust vs. Area Ratio ({pressure_guage} psig, r_t = {throat} in)",
          fontsize=12, fontweight='bold')
plt.xlabel("Area Ratio (A_e / A*)", fontsize=10)
plt.ylabel("Thrust (N)", fontsize=10)
plt.grid(True, linestyle="--", alpha=0.6)
plt.legend()

plt.show()
