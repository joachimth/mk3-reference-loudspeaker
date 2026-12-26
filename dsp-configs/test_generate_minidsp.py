"""
python3 -m unittest discover -s dsp-configs

Reads the files that lie in the repository, as a miniDSP would, and holds them
against the analogue formulas written out here, not against the generator's own.
"""
import math
import re
import subprocess
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import generate_minidsp as gen  # noqa: E402

FILES = HERE / "minidsp-files"
RATES = {"4x10-HD-96kHz": 96000, "2x4-not-HD-48kHz": 48000}
KEYS = ("b0", "b1", "b2", "a1", "a2")


def read(path):
    """Strict reader of the import syntax; returns the biquads."""
    lines = path.read_text().split("\n")
    assert all(line.endswith(",") for line in lines[:-1]), path
    assert not lines[-1].endswith(","), path
    lines = [line.rstrip(",") for line in lines]
    assert len(lines) == 8 * 6, path
    out = []
    for i in range(8):
        head, *rest = lines[6 * i:6 * i + 6]
        assert head == f"biquad{i + 1}", path
        values = []
        for key, line in zip(KEYS, rest):
            match = re.fullmatch(rf"{key}=(-?\d+\.\d+)", line)
            assert match, f"{path}: {line}"
            values.append(float(match[1]))
        out.append(values)
    return out


def level(biquads, f, rate):
    """What the unit does: y = b0 x + b1 x1 + b2 x2 + a1 y1 + a2 y2."""
    z1 = complex(math.cos(2 * math.pi * f / rate), -math.sin(2 * math.pi * f / rate))
    h = 1
    for b0, b1, b2, a1, a2 in biquads:
        h *= (b0 + b1 * z1 + b2 * z1 ** 2) / (1 - a1 * z1 - a2 * z1 ** 2)
    return 20 * math.log10(abs(h))


def db(x):
    return 20 * math.log10(x)


def warped(f, fc, rate):
    """f/fc as the bilinear transform sees it."""
    return math.tan(math.pi * f / rate) / math.tan(math.pi * fc / rate)


def lr4(x):                                  # x: f/fc for a low-pass, fc/f for a high-pass
    return -db(1 + x ** 4)


def bw(x, order):
    return -10 * math.log10(1 + x ** (2 * order))


def transform(f, f0=41.0, q0=0.80, fp=28.0, qp=0.707):
    def poly(fc, q):
        return abs(complex(fc * fc - f * f, f * fc / q))
    return db(poly(f0, q0) / poly(fp, qp))


def each():
    for folder, rate in RATES.items():
        yield folder, rate, {n: read(FILES / folder / f"{n}-{rate // 1000}kHz.txt") for n in ("woofer", "mid", "tweeter")}


class CommittedFiles(unittest.TestCase):
    def test_every_tweeter_file_has_its_high_pass(self):
        found = sorted(FILES.rglob("*tweeter*"))
        self.assertEqual(len(found), len(RATES))
        for path in found:
            rate = RATES[path.parent.name]
            biquads = read(path)
            self.assertAlmostEqual(level(biquads, 1100, rate), -6.02, delta=0.05)
            for f in (20, 50, 100, 200, 400, 550, 800, 2000, 5000):
                self.assertAlmostEqual(level(biquads, f, rate), lr4(1 / warped(f, 1100, rate)), delta=0.05, msg=f"{path} {f} Hz")
            self.assertLess(level(biquads, 550, rate), -24)

    def test_midrange_is_held_from_both_sides(self):
        for folder, rate, chans in each():
            for f in (50, 100, 200, 500, 1100, 2200, 4400):
                want = bw(1 / warped(f, 200, rate), 4) + lr4(warped(f, 1100, rate))
                self.assertAlmostEqual(level(chans["mid"], f, rate), want, delta=0.05, msg=f"{folder} {f} Hz")

    def test_woofer_has_subsonic_transform_and_low_pass(self):
        for folder, rate, chans in each():
            for f in (10, 18, 25, 28, 41, 60, 100, 200, 400):
                want = bw(18 / f, 2) + transform(f) + bw(warped(f, 200, rate), 4)
                self.assertAlmostEqual(level(chans["woofer"], f, rate), want, delta=0.05, msg=f"{folder} {f} Hz")

    def test_stable_and_within_the_units_number_format(self):
        """5.23 on the older 2x4: under 16, and the filter survives rounding to 2^-23."""
        for folder, rate, chans in each():
            for name, biquads in chans.items():
                rounded = [[round(v * 2 ** 23) / 2 ** 23 for v in b] for b in biquads]
                for *b, a1, a2 in rounded:
                    self.assertLess(max(map(abs, (*b, a1, a2))), 16)
                    self.assertTrue(abs(a2) < 1 and abs(a1) < 1 - a2, f"{folder} {name}")
                for f in (18, 28, 50, 200, 1100, 5000):
                    self.assertAlmostEqual(level(rounded, f, rate), level(biquads, f, rate), delta=0.3, msg=f"{folder} {name} {f} Hz")

    def test_no_output_is_boosted_over_full_scale(self):
        text = (FILES / "README.txt").read_text()
        for folder, rate, chans in each():
            for label, name in (("Woofers", "woofer"), ("Midrange", "mid"), ("Tweeter", "tweeter")):
                gain = float(re.search(rf"{label}\s+{name}-\.\.\.txt\s+(-?[\d.]+) dB", text)[1])
                peak = max(level(chans[name], 10 * 1.02 ** i, rate) for i in range(380))
                self.assertLessEqual(gain + peak, 0.01, f"{folder} {name}")

    def test_the_files_are_the_generators(self):
        want = gen.files(gen.parser().parse_args([]))
        have = {str(p.relative_to(FILES)): p.read_text() for p in FILES.rglob("*") if p.is_file()}
        self.assertEqual(have, want)


class Generator(unittest.TestCase):
    def test_an_unknown_filter_is_refused(self):
        for kind in ("BW4", "lr8", "", None):
            with self.assertRaises(ValueError):
                gen.crossover(kind, "hp", 1100, 96000)

    def test_a_tweeter_crossed_too_low_is_refused(self):
        with self.assertRaises(ValueError):
            gen.files(gen.parser().parse_args(["--tweeter-hp", "110"]))


class TheOldFiles(unittest.TestCase):
    """The v9 XML files had no tweeter high-pass. They are not to come back, nor to be pointed at."""

    def test_no_xml_file_and_no_text_that_loads_one(self):
        root = HERE.parent
        tracked = subprocess.run(["git", "ls-files", "-z"], cwd=root, capture_output=True, text=True, check=True).stdout.split("\0")
        self.assertEqual([p for p in tracked if p.startswith("dsp") and p.endswith(".xml") and (root / p).exists()], [])
        old = re.compile(r"mk[23][\w-]*\.xml|generate_minidsp_xml|generate_biquads")
        # Where the withdrawal itself is told.
        told = {"CHANGELOG.md", "DESIGN_DECISIONS.md", "dsp-configs/README.md", "dsp-configs/test_generate_minidsp.py",
                ".github/workflows/delete-old-dsp-files.yml"}
        hits = [p for p in tracked if p.endswith((".md", ".py", ".yml", ".html")) and p not in told
                and (root / p).exists() and old.search((root / p).read_text())]
        self.assertEqual(hits, [])


if __name__ == "__main__":
    unittest.main()
