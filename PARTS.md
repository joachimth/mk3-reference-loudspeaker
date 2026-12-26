# Parts — Mk3 Reference Loudspeaker

All quantities and prices are **per pair** unless noted otherwise.
Prices are indicative (sourced June 2026); verify before ordering.

---

## Drivers

| Part | Qty/pair | Unit price | Supplier | Notes |
|---|---|---|---|---|
| GRS 12SW-4HE (12" woofer) | 4 | ~€75 | Parts-Express | 2 per enclosure, push-push. Fs 22 Hz (datasheet), DATS: Fs=23.3, Qts=0.46 after 10h break-in. Vas 80.4 L, Xmax 12.5 mm, Sd 504 cm², 250 W |
| ScanSpeak 18W/4424G00 (midrange) | 2 | ~€95 | Scan-Speak / Hifi-Skabet | v9: replaces 15W/4434G00 (DD-016). Fs 49 Hz (datasheet), DATS: Fs=64.5 after 5h break-in (still settling). Qts 0.38 (datasheet), DATS: 0.58. Vas 24.1 L, Sd 137 cm², 91 dB, 4 Ω. Parametric model `cad/midrange.scad` |
| SB Acoustics SB26STAC-C000-4 (tweeter) | 2 | ~€35 | SB Acoustics / Parts-Express | Custom waveguide, no horn loading |

## Waveguide

| Part | Qty/pair | Notes |
|---|---|---|
| SB26STAC custom waveguide | 2 | 3D print from `cad/waveguide.scad`. BCD 88.5 mm, throat 32 mm (caliper-verified Jul 25). GrabCAD STEP is fake — dimensions from physical measurement. |

## Cabinet

| Part | Notes |
|---|---|
| 22 mm birch plywood | ~2.35 m² of parts per cabinet, see [`cut_list.svg`](assets/drawings/cut_list.svg). A standard 1220 × 2440 mm sheet is 2.98 m²; lay the parts out before ordering. |
| PVA woodworking glue | Titebond III or equivalent |
| Wood screws + threaded inserts | For driver mounting |
| Gasket tape (closed-cell foam, 5 mm) | All driver openings |
| Damping felt/foam | Mid chamber: fully lined. Bass chamber: 50 mm rear/top/sides. |
| Terminal cup or amplifier plate cutout | Depends on DSP/amp selection |

External dimensions (v9): **320 × 420 × 1180 mm**, 22 mm walls, R19 front roundovers ([DD-019](DESIGN_DECISIONS.md)). Do not cut from drawings in releases up to cad-r38.

### Alternative material: massiv fyr bordplade (25 mm)

Jem & Fix sælger massive fyrrebordplader i 25 × 620 × 2420 mm som en potentiel kabinetalternativ.
Produkt: [Massiv bordplade i fyr — 25 mm × 62 × 242 cm](https://www.jemogfix.dk/massiv-bordplade-i-fyr-25-mm-x-62-x-242-cm/4137/9048870/)

**Implikationer ved 25 mm vs. 22 mm:**
- Udvendige mål er de samme: 320 × 420 × 1180 mm
- Indvendige mål: 270 × 370 × 1130 mm (mod 276 × 376 × 1136 mm med 22 mm krydsfiner)
- Basrum ca. 88,7 L netto (mod ca. 93,5 L), Qtc ca. 0,72, Fc ca. 37 Hz; mellemtonekammer ca. 10,2 L (beregnet)
- `cabinet.scad` skal opdateres: `wall = 25;`
- Massiv fyr er tungere og densere end krydsfinér — potentielt bedre kabinetttræ masse, men blødere overflade (dents lettere)
- Kræver grundning/oliering på alle sider inden samling (som med ply)

**Skæreplan — 5 stk. 620 × 2420 mm bordplader — et par (venstre + højre):** se [`pine_cutplan.svg`](assets/drawings/pine_cutplan.svg) ([PDF](assets/drawings/pine_cutplan.pdf)). Den er tegnet ud fra de aktuelle mål.

| Plade | Stykker (mm) |
|---|---|
| 1 | 2 sider 395 × 1180 |
| 2 | 2 sider 395 × 1180 |
| 3 | 2 fronter 320 × 1180, 2 bagplader 270 × 1130 |
| 4 | 2 skilleplader 400 × 270, 6 ringhylder 370 × 270 |
| 5 | 2 toppe og 2 bunde 395 × 270, 8 basafstivere 70 × 270 |

*Tabellen, der stod her før 26. december 2026, var til et 300 mm bredt kabinet. Brug den ikke.*

## Electronics / DSP

**MiniDSP 4×10 HD** selected as DSP platform for initial prototyping. USB/optical in, 10 outputs, well-documented with REW export. Filter files are in `dsp-configs/minidsp-files/`, also for the older MiniDSP 2×4 (one unit per loudspeaker). Not tried in a unit.

## DSP Filter Plan (v9)

| Driver path | Filters |
|---|---|
| Woofer (×2) | Subsonic HP 18 Hz BW2, Linkwitz Transform (36.3→28 Hz, Q 0.71→0.707; calculated for ~93.5 L, replace with the measured box), LP 200 Hz BW4, gain 0 dB |
| Midrange | HP 200 Hz BW4, LP 1100 Hz LR4, gain -4.0 dB |
| Tweeter | HP 1100 Hz LR4, gain -9.0 dB |

**Note:** 1100 Hz crossover frequency is **unconfirmed** — depends on SB26STAC distortion measurement in the waveguide. If distortion is too high, raise to 1300-1500 Hz. Filter files: `dsp-configs/minidsp-files/`.

## Open Items

- [ ] Caliper-verify SB26STAC-C000-4 dimensions → update `cad/waveguide.scad`
- [ ] Caliper-verify 18W/4424G00 flange/cutout/depth → update `cad/midrange.scad`
- [ ] Print SB26STAC waveguide prototype → fit-check against SB26STAC and 18W/4424G00
- [ ] Measure SB26STAC distortion at 1100 Hz → confirm or adjust crossover
- [ ] Re-validate 1100 Hz LR4 for the 18 cm midrange cone (directivity) and 165 mm c-c (vertical lobing)
- [ ] Confirm actual c-c spacing (165 mm computed minimum; `cad/cabinet.scad` echoes it from part dimensions)
- [ ] Confirm woofer cutout diameter (282 mm for the Ø280 mm basket in the GRS drawing) and depth (148 mm behind the flange) before cutting side panels
- [ ] Verify opposed 12SW magnet gap (~24 mm computed from datasheet depth at 320 mm width) and coupling block length before cutting panels
- [ ] Finalize cut list from CAD model before ordering sheet material
