# DATS vs Datasheet — Simulation Results

**Dato:** Lørdag 25. juli 2026
**Script:** `simulations/dats_vs_datasheet_bass.py`
**Output plot:** `simulations/plots/dats_vs_datasheet_bass.png`

## Resultater

Regnet for kabinettet på 320 × 420 × 1180 mm (DD-019). Tidligere udgaver regnede
med 65 L og 13 L, som ikke passer til noget af kabinetterne.

### Bas: 2× GRS 12SW-4HE (~93,5 L lukket)

| Parameter | Datablad | DATS 25. juli | Forskel |
|---|---|---|---|
| Qts | 0.43 | **0.51** | +19% |
| Qtc (i ~93,5 L) | 0.71 | **0.84** | Højere |
| Fc | 36.3 Hz | 36.3 Hz | Ingen |
| Linkwitz Transform | 36.3→28 Hz, Q 0.71→0.707 | 36.3→28 Hz, Q 0.84→0.707 | Mål kassen først |

**Konklusion:** Den højere Qts (0,51 mod 0,43) giver en Qtc på ca. 0,84 i stedet for 0,71, altså lidt mere niveau omkring Fc før EQ. Linkwitz Transform kan stadig rette det til 28 Hz / Q 0,707, men filen skal skrives igen med de målte tal. **Kabinettet behøver ikke ændres.**

### Mellemtone: 18W/4424G00 (~11 L lukket)

| Parameter | Datablad | DATS efter 5 timer | Forskel |
|---|---|---|---|
| Fs | 49.0 Hz | **64.5 Hz** | +32% |
| Qts | 0.38 | **0.58** | +53% |
| Qtc | 0.63 | **0.96** | Højere |
| Fc | 80.9 Hz | **106.5 Hz** | +26 Hz |

**Konklusion:** Enheden var ikke spillet til. Fc på ca. 107 Hz mod ventet 81 Hz er stadig **under delefrekvensen på 200 Hz**. Mål igen efter 15 og 20 timer.

## Anbefaling

1. **Cabinet uændret** — begge driveres afvigelser er indenfor justeringsområdet for DSP
2. **18W break-in fortsætter** — re-mål ved 15h og 20h
3. **DSP config opdateres** når 18W er stabiliseret
