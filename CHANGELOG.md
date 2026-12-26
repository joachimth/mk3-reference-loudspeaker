# Changelog

All notable design changes for the Mk3 Reference Loudspeaker are documented here.

## v9 (in progress) — 18W/4424G00 midrange, mid-over-waveguide layout

### One cabinet: 320 × 420 × 1180 mm (26 December 2026, DD-019)

- **Do not cut wood from drawings, models or cut lists in releases up to
  cad-r38.** They were for a 300 mm wide cabinet with the wrong woofer holes, while
  the documents said 320 × 380 mm. Everything now says 320 × 420 × 1180 mm.
- **Woofer holes corrected** to the manufacturer's drawing: Ø282 mm hole and
  Ø295 mm bolt circle for the Ø308 mm frame. The earlier screw holes, on Ø319 mm,
  lay outside the frame.
- **~24 mm between the woofer magnets**, against ~4 mm at 300 mm. The coupling
  block is 24 mm long.
- **Bass volume ~93.5 L net** (Qtc ~0.71, Fc ~36 Hz), midrange chamber ~11 L net.
  The earlier ~65 L (Qtc 0.80, Fc 41 Hz) fitted none of the cabinets.
- **The miniDSP files are written again** for that box (36.3 Hz, Q 0.71 → 28 Hz,
  0.707). Do not use the files in releases up to cad-r38: their transform is for
  the ~65 L box.
- **Both woofers get the same polarity.** Two texts said that one is reversed; that
  would cancel the bass.
- **The brace at the woofers is two bars.** The earlier ring floated: it did not
  reach the panels.
- **Withdrawn:** `cad/cabinet_v2.scad` with its renders, and the 12 mm cut plan.
  The model had another depth and an earlier woofer, its insert sat at half the
  height of the cabinet, and its 287 mm pocket is wider than the 282 mm of flat front.
- **Simulations run again** for the new depth and volume. `baffle_step.py` had an
  error in its formula, and `dats_vs_datasheet_full.py` counted the compliance of
  one woofer where there are two.

### Fixed (26 December 2026)

- **The miniDSP XML files are withdrawn. Do not use a copy.** They were deleted
  from the releases cad-r29 to cad-r36 the same day. The two v9 files had no high-pass on the tweeter and no low-pass on the
  midrange, because the generator left out a filter type it did not know. All
  four also had a wrong Linkwitz transform and feedback signs, and the right
  tweeter on a digital output.
- **New filter files** in `dsp-configs/minidsp-files/`, for the 4×10 HD (96 kHz)
  and the older 2×4 (48 kHz), with a test that every tweeter file has its
  high-pass. Not tried in a unit.
- **The Linkwitz transform follows the box.** It was first corrected to ~65 L
  (41 Hz, Q 0.80); that figure was wrong too, see above.
- **The woofers' 18 Hz high-pass is BW2.** Documents said LR4, LR2 and BW2.
- **No delay is stated any more.** The tweeter's 0.12 ms was never measured.
- **Phase and group delay calculated again** (`docs/12_phase_and_group_delay.md`):
  the script had every 4th-order filter in twice. The woofer path is 15.4 ms at
  20 Hz, not 51.

### Changed

- **Midrange driver changed** from ScanSpeak 15W/4434G00 to **ScanSpeak
  18W/4424G00** (Discovery, 18 cm, 4 Ω): Fs 49 Hz, Qts 0.38, Vas 24.1 L,
  Sd 137 cm², 91 dB — sensitivity now within 0.5 dB of the SB26STAC.
  Drawing dims: Ø179.2 faceplate, Ø144.3 cutout, Ø167 BCD (6×Ø5.3),
  72.2 mm depth. Parametric model: `cad/midrange.scad`; datasheet:
  `assets/datasheets/18W-4424G00.pdf` + `.md`. See DD-016.
- **Front layout flipped**: the midrange now sits at the TOP of the baffle
  with the waveguide BELOW it, and the full-width tilted divider plate runs
  between them. The mid chamber is the top section of the cabinet (~11 L
  net — near the 18W's 13 L closed-box recommendation, predicted Qtc ~0.68,
  Fc ~88 Hz), and the bass volume below grows to **~65 L net** (predicted
  Qtc ~0.80, Fc ~41 Hz before Linkwitz Transform).
- **Mid/tweeter c-c increased to 165 mm** — the physical minimum with the
  Ø179.2 mid faceplate and the 143 mm waveguide flange both flush-recessed
  (DD-011's 140 mm target is not reachable with these parts).
- **Cabinet external width documented as 320 mm** (spec tables previously
  said 300 mm; 256 mm internal cannot fit two opposed 136 mm-deep
  12SW-4HE). Front roundovers documented as R19 (R50 leaves only 220 mm
  flat baffle — narrower than the 242 mm waveguide flange).

### Added

- **`cad/cabinet.scad` rewritten** around real datasheet dimensions with
  automatic volume calculation and mechanical self-checks (echoed in litres /
  mm on every render, updating with any parameter change):
  - Bass and mid chamber volume in litres + predicted sealed Qtc/Fc from
    datasheet T-S values; WARNINGs on collisions or missed targets.
  - **Waveguide front-mounted**: flange recessed flush into the front baffle
    face (matching its countersunk front screws), with a tapered body
    clearance hole derived from the waveguide profile exports.
  - **Divider plate height derived** from the midrange basket envelope
    (tilt 12°, front low); braces are ring shelves with open centres
    (single connected bass air volume), notched for the woofer baskets.
  - **Push-push magnet gap computed** from datasheet depths: ~48 mm at
    276 mm internal width (not ~4 mm as previously noted); the coupling
    block length derives from the gap.
  - Flush-mount rebates, pilot holes on all datasheet bolt circles, and the
    real `cad/midrange.scad` driver model in assembly renders.
- `assets/datasheets/15W-4434G00.md` corrected: the earlier mechanical
  table (104 / 95 / 45.1 / Ø72) did not match the official drawing
  (Ø149.3 faceplate, Ø136.5 BCD, 61.9 mm depth) — the Ø72 figure had
  produced an impossible midrange cutout in earlier cabinet models.

### Notes

- Cabinet size, bass volume, magnet gap, divider tilt (now 19°) and woofer hole in the older entries of v9 are superseded by DD-019.
- 1100 Hz LR4 mid/tweeter crossover is unchanged. Re-validate for the larger 18 cm cone (directivity at the top of the mid band) and the 164 mm c-c (vertical lobing) once parts are measured.
- **Bass/mid crossover updated from 150 Hz LR4 to 200 Hz BW4**: BW4's +3 dB sum at crossover fills the dip that LR4 created where the woofer's sealed rolloff left a hole before the mid was fully online. 18W/4424G00 has 27.9 dB excursion headroom at 200 Hz (Xmax 4.5 mm @ 90 dB). 12SW ka=0.46 at 200 Hz (no directivity issues).
- **DSP gains updated**: Woofer 0 dB (unity, avoids DAC headroom waste), Mid -4.0 dB, Tweeter -9.0 dB. Optimized against Harman in-room target at 0.1 dB resolution. Spreads: W-M=4.0, M-T=5.0. Post-DSP residual ±0.3 dB.
- **Baffle step modeled from cabinet.scad**: side woofers D/2 (210 mm since DD-019, f_bs=260 Hz), front mid/tweeter W/2=160 mm (f_bs=341 Hz). All v9 simulation scripts import from `simulations/cabinet_params.py` which parses `cad/cabinet.scad` at runtime.
- **DSP config**: `dsp-configs/mk3-v9-200-1100-bw4-lr4.xml` (renamed from mk3-v9-150-1100-lr4.xml). *Withdrawn 26 Dec 2026, see above: do not use it.*

## v8 — GRS 12SW-4HE woofer upgrade

### Changed

- **Woofer upgraded** from GRS 8SW-4HE-8 (8") to **GRS 12SW-4HE (12" high
  excursion)**. Push-push configuration retained (2 per enclosure, side-mounted).
  The 8SW remains in the repo as a historical comparison driver.
- **Bass volume** increased from ~69 L (total) to **~75 L under the divider plate**.
- **Sealed alignment** changed: Fc ~39 Hz, Qtc ~0.76 (was Fc ~34.5 Hz, Qtc ~0.62).
- **Linkwitz Transform** updated: Fc 39.0→28 Hz, Qtc 0.76→0.707 (was 47.2→28 Hz,
  0.63→0.707).
- **Woofer cutout** increased from 185 mm to **284 mm**.
- **Cabinet CAD** (`cad/cabinet.scad`) updated for 12SW frame (~332 mm overall,
  ~136 mm mounting depth, 284 mm cutout, coupling block h=20/r=55 mm).

### Added

- New key 12SW T/S parameters: Fs 22 Hz, Qts 0.43, Vas 80.4 L, Sd 504 cm²,
  Xmax 12.5 mm (Klippel verified), Bl 16.2 Tm, sensitivity 84.5 dB, 250 W,
  ~€75 per driver.
- **Max SPL @ 30 Hz: +16 dB** over the previous 8SW design.
- **Displacement: 12.6 cm³** (was 2.0 cm³) — 6.3× more, from the larger Sd and
  much higher Xmax.

### Notes

- Opposed magnet clearance is tight (~4 mm gap at 276 mm internal width vs ~22 mm
  for the old 8SW). The coupling block and basket depth must be verified before
  cutting panels.
- Design decisions recorded as DD-015.

## v7 — SB26STAC tweeter, 1100 Hz crossover

### Added

- **SB Acoustics SB26STAC-C000-4** conventional dome tweeter selected as the
  tweeter. Fs 750 Hz, 0.6 mm Xmax, 91.5 dB, 4 Ω.
- **1100 Hz LR4** mid/tweeter crossover selected.
- **Custom non-horn-loaded waveguide** (`cad/waveguide.scad`) — the SB26STAC is a
  conventional dome and is not horn-loaded, so it uses a waveguide geometry that
  provides directivity control without relying on a built-in horn.
- **+8.1 dB excursion headroom** at the crossover frequency — the lower Fs
  (750 Hz) and 1100 Hz crossover place the operating point at ~1.47 × Fs,
  reducing distortion/excursion risk.
- New simulation scripts: `system_response_realistic.py`,
  `spinorama_estimate.py`, `crossover_optimization.py`,
  `tweeter_comparison.py` (see `simulations/`).
