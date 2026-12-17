# Choke ratio correction: convergent vs convergent-divergent nozzles

**Short version.** Early in the project I used a tank-to-room pressure ratio of $P_0/P_b = 1.893$ as the point where the nozzle chokes. That ratio belongs to a convergent-only nozzle. The Mach 2 nozzle in this project has a divergent section, and for its area ratio of 1.6875 the throat chokes at $P_0/P_b = 1.100$, which is 1.5 psig on the dial. A normal shock then sits inside the divergent section until the tank reaches 10.9 psig.

This file derives both cases step by step, explains how the error happened, and lists what changed in `sizing.py`. The design itself (area ratio, exit diameter, mass flow, run times, the 40 psig imaging window) was never affected.

---

## Contents

1. What went wrong
2. The three formulas used throughout
3. Convergent-only nozzle (where 1.893 is correct)
4. Convergent-divergent nozzle (the case this project needs)
5. Side-by-side comparison
6. How the CD choke ratio depends on area ratio
7. What this means for the rig
8. Other corrections from the same review
9. What changed in `sizing.py`

---

## 1. What went wrong

### The original claim

`sizing.py` computed the choking threshold as

```python
ratio_choke = p0_over_p(1.0)    # 1.893
```

and printed "Choking threshold: 13.1 psig (P0/Pb = 1.893)". The `assert` that guards the design, and the `expansion_state()` label "SUBSONIC (unchoked)" for anything below 13 psig, both used that number.

### Where 1.893 comes from

It is the isentropic pressure ratio evaluated at Mach 1:

$$\frac{P_0}{p^*}=\left(1+0.2\cdot 1^2\right)^{3.5}=1.893 \qquad\Longleftrightarrow\qquad \frac{p^*}{P_0}=0.528$$

Whenever the flow at any point reaches Mach 1, the static pressure at that point equals $0.528\,P_0$. The relation compares tank pressure to the pressure at the sonic point.

### The slip

In a convergent-only nozzle the sonic point is the exit plane, and the pressure there equals room pressure until the nozzle chokes. So tank-to-sonic-point and tank-to-room are the same ratio, 1.893.

In a CD nozzle the sonic point is the throat, upstream of a diverging section. Room pressure acts at the far end of that section. The pressure at the exit then depends on what the divergent section does to the subsonic flow, and that depends on the area ratio. I carried the convergent-only result over without making that distinction.

### Why it was not caught

- Earlier in the project the question "isn't it 0.58?" came up. That turned out to be the reciprocal (0.528 compared with 1.893), and it was settled. The deeper question of which two pressures the ratio compares was not revisited.
- The wrong threshold, 13.1 psig, sits far below the 40 psig imaging floor. The `assert` passed with plenty of room, and nothing in the printed output looked odd.
- The same figure appeared in chat explanations ("below 1.89 the flow stays subsonic everywhere"), which repeated the error in prose.

### How it was found

While building the interactive calculator I checked each regime boundary numerically against the area-Mach relation. The subsonic root of $A/A^*=1.6875$ gave a choke ratio of 1.100, which disagreed with 1.893 and prompted this review.

### What it affected

| Item | Status |
|---|---|
| "Choking threshold" line in the spec sheet | Wrong (13.1 psig; correct value 1.5 psig) |
| `expansion_state()` below 13 psig | Wrong label ("SUBSONIC"; correct label is a normal shock inside the nozzle between 1.5 and 10.9 psig) |
| `assert ratio_full > ratio_choke` | Guarded the wrong value |
| Chat statement "below 1.89 the flow stays subsonic everywhere" | Wrong for a CD nozzle |
| Area ratio, exit diameter, mass flow, stored air, time constant, run times | Unaffected |
| Perfect-expansion pressure (100.3 psig) | Unaffected |
| 40 psig imaging floor and the design itself | Unaffected |

---

## 2. The three formulas used throughout

For air, $\gamma = 1.4$, which simplifies the general isentropic relations:

| Quantity | General form | With $\gamma = 1.4$ |
|---|---|---|
| Pressure ratio | $\left(1+\frac{\gamma-1}{2}M^2\right)^{\gamma/(\gamma-1)}$ | $(1+0.2M^2)^{3.5}$ |
| Area ratio | $\frac{1}{M}\left[\frac{2}{\gamma+1}\left(1+\frac{\gamma-1}{2}M^2\right)\right]^{\frac{\gamma+1}{2(\gamma-1)}}$ | $\frac{1}{M}\left[\frac{1+0.2M^2}{1.2}\right]^{3}$ |
| Normal shock pressure jump | $1+\frac{2\gamma}{\gamma+1}(M_1^2-1)$ | $1+\frac{7}{6}(M_1^2-1)$ |

Exponent check: $\gamma/(\gamma-1)=1.4/0.4=3.5$ and $(\gamma+1)/(2(\gamma-1))=2.4/0.8=3$.

Symbols: $P_0$ is the tank pressure (absolute), $P_b$ is the room (back) pressure, $P_e$ is the static pressure at the nozzle exit, $A^*$ is the throat area, and $A$ is the local area.

---

## 3. Convergent-only nozzle (where 1.893 is correct)

The throat is the exit. The flow chokes when the exit reaches Mach 1.

### Step 1: Throat pressure at the sonic condition

$$\frac{p^*}{P_0}=\left(\frac{2}{\gamma+1}\right)^{\frac{\gamma}{\gamma-1}}$$

Plug in piece by piece:

- $\dfrac{2}{\gamma+1}=\dfrac{2}{2.4}=0.8333$
- exponent: $\dfrac{\gamma}{\gamma-1}=\dfrac{1.4}{0.4}=3.5$
- $0.8333^{3.5}=0.5283$

$$\frac{p^*}{P_0}=0.5283$$

### Step 2: Choke condition in terms of the room pressure

Before the nozzle chokes, the exit pressure equals room pressure: $P_e=P_b$. The nozzle reaches Mach 1 when $P_e=p^*$, so

$$\frac{P_0}{P_b}=\frac{1}{0.5283}=1.893$$

Cross-check from the other direction: $1.2^{3.5}=1.2^{3}\cdot\sqrt{1.2}=1.728\cdot1.0954=1.893$.

### Step 3: Convert to gauge

$$P_0=1.893\times14.7=27.83\ \text{psia}$$

$$P_{gauge}=27.83-14.7=13.13\ \text{psig}$$

### Step 4: Exit Mach number below the choke point

For $P_0/P_b<1.893$ the exit Mach number follows directly from the pressure ratio:

$$M_e=\sqrt{\frac{2}{\gamma-1}\left[\left(\frac{P_0}{P_b}\right)^{\frac{\gamma-1}{\gamma}}-1\right]}=\sqrt{5\left[\left(\frac{P_0}{P_b}\right)^{0.2857}-1\right]}$$

Check at the choke ratio: $1.893^{0.2857}=1.2$, so $M_e=\sqrt{5\,(1.2-1)}=\sqrt{1}=1$. ✓

**Result:** a convergent-only nozzle chokes at $P_0/P_b = 1.893$ (13.1 psig). No other ratios matter, and there is no shock regime.

---

## 4. Convergent-divergent nozzle (the case this project needs)

### The physical picture

Raise the tank pressure from zero and the nozzle passes through these stages:

1. **Venturi flow.** The air accelerates through the converging section, reaches its fastest point at the throat, and slows down again in the divergent section. The whole nozzle is subsonic, and the divergent section recovers pressure like a diffuser.
2. **First critical point.** The throat reaches Mach 1 while the divergent section is still subsonic. The throat is now choked, so mass flow stops rising with lower back pressure.
3. **Normal shock inside the divergent section.** Past the first critical point the flow accelerates to supersonic speed after the throat, then a normal shock returns it to subsonic before the exit. The shock sits closer to the exit as tank pressure rises.
4. **Second critical point.** The shock reaches the exit plane.
5. **Overexpanded jet.** The nozzle flows supersonic all the way to the exit. Exit pressure is below room pressure, and oblique shocks form at the lip.
6. **Third critical point (perfect expansion).** Exit pressure equals room pressure.
7. **Underexpanded jet.** Exit pressure exceeds room pressure, and an expansion fan forms at the lip.

The divergent section is what makes the first critical point so low. The subsonic diffuser raises the pressure on the way out, so the throat can reach Mach 1 while the exit still sits only slightly below tank pressure. The size of that effect is set by the area ratio.

### Step 1: Area ratio from the design Mach number

$$\frac{A_e}{A^*}=\frac{1}{M}\left[\frac{1+0.2M^2}{1.2}\right]^{3}$$

For $M=2$:

- $M^2=4$, so $1+0.2\cdot4=1.8$
- $\dfrac{1.8}{1.2}=1.5$
- $1.5^3=3.375$
- $\dfrac{3.375}{2}=1.6875$

$$\frac{A_e}{A^*}=1.6875$$

The same area ratio has a second solution on the subsonic branch of the curve, found next.

### Step 2: Exit Mach number on the subsonic branch

Setting $A/A^*=1.6875$ and solving for $M<1$ has no closed form, so the code uses bisection (`mach_subsonic_for_area_ratio`). The result:

$$M_{sub}=0.3722$$

Plug it back in as a check:

- $M^2=0.1385$
- $1+0.2\cdot0.1385=1.027706$
- $\dfrac{1.027706}{1.2}=0.856422$
- $0.856422^3=0.6281$
- $\dfrac{0.6281}{0.3722}=1.6876$ ✓ (matches 1.6875 to rounding)

This is the exit Mach number at the moment the throat first reaches Mach 1.

### Step 3: First critical point (throat chokes)

Apply the pressure-Mach relation at the exit Mach number from Step 2. With the nozzle fully subsonic apart from the sonic throat, the exit pressure equals room pressure.

$$\frac{P_0}{P_b}=\left(1+0.2\cdot0.3722^2\right)^{3.5}=1.027706^{3.5}$$

- $1.027706^3=1.0854$
- $\sqrt{1.027706}=1.0138$
- $1.0854\times1.0138=1.1004$

$$\frac{P_0}{P_b}=1.100$$

Convert to gauge:

- $1.1004\times14.7=16.18\ \text{psia}$
- $16.18-14.7=1.48\ \text{psig}$

### Step 4: Third critical point (perfect expansion)

The supersonic branch at $M=2$:

- $1.8^{3}=5.832$
- $\sqrt{1.8}=1.3416$
- $5.832\times1.3416=7.824$

$$\frac{P_0}{P_b}=7.824$$

Convert to gauge:

- $7.824\times14.7=115.0\ \text{psia}$
- $115.0-14.7=100.3\ \text{psig}$

### Step 5: Second critical point (normal shock at the exit plane)

At the exit plane with the nozzle running supersonic up to the shock, the pressure just upstream of the shock is $P_e=P_0/7.824$. The shock raises it to the room pressure.

Pressure jump across a normal shock at $M_1=2$:

- $M_1^2-1=3$
- $\dfrac{7}{6}\times3=3.5$
- $1+3.5=4.5$

$$\frac{p_2}{p_1}=4.5$$

The room pressure equals the pressure behind the shock, so $P_b=4.5\,P_e$:

$$\frac{P_0}{P_b}=\frac{7.824}{4.5}=1.739$$

Convert to gauge:

- $1.739\times14.7=25.56\ \text{psia}$
- $25.56-14.7=10.86\ \text{psig}$

### Step 6: Flow separation rule of thumb

An overexpanded nozzle tends to shed its flow from the wall once the exit pressure falls below about 40% of room pressure (the Summerfield criterion). This empirical rule marks where a real nozzle may behave differently from the ideal picture.

$$\frac{P_e}{P_b}=\frac{P_0/P_b}{7.824}<0.4\quad\Longrightarrow\quad\frac{P_0}{P_b}<0.4\times7.824=3.130$$

Convert to gauge:

- $3.130\times14.7=46.01\ \text{psia}$
- $46.01-14.7=31.31\ \text{psig}$

### Step 7: The regime map for this nozzle

| Tank gauge | $P_0/P_b$ | What the jet does |
|---|---|---|
| Above 100.3 psig | above 7.82 | Underexpanded: expansion fan at the lip, then oblique shocks |
| 31.3 to 100.3 psig | 3.13 to 7.82 | Overexpanded: oblique shocks fold in from the lip |
| 10.9 to 31.3 psig | 1.74 to 3.13 | Overexpanded with separation risk: the shock may move into the nozzle |
| 1.5 to 10.9 psig | 1.10 to 1.74 | Normal shock inside the divergent section, subsonic jet |
| Below 1.5 psig | below 1.10 | Subsonic throughout |

---

## 5. Side-by-side comparison

| | Convergent only | CD nozzle, $A/A^*=1.6875$ |
|---|---|---|
| Where choking happens | At the exit (the throat) | At the throat, with a subsonic diffuser downstream |
| Choke condition | $M_e=1$ | $M_{throat}=1$ and exit Mach on the subsonic branch of $A/A^*$ |
| Formula | $\left(\frac{\gamma+1}{2}\right)^{\gamma/(\gamma-1)}$ | $\left(1+0.2M_{sub}^2\right)^{3.5}$ with $M_{sub}$ from the area-Mach relation |
| $P_0/P_b$ at choke | 1.893 | 1.100 |
| Gauge at choke | 13.1 psig | 1.5 psig |
| Depends on | $\gamma$ only | $\gamma$ and area ratio |
| Shock-in-nozzle regime | None | 1.5 to 10.9 psig |
| Where 1.893 still shows up | Everywhere | Only as $P_0/p^*$, the ratio between tank and throat once choked |

---

## 6. How the CD choke ratio depends on area ratio

The choke ratio falls as the nozzle gets more divergent, because a longer diffuser recovers more pressure. All rows use $\gamma=1.4$ and 14.7 psia room pressure.

| Design Mach | $A_e/A^*$ | $M_{sub}$ | First critical $P_0/P_b$ | Gauge | Second critical $P_0/P_b$ | Gauge | Perfect expansion $P_0/P_b$ |
|---|---|---|---|---|---|---|---|
| 1.2 | 1.030 | 0.820 | 1.555 | 8.2 psig | 1.602 | 8.9 psig | 2.425 |
| 1.5 | 1.176 | 0.610 | 1.286 | 4.2 psig | 1.493 | 7.3 psig | 3.671 |
| **2.0** | **1.688** | **0.372** | **1.100** | **1.5 psig** | **1.739** | **10.9 psig** | **7.824** |
| 2.5 | 2.637 | 0.226 | 1.036 | 0.5 psig | 2.398 | 20.6 psig | 17.086 |
| 3.0 | 4.235 | 0.138 | 1.013 | 0.2 psig | 3.555 | 37.6 psig | 36.733 |

Limit check: as the area ratio approaches 1 the nozzle approaches a convergent-only shape, and the choke ratio rises toward 1.893. At $A/A^*=1.000001$ the code returns 1.8905. The approach is slow because $A/A^*$ changes with the square of $(1-M)$ near Mach 1.

---

## 7. What this means for the rig

Setup: 10 gal tank, 175 psig maximum, 0.125 in throat, Mach 2 design, 14.7 psia room pressure.

- **Design unchanged.** Area ratio 1.6875, exit diameter 4.124 mm, perfect expansion at 100.3 psig.
- **Imaging window unchanged.** The run starts underexpanded at 175 psig, passes perfect expansion near 12 s, and reaches the 40 psig floor near 30 s.
- **Margin above separation.** The 40 psig floor sits 8.7 psi above the 31.3 psig separation rule of thumb. The window stays in the clean overexpanded regime. A different, lower floor would be the point at which the rule of thumb starts to matter.
- **The shock-in-nozzle band is below the window.** It spans 1.5 to 10.9 psig, which the isothermal model reaches only after the imaging window has closed.
- **Real tanks cool during blowdown.** The measured pressure will fall faster than the isothermal curve, so every pressure-to-time conversion above is slightly optimistic.

---

## 8. Other corrections from the same review

### Air flow in SCFM

Earlier chat estimates said roughly 25 SCFM at full charge. The correct conversion from the choked mass flow of 24.45 g/s:

- $\dot m = 0.02445\ \text{kg/s}$
- Standard air density at 14.7 psia and 68 °F: $\rho_{std}=1.2044\ \text{kg/m}^3$
- Volume flow: $\dfrac{0.02445}{1.2044}=0.02030\ \text{m}^3/\text{s}$
- Convert with $1\ \text{m}^3/\text{s}=2118.88\ \text{CFM}$: $0.02030\times2118.88=43.0\ \text{SCFM}$

The nozzle uses about 43 SCFM at full charge, roughly ten times what the compressor refills (4.5 SCFM at 90 psi). The run is a pure blowdown from stored air. The hose and gauge conclusions from earlier still hold.

### Statement about subsonic flow

The earlier statement "below 1.89 the flow stays subsonic everywhere" is correct only for a convergent-only nozzle. For this nozzle the flow is subsonic everywhere only below 1.10 (1.5 psig). Between 1.10 and 1.74 the throat is sonic and a normal shock sits inside the divergent section.

---

## 9. What changed in `sizing.py`

### Code changes

| Area | Before | After |
|---|---|---|
| Module docstring | No mention of CD thresholds | Paragraph on the corrected thresholds and a pointer to this file |
| `p0_over_p` docstring | "p0_over_p(1) = 1.893 (choking)" | States that 1.893 is the tank-to-throat ratio once choked |
| New constant | none | `SEPARATION_PE_OVER_PB = 0.4` (Summerfield rule) |
| New function | none | `mach_subsonic_for_area_ratio(ar)`, bisection on the subsonic branch |
| New function | none | `normal_shock_p2_over_p1(M1)` |
| `ratio_choke` | `p0_over_p(1.0)` = 1.893 | `p0_over_p(M_sub_exit)` = 1.100 |
| New ratios | none | `ratio_shock_exit` = 1.739, `ratio_separation` = 3.130 |
| Assertions | Full charge exceeds 1.893 | Full charge exceeds 1.100, and exceeds 1.739 (no normal shock at full charge) |
| Landmarks | `p_choke_psig` only | Added `p_shock_exit_psig`, `p_separation_psig`, helper `_to_psig()` |
| `expansion_state()` | Four labels | Added "NORMAL SHOCK INSIDE NOZZLE" and "OVERexpanded, SEPARATION RISK" |
| Spec sheet ladder | One choke line | Separation, shock-at-exit, and choke lines, plus the margin between the imaging floor and the separation rule |
| Spec sheet flow | g/s only | g/s plus SCFM and the compressor refill rate |
| Plot | Perfect expansion and imaging floor lines | Added the separation rule line |

The blowdown model, geometry, mass flow function, and hardware inputs are unchanged.

### Spec sheet output before and after

| Line | Before | After |
|---|---|---|
| Choking threshold | 13.1 psig (1.893) | 1.5 psig (1.100) |
| Shock at exit plane | not shown | 10.9 psig (1.739) |
| Separation rule | not shown | 31.3 psig (3.13) |
| Label at 25 psig | OVERexpanded (oblique shocks fold in from the lip) | OVERexpanded, SEPARATION RISK (shock may move into the nozzle) |
| Label at 10 psig | SUBSONIC (unchoked, no supersonic jet) | NORMAL SHOCK INSIDE NOZZLE (throat choked, jet leaves subsonic) |
| Mass flow, full charge | 24.5 g/s | 24.5 g/s (~43 SCFM) |
| Time to 100 psig | 12.0 s | 12.0 s |
| Time to 40 psig | 29.9 s | 29.9 s |

### Verify it yourself

```python
import sizing as s

print(f"first critical : {s.ratio_choke:.4f}  ->  {s.p_choke_psig:.2f} psig")
print(f"second critical: {s.ratio_shock_exit:.4f}  ->  {s.p_shock_exit_psig:.2f} psig")
print(f"separation rule: {s.ratio_separation:.4f}  ->  {s.p_separation_psig:.2f} psig")
print(f"perfect expand : {s.ratio_design:.4f}  ->  {s.p0_perfect_psig:.2f} psig")
print(f"exit Mach when throat just chokes: {s.M_sub_exit:.4f}")
```

Expected output:

```
first critical : 1.1004  ->  1.48 psig
second critical: 1.7388  ->  10.86 psig
separation rule: 3.1298  ->  31.31 psig
perfect expand : 7.8244  ->  100.32 psig
exit Mach when throat just chokes: 0.3722
```

---

## Sources and limits

- Relations follow Anderson, *Modern Compressible Flow* (3rd ed.), Ch. 3 to 5: isentropic flow, area-Mach relation, normal shock relations, and nozzle operating regimes.
- All results assume steady, one-dimensional, isentropic flow of a calorically perfect gas ($\gamma=1.4$). Boundary layers and friction are ignored.
- The separation pressure is an empirical rule of thumb (Summerfield criterion). Real separation depends on nozzle contour and wall conditions.
- The blowdown model treats the tank air as isothermal. Real tanks cool during discharge, so measured pressure falls faster than the model predicts.
