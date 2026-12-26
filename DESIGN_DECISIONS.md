# Design Decisions

This file documents the important design decisions and the reasoning behind them.

---

# DD-001 - Use active DSP

## Decision

The loudspeaker will be an active DSP-controlled 3-way system.

## Reasoning

Active DSP allows:

- Accurate crossover slopes
- Driver delay correction
- Low-frequency EQ
- Baffle/waveguide correction
- Multiple target curves
- Easier iteration after measurements

## Consequence

The design depends on DSP and individual amplifier channels. A passive crossover is not currently part of the design goal.

---

# DD-002 - Use sealed bass alignment

## Decision

The bass system will be sealed.

## Reasoning

A sealed alignment offers:

- No port noise
- Easier integration with room gain
- Predictable roll-off
- Lower group delay than heavily tuned reflex systems
- Easy DSP extension

## Consequence

The system requires more amplifier power and excursion than a reflex design for the same SPL at very low frequencies.

---

# DD-003 - Use side-mounted push-push woofers

## Decision

Use two side-mounted woofers in a push-push configuration.

## Reasoning

Push-push placement reduces cabinet reaction forces and vibration. Side mounting also keeps the front baffle clear for the midrange and waveguide.

## Consequence

Woofer placement, wiring and mechanical coupling must be carefully planned.

---

# DD-004 - Select GRS 8SW-4HE-8 woofers (superseded by DD-015)

## Decision

Use 2 x GRS 8SW-4HE-8 per loudspeaker.

**Superseded in v8 by DD-015** (GRS 12SW-4HE). Retained for historical reference.

## Reasoning

The GRS woofer has:

- Low Fs
- Useful excursion
- Good fit for approx. 64-70 L sealed volume when used as a pair
- Attractive cost/performance ratio

## Consequence

Two 4-ohm woofers should normally be wired in series for an 8-ohm load unless the amplifier is explicitly stable into 2 ohms.

---

# DD-005 - Select ScanSpeak 15W/4434G00 midrange

## Decision

Use ScanSpeak 15W/4434G00 as the midrange driver.

## Reasoning

The 15W size offers a useful balance between:

- Low enough frequency range to meet the woofers around 150 Hz
- Small enough radiating diameter to match a waveguide around 1.1-1.6 kHz
- Good expected distortion performance

## Consequence

The vertical c-c spacing to the tweeter/waveguide remains a critical design constraint.

---

# DD-007 - Select 300 mm cabinet width

> Superseded: the cabinet is 320 mm wide (DD-017, DD-019).

## Decision

Use a 300 mm wide front baffle.

## Reasoning

The 300 mm width is the best current compromise between:

- Directivity
- Diffraction
- Practical waveguide integration
- Visual proportions
- Cabinet volume

280 mm was attractive but more mechanically constrained. Wider cabinets offered only small simulated improvements and increased size.

---

# DD-008 - Use R50 vertical front roundovers

> Superseded: the roundovers are R19 (DD-017).

## Decision

Use approx. R50 mm vertical front edge roundovers.

## Reasoning

The simulations suggested that larger roundovers reduce diffraction ripple and smooth the off-axis response.

## Consequence

The cabinet front construction must support a large radius, possibly through laminated/machined corner pieces or thick front edge stock.

---

# DD-009 - Retain ~212 mm waveguide mouth rather than larger WG230

## Decision

Keep the current direction around a ~212 mm waveguide mouth.

## Reasoning

The simplified directivity comparison suggested that larger waveguides did not provide enough benefit compared with the gains from lower crossover frequency and shorter c-c spacing.

## Consequence

Waveguide refinement should focus on profile, mouth termination, throat geometry and physical integration rather than simply increasing mouth size.

---

# DD-011 - Target 140 mm mid/tweeter c-c spacing

## Decision

Target 140 mm center-to-center spacing between waveguide/tweeter and midrange.

## Reasoning

Shorter c-c spacing reduces vertical lobing around the mid/tweeter crossover.

## Consequence

The front layout becomes mechanically tight. The waveguide flange and midrange recess must be designed together.

## Caveat (review)

The geometric minimum c-c is ~145-160 mm: the 15W frame is ~Ø149 (half ~74.5 mm)
and a waveguide flange is ~140-150 mm tall (half ~70-75 mm), so 140 mm is only
achievable with a deliberately compact / bottom-trimmed ("D-shaped") flange. The
lobing analysis (`simulations/vertical_lobing.py`) shows ~155-160 mm crossed near
the waveguide control limit is still clean vertically, so treat **~150-160 mm** as
the realistic target and set the final value from the actual waveguide flange + mid
recess in CAD rather than over-committing to 140 mm.

---

# DD-013 - Select SB Acoustics SB26STAC-C000-4 tweeter

## Decision

Use SB Acoustics SB26STAC-C000-4 as the tweeter.

## Reasoning

The SB26STAC-C000-4 conventional dome tweeter is selected for its acoustic
advantages:

- **Fs 750 Hz gives 350 Hz margin at the 1100 Hz crossover** — a comfortable
  margin that requires no distortion-test gate before committing to the
  crossover frequency.
- **0.6 mm Xmax gives +8.1 dB excursion headroom** at 1100 Hz, substantially more
  maximum SPL capability near the crossover.
- **91.5 dB sensitivity is a better match to the 15W/4434G00's 89.7 dB** — only
  -1.8 dB of DSP pad is needed. This reduces wasted amplifier power and the
  thermal/level mismatch.
- **No horn loading** — the SB26STAC is a conventional dome used in a custom
  waveguide rather than a horn-loaded tweeter. The waveguide provides directivity
  control without relying on the driver's built-in horn.

The selection analysis comparing the SB26STAC against the earlier horn-dome
candidate is documented in `docs/SB26STAC-C000-4_analysis.md`.

## Consequence

A waveguide model (`cad/waveguide.scad`) is required with a throat sized for the
SB26STAC dome and surround (28 mm) and no horn loading. The crossover is set at
1100 Hz (see DD-014).

---

# DD-014 - Target 1100 Hz LR4 mid/tweeter crossover

## Decision

Use 1100 Hz LR4 acoustic crossover as the mid/tweeter target.

## Reasoning

The SB26STAC-C000-4's Fs of 750 Hz gives a comfortable 350 Hz margin at 1100 Hz.
The crossover optimization sweep (`simulations/mk3_crossover_optimization.py`)
confirms 1100 Hz as optimal, scoring 8.1 across Fs margin, excursion headroom,
directivity match, vertical lobing, and system sum flatness. The 1100 Hz point
sits below the broadside null (1147 Hz for 150 mm c-c) so the null is outside the
active crossover band, and the LR4 rolloff suppresses it almost entirely (under
0.7 dB ripple at ±15°).

Because the Fs margin is comfortable, no distortion-test gate is required before
committing to 1100 Hz.

## Consequence

The midrange low-pass and tweeter high-pass are both 1100 Hz LR4.

---

# DD-015 - Upgrade woofer to GRS 12SW-4HE

> Volume, woofer cutout and magnet gap are superseded by DD-019.

## Decision

Replace the GRS 8SW-4HE-8 (8") with the **GRS 12SW-4HE (12" high excursion)** as
the push-push woofer, 2 per enclosure. Sealed alignment retained; bass volume
increased to ~75 L under the divider plate.

## Reasoning

The 12SW-4HE offers a substantial low-frequency performance improvement over the
8SW while keeping the push-push, sealed, DSP-controlled architecture:

- **Fs 22 Hz** (vs 48 Hz) — much deeper native bass extension
- **Xmax 12.5 mm Klippel-verified** (vs 4.5 mm) — 2.8× more linear excursion
- **Sd 504 cm²** (vs 220 cm²) — 2.3× more radiating area
- **Displacement 12.6 cm³** per pair (vs 2.0 cm³) — 6.3× more, giving **+16 dB
  max SPL @ 30 Hz** over the previous design
- **Bl 16.2 Tm** (vs 10.5) — stronger motor
- **Vas 80.4 L** per driver (vs 28 L) — suits a ~75 L sealed chamber
- **Qts 0.43** (vs 0.38) — works well with a Linkwitz Transform to 0.707
- Cost increase is modest: ~€75 vs ~€45 per driver

The push-push configuration, side mounting, sealed alignment, and 150 Hz LR4
bass/mid crossover are all retained. Only the woofer driver and bass volume change.

## Consequence

- **Bass volume:** ~75 L under the divider plate (was ~69 L total).
- **Sealed alignment:** Fc ~39 Hz, Qtc ~0.76 (was ~34.5 Hz / 0.62).
- **Linkwitz Transform:** Fc 39.0 → 28 Hz, Qtc 0.76 → 0.707 (was 47.2 → 28 Hz,
  0.63 → 0.707).
- **Woofer cutout:** 284 mm (was 185 mm) — larger side-panel cutout.
- **Opposed magnet clearance:** only ~4 mm at 276 mm internal width (vs ~22 mm
  for the 8SW). The coupling block (h=20 mm, r=55 mm) and basket profile must be
  verified against a physical 12SW before committing the cabinet.
- **Sensitivity:** 84.5 dB (vs 85.0) — slightly more amplifier power needed, but
  the displacement advantage dominates at low frequencies.
- **Power handling:** 250 W (vs 100 W) — higher thermal capacity.
- DD-004 (8SW selection) is superseded; the 8SW remains in the repo as a
  historical comparison driver.

# DD-016 - ScanSpeak 18W/4424G00 midrange, mid-over-waveguide layout

> The bass volume (~65 L) is superseded by DD-019.

## Decision

Replace the ScanSpeak 15W/4434G00 midrange with the **ScanSpeak 18W/4424G00**
(Discovery, 18 cm, 4 Ω), and flip the front layout: the midrange moves to the
**top** of the baffle, the waveguide/tweeter sits **below** it, and the
full-width tilted divider plate runs **between** them (sealed mid chamber
above, bass volume below). Mid/tweeter c-c becomes 165 mm.

## Reasoning

- **Chamber volumes finally close.** With the old tweeter-on-top layout the
  divider had to sit below the midrange at ~2/3 height, leaving only ~45 L
  net for the bass (target 75 L) while the mid chamber ballooned to ~31 L.
  With the mid on top, the divider rises to ~900 mm: bass grows to **~65 L
  net** (predicted Qtc ~0.80 / Fc ~41 Hz, workable with the Linkwitz
  Transform) and the mid chamber shrinks to **~11 L net** — right at the
  18W's official closed-box recommendation (13 L), predicted Qtc ~0.68 /
  Fc ~88 Hz, comfortably below the 150 Hz LR4 highpass.
- **Driver match.** 91 dB sensitivity is within 0.5 dB of the SB26STAC
  (vs 1.5 dB for the 15W); Sd 137 cm² (vs 80) gives more headroom at the
  150 Hz highpass; Xmax ±2.8 mm is adequate above 150 Hz.
- **Documented dimensions.** The 18W drawing (assets/datasheets/
  18W-4424G00.pdf) is fully dimensioned: Ø179.2 faceplate, Ø144.3 cutout,
  Ø167 BCD (6×Ø5.3), 72.2 mm depth — modeled parametrically in
  `cad/midrange.scad`, which `cad/cabinet.scad` imports directly.

## Consequence

- Mid/tweeter c-c grows from 150 to **165 mm** — the physical minimum with
  the Ø179.2 faceplate and the 143 mm waveguide flange both flush-recessed.
  At 1100 Hz (λ ≈ 312 mm) this is ~0.53 λ: vertical lobing must be
  re-checked in simulation/measurement, and the crossover may need to move
  down or the c-c tightened by surface-mounting one part (DD-011's 140 mm
  target is formally superseded).
- The tweeter/waveguide moves off the top of the baffle (~805 mm axis
  height at default parameters) — listening axis height must be revisited.
- The waveguide body now hangs in the bass volume; its flange must be
  gasketed against the baffle recess to keep the bass chamber sealed.
- The 18 cm cone narrows earlier than the 15 cm at the top of the mid band;
  the 1100 Hz LR4 must be re-validated against measured directivity.
- 15W/4434G00 files remain in the repo as historical reference.

# DD-017 - 200 Hz BW4 bass/mid crossover + 320 mm cabinet width (v9)

> The depth and the magnet clearances are superseded by DD-019.

## Decision

1. Change the bass/mid crossover from **150 Hz LR4** to **200 Hz BW4**
   (Butterworth 4th order). The mid/tweeter crossover remains 1100 Hz LR4.
2. Increase cabinet width from **300 mm to 320 mm** (external), depth to
   380 mm, height to 1180 mm. Front roundovers revised from R50 to R19.
3. Rebalance DSP gains to **W0/M-4/T-9** (woofer at 0 dB unity, mid -4 dB,
   tweeter -9 dB) — pad down from unity rather than boosting the woofer.

## Reasoning

- **Crossover:** Simulation (`simulations/crossover_woofer_mid.py`) showed a
  response dip at the woofer rolloff with 150 Hz LR4 slopes. Raising the
  crossover to 200 Hz and switching to BW4 (−3 dB at Fc vs −6 dB for LR4)
  fills the dip and produces a flatter summed response. The 18W/4424G00
  has adequate excursion headroom above 200 Hz (Xmax ±2.8 mm, Fs 49 Hz).
- **Cabinet width:** The 300 mm cabinet (276 mm internal) left only ~4 mm
  clearance between opposed GRS 12SW-4HE magnets. Increasing to 320 mm
  provides a safer margin while remaining a reasonable proportion.
- **Gains:** Joachim's insight — pad the more sensitive channels down from
  unity rather than boosting the woofer. This avoids wasting amplifier
  headroom and keeps the woofer channel at 0 dB. DSP correction reduced
  from ±6 dB to approximately ±1.3 dB.

## Consequence

- DSP files: `dsp-configs/minidsp-files/` (the XML file first written for this
  decision, `mk3-v9-200-1100-bw4-lr4.xml`, had no tweeter high-pass and is withdrawn)
- Baffle step per-driver: side woofers D/2 = 190 mm, front mid/tweeter
  W/2 = 160 mm (from `simulations/cabinet_params.py`)
- DD-007 (300 mm cabinet width) and DD-008 (R50 roundovers) are superseded
  for the current design; retained as historical record.
- DD-014 (1100 Hz LR4 mid/tweeter) remains in effect.

---

# DD-018 - DSP files from one tested generator, 18 Hz BW2 for the woofers

> The box the transform starts from (~65 L, 41 Hz, Q 0.80) is superseded by DD-019: ~93.5 L, 36.3 Hz, Q 0.71.

## Decision

The XML files in `dsp-configs/` are withdrawn. The filters are written by
`dsp-configs/generate_minidsp.py` as text for the plug-in's crossover block, for the
miniDSP 4×10 HD (96 kHz) and the older 2×4 (48 kHz). The woofers' protective
high-pass is 18 Hz **BW2**. The Linkwitz transform starts from the calculated
~65 L box of DD-016 (41 Hz, Q 0.80). No delay is stated.

## Reasoning

- Two of the XML files had no high-pass on the tweeter: the generator skipped a
  filter type it did not know. The new one refuses it, and a test reads the files.
- The documents gave the 18 Hz filter as LR4, LR2 and BW2. BW2 costs 3 dB at 18 Hz
  where the others cost 6 dB, with less group delay than LR4. It protects less far
  below 18 Hz.
- The delays in the documents contradicted each other, and none was measured.

## Consequence

- The files have not been tried in a miniDSP. The first check is the tweeter
  output's high-pass, with the tweeter not connected.
- All outputs are turned down alike, so that the transform's bass lift does not clip.
- When the finished box is measured, the files are written again with its values.

---

# DD-019 - One cabinet: 320 × 420 × 1180 mm

## Decision

The cabinet is **320 mm wide, 420 mm deep and 1180 mm high** outside, in 22 mm
birch plywood with R19 front roundovers. The width is the project owner's choice.
Drawings, CAD, simulations, DSP files and documents all use it. The net bass volume
is ~93.5 L and the net midrange chamber ~11 L, as calculated by `cad/cabinet.scad`.

## Reasoning

- The CAD and the drawings were 300 × 420 mm, the documents 320 × 380 mm. A
  cabinet cut from one would not have matched the filters made for the other.
- **Width:** the GRS 12SW-4HE is 148 mm deep behind its flange. At 300 mm the
  magnets are ~4 mm apart, at 320 mm ~24 mm, which leaves room for tolerances and
  for the coupling block.
- **Depth and height** are kept from the CAD. They give ~93.5 L net, where the two
  woofers reach Qtc ~0.71 and Fc ~36 Hz by datasheet values, so the Linkwitz
  transform mainly moves the frequency and lifts less than from a smaller box.
- **Height** also carries the driver positions: the tweeter's centre stands ~900 mm above
  the floor, close to a seated ear.
- **Woofer hole:** Ø282 mm with a Ø295 mm bolt circle, from the manufacturer's
  drawing.

## Consequence

- Drawings, models and cut lists in releases up to cad-r38 must not be used, nor
  the DSP files in them.
- `cad/cabinet_v2.scad` and the 12 mm cut plan are withdrawn. `baffel_insert_1.scad`
  does not fit this cabinet.
- All volumes and alignments are calculated. Measure the drivers before cutting, and
  the finished box before the transform is final.
