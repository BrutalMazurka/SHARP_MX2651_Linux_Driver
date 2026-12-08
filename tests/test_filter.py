import importlib.machinery
import importlib.util
import os
from pathlib import Path
import subprocess
import tempfile
import time
import unittest

ROOT = Path(__file__).resolve().parents[1]
FILTER = ROOT / "src/sharp-mx2651-raster-v02"
PPD = ROOT / "ppd/Sharp-MX-2651-Raster-v02.ppd"
loader = importlib.machinery.SourceFileLoader("sharp", str(FILTER))
spec = importlib.util.spec_from_loader(loader.name, loader)
sharp = importlib.util.module_from_spec(spec)
loader.exec_module(sharp)

class TestFilter(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR"))
        cls.work = Path(cls.temp.name)
        cls.env = {**os.environ, "PPD": str(PPD), "TMPDIR": str(cls.work)}
        gray = "%!PS\n<< /PageSize [595 842] >> setpagedevice\n0.5 setgray 50 50 100 100 rectfill showpage\n"
        color = "1 0 0 setrgbcolor 100 100 100 100 rectfill showpage\n"
        for name, content in [("gray", gray), ("mixed", gray + color)]:
            ps = cls.work / (name + ".ps")
            ps.write_text(content)
            subprocess.run([sharp.GS, "-q", "-dSAFER", "-dBATCH", "-dNOPAUSE", "-sDEVICE=pdfwrite",
                            "-sOutputFile="+str(cls.work/(name+".pdf")), str(ps)], check=True, env=cls.env)

    @classmethod
    def tearDownClass(cls):
        cls.temp.cleanup()

    def run_filter(self, opts="", name="gray", stdin=False, copies="1", env=None):
        p = self.work / (name+".pdf")
        args = [str(FILTER), "1", "test", "test", copies, opts]
        return subprocess.run(args if stdin else args+[str(p)],
                              input=p.read_bytes() if stdin else None,
                              capture_output=True, env=env or self.env, timeout=90)

    def assert_job(self, job, color):
        self.assertEqual(job.returncode, 0, job.stderr.decode())
        self.assertTrue(job.stdout.startswith(sharp.UEL))
        self.assertTrue(job.stdout.endswith(sharp.UEL))
        self.assertIn(b"RENDERMODE="+(b"COLOR" if color else b"GRAYSCALE"), job.stdout[:200])

    def test_color_and_mono(self):
        self.assert_job(self.run_filter("ColorModel=RGB Resolution=600dpi", "mixed"), True)
        self.assert_job(self.run_filter("ColorModel=Gray Resolution=600dpi", "mixed", stdin=True), False)

    def test_auto(self):
        self.assert_job(self.run_filter("ColorModel=Auto Resolution=300dpi"), False)
        self.assert_job(self.run_filter("ColorModel=Auto Resolution=300dpi", "mixed"), True)

    def test_conflicting_color_options(self):
        for opts in (
            "ColorModel=Gray print-color-mode=color",
            "print-color-mode=color ColorModel=Gray",
            "ColorModel=RGB print-color-mode=monochrome",
            "ColorModel=Auto print-color-mode=monochrome",
            "ColorModel=Gray print-color-mode=auto",
            "ColorModel=Grayscale print-color-mode=color",
            "ColorModel=Greyscale print-color-mode=color",
        ):
            with self.subTest(opts=opts):
                job = self.run_filter(opts + " Resolution=300dpi", "mixed")
                self.assert_job(job, False)
                self.assertIn(b"effective=mono", job.stderr)
                self.assertNotIn(b"Checking RGB pixels", job.stderr)
                self.assertNotIn(b"Rasterizing PDF", job.stderr)
        for opts in ("ColorModel=Auto print-color-mode=color", "ColorModel=RGB print-color-mode=auto"):
            with self.subTest(opts=opts):
                job = self.run_filter(opts + " Resolution=300dpi", "gray")
                self.assert_job(job, False)
                self.assertIn(b"effective=auto", job.stderr)
                self.assert_job(self.run_filter(opts + " Resolution=300dpi", "mixed"), True)

    def test_single_color_option_overrides_default(self):
        # A PPD default is used only if no explicit color choice was supplied.
        defaults = {**sharp.DEFAULTS, "colormodel": "Gray"}
        self.assertEqual(sharp.select("print-color-mode=color", defaults)[0], "color")
        self.assertEqual(sharp.select("", defaults)[0], "mono")
        self.assertEqual(sharp.select("ColorModel=RGB", defaults)[0], "color")
        self.assertEqual(sharp.select("ColorModel=Gray", sharp.DEFAULTS)[0], "mono")

    def test_quality_and_media(self):
        job = self.run_filter("ColorModel=RGB Resolution=300dpi SharpQuality=Enhanced InputSlot=Tray2 MediaType=Recycled")
        self.assert_job(job, True)
        self.assertIn(b"RESOLUTION=300", job.stdout[:200])
        self.assertIn(bytes.fromhex("c005f826"), job.stdout[:512])
        self.assertIn(b"Recycled\xf8\x27", job.stdout[:512])
        self.assert_job(self.run_filter("print-color-mode=monochrome print-quality=5"), False)

    def test_manual_bypass_trays(self):
        for source, number in [("Tray1", 4), ("Tray2", 5), ("Tray3", 7), ("Bypass", 3), ("Manual", 2)]:
            job = self.run_filter("ColorModel=Gray Resolution=300dpi InputSlot="+source)
            self.assert_job(job, False)
            self.assertIn(bytes([0xc0, number, 0xf8, 0x26]), job.stdout[:512])

    def test_defaults_and_ipp(self):
        path = self.work / "changed.ppd"
        path.write_text(PPD.read_text().replace("*DefaultColorModel: RGB", "*DefaultColorModel: Gray"))
        self.assert_job(self.run_filter("print-quality=3 media-source=main media-type=stationery",
                                       env={**self.env, "PPD": str(path)}), False)

    def test_failures(self):
        for opts in ["Resolution=1200dpi", "InputSlot=Tray4", "MediaType=Labels",
                     "MediaType=Heavy Duplex=DuplexNoTumble", "ColorModel=bogus"]:
            job = self.run_filter(opts)
            self.assertNotEqual(job.returncode, 0)
            self.assertEqual(job.stdout, b"")
        (self.work/"invalid.pdf").write_bytes(b"not PDF")
        job = self.run_filter(name="invalid")
        self.assertNotEqual(job.returncode, 0)
        self.assertEqual(job.stdout, b"")
        job = self.run_filter(copies="2")
        self.assertNotEqual(job.returncode, 0)
        self.assertEqual(job.stdout, b"")

    def test_cancel_during_rasterization(self):
        # Wait for the real filter to enter the expensive Ghostscript pass,
        # then terminate it as CUPS would. This is not a backend/printer test.
        job_tmp = self.work / "cancel-spool"
        job_tmp.mkdir()
        log_path = self.work / "cancel-stderr.txt"
        output = self.work / "cancel-output.prn"
        env = {**self.env, "TMPDIR": str(job_tmp)}
        args = [str(FILTER), "1", "test", "cancel", "1",
                "ColorModel=RGB Resolution=600dpi SharpQuality=Enhanced",
                str(self.work / "mixed.pdf")]
        with log_path.open("wb") as log, output.open("wb") as data:
            proc = subprocess.Popen(args, stdout=data, stderr=log, env=env)
            try:
                deadline = time.monotonic() + 15
                while b"Rasterizing PDF" not in log_path.read_bytes():
                    self.assertIsNone(proc.poll(), log_path.read_text())
                    self.assertLess(time.monotonic(), deadline, "Raster stage not reached")
                    time.sleep(0.01)
                # Give Ghostscript time to start; 1200 dpi on two A4 pages
                # keeps the conversion busy on typical CI systems.
                time.sleep(0.08)
                self.assertIsNone(proc.poll(), log_path.read_text())
                proc.terminate()
                status = proc.wait(timeout=10)
                self.assertNotEqual(status, 0)
                self.assertIn(b"Job cancelled", log_path.read_bytes())
            finally:
                if proc.poll() is None:
                    proc.kill()
                    proc.wait(timeout=10)
        self.assertEqual(output.stat().st_size, 0)
        self.assertEqual(list(job_tmp.iterdir()), [])

    def test_ppm_and_mapping(self):
        p = self.work/"probe-test.ppm"
        p.write_bytes(b"P6\n# comment\n1 1\n255\n\x00\x00\x00P6\n1 1\n255\n\xff\x00\x00")
        self.assertTrue(sharp.ppm_has_color(p))
        p.write_bytes(b"P6\n1 1\n255\n\x00")
        with self.assertRaises(sharp.PrintError):
            sharp.ppm_has_color(p)
        config = self.work/"tray-map.json"
        config.write_text('{"tray4": 20, "bypass": 19}')
        old = sharp.CONFIG
        try:
            sharp.CONFIG = config
            self.assertEqual(sharp.tray_number("tray4"), 20)
            self.assertEqual(sharp.tray_number("bypass"), 19)
        finally:
            sharp.CONFIG = old

if __name__ == "__main__":
    unittest.main(verbosity=2)
