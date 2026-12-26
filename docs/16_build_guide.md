# Chapter 16 - Build Guide

---

## Status

The physical build has not yet started. This chapter documents the planned build sequence. It will be updated with actual notes, problems, and fixes as the prototype is built.

See also: [BUILD_LOG.md](../BUILD_LOG.md) for the running construction log.

---

## Prerequisites

Before starting the build:

- [ ] Use the drawings for the 320 × 420 × 1180 mm cabinet (DD-019), not older ones
- [ ] Verify all driver dimensions (cutout, frame, mounting depth)
- [ ] Verify waveguide CAD and print prototype
- [ ] Confirm mid chamber dimensions
- [ ] Order all materials and drivers
- [ ] Confirm DSP/amplifier platform

---

## Materials list

### Cabinet

| Item | Specification | Quantity |
|---|---|---|
| Birch plywood | 22 mm, grade BB or better | ~2.35 m² of parts per cabinet; see `assets/drawings/cut_list.svg` |
| Wood glue | PVA or similar | 1 bottle |
| Clamps | Various sizes | As needed |
| Sandpaper | 80/120/180/240 grit | Assorted |
| Primer and paint | Or veneer finish | TBD |

### Damping

| Item | Quantity |
|---|---|
| Bitumen damping pads | For inside panel faces |
| Acoustic foam or mineral wool (bass chamber) | ~2-3 L |
| Acoustic foam or long-fiber wool (mid chamber) | ~0.5-1 L |

### Hardware

| Item | Specification | Quantity |
|---|---|
| Threaded inserts | M4 or M5 for driver mounting | ~20 |
| Driver mounting screws | M4 or M5 | ~20 |
| Gasket tape | 3-5 mm foam, self-adhesive | ~2 m |
| Terminal plate or amplifier cutout plate | TBD | 1 per speaker |
| Internal speaker cable | TBD | ~2 m per speaker |

### Drivers (per speaker)

| Driver | Quantity |
|---|---|
| GRS 12SW-4HE | 2 |
| ScanSpeak 18W/4424G00 | 1 |
| SB Acoustics SB26STAC-C000-4 | 1 |
| Printed waveguide | 1 |

---

## Build sequence

### Phase 1: Panel cutting

1. Cut all cabinet panels to final dimensions from plywood sheet
2. Cut mid chamber panels
3. Cut the three ring shelves and the brace bars
4. Label all panels
5. Check fit (dry assembly without glue)

### Phase 2: Driver cutouts

1. Cut woofer cutouts on side panels (282 mm diameter for the Ø280 mm basket in the GRS 12SW-4HE drawing — verify on physical driver first)
2. Cut midrange cutout on front baffle
3. Cut waveguide cutout on front baffle
4. Cut terminal/amplifier cutout on rear panel
5. Deburr and sand all cutouts smooth

### Phase 3: Mid chamber

1. Cut the divider plate and bevel its front and back edges to 19°
2. Test fit it between the side panels (front ~985 mm, back ~1114 mm above the bottom)
3. Install midrange threaded inserts in the front baffle

### Phase 4: Main cabinet assembly

1. Lay one side panel flat and glue the bottom, top and back to it
2. Glue in the three ring shelves (160, 330 and 730 mm), the two brace bars (520 mm) and the divider plate
3. Glue on the second side panel
4. Seal every joint of the divider plate from both sides through the front opening
5. Glue on the front
6. Clamp and let cure fully (24 h minimum)
7. Check all joints for gaps, fill if needed

### Phase 5: Internal damping

1. Apply bitumen pads to inside faces of all bass chamber panels
2. Apply acoustic fill (moderate amount) to bass chamber
3. Keep the fill clear of the woofers and the vents in their magnets
4. Seal any remaining gaps around brace edges

### Phase 6: Woofer installation

1. Install threaded inserts in side panels at woofer positions
2. Apply gasket tape around woofer cutouts (282 mm)
3. Install the woofer in the left side panel (GRS 12SW-4HE)
4. Install the woofer in the right side panel at the same height
5. Check push-push wiring polarity (battery test) — both cones must move in the same direction
6. Verify the coupling block (24 mm long, Ø110 mm) bridges the ~24 mm magnet gap without covering the magnet vents
7. Run wiring to terminal area

### Phase 7: Mid chamber installation

1. Line the mid chamber with damping material
2. Check that it is airtight towards the bass chamber
3. Install midrange (ScanSpeak 18W/4424G00) with gasket tape
4. Run midrange wiring to terminal area

### Phase 8: Waveguide and tweeter

1. Test fit printed waveguide in front baffle cutout
2. Confirm c-c spacing to midrange (target: 165 mm, DD-016)
3. Mount SB26STAC tweeter into waveguide
4. Install waveguide + tweeter assembly in front baffle
5. Run tweeter wiring to terminal area

### Phase 9: Finishing

1. Sand cabinet exterior (start with 80, finish with 180 or 240)
2. Apply primer coat
3. Fill any surface defects
4. Apply final paint or veneer

### Phase 10: Electronics

1. Install terminal plate or amplifier module in rear cutout
2. Terminate and route all internal wiring
3. Connect DSP/amplifier per signal chain
4. Set initial crossover settings in DSP
5. Connect source

---

## Commissioning and first checks

1. Apply signal and verify all three driver systems produce sound
2. Run polarity test on woofers (battery test on each, verify push-push)
3. Run initial frequency sweep - check for gross problems
4. Run distortion measurement on tweeter at 1100 Hz
5. Proceed to full measurement campaign (Chapter 15)

---

## Known risks and watch points

| Risk | Mitigation |
|---|---|
| Mid chamber not fully sealed | Check all joints with smoke test or listen for leaks |
| Push-push wiring reversed | Battery polarity test before full assembly |
| SB26STAC distortion too high at 1100 Hz | Measure before committing to crossover frequency (expected comfortable — 350 Hz Fs margin) |
| Woofer mounting depth too deep for 22 mm wall | Verify GRS 12SW-4HE spec (148 mm behind the flange, 160 mm overall); the opposed magnet gap is ~24 mm — check it on the drivers |
| R19 roundovers - router tear-out | Sharp bit, slow passes, backing board |
| Waveguide print warping | Use PETG, print flat, allow to cool slowly |

---

## Issue log

Document all problems found during the build here. This becomes part of the permanent record for future versions.

(No issues yet - build not started.)
