"""
sizing.py — Isentropic sizing for a Mach 2 convergent-divergent nozzle
======================================================================
Schlieren test article, sized against a specific shop compressor.

Physics layer:  pure isentropic relations, f(Mach, gamma) only.
Hardware layer: applies the relations to THIS tank / throat / room.

References: Anderson, "Modern Compressible Flow" (3rd ed.), Ch. 3-5.
All relations assume steady, 1-D, isentropic flow of a calorically
perfect gas (air, gamma = 1.4). Real losses (boundary layer, nozzle
divergence) are small for a short, smooth nozzle and are ignored here.

Model limitation worth knowing: the blowdown model assumes the tank
air stays at room temperature (isothermal). A real blowdown cools the
tank (closer to adiabatic), so measured pressure will fall somewhat
FASTER than predicted. Comparing this curve against the measured one
in Phase 4 — and explaining the gap — is part of the project.

Choking thresholds (corrected): a CD nozzle does NOT choke at P0/Pb =
1.893. That figure is the critical ratio of a convergent-only nozzle,
and also the ratio P0/p* between tank and throat once ANY nozzle is
choked. A CD nozzle's throat chokes much earlier, at the ratio that puts
the SUBSONIC branch of A/A* on the exit area (about 1.10 for A/A* =
1.6875). Between that and the shock-at-exit ratio (about 1.74) a normal
shock sits inside the divergent section. Derivation and the story of the
original mistake are in choke-ratio-correction.md.
"""

import math

# ----------------------------------------------------------------------
# PHYSICS LAYER — isentropic relations (no hardware knowledge)
# ----------------------------------------------------------------------
GAMMA = 1.4          # ratio of specific heats, air
R_AIR = 287.0        # specific gas constant, J/(kg*K)

# Empirical flow-separation rule (Summerfield criterion): in an overexpanded
# nozzle the flow tends to detach from the wall once exit pressure drops
# below about 40% of back pressure. A rule of thumb, not an exact threshold.
SEPARATION_PE_OVER_PB = 0.4


def p0_over_p(M: float) -> float:
    """Stagnation-to-static pressure ratio at Mach M.  Anderson Eq. 3.30.
    p0_over_p(1) = 1.893 is the ratio between the tank and a CHOKED THROAT
    (p* = 0.528 P0). It is the room-pressure choke threshold only for a
    convergent-only nozzle. For a CD nozzle see mach_subsonic_for_area_ratio.
    p0_over_p(2) = 7.824 (perfect-expansion ratio for a Mach 2 nozzle)."""
    return (1.0 + 0.5 * (GAMMA - 1.0) * M**2) ** (GAMMA / (GAMMA - 1.0))


def T0_over_T(M: float) -> float:
    """Stagnation-to-static temperature ratio at Mach M. Anderson Eq. 3.28."""
    return 1.0 + 0.5 * (GAMMA - 1.0) * M**2


def area_ratio(M: float) -> float:
    """A/A* — local area over throat area for isentropic flow at Mach M.
    Anderson Eq. 5.20.  Minimum (=1) at M=1; every ratio >1 has one
    subsonic and one supersonic solution — the nozzle geometry plus a
    high enough pressure ratio selects the supersonic branch."""
    t = (2.0 / (GAMMA + 1.0)) * T0_over_T(M)
    return (1.0 / M) * t ** ((GAMMA + 1.0) / (2.0 * (GAMMA - 1.0)))


def choked_mass_flow(p0_pa: float, T0_K: float, A_star_m2: float) -> float:
    """Mass flow (kg/s) through a choked throat. Anderson Eq. 5.24.
    Linear in p0 — this is what makes the blowdown an exponential decay."""
    return (A_star_m2 * p0_pa / math.sqrt(T0_K)) * math.sqrt(GAMMA / R_AIR) \
        * (2.0 / (GAMMA + 1.0)) ** ((GAMMA + 1.0) / (2.0 * (GAMMA - 1.0)))


def mach_for_pressure_ratio(p0_pb: float) -> float:
    """Invert p0_over_p: the exit Mach whose full expansion exactly
    'spends' the available pressure ratio. Bisection — no SciPy needed."""
    lo, hi = 1.0, 6.0
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        if p0_over_p(mid) < p0_pb:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def mach_subsonic_for_area_ratio(ar: float) -> float:
    """Subsonic root of area_ratio(M) = ar, with 0 < M < 1.
    This is the exit Mach number at the moment the THROAT first reaches
    Mach 1: the whole nozzle is subsonic except the throat, and the
    divergent section acts as a diffuser. No closed form, so bisection.
    On the subsonic branch A/A* falls as M rises, so a too-large area
    ratio at 'mid' means mid is too slow."""
    if ar < 1.0:
        raise ValueError("Area ratio must be >= 1.")
    lo, hi = 1e-6, 1.0
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        if area_ratio(mid) > ar:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def normal_shock_p2_over_p1(M1: float) -> float:
    """Static pressure jump across a normal shock at upstream Mach M1.
    Anderson Eq. 3.57: p2/p1 = 1 + 2*gamma/(gamma+1) * (M1^2 - 1)."""
    return 1.0 + 2.0 * GAMMA / (GAMMA + 1.0) * (M1 ** 2 - 1.0)


# ----------------------------------------------------------------------
# HARDWARE LAYER — inputs (the only block you edit)
# ----------------------------------------------------------------------
PSI = 6894.757                      # Pa per psi
RHO_STD = 1.2044                    # kg/m^3, air at 14.7 psia and 68 F (SCFM reference)
M3S_TO_CFM = 2118.88                # m^3/s -> ft^3/min

# Compressor: Husky 10 gal, 175 psi max, 4.5 SCFM @ 90 psi
TANK_VOLUME_M3   = 10.0 * 3.78541e-3   # 10 US gal -> m^3
P_MAX_PSIG       = 175.0               # gauge, full charge
P_AMBIENT_PSIA   = 14.7                # sea level (Miami). Austin ~14.4.
T_ROOM_K         = 293.0               # ~68 F

# Nozzle design choices
MACH_DESIGN      = 2.0
D_THROAT_IN      = 0.125               # 1/8" — matches a standard drill size

# Imaging floor: below this gauge pressure the diamonds are weak/gone
P_IMAGING_FLOOR_PSIG = 40.0

# ----------------------------------------------------------------------
# DERIVED QUANTITIES — how the numbers interact
# ----------------------------------------------------------------------
# Geometry: Mach number is machined into the metal via the area ratio.
d_throat_m  = D_THROAT_IN * 0.0254
A_throat_m2 = math.pi / 4.0 * d_throat_m**2
AR          = area_ratio(MACH_DESIGN)              # 1.687 for M=2
A_exit_m2   = AR * A_throat_m2
d_exit_m    = d_throat_m * math.sqrt(AR)           # dia scales with sqrt(area)

# Pressures: the tank pays, the room demands, the geometry prices.
p0_full_psia   = P_MAX_PSIG + P_AMBIENT_PSIA       # gauge -> ABSOLUTE (rookie trap)
ratio_full     = p0_full_psia / P_AMBIENT_PSIA     # what the tank can pay: 12.9
ratio_design   = p0_over_p(MACH_DESIGN)            # 7.824 — perfect expansion

# Critical ratios of a CD nozzle (P0/Pb). Each depends on the area ratio.
M_sub_exit       = mach_subsonic_for_area_ratio(AR)             # 0.372: exit Mach when the throat just chokes
ratio_choke      = p0_over_p(M_sub_exit)                        # 1.100: first critical, throat chokes
ratio_shock_exit = ratio_design / normal_shock_p2_over_p1(MACH_DESIGN)   # 1.739: shock at exit plane
ratio_separation = SEPARATION_PE_OVER_PB * ratio_design         # 3.13: separation rule of thumb

# The checks: if either fails, nothing downstream means anything.
assert ratio_full > ratio_choke, "Supply cannot choke the throat — no sonic flow."
assert ratio_full > ratio_shock_exit, \
    "At full charge a normal shock sits inside the divergent section — " \
    "raise tank pressure or lower the design Mach."


def _to_psig(ratio: float) -> float:
    """Tank pressure ratio P0/Pb -> gauge reading on the dial."""
    return ratio * P_AMBIENT_PSIA - P_AMBIENT_PSIA


# Expansion landmarks (all reported in gauge, i.e., what YOUR dial reads)
p0_perfect_psia  = ratio_design * P_AMBIENT_PSIA   # exit pressure == room
p0_perfect_psig  = _to_psig(ratio_design)
p_separation_psig = _to_psig(ratio_separation)
p_shock_exit_psig = _to_psig(ratio_shock_exit)
p_choke_psig     = _to_psig(ratio_choke)
mach_max_payable = mach_for_pressure_ratio(ratio_full)


def expansion_state(p_gauge_psi: float, tol_psi: float = 5.0) -> str:
    """Plume regime for a given gauge reading — used in Phase 5 to
    annotate each photo of the pressure sweep."""
    if p_gauge_psi < p_choke_psig:
        return "SUBSONIC (throat unchoked — no supersonic jet)"
    if p_gauge_psi < p_shock_exit_psig:
        return "NORMAL SHOCK INSIDE NOZZLE (throat choked, jet leaves subsonic)"
    d = p_gauge_psi - p0_perfect_psig
    if abs(d) <= tol_psi:
        return "~PERFECTLY EXPANDED (diamonds nearly vanish)"
    if d > 0:
        return "UNDERexpanded (strong diamonds)"
    if p_gauge_psi < p_separation_psig:
        return "OVERexpanded, SEPARATION RISK (shock may move into the nozzle)"
    return "OVERexpanded (oblique shocks fold in from the lip)"


# ----------------------------------------------------------------------
# BLOWDOWN SIMULATION — pressure vs. time for one run
# ----------------------------------------------------------------------
# Tank state: ideal gas, isothermal.  m = pV/RT ; choked mdot ~ p0,
# so dp/dt = -(p / tau):  exponential decay with time constant
#   tau = m_tank / mdot  (independent of pressure).
def simulate_blowdown(dt: float = 0.01, t_max: float = 120.0):
    """Euler-integrate tank pressure. Returns (times, p_gauge) lists."""
    p_abs = p0_full_psia * PSI                      # Pa
    times, gauges = [0.0], [P_MAX_PSIG]
    t = 0.0
    while t < t_max and p_abs > (P_IMAGING_FLOOR_PSIG * 0.5 + P_AMBIENT_PSIA) * PSI:
        m_tank = p_abs * TANK_VOLUME_M3 / (R_AIR * T_ROOM_K)
        mdot   = choked_mass_flow(p_abs, T_ROOM_K, A_throat_m2)
        m_tank -= mdot * dt
        p_abs   = m_tank * R_AIR * T_ROOM_K / TANK_VOLUME_M3
        t      += dt
        times.append(t)
        gauges.append(p_abs / PSI - P_AMBIENT_PSIA)
    return times, gauges


def time_to(gauges, times, target_psig):
    for t, p in zip(times, gauges):
        if p <= target_psig:
            return t
    return None


# ----------------------------------------------------------------------
# SPEC SHEET
# ----------------------------------------------------------------------
if __name__ == "__main__":
    times, gauges = simulate_blowdown()
    mdot_full = choked_mass_flow(p0_full_psia * PSI, T_ROOM_K, A_throat_m2)
    m_tank_full = p0_full_psia * PSI * TANK_VOLUME_M3 / (R_AIR * T_ROOM_K)

    t_perfect = time_to(gauges, times, p0_perfect_psig)
    t_floor   = time_to(gauges, times, P_IMAGING_FLOOR_PSIG)

    W = 66
    print("=" * W)
    print("MACH 2 CD NOZZLE — PHASE 0 SPEC SHEET".center(W))
    print("=" * W)

    print("\n-- GEOMETRY (the lathe sets the Mach number) --")
    print(f"  Design Mach number      : {MACH_DESIGN:.2f}")
    print(f"  Area ratio  A_e/A*      : {AR:.3f}")
    print(f"  Throat diameter         : {D_THROAT_IN:.3f} in  = {d_throat_m*1e3:.3f} mm")
    print(f"  Exit diameter           : {d_exit_m/0.0254:.3f} in  = {d_exit_m*1e3:.3f} mm")

    print("\n-- PRESSURE LADDER (gauge readings on YOUR dial) --")
    print(f"  Full charge             : {P_MAX_PSIG:.0f} psig  (P0/Pb = {ratio_full:.1f})")
    print(f"  Perfect expansion       : {p0_perfect_psig:.0f} psig  (P0/Pb = {ratio_design:.2f})")
    print(f"  Imaging floor (chosen)  : {P_IMAGING_FLOOR_PSIG:.0f} psig")
    print(f"  Separation risk (rule)  : {p_separation_psig:.1f} psig  (P0/Pb = {ratio_separation:.2f})")
    print(f"  Shock at exit plane     : {p_shock_exit_psig:.1f} psig  (P0/Pb = {ratio_shock_exit:.3f})")
    print(f"  Throat chokes           : {p_choke_psig:.1f} psig  (P0/Pb = {ratio_choke:.3f})")
    print(f"  Max fully-payable Mach  : {mach_max_payable:.2f}  (if you ever cut a hotter nozzle)")
    margin = P_IMAGING_FLOOR_PSIG - p_separation_psig
    print(f"  Imaging floor vs separation rule: {margin:+.1f} psi "
          f"({'above' if margin > 0 else 'BELOW'} the separation rule of thumb)")

    print("\n-- FLOW & RUN TIME --")
    print(f"  Mass flow, full charge  : {mdot_full*1e3:.1f} g/s  "
          f"(~{mdot_full / RHO_STD * M3S_TO_CFM:.0f} SCFM; the compressor refills 4.5 SCFM @ 90 psi)")
    print(f"  Air stored, full charge : {m_tank_full*1e3:.0f} g")
    print(f"  Decay time constant tau : {m_tank_full/mdot_full:.1f} s")
    print(f"  175 -> {p0_perfect_psig:.0f} psig (under -> perfect)   : "
          f"{t_perfect:.1f} s" if t_perfect else "  never reaches perfect expansion")
    print(f"  175 -> {P_IMAGING_FLOOR_PSIG:.0f} psig (usable imaging window): "
          f"{t_floor:.1f} s" if t_floor else "")

    print("\n-- EXPANSION REGIME vs GAUGE READING (Phase 5 photo labels) --")
    for pg in (175, 150, 125, 100, 75, 50, 25, 10):
        print(f"  {pg:>4d} psig : {expansion_state(pg)}")

    print("\n-- BLOWDOWN CURVE (every 5 s) --")
    for i, (t, p) in enumerate(zip(times, gauges)):
        if abs(t - round(t / 5.0) * 5.0) < 5e-3 and t <= 40:
            print(f"  t = {t:>5.1f} s : {p:>6.1f} psig   {expansion_state(p)}")

    # Optional plot — runs if matplotlib is installed, silent if not.
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        fig, ax = plt.subplots(figsize=(7, 4.5))
        ax.plot(times, gauges, lw=2)
        ax.axhline(p0_perfect_psig, ls="--", lw=1,
                   label=f"perfect expansion ({p0_perfect_psig:.0f} psig)")
        ax.axhline(P_IMAGING_FLOOR_PSIG, ls=":", lw=1,
                   label=f"imaging floor ({P_IMAGING_FLOOR_PSIG:.0f} psig)")
        ax.axhline(p_separation_psig, ls="-.", lw=1,
                   label=f"separation rule of thumb ({p_separation_psig:.0f} psig)")
        ax.set_xlabel("time (s)")
        ax.set_ylabel("tank pressure (psig)")
        ax.set_title(f"Predicted blowdown — {D_THROAT_IN}\" throat, 10 gal @ 175 psig")
        ax.legend()
        ax.grid(alpha=0.3)
        fig.tight_layout()
        fig.savefig("blowdown_curve.png", dpi=150)
        print("\n  [saved blowdown_curve.png]")
    except ImportError:
        pass
