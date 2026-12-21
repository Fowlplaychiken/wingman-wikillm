"""Player memory uses the installed offline lookup, even after a restart."""
import socket
import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from wiki_llm.dependencies.wingman_wiki.library import (
    lookup, note_history, note_topics, record_note,
)


class RecallTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.db = Path(tmp.name) / "wiki.sqlite3"
        self.guides = Path(__file__).resolve().parents[1] / "wiki_llm" / "guides"
        self.enterContext(patch.object(socket, "socket", side_effect=AssertionError("unexpected network")))

    def save(self, slug, title, finding, revision=0, status="reviewed", build=None, **kwargs):
        return record_note(slug, title, finding, status=status, previous_revision=revision,
                           game_build=build, db_path=self.db, **kwargs)

    def ask(self, question, build=None):
        return lookup(self.guides, question, build, self.db, notes_only=True)

    def test_new_conversation_retrieves_correction_and_follows_only_one_reviewed_link(self):
        self.save("filters", "Supplies", "Spare filters in bay two.")
        self.save("cargo", "Ursa cargo", "Four crates.", related="filters")
        self.save("parking", "Ursa parking", "East gate.", aliases="rover, Moon Buggy", related="cargo")
        q = "Where did we leave the rover?"
        first = self.ask(q)["references"][0]
        self.assertEqual(first["excerpt"], "East gate.")
        self.assertEqual(first["related_topics"], [{"slug": "cargo", "title": "Ursa cargo"}])
        self.assertNotIn("Four crates", str(first))
        self.assertNotIn("filters", str(first))
        self.save("parking", "Ursa parking", "Check the south gate.", 1, "draft")
        self.assertEqual(self.ask(q)["references"], [first])
        self.assertEqual(note_topics("Moon Buggy", self.db)[0]["revision"], 2)
        self.save("parking", "Ursa parking", "North gate.", 2)
        corrected = self.ask("Where did we park the MOON BUGGY?")["references"][0]
        self.assertEqual((corrected["excerpt"], corrected["revision"]), ("North gate.", 3))
        self.assertEqual(corrected["related_topics"], first["related_topics"])
        self.assertFalse(corrected["live_state"])
        self.assertNotIn("aliases", corrected)
        self.assertEqual(note_history("parking", self.db)[0]["aliases"], "rover, Moon Buggy")
        self.assertEqual(self.ask("cargo")["references"][0]["excerpt"], "Four crates.")
        self.save("cargo", "Ursa cargo", "Emptied.", 1, "withdrawn")
        self.assertNotIn("related_topics", self.ask(q)["references"][0])
        self.save("parking", "Ursa parking", "Removed.", 3, "withdrawn")
        self.assertFalse(self.ask(q)["references"])
        self.assertFalse(note_topics("Moon Buggy", self.db))
        self.save("parking", "Ursa parking", "Garage.", 4)
        self.assertFalse(self.ask(q)["references"])

    def test_ask_before_disclosing_any_finding_for_a_shared_name(self):
        for slug, title, build in (("west", "Western Keep", "5.0-LIVE"), ("east", "Eastern Keep", "5.0-PTU")):
            self.save(slug, title, "Private location.", build=build, aliases="Camp 12")
        ambiguous = self.ask("Camp 12")
        self.assertEqual(ambiguous["status"], "ambiguous_note_alias")
        self.assertEqual(set(ambiguous["note_titles"]), {"Western Keep", "Eastern Keep"})
        self.assertNotIn("Private location", str(ambiguous))
        self.assertFalse(self.ask("Camp 120")["references"])
        self.assertFalse(self.ask("Camp 12 on Hurston")["references"])
        self.assertEqual(self.ask("Camp 12 on PTU")["references"][0]["slug"], "east")
        self.assertEqual(self.ask("Camp 12 Western Keep")["references"][0]["slug"], "west")
        self.assertFalse(self.ask("east", "5.0-LIVE")["references"])

    def test_name_changes_are_explicit_reviewed_and_atomic(self):
        args = ("depot", "Western Keep", "Lockers upstairs.")
        self.save(*args, aliases="Tin Roof")
        self.assertTrue(self.save(*args, aliases="Tin Roof")["unchanged"])
        with self.assertRaises(ValueError):
            self.save(*args, aliases="New Name")
        for field in ({"aliases": "not\nvalid"}, {"related": "depot"}, {"related": "missing"},
                      {"aliases": "draft", "status": "draft"}, {"aliases": ",".join(["abc"] * 9)}):
            with self.subTest(field=field), self.assertRaises(ValueError):
                self.save(*args, revision=1, **field)
        self.assertEqual(self.ask("Tin Roof")["references"][0]["revision"], 1)
        self.save(*args, revision=1, aliases="")
        self.assertFalse(self.ask("Tin Roof")["references"])
        self.assertEqual(self.ask("depot")["references"][0]["revision"], 2)

    def test_multiple_terms_must_describe_the_same_note_and_never_a_discovery_link(self):
        self.save("aberdeen-heat", "Aberdeen heat", "Very hot.")
        self.save("aberdeen-fuel", "Aberdeen fuel", "Use pad seven.")
        self.save("hurston-fuel", "Hurston fuel", "Use pad four.")
        rows = self.ask("What did I say about Aberdeen fuel?")["references"]
        self.assertEqual([r["slug"] for r in rows], ["aberdeen-fuel"])
        self.assertFalse(self.ask("What about Daymar fuel?")["references"])
        answer = self.ask("How do I calibrate the Starmap?")
        self.assertFalse(answer["references"] or answer["discovery_links"])
        self.assertTrue(lookup(self.guides, "How do I calibrate the Starmap?", db_path=self.db)["references"])

    def test_a_previous_library_opens_read_only_and_gains_names_on_the_next_save(self):
        self.save("rover", "Rover supplies", "Filters in the cab.")
        with sqlite3.connect(self.db) as db:
            db.execute("DROP TABLE note_context")
        db.close()
        original = self.db.read_bytes()
        self.assertEqual(self.ask("Rover supplies")["references"][0]["revision"], 1)
        self.assertEqual(note_history("rover", self.db)[0]["revision"], 1)
        self.assertEqual(note_topics("rover", self.db)[0]["slug"], "rover")
        self.assertEqual(self.db.read_bytes(), original)
        self.save("rover", "Rover supplies", "Filters moved.", 1, aliases="Buggy locker")
        self.assertEqual(self.ask("Buggy locker")["references"][0]["revision"], 2)

    def test_a_vault_and_a_saved_note_can_contend_for_the_same_spoken_name(self):
        self.save("station", "Transit station", "Locker number seven.", aliases="Tin Roof")
        notes = self.db.parent / "notes"
        notes.mkdir()
        (notes / "outpost.md").write_text(
            "---\naliases: [Tin Roof]\n---\n# Research outpost\n\nReviewed 2026-11-20.\n\n"
            "## Supplies\n\nPrivate locker code.", encoding="utf-8")
        choice = self.ask("Tin Roof")
        self.assertEqual(choice["note_titles"], ["Research outpost", "Transit station"])
        self.assertFalse(choice["references"])
        self.assertNotIn("locker", str(choice).lower())
        self.assertFalse(self.ask("Tin Roof on Daymar")["references"])
        self.assertEqual(self.ask("Transit station")["references"][0]["slug"], "station")

    def test_links_stay_in_scope_and_their_targets_must_still_be_reviewed(self):
        self.save("cargo", "Ursa cargo", "Four crates.", build="5.0-LIVE")
        for build in (None, "5.0-PTU"):
            with self.assertRaises(ValueError):
                self.save("parking", "Ursa parking", "East gate.", build=build, related="cargo")
        self.save("parking", "Ursa parking", "East gate.", build="5.0-LIVE", related="cargo", aliases="Buggy")
        self.assertEqual(self.ask("cargo")["references"][0]["related_topics"][0]["slug"], "parking")
        self.save("parking", "Ursa parking", "West gate.", revision=1, build="5.0-PTU")
        self.assertNotIn("related_topics", self.ask("cargo")["references"][0])
        self.assertFalse(self.ask("Buggy")["references"])
