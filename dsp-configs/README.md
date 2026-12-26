# miniDSP files for the Mk3 v9

> **Not tried in any miniDSP, and no loudspeaker has been built or measured
> with them.** The import format is from miniDSP's manuals, the filters are held
> against their analogue formulas by a test, and the levels are from simulation.

> **The XML files that lay here until 26 December 2026 must not be used.** Two of
> them (`mk3-v9-200-1100-bw4-lr4.xml`, `mk3-sb26stac-200hz-bw4.xml`) have **no
> high-pass on the tweeter** and no low-pass on the midrange: the tweeter gets
> the whole bass and can be destroyed. All four have a wrong Linkwitz transform,
> feedback coefficients with the wrong sign for a miniDSP, the right tweeter on
> one of the 4×10 HD's digital outputs, and an XML form that no miniDSP document
> describes. If you have a copy, delete it.

## The files

| Folder | Unit | Sample rate |
|---|---|---|
| `minidsp-files/4x10-HD-96kHz/` | miniDSP 4×10 HD | 96 kHz |
| `minidsp-files/2x4-not-HD-48kHz/` | the older miniDSP 2×4 (no HD in its name) | 48 kHz |

**Take the folder for your unit.** A 96 kHz file in a 48 kHz unit puts the
tweeter's high-pass at 550 Hz instead of 1100 Hz.

Each folder has one file per driver: `woofer`, `mid` and `tweeter`. A file is the
8 biquads of one output's crossover block (advanced mode, paste, Process).
[`minidsp-files/README.txt`](minidsp-files/README.txt) says which output each one
belongs to, what to type for the gain, and what to check **before the tweeter is
connected**.

An older 2×4 has four outputs, so a stereo pair needs one unit per loudspeaker.

## What the filters are

| Driver | Filters | Design level |
|---|---|---|
| Woofers (2, in series) | HP 18 Hz BW2, Linkwitz transform 36.3 Hz Q 0.71 → 28 Hz Q 0.707, LP 200 Hz BW4 | 0 dB |
| Midrange | HP 200 Hz BW4, LP 1100 Hz LR4 | -4 dB |
| Tweeter | HP 1100 Hz LR4 | -9 dB |

The gains to type are 2.5 dB lower for all three (-2.5 / -6.5 / -11.5 dB): the transform
lifts the deep bass, and without that room a loud bass note would clip.

The 18 Hz filter stood as LR4, LR2 and BW2 in different documents. It is **BW2**
here: 3 dB down at 18 Hz where the other two are 6 dB down, with less group delay
than LR4, and it is what the design app calculates with. It protects less than
LR4 far below 18 Hz (12 dB/oct instead of 24). `--subsonic-type lr4` changes it.

## What is not known yet

- **Delays.** All are 0 ms. Earlier documents gave the tweeter 0.12 ms, but the
  dome sits behind the baffle in its waveguide, which points the other way. Only
  a measurement on the finished loudspeaker can say.
- **The box.** 36.3 Hz and Q 0.71 are calculated from datasheet values in the
  ~93.5 L of the 320 × 420 × 1180 mm cabinet (DD-019). The files up to release
  cad-r38 were made for a ~65 L box that fits none of the cabinets: do not use
  them. The first woofer that was measured gives a higher Q than its datasheet
  (`simulations/DATS_FINDINGS.md`). Measure the finished box and write the files again.
- **1100 Hz** still waits for the tweeter's distortion measurement.

## Write the files again

```bash
python3 dsp-configs/generate_minidsp.py --box-fc 38.3 --box-q 0.76   # example: the box as measured
python3 dsp-configs/generate_minidsp.py --help
python3 -m unittest discover -s dsp-configs
```

Standard library only. A filter the script does not know, or a tweeter high-pass
under 1000 Hz, is refused. The test reads the committed files, so it fails if a
tweeter file has no high-pass; the build stops on it before anything is published.
After files with other values are committed, change the test's figures with them.
