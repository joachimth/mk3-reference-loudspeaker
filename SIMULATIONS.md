# Simulations

This file tracks simulation work and assumptions for the Mk3 Reference Loudspeaker.

---

# Important Note

The simulations so far are simplified design-direction estimates, not final measured data. They are intended to guide design choices before CAD, prototyping and measurements.

Final crossover and DSP decisions must be based on real measurements in the finished cabinet.

Version-controlled, assumption-headed scripts and their plots now live in
[`simulations/`](simulations/) (`bass_alignment_maxspl.py`, `bass_volume_compare.py`,
`vertical_lobing.py`, `directivity_estimate.py`, `crossover_simulation.py`,
`system_response.py`, `polar_response.py`, `vertical_polar_map.py`,
`system_response_realistic.py`, `spinorama_estimate.py`,
`crossover_optimization.py`, `tweeter_comparison.py`); parametric
OpenSCAD geometry lives in [`cad/`](cad/) (waveguide + cabinet).

### Current design scripts

The following scripts document the current SB26STAC / 1100 Hz design and the
tweeter selection analysis:

- `system_response_realistic.py` — realistic system response using actual
  digitized datasheet frequency-response curves, baffle step, waveguide loading
  and LR4 crossovers.
- `spinorama_estimate.py` — spinorama estimate (on-axis, listening window,
  early reflections, sound power, DI, PIR) using real datasheet curves.
- `crossover_optimization.py` — systematic crossover-frequency sweep for
  the SB26STAC scoring Fs margin, excursion headroom, directivity match,
  vertical lobing ripple and system-sum flatness. Confirms 1100 Hz as optimal.
- `tweeter_comparison.py` — tweeter selection analysis (excursion,
  distortion, sensitivity) documenting why the SB26STAC was chosen.
- `system_response_inroom.py` — four-stage progression: anechoic (pre-DSP)
  → in-room (average living room 4.5×4×2.4m, room gain + HF absorption)
  → level-corrected (normalized @500 Hz) → post-DSP (EQ toward Harman
  in-room target, 1/3 octave PEQ simulation). Uses v9 drivers: 2× GRS
  12SW-4HE, ScanSpeak 18W/4424G00, SB26STAC-C000-4. Output:
  `plots/system_response_inroom.png`, `csv/system_response_inroom.csv`.

---

# In-Room Response Simulation

## Model (added July 6, 2026)

The in-room simulation (`system_response_inroom.py`) extends the anechoic
system response with a room acoustics model and DSP correction simulation.

### Room model — average living room

- Dimensions: 4.5 × 4.0 × 2.4 m (V = 43.2 m³) — typical Danish stue
- RT60 ≈ 0.4 s (furnished room with carpet, curtains, sofa)
- Schroeder frequency: ~192 Hz
- Room gain: +6 dB/octave below f_schroeder, capped at +9 dB
  (3 boundary surfaces + modal density boost)
- HF absorption: −1.5 dB/octave above 5 kHz, capped at −3 dB
  (furnishings, carpet, curtains)

### Harman in-room target curve

- Flat 100 Hz – 1 kHz (0 dB reference)
- Bass shelf: +3.5 dB below 100 Hz (second-order transition)
- HF tilt: −1 dB/octave above 1 kHz

### DSP simulation

- Uses optimized DSP gains (woofer 0 dB (unity), mid −4.0 dB, tweeter −9.0 dB)
- Optimized for in-room response vs Harman target curve
- Simulates ~10 PEQ bands at 1/3 octave resolution
- DSP correction range: ±1.4 dB (smoothed, 1/3 octave)
- Residual deviation from target: ±0.3 dB (500 Hz – 10 kHz)

### Results

| Stage | Ripple 200–15k | Ripple 500–10k | @100 Hz | @500 Hz | @2 kHz | @10 kHz |
|---|---|---|---|---|---|---|
| Anechoic (pre-DSP) | 3.7 dB | 2.8 dB | 83.4 | 86.8 | 84.5 | 85.1 |
| In-room | 4.5 dB | 3.7 dB | 89.0 | 86.8 | 84.5 | 83.6 |
| Level-corrected | 4.5 dB | 3.7 dB | 2.2 | 0.0 | −2.3 | −3.2 |
| Post-DSP | 4.8 dB | 3.5 dB | 1.7 | 0.1 | −1.0 | −3.3 |

Post-DSP deviation from Harman target: ±0.3 dB (500 Hz – 10 kHz).
The 4.8 dB ripple 200–15k is the intentional bass shelf + HF tilt, not ripple.

### Target comparison: Harman vs BBC-style

A second target curve (BBC-style) was optimized with its own gain set:

| Target | Woofer | Mid | Tweeter | W-M | M-T | Pre-EQ RMS | Post-DSP residual |
|---|---|---|---|---|---|---|---|
| Harman | 0.0 dB | −4.0 dB | −9.0 dB | 4.0 dB | 5.0 dB | 0.62 dB | ±0.3 dB |
| BBC-style | 0.0 dB | −3.0 dB | −8.0 dB | 3.0 dB | 5.0 dB | 0.61 dB | ±0.3 dB |

BBC target: −2 dB presence dip at 2 kHz, +2 dB bass shelf below 120 Hz,
−0.8 dB/octave HF tilt above 3 kHz. Both targets achievable with ±1.6 dB
DSP correction. M-T spread is 5.0 dB for both; only W-M differs (BBC
needs 1 dB less due to the presence dip lowering the mid region).

---

# Bass Simulations

## Current assumption

- 2 x GRS 12SW-4HE
- Sealed cabinet, ~93.5 L net (volume under the divider plate, DD-019)
- Fs 22 Hz
- Vas 80.4 L per driver (160.8 L combined)
- Qts 0.43
- Xmax 12.5 mm (manufacturer's figure), Sd 504 cm²

## Current estimate

- Sealed Fc ~36 Hz, Qtc ~0.71
- Linkwitz Transform target: Fc 36.3 → 28 Hz, Qtc 0.71 → 0.707
- Max SPL @ 30 Hz: +16 dB over the previous 8SW design
- Displacement: ~1260 cm³ one way for the pair (2 × 504 cm² × 12.5 mm)

## Interpretation

This is a low-Q sealed alignment with a Linkwitz Transform to 28 Hz / 0.707. The
12SW's large Sd and high Xmax give substantially more low-frequency headroom than
the previous 8SW.

---

# Cabinet Width and Roundover Simulations

Variants explored:

- 270 mm front
- 280 mm front
- 300 mm front
- 320 mm front
- 340 mm front
- R20-R70 roundovers

## Current conclusion

320 mm front width with R19 vertical front roundovers is the current v9 cabinet (see `cad/cabinet.scad`). The two opposed 12SW-4HE woofers are 148 mm deep behind the flange (manufacturer's drawing) and reach 126 mm past the inside of each 22 mm side panel. That leaves ~24 mm between the magnets at 276 mm inside; at 300 mm outside only ~4 mm was left
([DD-019](DESIGN_DECISIONS.md)).

---

# Waveguide and Crossover Simulations

Variants explored:

- ~212 to ~240 mm waveguide mouths
- 1100-1600 Hz mid/tweeter crossover region
- 140-157 mm c-c spacing

## Current conclusion

The strongest improvement comes from:

- Lower mid/tweeter crossover
- Shorter c-c spacing
- Smooth baffle/waveguide integration

The custom SB26STAC waveguide with approx. 1100 Hz LR4 and 165 mm c-c (DD-016) is the current best simplified candidate.

---

# Spinorama-style Curves

Curves to maintain:

- On-axis
- Listening window
- Early reflections estimate
- Sound power estimate
- Predicted in-room estimate
- Directivity Index

---

# Simulation Tasks

- [x] Recreate all current Python simulations in version-controlled scripts
- [x] Add assumptions at top of each script
- [x] Export plots to `simulations/plots/` (CI auto-commits on every push)
- [x] Export CSV data to `simulations/csv/` (crossover, system, spinorama, polar, vertical)
- [x] Create a comparison table for all design versions (`design_versions_comparison.py` → `design_versions.md` + `csv/design_versions.csv`)
- [ ] Validate against actual measurements (blocked: prototype not yet built)
