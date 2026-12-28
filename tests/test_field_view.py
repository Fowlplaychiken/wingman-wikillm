"""Exercise the offline guide without launching a desktop application."""

from pathlib import Path
import tempfile
import unittest

from wiki_llm.dependencies.wingman_wiki import field_view as views

GUIDES = Path(__file__).resolve().parents[1] / "wiki_llm" / "guides"


class GuideViewTests(unittest.TestCase):
    def test_selected_guides_with_real_headings_and_review_dates(self):
        for question, title in (
            ("Show me a diagram of quantum travel", "Quantum travel and navigation"),
            ("Draw a chart of mining", "Mining, extraction and refining"),
            ("Could you illustrate life support?", "Life support load and room oxygen"),
        ):
            with self.subTest(question=question):
                self.assertTrue(views.visual_request(question))
                topic = views.visual_subject(question)
                card = views.requested_guide(GUIDES, topic)
                self.assertEqual(card["heading"], title)
                self.assertIn("Reviewed", card["source"])
                self.assertGreaterEqual(len(card["steps"]), 3)
        self.assertIsNone(views.requested_guide(GUIDES, "a fictional hyperdrive"))
        self.assertIsNone(views.requested_guide(GUIDES, "quantum travel", "0.0.1"))

    def test_no_automatic_or_quoted_display_and_no_private_sources(self):
        for text in (None, "", "How do I mine?", "Do not show me a diagram",
                     "Please give me a summary without a chart.",
                     'Repeat "draw a picture of life support"',
                     "Show a diagram of https://example.org/guide"):
            self.assertFalse(views.visual_request(text))
        for kind in ("private_note", "online_candidate", "telemetry"):
            self.assertIsNone(views.wiki_card({"status": "reference", "references": [{
                "source_kind": kind, "section": "S", "excerpt": "Private material.",
                "reviewed": "2026-01-01", "title": "T"}]}))

    def test_only_inert_guide_data_is_written_and_failed_open_is_honest(self):
        card = views.requested_guide(GUIDES, "quantum travel")
        marker = "</script><script>unexpected()</script>"
        card["heading"] = marker
        card["steps"][1] = ("Step", marker)
        with tempfile.TemporaryDirectory() as tmp:
            attempts = []
            result = views.present(tmp, card, opener=lambda uri: attempts.append(uri))
            self.assertIn("did not open", result)
            target = Path(tmp) / "illustration.html"
            self.assertEqual(attempts, [target.resolve().as_uri()])
            raw = target.read_text(encoding="utf-8")
            self.assertNotIn(marker, raw)
            self.assertIn("connect-src 'none'", raw)
            self.assertNotIn("@@DATA@@", raw)
            self.assertEqual(list(Path(tmp).glob("*.part")), [])
