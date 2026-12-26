Mk3 v9 - miniDSP filter files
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
   Woofers     woofer-...txt     -2.5 dB     0 ms    normal
   Midrange    mid-...txt        -6.5 dB     0 ms    normal
   Tweeter     tweeter-...txt   -11.5 dB     0 ms    normal
   The design's levels are 0 / -4 / -9 dB. All three are turned 2.5 dB further
   down, because the Linkwitz transform lifts the deep bass by nearly that much.
   Delays are NOT known. They are measured on the finished loudspeaker.

4. PUT THE FILE IN
   The output's crossover block, advanced mode: paste the whole file, press Process.
   Leave the PEQ block empty. It is for what the measurements ask for.

5. BEFORE THE TWEETER IS CONNECTED
   Look at the output's curve in the plug-in, or measure the output: the level
   must be 6 dB down at 1100 Hz and about 24 dB down an octave lower. If not, stop.
   Then put a capacitor in series with the tweeter for the first tests.

FILTERS
   Woofers     high-pass 18 Hz BW2; Linkwitz transform 36.3 Hz, Q 0.71
               to 28 Hz, Q 0.707; low-pass 200 Hz BW4
   Midrange    high-pass 200 Hz BW4; low-pass 1100 Hz LR4
   Tweeter     high-pass 1100 Hz LR4
   The transform starts from a CALCULATED box. Measure the finished one and write
   the files again: generate_minidsp.py --box-fc ... --box-q ...
