"""Regression tests for the Literature Review 001 publication checks."""
from hashlib import sha256
from pathlib import Path
import runpy
from tempfile import TemporaryDirectory
import unittest

VERIFIER = (
    Path(__file__).resolve().parents[1]
    / "literature/review-001/scripts/verify_public_package.py"
)
VERIFIER_FUNCTIONS = runpy.run_path(str(VERIFIER))


class PublicLiteraturePackageTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.payload = self.root / ".licenses" / "notice.txt"
        self.payload.parent.mkdir()
        self.payload.write_text("Fixture notice\n", encoding="utf-8")
        self.entry = f"{sha256(self.payload.read_bytes()).hexdigest()}  .licenses/notice.txt\n"
        self.manifest = self.root / "SHA256SUMS"
        self.manifest.write_text(self.entry, encoding="utf-8")

    def verify_manifest(self):
        return VERIFIER_FUNCTIONS["verify_manifest"](self.root)

    def scan_disclosure(self):
        return VERIFIER_FUNCTIONS["scan_disclosure"](self.root)

    def test_exact_manifest_coverage_includes_hidden_files(self):
        self.assertEqual(self.verify_manifest(), 1)
        (self.root / "unlisted.txt").write_text("Unlisted fixture", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "unlisted.*unlisted.txt"):
            self.verify_manifest()

    def test_missing_manifest_file_and_outside_path_are_rejected(self):
        self.manifest.write_text(self.entry.replace(".licenses/notice.txt", "../outside.txt"), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "unsafe manifest path"):
            self.verify_manifest()
        self.manifest.write_text(self.entry.replace(".licenses/notice.txt", "missing.txt"), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "missing.*missing.txt"):
            self.verify_manifest()

    def test_duplicate_entries_cannot_mask_missing_coverage(self):
        self.manifest.write_text(self.entry * 2, encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "duplicate manifest entry"):
            self.verify_manifest()

    def test_checksum_mismatch_is_rejected(self):
        self.payload.write_text("Changed fixture", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "checksum mismatch"):
            self.verify_manifest()

    def test_verifier_scans_itself_without_matching_its_regex_literals(self):
        candidate = self.root / VERIFIER.name
        candidate.write_bytes(VERIFIER.read_bytes())
        self.scan_disclosure()
        synthetic_session = "-".join(("0" * 8, "0" * 4, "0" * 4, "0" * 4, "0" * 12))
        with candidate.open("a", encoding="utf-8") as stream:
            stream.write(f"\n# Synthetic session: {synthetic_session}\n")
        with self.assertRaisesRegex(ValueError, f"session identifier.*{VERIFIER.name}") as error:
            self.scan_disclosure()
        self.assertNotIn(synthetic_session, str(error.exception))

    def test_public_url_is_allowed_but_local_host_path_is_rejected(self):
        self.payload.write_text("https://www.ncbi.nlm.nih.gov/home/example/\n", encoding="utf-8")
        self.scan_disclosure()
        path = "/" + "home" + "/example/private.txt"
        self.payload.write_text(f"Local path: {path}\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "local host path"):
            self.scan_disclosure()
