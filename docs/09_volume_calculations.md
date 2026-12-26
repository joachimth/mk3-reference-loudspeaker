# Chapter 9 - Volume Calculations

---

## Overview

The cabinet contains two distinct acoustically separate volumes:

1. **Bass chamber** - main sealed enclosure for the two GRS 12SW-4HE woofers (volume under the divider plate)
2. **Mid chamber** - sealed sub-enclosure for the ScanSpeak 18W/4424G00 midrange

These two volumes must be designed independently. The mid chamber is fully sealed from the bass chamber.

---

## Bass chamber

### Target

- Net bass volume: approximately 93.5 L (volume under the divider plate, DD-019)
- Sealed alignment: Fc ~36 Hz, Qtc ~0.71 → 28 Hz / 0.707 via Linkwitz Transform

### Driver parameters (two GRS 12SW-4HE)

| Parameter | Per driver | Combined |
|---|---|---|
| Fs | 22 Hz | 22 Hz (unchanged) |
| Vas | 80.4 L | Equivalent pair: see below |
| Qts | 0.43 | 0.43 (unchanged) |
| Sd | 504 cm² | 1008 cm² |
| Xmax | 12.5 mm | — |

For **N** identical drivers sharing one sealed enclosure, the system behaves like
a single equivalent driver with N times the Sd and **N times the Vas**:

```
Vas_total = N × Vas_single
Qtc = Qts × sqrt(1 + Vas_total / Vb)
Fc  = Fs  × sqrt(1 + Vas_total / Vb)
```

For two GRS 12SW-4HE (Vas 80.4 L each), `Vas_total = 2 × 80.4 = 160.8 L`. In a
~93.5 L net enclosure:

```
Qtc = 0.43 × sqrt(1 + 160.8/93.5) ≈ 0.71
Fc  = 22.0 × sqrt(1 + 160.8/93.5) ≈ 36.3 Hz
```

This gives a sealed Fc of ~36 Hz with Qtc ~0.71, which is then transformed via a
Linkwitz Transform to Fc 28 Hz / Qtc 0.707 in the DSP. The figures are simplified
estimates — reproduced by
[../simulations/bass_alignment_maxspl.py](../simulations/bass_alignment_maxspl.py)
and [../simulations/bass_volume_compare.py](../simulations/bass_volume_compare.py)
— and should still be confirmed before construction.

### Gross vs. net volume

The cabinet is 320 × 420 × 1180 mm outside with 22 mm panels:

```
Internal width:  320 - 2×22 = 276 mm
Internal depth:  420 - 2×22 = 376 mm
Internal height: 1180 - 2×22 = 1136 mm

Total gross internal volume = 276 × 376 × 1136 / 1,000,000 = ~117.9 L
```

The tilted divider plate splits it. The figures are echoed by
[`cad/cabinet.scad`](../cad/cabinet.scad) when it is rendered:

| Bass chamber | Volume |
|---|---|
| Gross, under the divider plate | ~104.2 L |
| Two GRS 12SW-4HE (estimate) | −5.0 L |
| Shelves, brace bars and coupling block | −5.1 L |
| Waveguide and tweeter (estimate) | −0.7 L |
| **Net** | **~93.5 L** |

Damping material is not counted. In 25 mm pine with the same outside dimensions
the net bass volume is ~88.7 L (Qtc ~0.72, Fc ~37 Hz).

---

## Mid chamber

### Target

- Net mid chamber volume: approximately 11 L (gross ~11.3 L less ~0.3 L for the driver); Qtc ~0.68, Fc ~88 Hz from datasheet values

### Purpose

The ScanSpeak 18W/4424G00 midrange operates in a sealed chamber to:
- Provide controlled acoustic loading below the crossover frequency
- Isolate the midrange from the bass chamber (prevents bass energy from entering the midrange from behind)
- Allow independent damping optimization

### Chamber location

The mid chamber is positioned at the top of the cabinet interior, behind the midrange driver cutout on the front baffle.

### Construction

One tilted divider plate (22 mm plywood, 19°) separates the chamber from the bass
chamber. It runs from ~985 mm above the bottom at the front to ~1114 mm at the
back, and the front, sides, top and back of the cabinet are the chamber's other
walls. All seams must be fully sealed.

### Damping

The mid chamber should be:
- Lined on all walls with absorptive material (e.g. acoustic foam, open-cell foam, or long-fiber wool)
- Not overstuffed - over-damping reduces the effective volume and can change the acoustic rolloff behavior
- Sealed completely before assembly

---

## Summary

| Volume | Target (net) | Status |
|---|---|---|
| Bass chamber | ~93.5 L (under the divider plate) | Calculated by the CAD model, not measured |
| Mid chamber | ~11 L | Calculated by the CAD model, not measured |

Measure the finished box (impedance sweep) before the Linkwitz Transform is final.
