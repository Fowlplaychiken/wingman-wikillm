import hashlib
import os
import re
import shutil
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch

import build
from wiki_llm.dependencies.wingman_wiki.snapshots import EDITION_FILENAME, EDITION_SHA256
from wiki_llm.dependencies.wingman_wiki.library import lookup, record_note


class DistributionPrivacyTests(unittest.TestCase):
    def test_installed_cockpit_guide_and_readme_work_from_the_zip(self):
        from wiki_llm.dependencies.wingman_wiki.reference import guide_status
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp)
            with zipfile.ZipFile(build.build(target / "dist")) as bundle:
                bundle.extractall(target)
            skill = target / "wiki_llm"
            guide = "guides/cockpit-companions.md"
            readme = (skill / "README.md").read_text(encoding="utf-8")
            self.assertIn("](" + guide + ")", readme)
            self.assertTrue((skill / "logo.png").read_bytes().startswith(b"\x89PNG"))
            self.assertEqual(guide_status(skill / "guides")["status"], "ready")
            views = list((skill / "dependencies").glob("wingman_wiki_v*/field_view.py"))
            self.assertEqual(len(views), 1)
            self.assertTrue(views[0].with_suffix(".html").is_file())
            page = skill / guide
            page.write_text(re.sub(r"Reviewed \d{4}-\d\d-\d\d", "Reviewed 2026-02-30",
                                   page.read_text(encoding="utf-8")), encoding="utf-8")
            status = guide_status(skill / "guides")
            self.assertEqual(status["status"], "partial")
            self.assertEqual(status["unreadable"], ["Cockpit displays and voice controls"])

    def test_release_excludes_operator_notes_even_inside_checkout(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            package = root / "wiki_llm"
            shutil.copytree(build.PACKAGE, package)
            (root / "docs").mkdir()
            for name in (*build.DOCUMENTS, *build.BINARY_FILES):
                shutil.copyfile(build.ROOT / name, root / name)
            marker = "PRIVATE-OBSERVATION-573A"
            (root / "docs" / "private.webp").write_bytes(marker.encode())
            for relative in ("guides/personal-draft.md", "notes/local.md", "wiki.sqlite3", "docs/private.webp",
                             "editions/personal.jsonl.gz", "snapshots/private.json", "exports/pilot.json"):
                file = package / relative
                file.parent.mkdir(parents=True, exist_ok=True)
                file.write_text(marker, encoding="utf-8")
            db = root / "personal" / "wiki.sqlite3"
            record_note("local", "Local", marker, status="reviewed", db_path=db)
            with patch.object(build, "ROOT", root), patch.object(build, "PACKAGE", package), patch.dict(
                    os.environ, {"SC_WIKI_DB": str(db)}):
                archive = build.build(root / "dist")
            version = re.search(r"^version: ([0-9.]+)$", (package / "default_config.yaml").read_text(), re.M)[1]
            namespace = "wingman_wiki_v" + version.replace(".", "_")
            with zipfile.ZipFile(archive) as bundle:
                edition = "wiki_llm/editions/" + EDITION_FILENAME
                self.assertEqual(set(bundle.namelist()), {
                    "wiki_llm/" + name.replace("dependencies/wingman_wiki/", f"dependencies/{namespace}/")
                    for name in (*build.FILES, *build.BINARY_FILES, *build.DOCUMENTS)} | {edition})
                self.assertEqual(hashlib.sha256(bundle.read(edition)).hexdigest(), EDITION_SHA256)
                self.assertFalse(any(marker.encode() in bundle.read(k) for k in bundle.namelist()))

    def test_wrong_or_missing_starter_library_cannot_ship(self):
        with tempfile.TemporaryDirectory() as tmp:
            package = Path(tmp) / "wiki_llm"
            shutil.copytree(build.PACKAGE, package)
            source = package / "editions" / EDITION_FILENAME
            with patch.object(build, "PACKAGE", package):
                source.write_bytes(b"personal export")
                with self.assertRaisesRegex(ValueError, "checksum"):
                    build.build(Path(tmp) / "release")
                source.unlink()
                with self.assertRaises(FileNotFoundError):
                    build.build(Path(tmp) / "release")
            self.assertEqual(list(Path(tmp).rglob("*.zip")), [])

    def test_binary_banner_is_exact_and_readme_relative(self):
        members = build.package_members("0.1.2")
        self.assertIn(b"](docs/field-guide.webp)", members["README.md"])
        self.assertEqual(members["docs/field-guide.webp"],
                         (build.ROOT / "docs/field-guide.webp").read_bytes())
        self.assertEqual(members["docs/field-guide.webp"][:4], b"RIFF")
        self.assertEqual(members["docs/field-guide.webp"][8:12], b"WEBP")

    def test_archives_are_deterministic_and_portable(self):
        with tempfile.TemporaryDirectory() as tmp:
            first = build.build(Path(tmp) / "first")
            second = build.build(Path(tmp) / "second")
            self.assertEqual(first.read_bytes(), second.read_bytes())
            with zipfile.ZipFile(first) as bundle:
                for entry in bundle.infolist():
                    self.assertNotIn("\\", entry.filename)
                    self.assertEqual(entry.date_time, (1980, 1, 1, 0, 0, 0))
                    self.assertEqual(entry.create_system, 3)
                    self.assertEqual(entry.external_attr >> 16, 0o100644)

    def test_two_users_share_public_references_but_never_each_others_notes(self):
        with tempfile.TemporaryDirectory() as tmp:
            first, other = (Path(tmp) / user / "wiki.sqlite3" for user in ("one", "two"))
            record_note("quasar", "Quasar", "My observation", status="reviewed", db_path=first)
            guides = build.PACKAGE / "guides"
            self.assertTrue(lookup(guides, "quasar", db_path=first)["references"])
            self.assertFalse(lookup(guides, "quasar", db_path=other)["references"])
            notes = first.parent / "notes"
            notes.mkdir()
            (notes / "sample.md").write_text(
                "# SolsticeMap\n\nReviewed 2026-12-01.\n\n## Landmark\n\nSpare filters in bay five.\n",
                encoding="utf-8",
            )
            results = lookup(guides, "SolsticeMap", db_path=first)["references"]
            self.assertIn("Spare filters", results[0]["excerpt"])
            self.assertFalse(lookup(guides, "SolsticeMap", db_path=other)["references"])
            self.assertEqual(lookup(guides, "Aberdeen", db_path=first)["references"],
                             lookup(guides, "Aberdeen", db_path=other)["references"])
