# Mk3 Reference Loudspeaker — Bench Cheat Sheet

> Print this (one page). Keep it at the workbench or next to the MiniDSP plugin.

---

## System Overview

| Item | Value |
|---|---|
| **Design** | Active DSP 3-way, sealed, push-push woofers |
| **Cabinet** | W300 × D420 × H1180 mm, 22 mm birch plywood (locked Jul 8) |
| **Bass volume** | ~65 L (under divider plate) |
| **Front roundovers** | R19 mm vertical edges |

---

## Drivers

| Band | Driver | Quantity | Sensitivity | Notes |
|---|---|---|---|---|
| **Woofer** | GRS 12SW-4HE | 2 (push-push) | 84.5 dB | 12" high excursion, Fs 22 Hz, Xmax 12.5 mm |
| **Mid** | ScanSpeak 18W/4424G00 | 1 | 91 dB | Discovery series, 18 cm |
| **Tweeter** | SB Acoustics SB26STAC-C000-4 | 1 | 91.5 dB | Conventional dome, Fs 750 Hz, waveguide-mounted |

---

## Crossover

| Band | Frequency | Slope |
|---|---|---|
| Bass → Mid | **200 Hz** | BW4 (24 dB/oct) |
| Mid → Tweeter | **1100 Hz** | LR4 (24 dB/oct) |

### Why 1100 Hz
- SB26STAC Fs is 750 Hz — 350 Hz margin, no distortion gate needed.
- 1100 Hz is below the broadside null for ~150 mm c-c spacing (1147 Hz).
- Optimisation sweep scored 8.1/10 at this point.

### Wiring
- **Woofers:** wired in **series** → 8 Ω load per side
- Mid: single driver
- Tweeter: single driver
- **Level trim:** woofer 0 dB (unity), mid -4 dB, tweeter -9 dB (W0/M-4/T-9)

---

## Critical Dimensions

| Dimension | Value | Verified? |
|---|---|---|
| Mid/tweeter c-c spacing | **~150-160 mm** (realistic target; 140 mm ideal if D-flange waveguide) | [ ] |
| Tweeter waveguide throat | **32 mm** (caliper-verified Jul 25) | [x] |
| Waveguide mouth | **~293 mm** | [ ] |
| Waveguide BCD | **88.5 mm** (4-hole, Ø4.0 + Ø8.0 CBSK) | [x] |
| 18W cutout | Ø144.3 mm | [ ] |
| 12SW cutout | Ø284 mm | [ ] |
| Cabinet internal width | 256 mm (300 - 2×22 mm walls) | [ ] |
| Opposed woofer magnet clearance | ~4 mm @ 256 mm internal width | [ ] ⚠️ |

> ⚠️ **Verify 12SW magnet clearance with physical driver before cutting panels.**
> Coupling block: h=20 mm, r=55 mm. Basket profile must be checked against a real
> 12SW. The 300 mm cabinet width (256 mm internal) was chosen to provide adequate
> opposed-magnet clearance.

---

## DSP Chain (per channel)

```
Input → Subsonic HP 18 Hz BW2 → Linkwitz Transform → Crossover → Output
```

### Linkwitz Transform (12SW in ~65 L sealed)

| Parameter | Before LT | After LT |
|---|---|---|
| Fc | ~42 Hz (DATS: Fs=23.3, Qts=0.46) | 28 Hz |
| Qtc | ~0.88 (DATS-measured) | 0.707 |

### Delays

Not known. Start at 0 ms on every output; the earlier estimates contradicted each other.

> Measure with REW timing reference for exact values.

---

## Verification Steps (in order)

- [x] **1. Print waveguide** — throat 32 mm ✓, BCD 88.5 mm ✓, caliper-verified Jul 25
- [ ] **2. SB26STAC distortion test** — 1100 Hz, 96 dB. Target: ≤2% THD. If >3%, rethink XO
- [x] **3. Measure T/S on 12SW** — DATS measured, break-in 10h complete: Fs=23.3, Qts=0.46
- [ ] **4. Mock up magnet clearance** — cut cardboard templates from STEP, check opposed gap
- [ ] **5. Full cabinet** — build, mount drivers, seal, wire series
- [ ] **6. DSP load** — follow `dsp-configs/minidsp-files/README.txt`. **Check the tweeter's high-pass (1100 Hz) before the tweeter is connected.** The old XML files had none: do not use them
- [ ] **7. Nearfield measurements** — each driver individually with REW
- [ ] **8. Gated measurements** — quasi-anechoic at 1 m, full system
- [ ] **9. Iterate** — adjust delay, level, PEQ based on measured response

---

## Cabinet Construction Notes

- **12SW cutout:** 284 mm — significantly larger than the old 8SW (185 mm)
- **Bracing:** new angle divider plate (12°) in cad/ — reduces internal reflections
- **Vertical braces** added to all panels in cad/
- **Ideal panel material:** 24 mm plywood (18 mm minimum + 3 mm laminate)
- **Internal volume:** target ~75 L under divider plate after deducting braces

---

## Tooling Reference

| Tool | Purpose |
|---|---|
| **MiniDSP 4×10 HD**, or an older 2×4 per loudspeaker | Active crossover, EQ, delay |
| **REW** | Measurements, gating, distortion, timing |
| **OpenSCAD + cad/** | Waveguide profile, cabinet model, STL export |
| **dsp-configs/generate_minidsp.py** | Write the MiniDSP files again (box as measured, other frequencies) |

---

## Quick Links

| File | What it covers |
|---|---|
| `DESIGN_DECISIONS.md` | All DD entries with rationale |
| `docs/07_cabinet_development.md` | Cabinet design evolution |
| `docs/11_crossovers.md` | Crossover design and optimization |
| `docs/14_dsp.md` | Full DSP architecture |
| `docs/16_build_guide.md` | Assembly instructions |
| `cad/` | All CAD files (cabinet, waveguide, braces) |
| `simulations/` | Simulation scripts and outputs |
| `dsp-configs/` | MiniDSP files, generator and test |

---

*Last updated: July 26, 2026 — v9 (18W/4424G00 midrange, 200 Hz BW4 crossover, W300 D420 cabinet, DATS-measured drivers).*
