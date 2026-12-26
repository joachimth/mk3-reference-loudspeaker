#!/usr/bin/env python3
"""
miniDSP filter files for the Mk3 v9: one text file per driver, per sample rate.

    python3 dsp-configs/generate_minidsp.py            # writes dsp-configs/minidsp-files/
    python3 dsp-configs/generate_minidsp.py --help     # box as measured, other filters

Each file holds the 8 biquads that an output's crossover block takes in its
advanced mode, in the syntax of miniDSP's own manuals. Two things decide
whether such a file is right, and both can destroy a tweeter when wrong:

  - THE SAMPLE RATE. The 4x10 HD calculates at 96 kHz, the older 2x4 (not HD)
    at 48 kHz. A 96 kHz file in a 48 kHz unit puts every corner an octave too
    low. So there is a folder per unit, and the rate is in every file name.
  - THE SIGN. miniDSP adds the feedback terms: y = b0 x + ... + a1 y1 + a2 y2.
    a1 and a2 therefore have the opposite sign of the textbook's.

A filter this script does not know is refused. The generator it replaces left
such a filter out without a word, and wrote a tweeter with no high-pass.

Standard library only. Tests: dsp-configs/test_generate_minidsp.py
"""
import argparse
import math
from pathlib import Path

CROSSOVER_BIQUADS = 8           # per output; the block wants all of them stated
UNITS = {                       # folder: sample rate in Hz
    "4x10-HD-96kHz": 96000,
    "2x4-not-HD-48kHz": 48000,
}
TWEETER_HP_MIN_HZ = 1000.0      # SB26STAC: Fs 750 Hz by the datasheet

# Q of each second-order section.
FILTER_QS = {
    "bw2": (math.sqrt(0.5),),
    "lr2": (0.5,),
    "bw4": (0.541196100146197, 1.306562964876377),
    "lr4": (math.sqrt(0.5), math.sqrt(0.5)),
}

UNITY = (1.0, 0.0, 0.0, 0.0, 0.0)


def _bilinear(num, den, match_hz, rate):
    """(s2, s1, s0) / (s2, s1, s0), s in rad/s, to miniDSP's (b0, b1, b2, a1, a2).

    The digital response equals the analogue one exactly at match_hz.
    """
    w = 2 * math.pi * match_hz
    k = w / math.tan(w / (2 * rate))

    def z(p):
        s2, s1, s0 = p
        return s2 * k * k + s1 * k + s0, 2 * (s0 - s2 * k * k), s2 * k * k - s1 * k + s0

    n, d = z(num), z(den)
    return n[0] / d[0], n[1] / d[0], n[2] / d[0], -d[1] / d[0], -d[2] / d[0]


def crossover(kind, side, fc, rate):
    """Sections of a low-pass ('lp') or high-pass ('hp')."""
    if kind not in FILTER_QS:
        raise ValueError(f"unknown filter type {kind!r}; known: {', '.join(FILTER_QS)}")
    if side not in ("lp", "hp"):
        raise ValueError(f"unknown side {side!r}")
    w = 2 * math.pi * fc
    num = (0.0, 0.0, w * w) if side == "lp" else (1.0, 0.0, 0.0)
    return [_bilinear(num, (1.0, w / q, w * w), fc, rate) for q in FILTER_QS[kind]]


def linkwitz_transform(f0, q0, fp, qp, rate):
    """Moves a closed box from (f0, q0) to (fp, qp)."""
    w0, wp = 2 * math.pi * f0, 2 * math.pi * fp
    return [_bilinear((1.0, w0 / q0, w0 * w0), (1.0, wp / qp, wp * wp), math.sqrt(f0 * fp), rate)]


def gain_db(sections, f, rate):
    """Level in dB of a chain of miniDSP biquads at f."""
    w = 2 * math.pi * f / rate
    z1 = complex(math.cos(w), -math.sin(w))
    h = 1 + 0j
    for b0, b1, b2, a1, a2 in sections:
        h *= (b0 + b1 * z1 + b2 * z1 * z1) / (1 - a1 * z1 - a2 * z1 * z1)
    return 20 * math.log10(max(abs(h), 1e-12))


def channels(args, rate):
    """Name, sections and level of each driver."""
    if args.tweeter_hp < TWEETER_HP_MIN_HZ:
        raise ValueError(f"tweeter high-pass {args.tweeter_hp:g} Hz is under {TWEETER_HP_MIN_HZ:g} Hz")
    return [
        ("woofer", args.woofer_gain,
         crossover(args.subsonic_type, "hp", args.subsonic, rate)
         + linkwitz_transform(args.box_fc, args.box_q, args.target_fc, args.target_q, rate)
         + crossover("bw4", "lp", args.bass_xo, rate)),
        ("mid", args.mid_gain,
         crossover("bw4", "hp", args.bass_xo, rate) + crossover("lr4", "lp", args.mid_lp, rate)),
        ("tweeter", args.tweeter_gain,
         crossover("lr4", "hp", args.tweeter_hp, rate)),
    ]


def biquad_text(sections):
    """8 biquads as the plug-in reads them: a comma after every line but the last."""
    if len(sections) > CROSSOVER_BIQUADS:
        raise ValueError(f"{len(sections)} biquads; an output takes {CROSSOVER_BIQUADS}")
    filled = list(sections) + [UNITY] * (CROSSOVER_BIQUADS - len(sections))
    lines = []
    for i, section in enumerate(filled, 1):
        lines.append(f"biquad{i}")
        lines += [f"{name}={value:.15f}" for name, value in zip(("b0", "b1", "b2", "a1", "a2"), section)]
    return ",\n".join(lines)


def headroom_db(chans, rate):
    """How far every output is turned down, so that no channel is boosted over full scale."""
    grid = [10 * 1000 ** (i / 600) for i in range(601)]     # 10 Hz to 10 kHz
    peak = max(level + gain_db(sections, f, rate) for _, level, sections in chans for f in grid)
    return max(0.0, math.ceil(peak * 2) / 2)                # up to the next half dB


def readme(args, chans, headroom):
    level = {name: g - headroom for name, g, _ in chans}
    return f"""Mk3 v9 - miniDSP filter files
Written by dsp-configs/generate_minidsp.py

NOT TRIED IN ANY miniDSP, AND NO LOUDSPEAKER HAS BEEN BUILT OR MEASURED WITH THEM.
The format is from miniDSP's manuals. The levels are from simulation.

1. TAKE THE RIGHT FOLDER
   4x10-HD-96kHz       miniDSP 4x10 HD, which calculates at 96 kHz
   2x4-not-HD-48kHz    the older miniDSP 2x4 (no HD in its name), 48 kHz
   A 96 kHz file in a 48 kHz unit puts the tweeter's high-pass an octave too
   low. That can destroy the tweeter.

2. OUTPUTS
   4x10 HD    left: 1 woofers, 2 mid, 3 tweeter.  right: 5 woofers, 6 mid, 7 tweeter.
              Use the eight ANALOGUE outputs only. The last two are digital.
   2x4        one unit per loudspeaker: 1 woofers, 2 mid, 3 tweeter.
   The two woofers of a loudspeaker are one output: wired in series, 8 ohm.

3. TYPE IN PER OUTPUT
               file              gain        delay   polarity
   Woofers     woofer-...txt   {level['woofer']:6.1f} dB     0 ms    normal
   Midrange    mid-...txt      {level['mid']:6.1f} dB     0 ms    normal
   Tweeter     tweeter-...txt  {level['tweeter']:6.1f} dB     0 ms    normal
   The design's levels are {args.woofer_gain:g} / {args.mid_gain:g} / {args.tweeter_gain:g} dB. All three are turned {headroom:g} dB further
   down, because the Linkwitz transform lifts the deep bass by nearly that much.
   Delays are NOT known. They are measured on the finished loudspeaker.

4. PUT THE FILE IN
   The output's crossover block, advanced mode: paste the whole file, press Process.
   Leave the PEQ block empty. It is for what the measurements ask for.

5. BEFORE THE TWEETER IS CONNECTED
   Look at the output's curve in the plug-in, or measure the output: the level
   must be 6 dB down at {args.tweeter_hp:g} Hz and about 24 dB down an octave lower. If not, stop.
   Then put a capacitor in series with the tweeter for the first tests.

FILTERS
   Woofers     high-pass {args.subsonic:g} Hz {args.subsonic_type.upper()}; Linkwitz transform {args.box_fc:g} Hz, Q {args.box_q:g}
               to {args.target_fc:g} Hz, Q {args.target_q:g}; low-pass {args.bass_xo:g} Hz BW4
   Midrange    high-pass {args.bass_xo:g} Hz BW4; low-pass {args.mid_lp:g} Hz LR4
   Tweeter     high-pass {args.tweeter_hp:g} Hz LR4
   The transform starts from a CALCULATED box. Measure the finished one and write
   the files again: generate_minidsp.py --box-fc ... --box-q ...
"""


def files(args):
    """Path under the output folder: content."""
    out = {}
    for folder, rate in UNITS.items():
        chans = channels(args, rate)
        for name, _, sections in chans:
            out[f"{folder}/{name}-{rate // 1000}kHz.txt"] = biquad_text(sections)
        out.setdefault("README.txt", readme(args, chans, headroom_db(chans, rate)))
    return out


def parser():
    p = argparse.ArgumentParser(description="miniDSP filter files for the Mk3 v9")
    p.add_argument("--out", type=Path, default=Path(__file__).parent / "minidsp-files")
    p.add_argument("--box-fc", type=float, default=41.0, help="the closed box's resonance before the transform, Hz")
    p.add_argument("--box-q", type=float, default=0.80, help="the closed box's Qtc before the transform")
    p.add_argument("--target-fc", type=float, default=28.0)
    p.add_argument("--target-q", type=float, default=0.707)
    p.add_argument("--subsonic", type=float, default=18.0, help="the woofers' protective high-pass, Hz")
    p.add_argument("--subsonic-type", choices=sorted(FILTER_QS), default="bw2")
    p.add_argument("--bass-xo", type=float, default=200.0, help="woofer/midrange, BW4, Hz")
    p.add_argument("--mid-lp", type=float, default=1100.0, help="midrange low-pass, LR4, Hz")
    p.add_argument("--tweeter-hp", type=float, default=1100.0, help="tweeter high-pass, LR4, Hz")
    p.add_argument("--woofer-gain", type=float, default=0.0)
    p.add_argument("--mid-gain", type=float, default=-4.0)
    p.add_argument("--tweeter-gain", type=float, default=-9.0)
    return p


def main():
    args = parser().parse_args()
    for name, content in files(args).items():
        path = args.out / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content)
        print(path)


if __name__ == "__main__":
    main()
