# Chapter 12 - Directivity

---

## What is directivity?

Directivity describes how a loudspeaker radiates sound in different directions. A loudspeaker with ideal directivity control radiates smoothly controlled patterns at all frequencies, with the pattern narrowing gradually with frequency as expected from the geometry.

Poor directivity produces:
- Sudden changes in the off-axis pattern at crossover frequencies ("directivity step")
- Narrow vertical lobes from c-c spacing at crossover
- Diffraction artifacts from cabinet edges
- Irregular reflections in the listening room

---

## Directivity Index (DI)

The Directivity Index is the difference in dB between the on-axis response and the sound power response (the integrated energy radiated in all directions).

A smooth, monotonically rising DI is a sign of well-controlled directivity. It indicates:
- The loudspeaker becomes gradually more directional at higher frequencies (as expected from increasing source size relative to wavelength)
- There are no abrupt directivity transitions

Irregularities in the DI (dips, steps, irregularities) indicate directivity problems at those frequencies.

---

## Sources of directivity problems

### Crossover directivity mismatch

At the crossover frequency, two drivers of different sizes transition between each other. If their off-axis responses do not match at the crossover frequency, the combined off-axis response will show a step or dip.

For the mid/tweeter crossover at 1100 Hz:
- The ScanSpeak 18W/4424G00 midrange at 1100 Hz radiates over a moderate angle (the ~144 mm cone diameter is beginning to narrow the pattern)
- The SB Acoustics SB26STAC-C000-4 is a conventional dome with no built-in horn, so the custom waveguide provides all of the directivity control
- Without the waveguide, a directivity step would be present at the crossover frequency

The custom SB26STAC waveguide (`cad/waveguide.scad`) is designed to provide directivity control matching the 18W/4424G00 midrange at the crossover frequency. Because the SB26STAC is a conventional dome (no built-in horn), this is a non-horn-loaded waveguide.

### Vertical lobing

Two vertically separated drivers produce an interference pattern in the vertical plane at frequencies where their separation is comparable to the wavelength. This appears as a lobe structure in the vertical polar plot.

The c-c spacing (now 165 mm, DD-016; 140 mm in the first simulations) and 1100 Hz crossover were selected together to minimize the lobing impact within the ±15° listening window. See Chapter 11 for quantitative analysis.

### Cabinet diffraction

The edges of the cabinet cause sound waves to diffract, adding a second source of radiation at the edge. This produces ripple in both the on-axis and off-axis responses, particularly in the 500-5000 Hz range depending on cabinet dimensions.

The R19 front edge roundovers minimize diffraction by presenting a smooth curve rather than a sharp edge to the propagating wavefront. Larger roundovers produce smoother diffraction.

### Driver beaming

At high frequencies, individual drivers become increasingly directional because their radiating diameter becomes large relative to the wavelength. This is called beaming.

The ScanSpeak 18W/4424G00 begins to beam above approximately 1500-2000 Hz in free-field. The 1100 Hz crossover is designed to transition to the tweeter/waveguide before significant beaming occurs.

---

## Design response

| Problem | Solution | Status |
|---|---|---|
| Mid/tweeter directivity mismatch | Custom SB26STAC waveguide | In development |
| Vertical lobing | 165 mm c-c + 1100 Hz crossover | Simulated |
| Cabinet diffraction | R19 front roundovers | Selected |
| Midrange beaming | Cross at 1100 Hz | Simulated |

---

## Simulation results summary

The simplified simulations explored multiple combinations of:
- Waveguide size (~212 to ~240 mm mouth)
- Crossover frequency (1100 to 1600 Hz)
- C-c spacing (140 to 157 mm)

Key finding: **lower crossover frequency and shorter c-c spacing produced more consistent benefit than larger waveguide mouth diameter.**

The SB26STAC waveguide with 1100 Hz and 165 mm c-c (DD-016) is the current best candidate. This must be verified with real measurements of the physical prototype.

---

## Target directivity behavior

| Frequency range | Expected pattern |
|---|---|
| Below 200 Hz | Omnidirectional (woofers, long wavelengths) |
| 200 Hz - 1 kHz | Gradually narrowing (midrange, baffle loading) |
| 1 kHz - 3 kHz | Controlled by custom waveguide |
| 3 kHz - 20 kHz | Gradually narrowing (tweeter in waveguide) |

The horizontal polar pattern should be smooth and symmetrical. The vertical polar pattern should be usable over at least ±15° without major lobing artifacts in the crossover region.

---

## Measurement requirements

To fully characterize the directivity:

- Horizontal: 0°, 10°, 20°, 30°, 40°, 50°, 60° minimum (70°, 80°, 90° extended)
- Vertical: ±10°, ±15°, ±20°, ±30°

These measurements feed into VituixCAD to compute the full spinorama and DI curve.

See Chapter 15 (Measurements) for the full measurement plan.
