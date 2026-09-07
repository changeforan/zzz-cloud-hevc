import csv
import hashlib
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location(
    "check_release_materials", ROOT / "tools/check-release-materials.py")
checker = importlib.util.module_from_spec(spec)
spec.loader.exec_module(checker)


FIELDS = checker.FIELDS


class ReleaseMaterialTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.candidate = self.root / "candidate"
        self.source = self.root / "source"
        self.candidate.mkdir()
        self.source.mkdir()
        self.inventory = self.root / "inventory.csv"

    def tearDown(self):
        self.temp.cleanup()

    def row(self, **changes):
        row = {field: "unknown" for field in FIELDS}
        row.update({
            "component": "synthetic",
            "version": "1",
            "binary_paths": "bin/tool",
            "license_evidence": "LICENSE",
            "notice_paths": "NOTICE",
            "source_delivery": "src/source.c",
            "build_recipe": "recipe/build.txt",
            "review_evidence": "review.txt",
            "source_requirement": "required",
            "source_origin": "corresponding-source",
            "source_sha256": "unknown",
            "binary_sha256": "unknown",
            "local_patches": "none",
            "status": "verified",
            "unresolved_gaps": "none",
        })
        row.update(changes)
        return row

    def write_inventory(self, rows, fields=FIELDS):
        with self.inventory.open("w", newline="", encoding="utf-8") as stream:
            writer = csv.DictWriter(stream, fieldnames=fields)
            writer.writeheader()
            writer.writerows(rows)

    def materialize_valid(self, row=None):
        row = row or self.row()
        for relative, content in (
            ("bin/tool", b"synthetic binary"),
            ("LICENSE", b"license"),
            ("NOTICE", b"notice"),
        ):
            path = self.candidate / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(content)
        for relative, content in (
            ("src/source.c", b"source"),
            ("recipe/build.txt", b"recipe"),
            ("review.txt", b"human review"),
        ):
            path = self.source / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(content)
        row["source_sha256"] = hashlib.sha256(b"source").hexdigest()
        row["binary_sha256"] = hashlib.sha256(b"synthetic binary").hexdigest()
        self.write_inventory([row])
        manifest = self.root / "manifest.json"
        manifest.write_text(json.dumps({"schema_version": 1, "files": {}}), encoding="utf-8")
        return row, manifest

    def check(self, mode, manifest=None):
        rows, errors = checker.validate_rows(self.inventory)
        if errors:
            return errors
        return checker.check_materials(
            rows, self.candidate, self.source, manifest, mode == "strict")

    def test_schema_validation_rejects_missing_column_and_duplicate(self):
        self.write_inventory([{field: row[field] for field in FIELDS[:-1]}
                              for row in [self.row(), self.row(component="synthetic")]],
                             fields=FIELDS[:-1])
        rows, errors = checker.validate_rows(self.inventory)
        self.assertEqual(rows, [])
        self.assertIn("inventory missing columns", errors[0])

        self.write_inventory([self.row(), self.row(component="synthetic")])
        _, errors = checker.validate_rows(self.inventory)
        self.assertTrue(any("duplicate component" in error for error in errors))

    def test_candidate_mode_allows_pending_evidence(self):
        row = self.row(status="pending", unresolved_gaps="source review pending",
                       source_delivery="unknown", review_evidence="unknown")
        self.write_inventory([row])
        self.assertEqual(self.check("candidate"), [])
        self.assertTrue(self.check("strict"))

    def test_strict_requires_source_and_notices(self):
        row = self.row(source_delivery="src/missing.tar.gz", notice_paths="NOTICE")
        self.write_inventory([row])
        errors = self.check("strict")
        self.assertTrue(any("missing source delivery" in error for error in errors))
        self.assertTrue(any("missing notice" in error for error in errors))

    def test_notice_only_exception_can_be_verified(self):
        row, manifest = self.materialize_valid(self.row(
            component="permissive", source_requirement="notice-only",
            source_delivery="not-required", source_origin="prebuilt-upstream"))
        self.assertEqual(self.check("strict", manifest), [])
        self.assertEqual(row["source_requirement"], "notice-only")

    def test_checksum_mismatch_is_blocking(self):
        row, manifest = self.materialize_valid()
        row["source_sha256"] = "0" * 64
        self.write_inventory([row])
        self.assertTrue(any("source checksum mismatch" in error
                           for error in self.check("strict", manifest)))

    def test_local_marker_and_unreviewed_snapshot_are_rejected(self):
        row, manifest = self.materialize_valid(self.row(
            status="pending", unresolved_gaps="review pending",
            source_origin="source-snapshot"))
        (self.candidate / "LOCAL-TEST-ONLY.txt").write_text("local", encoding="utf-8")
        errors = self.check("strict", manifest)
        self.assertTrue(any("local-only marker" in error for error in errors))
        self.assertTrue(any("status=verified" in error for error in errors))

    def test_traversal_and_symlink_escape_are_rejected(self):
        row = self.row(binary_paths="../outside")
        self.write_inventory([row])
        _, errors = checker.validate_rows(self.inventory)
        self.assertTrue(any("unsafe path" in error for error in errors))

        row = self.row()
        self.write_inventory([row])
        outside = self.root / "outside"
        outside.mkdir()
        (self.candidate / "bin").mkdir()
        (self.candidate / "bin" / "tool").symlink_to(outside / "tool")
        (outside / "tool").write_bytes(b"outside")
        errors = self.check("candidate")
        self.assertTrue(any("symlink escapes root" in error for error in errors))

    def test_strict_synthetic_reviewed_fixture_passes(self):
        _, manifest = self.materialize_valid()
        self.assertEqual(self.check("strict", manifest), [])


if __name__ == "__main__":
    unittest.main()
