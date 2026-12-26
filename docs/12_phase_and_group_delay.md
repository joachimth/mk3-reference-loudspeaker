# Phase and Group Delay Analysis — Mk3 v9

> Calculated again on 26 December 2026. The first version had every 4th-order
> filter in the chain twice and gave the woofer path 51 ms at 20 Hz. These are the
> DSP filters alone: no driver, box or acoustic distance is in them, and nothing
> is measured.

## Summary

| Metric | Value | Notes |
|---|---|---|
| Crossover | 200 Hz BW4 + 1100 Hz LR4 | |
| Woofer path | 4 biquads | HP 18 BW2 + LT + LP 200 BW4 |
| Mid path | 4 biquads | HP 200 BW4 + LP 1100 LR4 |
| Tweeter path | 2 biquads | HP 1100 LR4, no delay |
| Δφ @ 200 Hz (woofer to mid) | 34° | The two sum to +2.6 dB there |
| Δφ @ 1100 Hz (mid to tweeter) | 27° | The two sum to -0.2 dB there |

## Group Delay by Frequency

| Path | 20 Hz | 50 Hz | 200 Hz | 500 Hz | 1 kHz | 5 kHz |
|---|---|---|---|---|---|---|
| Woofer | 15.4 ms | 3.0 ms | 3.0 ms | 0.4 ms | 0.1 ms | 0.0 ms |
| Mid | 2.5 ms | 2.6 ms | 3.4 ms | 0.8 ms | 0.5 ms | 0.0 ms |
| Tweeter | 0.4 ms | 0.4 ms | 0.4 ms | 0.5 ms | 0.4 ms | 0.0 ms |
| **System** | **15.4 ms** | **3.1 ms** | **3.7 ms** | **0.9 ms** | **0.6 ms** | **0.0 ms** |

## Woofer Path by Filter

| Filter | 20 Hz | 30 Hz | 50 Hz |
|---|---|---|---|
| HP 18 BW2 | 11.1 ms | 5.4 ms | 1.8 ms |
| LT 36.3→28 Hz | 2.2 ms | 0.3 ms | -0.9 ms |
| LP 200 BW4 | 2.1 ms | 2.1 ms | 2.1 ms |
| **Total** | **15.4 ms** | **7.8 ms** | **3.0 ms** |

A closed box at 28 Hz, Q 0.707 has 9.6 ms at 20 Hz by itself.

## Observations

1. The 18 Hz high-pass gives most of the delay in the deep bass. That is one
   reason to keep it at 2nd order.
2. The midrange's 200 Hz high-pass still turns the phase at 1100 Hz, by about 27°.
   It costs 0.2 dB in the sum there.
3. The drivers' own phase and their distances are not in this. The delays come
   from a measurement on the finished loudspeaker.

## Generated
`simulations/plots/phase_analysis.png` — 4-panel plot showing:
1. Unwrapped phase per path
2. Group delay per path
3. Woofer filter stage breakdown
4. 1100 Hz crossover phase coherence zoom

Run `python3 simulations/phase_analysis.py` to regenerate.

*First generated July 6, 2026; corrected December 26, 2026*
