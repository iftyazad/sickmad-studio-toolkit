import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest


ROOT = Path(__file__).resolve().parents[1] / ".claude/skills"
AUDIO = ROOT / "check-audio-delivery/scripts/measure_mix.py"
EVIDENCE = ROOT / "audit-explainer-evidence/scripts/check_evidence.py"
SAMPLE = ROOT / "audit-explainer-evidence/examples/repair-workshop.json"


def run(script, *args):
    return subprocess.run(
        [sys.executable, "-B", str(script), *map(str, args)],
        capture_output=True, encoding="utf-8", check=False,
    )


class DeliveryAudioTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not shutil.which("ffmpeg"):
            raise unittest.SkipTest("FFmpeg required")
        work = TemporaryDirectory()
        cls.addClassCleanup(work.cleanup)
        cls.tone = Path(work.name) / "tone.wav"
        cls.silent = Path(work.name) / "silent.wav"
        for source, target in (("sine=frequency=440", cls.tone), ("anullsrc", cls.silent)):
            subprocess.run(
                ["ffmpeg", "-hide_banner", "-loglevel", "error", "-f", "lavfi", "-i", source,
                 "-t", "2", target], check=True,
            )

    def test_real_tone_observations_and_matching_thresholds(self):
        process = run(AUDIO, self.tone)
        self.assertEqual(process.returncode, 0, process.stderr)
        observed = json.loads(process.stdout)["observed"]
        check = run(AUDIO, self.tone, "--target-lufs", observed["integrated_lufs"],
                    "--tolerance-lu", "0", "--max-dbtp", "0")
        self.assertEqual(check.returncode, 0, check.stderr)
        self.assertLess(observed["true_peak_dbtp"], 0)

    def test_mismatch_reports_loudness_and_peak(self):
        check = run(AUDIO, self.tone, "--target-lufs", "-80", "--tolerance-lu", "1",
                    "--max-dbtp", "-100")
        self.assertEqual(check.returncode, 1, check.stderr)
        self.assertEqual(len(json.loads(check.stdout)["issues"]), 2)

    def test_silence_and_absent_track(self):
        result = run(AUDIO, self.silent)
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIsNone(json.loads(result.stdout)["observed"]["integrated_lufs"])
        missing = run(AUDIO, self.tone, "--track", "1")
        self.assertEqual(missing.returncode, 2)
        self.assertEqual(missing.stdout, "")


class ExplainerEvidenceTests(unittest.TestCase):
    def test_fresh_evidence_then_expiration(self):
        ok = run(EVIDENCE, SAMPLE, "--as-of", "2025-07-01T15:00:00Z")
        self.assertEqual(ok.returncode, 0, ok.stderr)
        self.assertEqual(json.loads(ok.stdout)["claims"][0]["current_origins"], 2)
        stale = run(EVIDENCE, SAMPLE, "--as-of", "2025-07-01T18:00:01Z")
        self.assertEqual(stale.returncode, 1, stale.stderr)
        self.assertEqual(json.loads(stale.stdout)["claims"][0]["current_origins"], 0)

    def test_reprinted_notice_counts_as_one_origin(self):
        data = json.loads(SAMPLE.read_text(encoding="utf-8"))
        data["sources"][1]["origin"] = "  WORKSHOP   ORGANIZER "
        self.run_case(data, 1, lambda report: self.assertEqual(report["claims"][0]["current_origins"], 1))

    def test_missing_note_and_unknown_source_are_reported(self):
        data = json.loads(SAMPLE.read_text(encoding="utf-8"))
        data["claims"][1].pop("on_screen_note")
        data["claims"][1]["sources"] = ["missing"]
        self.run_case(data, 1, lambda report: self.assertEqual(len(report["claims"][1]["issues"]), 2))

    def test_does_not_treat_empty_register_as_success(self):
        self.run_case({"sources": [], "claims": []}, 2, self.assertIsNone)

    def run_case(self, value, code, verify):
        with TemporaryDirectory() as work:
            temp = Path(work) / "register.json"
            temp.write_text(json.dumps(value), encoding="utf-8")
            check = run(EVIDENCE, temp, "--as-of", "2025-07-01T15:00:00Z")
        self.assertEqual(check.returncode, code, check.stderr)
        verify(json.loads(check.stdout) if check.stdout else None)
