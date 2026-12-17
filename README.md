# Schlieren nozzle sizing

Sizing tools for a 3D-printed Mach 2 convergent-divergent nozzle that feeds a single-mirror schlieren imaging rig. The nozzle runs off a shop air compressor, so the tools work out the nozzle geometry, the pressure levels where the jet changes behavior, and how long one tank of air lasts.

**Live calculator:** https://zubin-kamlani.github.io/schlieren-nozzle-sizing/

## What is in this repo

| File | What it does |
|---|---|
| `index.html` | Interactive calculator. Enter tank volume, max pressure, throat diameter, and design Mach number. It returns the exit diameter, the pressure thresholds, mass flow, and run time, with a pressure-versus-time chart and a step-by-step math section. It runs in the browser with no install. |
| `sizing.py` | Python version of the same physics, set up for this rig. Prints a spec sheet and saves the blowdown plot. |
| `choke-ratio-correction.md` | Derivations for convergent and convergent-divergent nozzles, plus a write-up of a choke-ratio error found in the first version and how it was corrected. |
| `blowdown_curve.png` | Predicted tank pressure against time for one run. |

## Results for this rig

Setup: 10 gal tank, 175 psig maximum, 0.125 in throat, Mach 2 design, 14.7 psia room pressure.

| Quantity | Value |
|---|---|
| Area ratio A<sub>e</sub>/A* | 1.6875 |
| Exit diameter | 0.162 in (4.12 mm) |
| Mass flow at full charge | about 24 g/s (about 43 SCFM) |
| Air stored at full charge | about 590 g |
| Perfect expansion | 100.3 psig, reached about 12 s into the run |
| Usable imaging window | 175 to 40 psig, about 30 s |
| Highest Mach the tank can fully expand | 2.32 |

What the jet does at each tank pressure:

| Tank gauge | Jet behavior |
|---|---|
| Above 100.3 psig | Underexpanded: expansion fan at the lip, then oblique shocks |
| 31.3 to 100.3 psig | Overexpanded: oblique shocks fold in from the lip |
| 10.9 to 31.3 psig | Overexpanded with separation risk (empirical rule of thumb) |
| 1.5 to 10.9 psig | Normal shock inside the divergent section |
| Below 1.5 psig | Subsonic throughout |

## Run the script

```
python sizing.py
```

It needs Python 3. If matplotlib is installed it also writes `blowdown_curve.png`. The hardware inputs sit in one block near the top of the file.

## Model assumptions

- Steady, one-dimensional, isentropic flow of air (gamma = 1.4). Boundary layers and friction are ignored.
- The tank air stays at room temperature while it drains. A real blowdown cools the tank, so measured pressure will fall faster than the predicted curve. Comparing the two is part of the project.
- The separation threshold uses the Summerfield rule of thumb: flow tends to detach once exit pressure falls below about 40% of room pressure.

## Status

Sizing is complete and the rig is in the build phase. Measured blowdown curves and schlieren images will be added and compared against these predictions.

## Reference

Anderson, *Modern Compressible Flow*, 3rd ed., chapters 3 to 5.

Built by Zubin Kamlani, mechanical engineering at UT Austin, with assistance from Claude.
