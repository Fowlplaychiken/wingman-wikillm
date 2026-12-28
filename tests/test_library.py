from contextlib import closing
from datetime import datetime, timedelta, timezone
import json
import socket
import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from wiki_llm.dependencies.wingman_wiki.library import check_inventory, library_status, lookup, note_history, note_topics, read_page, record_note

from wiki_llm.dependencies.wingman_wiki.reference import WikiReference


GUIDES = Path(__file__).resolve().parents[1] / "wiki_llm" / "guides"


class OfflineLibraryTests(unittest.TestCase):
    def test_player_annotation_survives_publisher_revision_and_withdrawal(self):
        from wiki_llm.dependencies.wingman_wiki.library import review_queue
        from wiki_llm.dependencies.wingman_wiki.snapshots import import_snapshot
        url = "https://example.org/wiki/Frost"
        export = self.db.parent / "game.jsonl"
        opts = {"include_star_citizen": False, "roots": ("https://example.org/wiki/",)}
        def publish(body):
            export.write_text(json.dumps({"url": url, "title": "Frost", "text": body}), encoding="utf-8")
            import_snapshot(self.db, export)
        publish("Cold slows travel.")
        note = dict(slug="frost-pass", title="Frost Pass", finding="My rover crossed before dawn.",
                    source=url + "#Travel", db_path=self.db)
        record_note(**note, status="draft")
        self.assertEqual([r["slug"] for r in review_queue(self.db, topic="frost")["notes"]], ["frost-pass"])
        self.assertFalse(review_queue(self.db, topic="desert")["notes"])
        self.assertNotIn("private_annotations", read_page(self.db, url, **opts))
        record_note(**note, status="reviewed", previous_revision=1)
        publish("Snow slows travel through the pass.")
        page = read_page(self.db, url, **opts)
        self.assertEqual(page["text"], "Snow slows travel through the pass.")
        self.assertEqual(page["private_annotations"][0]["finding"], note["finding"])
        self.assertTrue(page["private_annotations"][0]["needs_review"])
        record_note(**note, status="withdrawn", previous_revision=2)
        self.assertNotIn("private_annotations", read_page(self.db, url, **opts))

    def test_review_queue_finds_drafts_and_stale_citations_and_advances_after_review(self):
        from wiki_llm.dependencies.wingman_wiki.library import review_queue
        with patch.object(socket, "socket", side_effect=AssertionError("network access")):
            self.assertEqual(review_queue(self.db)["notes"], [])
            url = "https://starcitizen.tools/Aberdeen"
            for slug, state in (("a", "draft"), ("b", "reviewed"), ("c", "withdrawn"), ("d", "reviewed")):
                record_note(slug, "Visibility", "Observed haze", status=state, db_path=self.db,
                            source=url + "#Atmosphere" if slug == "b" else None)
            with closing(sqlite3.connect(self.db)) as db, db:
                db.execute("CREATE TABLE source_changes(url TEXT, observed_at TEXT, reason TEXT)")
                db.execute("INSERT INTO source_changes VALUES(?, ?, ?)",
                           (url, datetime.now(timezone.utc).isoformat(timespec="microseconds"), "changed"))
            first = review_queue(self.db, limit=1)
            self.assertEqual([(r["slug"], r["reason"]) for r in first["notes"]], [("a", "draft")])
            second = review_queue(self.db, after=first["next_after"], limit=1)
            self.assertEqual([(r["slug"], r["revision"], r["reason"]) for r in second["notes"]],
                             [("b", 1, "source_changed")])
            self.assertIsNone(second["next_after"])
            record_note("b", "Visibility", "Rechecked haze", status="reviewed", previous_revision=1,
                        source=url, db_path=self.db)
            self.assertEqual([r["slug"] for r in review_queue(self.db)["notes"]], ["a"])

    def setUp(self):
        root = tempfile.TemporaryDirectory()
        self.addCleanup(root.cleanup)
        self.db = Path(root.name) / "wiki.sqlite3"

    def test_only_an_enabled_readable_api_adds_offline_evidence(self):
        from wiki_llm.dependencies.wingman_wiki.json_feeds import JsonFeed, feed_db_path
        from wiki_llm.dependencies.wingman_wiki.snapshots import import_snapshot
        feed = JsonFeed("https://api.example.org/v1/entries")
        citation = "https://game.example.org/Iris"
        export = self.db.parent / "api-records.jsonl"
        export.write_text(json.dumps({"url": citation, "title": "Iris", "text": "A survey ship."}), encoding="utf-8")
        import_snapshot(feed_db_path(self.db, feed), export)
        inventory = self.db.parent / "titles.jsonl"
        inventory.write_text(json.dumps({"url": citation}), encoding="utf-8")
        opts = {"include_star_citizen": False, "feeds": (feed,)}
        with patch("wiki_llm.dependencies.wingman_wiki.library.api_status", return_value={"readable": True, "articles": 1}), patch.object(socket, "socket", side_effect=AssertionError("network access")):
            self.assertEqual(lookup(GUIDES, "Iris", db_path=self.db, **opts)["references"][0]["citation"], citation)
            self.assertEqual(read_page(self.db, citation, **opts)["text"], "A survey ship.")
            self.assertEqual(check_inventory(self.db, inventory, **opts)["present"], 1)
            self.assertIn(feed.url, library_status(self.db, **opts)["game_apis"])
            self.assertFalse(lookup(GUIDES, "Iris", db_path=self.db, include_star_citizen=False)["references"])
        with patch("wiki_llm.dependencies.wingman_wiki.library.api_status", return_value={"readable": False, "articles": 0}):
            self.assertEqual(read_page(self.db, citation, **opts)["status"], "unavailable")
            self.assertFalse(lookup(GUIDES, "Iris", db_path=self.db, **opts)["references"])

    def test_renamed_galactapedia_article_keeps_old_citation_and_revision_checks(self):
        from wiki_llm.dependencies.wingman_wiki import corpus
        from wiki_llm.dependencies.wingman_wiki.snapshots import import_snapshot
        prefix = corpus.GALACTAPEDIA + "/article/"
        old, new, different = (prefix + slug for slug in ("aBc-old", "aBc-new", "abc-other"))
        with closing(sqlite3.connect(self.db)) as db, db:
            db.executescript(corpus.SCHEMA)
            corpus.apply_catalog(db, "galactapedia", {old: "Old"}, "2026-11-01")
            corpus.apply_catalog(db, "galactapedia", {new: "New", different: "Other"}, "2026-11-02")
        export = self.db.parent / "articles.jsonl"
        export.write_text(json.dumps({"url": new, "title": "New", "text": "Publisher text.", "revision": 9}), encoding="utf-8")
        import_snapshot(self.db, export)
        manifest = self.db.parent / "inventory.jsonl"
        manifest.write_text(json.dumps({"url": old, "revision": 9}), encoding="utf-8")
        with patch.object(socket, "socket", side_effect=AssertionError("network access")):
            page = read_page(self.db, old)
            self.assertEqual((page["requested_url"], page["url"], page["text"]), (old, new, "Publisher text."))
            self.assertEqual(check_inventory(self.db, manifest)["present"], 1)
            self.assertFalse(read_page(self.db, prefix+"aBc-unseen").get("renamed"))
            self.assertEqual(read_page(self.db, old, include_star_citizen=False)["status"], "unavailable")
            manifest.write_text(json.dumps({"url": old, "revision": 8}), encoding="utf-8")
            self.assertEqual(check_inventory(self.db, manifest)["revision_unverified"], 1)

    def test_cold_install_returns_both_actual_publishers_with_network_disabled(self):
        with patch.object(socket, "socket", side_effect=AssertionError("network access")):
            found = lookup(GUIDES, "Aberdeen visibility", db_path=self.db)
            links = found["references"][0]["source_links"]
            self.assertIn("https://starcitizen.tools/Aberdeen", links)
            self.assertTrue(found["references"][0]["citation"].startswith(
                "https://robertsspaceindustries.com/galactapedia/article/"))
            self.assertFalse(self.db.exists())

    def test_build_filters_and_no_evidence(self):
        matched = lookup(GUIDES, "life support load", "4.10.3", self.db)["references"]
        self.assertTrue(matched)
        self.assertTrue(all(r["game_build"] == "4.10.3" for r in matched))
        self.assertTrue(all("https://github.com/" not in r["citation"] for r in matched))
        self.assertFalse(lookup(GUIDES, "life support load", "3.1.0", self.db)["references"])
        self.assertFalse(lookup(GUIDES, "nonexistentzz", db_path=self.db)["references"])

    def test_natural_patch_questions_do_not_fall_back_to_a_different_build(self):
        def ask(question, build=None):
            return lookup(GUIDES, question, build, self.db)

        with patch.object(socket, "socket", side_effect=AssertionError("network access")):
            for question in ("What does life support load mean in 5.0 PTU?",
                             "What does life support load mean on PTU 5.0?",
                             "What does life support load mean on the PTU in Alpha 5.0?"):
                result = ask(question)
                self.assertEqual(result["requested_game_build"], "5.0-ptu")
                self.assertEqual(result["status"], "no_matching_evidence")
                self.assertEqual((result["references"], result["discovery_links"]), ([], []))
            self.assertIn("rated capacity", ask("Life support load in 4.10.3")["references"][0]["excerpt"])
            self.assertEqual(ask("5.0 PTU life support", "5.0-LIVE")["reason"], "conflicting_game_builds")
            self.assertEqual(ask("Compare 4.10.3 and 5.0 PTU")["reason"], "conflicting_game_builds")
            self.assertIsNone(ask("What can I see on Aberdeen from 5.0 km?")["requested_game_build"])
            self.assertIsNone(ask("Engine efficiency at 5.0%")["requested_game_build"])
            self.assertTrue(ask("What happened to 4.11?")["references"])
            for question, expected in (("What does life support load mean on PTU?", "ptu"),
                                       ("How does 5.0 affect life support load?", "5.0"),
                                       ("What does life support mean on LIVE in 5.0?", "5.0-live"),
                                       ("What does life support mean in 5.0.0n?", "5.0.0n")):
                result = ask(question)
                self.assertEqual(result["requested_game_build"], expected)
                self.assertEqual(result["references"], [])

    def test_ptu_starter_guide_cites_publishers_and_respects_disabled_preset(self):
        question = "Will my 5.0 PTU credits transfer to LIVE?"
        with patch.object(socket, "socket", side_effect=AssertionError("network access")):
            for build in (None, "5.0", "Alpha 5.0 PTU", "PTU-5.0"):
                row = lookup(GUIDES, question, build, self.db)["references"][0]
                self.assertIn("stay on the test server", row["excerpt"])
                self.assertTrue(row["citation"].startswith("https://support.robertsspaceindustries.com/"))
                self.assertFalse(row["live_state"])
            self.assertFalse(lookup(GUIDES, question, db_path=self.db, include_star_citizen=False)["references"])
            self.assertFalse(lookup(GUIDES, "credit transfer", "5.0-LIVE", self.db)["references"])
            self.assertFalse(lookup(GUIDES, "credits transfer", "5.0.0-PTU.13429580", self.db)["references"])
            for question in ("Is Nyx I in 5.0?", "What’s new in Alpha 5.0.0?"):
                row = lookup(GUIDES, question, db_path=self.db)["references"][0]
                self.assertIn("Genesis", row["excerpt"])
                self.assertTrue(row["citation"].endswith("star-citizen-alpha-5-0-live-release-notes"))
                self.assertEqual(row["game_build"], "5.0.0-LIVE")

    def test_separated_channel_respects_the_players_question_offline(self):
        def ask(text, build):
            return lookup(GUIDES, text, build, self.db)

        with patch.object(socket, "socket", side_effect=AssertionError("network access")):
            for channel, supplied in (("PTU", "5.0.0-LIVE"), ("LIVE", "5.0-PTU"),
                                      ("ePTU", "5.0-LIVE"), ("PTU", "5.0.0-LIVE.12345")):
                question = f"How do I enable Game Telemetry on the {channel} in Alpha 5.0?"
                result = ask(question, supplied)
                self.assertEqual(result.get("reason"), "conflicting_game_builds", (channel, supplied))
                self.assertFalse(result.get("references"))
                self.assertFalse(result.get("discovery_links"))
            self.assertEqual(ask("Can I use StarDeck on the PTU?", "5.0-LIVE").get("reason"),
                             "conflicting_game_builds")
            self.assertEqual(ask("Does this affect the live servers?", "5.0-PTU").get("reason"),
                             "conflicting_game_builds")
            self.assertEqual(ask("What changed between PTU and LIVE?", "5.0-LIVE").get("reason"),
                             "conflicting_game_builds")
            self.assertIsNone(ask("Where can I live in Nyx?", None)["requested_game_build"])
            matched = ask("How do I enable Game Telemetry on LIVE in Alpha 5.0?", "5.0.0-LIVE")
            self.assertIn("127.0.0.1:2942", matched["references"][0]["excerpt"])
            self.assertFalse(ask("Game Telemetry on LIVE in Alpha 5.0", "5.0.0-LIVE.12345").get("references"))

    def test_directed_channel_transfers_use_the_packaged_ptu_guide_offline(self):
        with patch.object(socket, "socket", side_effect=AssertionError("network access")):
            for question, supplied, expected in (
                ("Will my PTU credits transfer to LIVE?", None, "ptu"),
                ("Do my PTU credits carry over to the live servers?", "5.0", "5.0-ptu"),
                ("Can I transfer gear from the PTU into live?", "5.0.0", "5.0.0-ptu"),
                ("Does anything carry over to LIVE from PTU?", None, "ptu"),
                ("Will the credits I earned on PTU transfer to the LIVE channel?", None, "ptu"),
                ("Will my 5.0 PTU credits transfer to LIVE?", None, "5.0-ptu"),
            ):
                with self.subTest(question=question, supplied=supplied):
                    answer = lookup(GUIDES, question, supplied, self.db)
                    self.assertEqual(answer["requested_game_build"], expected)
                    row = answer["references"][0]
                    self.assertEqual(row["section"], "PTU progress, credits and ships")
                    self.assertEqual(row["game_build"], "5.0-PTU")
                    self.assertIn("stay on the test server", row["excerpt"])
                    self.assertTrue(row["citation"].endswith("115013195927-Public-Test-Universe-PTU-FAQ"))
            copied = lookup(GUIDES, "How do I copy my live account to 5.0 PTU?", db_path=self.db)
            self.assertEqual(copied["requested_game_build"], "5.0-ptu")
            self.assertEqual(copied["references"][0]["section"], "Copy your account and launch PTU")
            self.assertIn("RSI account settings", copied["references"][0]["excerpt"])

    def test_directed_channel_transfers_keep_conflicts_and_exact_revisions(self):
        with patch.object(socket, "socket", side_effect=AssertionError("network access")):
            for question, supplied in (
                ("Will my PTU credits transfer to LIVE?", "5.0.0-LIVE"),
                ("How do I copy my LIVE account to PTU?", "5.0.0-LIVE"),
                ("Can I transfer live credits to PTU?", None),
                ("Can I copy LIVE credits from my account to PTU?", None),
                ("Compare whether PTU credits transfer to LIVE", None),
                ("Will PTU credits transfer to LIVE? How are the channels different?", None),
                ("How do credit transfers differ between 5.0 PTU and LIVE?", None),
                ("Can I copy PTU files to LIVE?", None),
                ("Can I transfer PTU credits from LIVE to Orison?", None),
                ("Will my 5.0 PTU credits transfer to 5.0 LIVE?", None),
            ):
                with self.subTest(question=question, supplied=supplied):
                    result = lookup(GUIDES, question, supplied, self.db)
                    self.assertEqual(result.get("reason"), "conflicting_game_builds")
                    self.assertEqual(result["references"], [])
            exact = lookup(
                GUIDES, "Will my 5.0.0-PTU.13429580 credits transfer to LIVE?", db_path=self.db,
            )
            self.assertEqual(exact["requested_game_build"], "5.0.0-ptu.13429580")
            self.assertEqual(exact["status"], "no_matching_evidence")
            self.assertEqual(exact["references"], [])
            verb = lookup(GUIDES, "Can I transfer my residence to live in Nyx?", db_path=self.db)
            self.assertIsNone(verb["requested_game_build"])

    def test_flight_procedures_and_build_specific_guidance_are_available_offline(self):
        cases = (
            ("How do I get landing clearance and exit the seat?", "Landing Services"),
            ("What is armor versus hull integrity in Alpha 5.0 PTU?", "protective layer"),
            ("Does Nyx I weather tell me my suit temperature in 5.0 PTU?", "suit's own status"),
        )
        with patch.object(socket, "socket", side_effect=AssertionError("network access")):
            for question, phrase in cases:
                with self.subTest(question=question):
                    result = lookup(GUIDES, question, db_path=self.db)
                    self.assertIn(phrase, result["references"][0]["excerpt"])
                    self.assertFalse(result["references"][0]["live_state"])

    def test_short_followups_require_a_topic_and_never_reuse_another_callers_search(self):
        def ask(query, **opts):
            return lookup(GUIDES, query, db_path=self.db, **opts)

        with patch.object(socket, "socket", side_effect=AssertionError("network access")):
            self.assertIn("Confirm auto GPS", ask("How do I start Auto GPS?")["references"][0]["excerpt"])
            for query in ("How do I turn it off?", "How do I set it up?", "How do I stop it?",
                          "How do I switch that off?", "Can I disable it?", "What about 0.2.11?"):
                with self.subTest(query=query):
                    result = ask(query)
                    self.assertEqual(result["status"], "needs_topic")
                    self.assertEqual(result["references"], [])
                    self.assertEqual(result["discovery_links"], [])
                    self.assertFalse(result["live_state"])
            for question, topic, answer in (
                ("How do I turn it off?", "Auto GPS", "Stop auto GPS"),
                ("How do I stop it?", "Flight Mix", "Stop the music"),
                ("How do I set it up?", "Voice Comms 0.1.3", "START HERE.html"),
                ("Can I disable it?", "Auto GPS in Wingman Navigation 0.1.21", "Stop auto GPS"),
                ("What about 0.1.3?", "Voice Comms 0.1.1", "START HERE.html"),
            ):
                with self.subTest(question=question, topic=topic):
                    result = ask(question, follow_up_topic=topic)
                    self.assertIn(answer, result["references"][0]["excerpt"])
                    self.assertIsNone(result["requested_game_build"])
            self.assertEqual(ask("How do I stop it?")["status"], "needs_topic")
            self.assertEqual(ask("What about 0.1.30?", follow_up_topic="Voice Comms 0.1.3")["status"],
                             "no_matching_evidence")
            self.assertEqual(ask("What about 0.1.3?", follow_up_topic="Auto GPS")["status"], "needs_topic")
            self.assertEqual(ask("What about 0.2.11?", follow_up_topic="SC Radio 0.3.0 Flight Mix")["status"],
                             "no_matching_evidence")
            self.assertEqual(ask("What about 0.1.3?", follow_up_topic="Voice Comms and VerseMFD")["status"],
                             "needs_topic")
            self.assertEqual(ask("How do I stop it?", follow_up_topic="Missing Widget")["references"], [])
            self.assertIn("START HERE.html", ask("What about 0.1.3?", follow_up_topic="Voice Comms")["references"][0]["excerpt"])
            self.assertEqual(ask("How do I turn it off?", follow_up_topic="Auto GPS",
                                 game_build="5.0-PTU")["references"], [])
            self.assertFalse(ask("How do I turn it off?", follow_up_topic="Auto GPS",
                                 notes_only=True)["references"])
            for bad in ([], True, "a" * 513, "Auto GPS\nVoice Comms"):
                self.assertEqual(ask("How do I stop it?", follow_up_topic=bad)["status"], "invalid_query")
            # An explicit new subject always wins over an older turn.
            self.assertIn("station spots off", ask("How do I turn off Flight Mix ads?",
                                                   follow_up_topic="Auto GPS")["references"][0]["excerpt"])
            self.assertIn("bookmark", ask("Does Flight Mix record a live radio stream?")["references"][0]["excerpt"])

    def test_companion_questions_do_not_change_patch_or_invent_release_support(self):
        cases = (
            ("Why can't I hear directions on VerseMFD 1.0.12?", None, "approved navigation bridge"),
            ("Wingman Controls v0.1.3 volume", None, "Lower or Raise"),
            ("VerseMFD says Open Wingman but Wingman is already open", None, "Tablet controls"),
            ("Open Wingman to connect", None, "Check tablet controls"),
            ("Which Wingman skill do I need for VerseMFD?", None, "Windows setup ZIP"),
            ("VerseMFD says connected but Wingman can't read navigation", None, "check your account"),
            ("My Wingman panels always say Open Wingman", None, "Tablet controls"),
            ("Can I play SC Radio 0.2.11 without mpv?", None, "Windows playback"),
            ("How do I play Flight Mix in SC Radio 0.3.0?", None, "Personal playlist"),
            ("How do I play Flight Mix in SC Radio 0.3.1?", None, "Personal playlist"),
            ("SC Radio 0.3.1 stays muted after switching stations", None, "Unmute the music"),
            ("How do I recover a missed reminder in Enhanced Timers 0.1.8?", None, "Run missed timer"),
            ("How do I install Wingman Navigation 0.1.22?", None, "START HERE.html"),
            ("How do I start Auto GPS in Wingman Navigation 0.1.22?", None, "Confirm auto GPS"),
            ("How do I play Flight Mix?", None, "Personal playlist"),
            ("How can I start Flight Mix in VerseMFD?", None, "Personal playlist"),
            ("How do I turn off station ads?", None, "station spots off"),
            ("How do I save this song?", None, "favorites"),
            ("Does Wingman Navigation 0.1.21 stop on a seat change?", None, "seat change"),
            ("How do I connect Wingman Navigation 0.1.21 to VerseGuide?", None, "Check navigation setup"),
            ("Flight Mix says select songs on my tablet", None, "Audio Library"),
            ("Can I play SC Radio 0.3.0 without mpv?", None, "Windows playback"),
            ("How do I save the previous song in Flight Mix?", None, "favorites"),
            ("Does Flight Mix record a live radio stream?", None, "bookmark"),
            ("How do I turn Flight Mix sponsor breaks off?", None, "station spots off"),
            ("Does Flight Mix need a music generator?", None, "studio"),
            ("Why did Flight Mix change mood while mining?", None, "Follow my flight"),
            ("How do I install Wingman Navigation 0.1.21?", None, "START HERE.html"),
            ("How do I start Auto GPS in Wingman Navigation 0.1.21?", None, "Confirm auto GPS"),
            ("Does Auto GPS type /showlocation for me?", None, "chat"),
            ("How do I turn off Auto GPS?", None, "Stop auto GPS"),
            ("How do I stop Flight Mix?", None, "Stop the music"),
            ("How do I set up Voice Comms?", None, "START HERE.html"),
            ("How do I set up Voice Comms 0.1.3?", None, "START HERE.html"),
            ("Why can't Voice Comms 0.1.3 identify who is speaking on Discord?", None, "approved Discord"),
            ("I don't see the Navigation skill in Wingman AI", None, "Install Skills.ps1"),
            ("How do I install Wingman Navigation 0.1.18?", None, "START HERE.html"),
            ("Why is Wingman Controls 0.1.5 offline?", None, "Check tablet controls"),
            ("Which buttons select a custom station in Wingman Controls 0.1.5?", None, "preview a station"),
            ("Why is the song title missing on SC Radio 0.2.11?", None, "mpv"),
            ("Wingman Navigation 0.1.18 duplicate bridge", None, "keep the Marketplace copy"),
            ("Does Wingman Navigation 0.1.18 stop on a seat change?", None, "seat change"),
            ("How do I connect Wingman Navigation 0.1.18 to VerseGuide?", None, "Check navigation setup"),
            ("How do I tune my radio on the tablet?", None, "preview a station"),
            ("Which buttons let me select custom stations in Wingman Controls 0.1.4?", None, "custom stations"),
            ("Why is the song title missing on SC Radio 0.2.9?", None, "song titles"),
            ("Why is the song title missing on SC Radio 0.2.10?", None, "song titles"),
            ("How do I lower SC Radio 0.2.10 during Discord calls?", None, "one quarter"),
            ("How do I start Voice Comms 0.1.1 and VerseMFD together?", None, "Start VerseMFD and Voice Comms.cmd"),
            ("Why can't Voice Comms 0.1.1 tell me who is speaking on Discord?", None, "approved Discord"),
            ("How do I calibrate the Starmap with SetRouteAI 3.2.0?", None, "search bar"),
            ("Why did Wingman Navigation 0.1.12 stop the flight director?", None, "seat change"),
            ("How do I put Wilma warnings on the HUD?", None, "Show warnings on Wingman HUD"),
            ("Why does my tablet show no warning even though I heard one?", None, "reading expires"),
            ("How do I enable heat and cold exposure warnings on foot?", None, "setting starts off"),
            ("What does atmospheric pressure mean on my tablet?", None, "flight warning"),
            ("What does component fault mean in Wailing Wilma 0.1.177?", None, "low component health"),
            ("Why did Wilma 0.1.177 show a component fault?", None, "low component health"),
            ("What do the ship and flight lamps mean?", None, "most urgent confirmed warning"),
            ("Why did Wingman Navigation 0.1.13 stop the flight director?", None, "seat change"),
            ("How do I connect Wingman Navigation 0.1.13 to VerseGuide?", None, "Allow and start"),
            ("Why can't I hear directions on VerseMFD 1.0.13?", None, "approved navigation bridge"),
            ("VerseMFD says connected but Wingman can't read navigation after a restart", None, "Connect"),
            ("How do I connect Wingman Navigation 0.1.14 to VerseGuide?", None, "Allow and start"),
            ("Why did Wingman Navigation 0.1.15 stop the flight director?", None, "seat change"),
            ("How do I connect Wingman Navigation 0.1.15 to VerseGuide?", None, "Allow and start"),
            ("Why does Wingman need the VerseGuide bridge if it already reads telemetry?",
             None, "selected VerseGuide route"),
            ("Wingman Navigation 0.1.15 telemetry reader off", None, "pauses these readings"),
            ("Why did Wilma 0.1.178 pause during the cockpit simulator?", None, "practice ship"),
            ("Why did Wilma 0.1.179 pause during the cockpit simulator?", None, "practice ship"),
            ("How do I ask Wilma 0.1.179 for my heading?", None, "Instruments"),
            ("What is a component fault in Wilma 0.1.179?", None, "low component health"),
            ("Wailing Wilma 0.1.179 exposure", None, "Heat and cold exposure warnings on foot"),
            ("Open the Wingman Navigation 0.1.17 listing", None, "Add to VerseMFD"),
            ("Wingman Navigation 0.1.17 duplicate bridge", None, "keep the Marketplace copy"),
            ("Why did Wingman Navigation 0.1.17 stop the flight director?", None, "seat change"),
            ("Why can't I hear directions on VerseMFD 1.3.1?", None, "approved navigation bridge"),
            ("Wingman Navigation 0.1.16 simulator", None, "eight seconds"),
            ("How do I connect Wingman Navigation 0.1.16 to VerseGuide?", None, "Allow and start"),
            ("What is a component fault in Wilma 0.1.178?", None, "low component health"),
            ("Do I need VerseMFD to use a Wingman cockpit?", None, "separate display"),
            ("How do I open the Wingman AI 3.3.2 cockpit on my tablet?", None, "Other screens"),
            ("How do I put Wingman on my tablet?", None, "Other screens"),
            ("How do I open Wingman 3.3.4 on my tablet?", None, "Tablet and phone"),
            ("Does Wingman AI 3.3.4 find my existing telemetry passphrase?",
             None, "passphrase automatically"),
            ("Does Wingman AI 3.3.4 find my telemetry passphrase on Star Citizen 5.0 LIVE?",
             "5.0-live", "passphrase automatically"),
            ("Where is the Game passphrase in Wingman 3.3.4?", None, "Advanced"),
            ("What happens if I start the simulator in Wingman 3.3.4 in-game?",
             None, "takes over"),
            ("Why is my cockpit empty?", None, "pilot seat"),
            ("Why did Wingman telemetry stop after the update?", None, "data-sharing prompt"),
            ("How do I enable Wingman telemetry after updating?", None, "data-sharing prompt"),
            ("How do I enable Wingman AI 3.3.2 telemetry on Star Citizen 5.0 LIVE?",
             "5.0-live", "Game passphrase"),
            ("Does Wingman 3.3.2 need Game actions for telemetry?", None, "read-only use"),
            ("Why did Wingman 3.3.2 pause during the cockpit simulator?", None, "practice ship"),
            ("Wingman Navigation 0.1.14 stopped the flight director", None, "seat change"),
            ("How do I use GameGlass without the App Store?", None, "app.gameglass.gg"),
            ("Does GameGlass run in Safari on a phone?", None, "app.gameglass.gg"),
            ("How do I open GameGlass on iOS 18.3.2?", None, "app.gameglass.gg"),
            ("Can I use GameGlass without an Apple account?", None, "GameGlass account"),
            ("How do I put GameGlass on the iPhone Home Screen?", None, "app.gameglass.gg"),
            ("How do I open VerseMFD without a browser bar?", None, "Add to Home Screen"),
            ("Why are my VerseMFD tabs hard to tap on iPhone?", None, "four large tabs at the top"),
            ("The iPhone Home indicator covers my bottom tabs", None, "Swipe sideways"),
            ("How do I reopen my VerseMFD display after a restart?", None, "Show button"),
            ("GameGlass stuck on signing in on my iPhone", None, "same GameGlass account you use for Hub"),
            ("Can I use a phone for VerseMFD without a browser bar?", None, "Add to Home Screen"),
            ("How do I use GameGlass on iOS 18.3.2.", None, "app.gameglass.gg"),
            ("Wingman AI 3.2.16 telemetry on Star Citizen 5.0 LIVE with iPadOS 18.3.2",
             "5.0-live", "different telemetry connections"),
            ("Why can't Voice Comms 0.1.0 tell me who is speaking on Discord?", None, "approved Discord"),
            ("How do I reconnect the Voice Comms panel?", None, "Restart the companion"),
            ("Can I use GameGlass and VerseMFD on my iPhone?", None, "GameGlass app for iPhone"),
            ("What does the thruster warning light mean?", None, "does not establish the exact cause"),
            ("Wingman AI 3.2.16 telemetry on Star Citizen 5.0 LIVE", "5.0-live",
             "different telemetry connections"),
        )
        with patch.object(socket, "socket", side_effect=AssertionError("network access")):
            for question, build, excerpt in cases:
                with self.subTest(question=question):
                    answer = lookup(GUIDES, question, db_path=self.db)
                    self.assertEqual(answer["requested_game_build"], build)
                    row = answer["references"][0]
                    self.assertIn(excerpt, row["excerpt"])
                    self.assertTrue(row["citation"].startswith("https://"))
                    self.assertFalse(row["live_state"])
            wrong = {"title": "Wingman's Hangar", "excerpt": "Volume 1.0.12"}
            with patch.object(WikiReference, "search_community", return_value=[wrong]), \
                 patch.object(WikiReference, "search_catalog", return_value=[wrong]):
                for question in ("Voice Comms 0.1.30 speaking", "Wingman Controls 0.1.2 volume",
                                 "SetRouteAI 3.2.1 Starmap calibration", "VerseMFD 1.0.120 spoken directions",
                                 "Wingman Navigation 0.1.120 flight director",
                                 "Wingman Navigation 0.1.180 install",
                                 "Wingman Controls 0.1.50 tablet setup",
                                 "SC Radio 0.2.110 song title",
                                 "SC Radio 0.3.00 Flight Mix",
                                 "SC Radio 0.3.10 Flight Mix",
                                 "Wingman Navigation 0.1.19 Auto GPS",
                                 "Wingman Navigation 0.3.0 Auto GPS",
                                 "SC Radio 0.1.22 Flight Mix",
                                 "Wingman Navigation 0.1.210 Auto GPS",
                                 "Wilma 0.1.1770 component fault",
                                 "Wailing Wilma 0.1.1790 exposure",
                                 "Wingman Navigation 0.1.130 flight director",
                                 "VerseMFD 1.0.12 and Wingman Controls 0.1.9",
                                 "Wingman AI 3.2.16 telemetry on Star Citizen 5.0 PTU",
                                 "Wingman 3.3.20 cockpit on my tablet",
                                 "Wingman 3.3.40 telemetry passphrase",
                                 "Wingman 3.3.4 telemetry on Star Citizen 5.0 PTU",
                                 "Wingman 3.3.2 telemetry on Star Citizen 5.0 PTU"):
                    rejected = lookup(GUIDES, question, db_path=self.db)
                    self.assertEqual(rejected["status"], "no_matching_evidence", question)
                    self.assertEqual(rejected["discovery_links"], [])

    def test_missile_warning_is_separate_from_stores_and_companion_capabilities(self):
        cases = (
            ("How do I tell the type of an incoming missile?", "cannot identify the seeker", "vehicleannunciator"),
            ("Can I tell what type of missile is incoming?", "time to impact", "vehicleannunciator"),
            ("How do countermeasures work?", "radar tracking", "countermeasures-countermeasuretype"),
            ("When should I deploy countermeasures?", "no countdown", "countermeasures-countermeasuretype"),
            ("How many countermeasures do I have left?", "no live inventory", "countermeasures"),
        )
        with patch.object(socket, "socket", side_effect=AssertionError("network access")):
            for question, excerpt, endpoint in cases:
                for build in (None, "5.0.0-LIVE"):
                    with self.subTest(question=question, build=build):
                        answer = lookup(GUIDES, question, build, self.db)
                        row = answer["references"][0]
                        self.assertIn(excerpt, row["excerpt"])
                        self.assertEqual(row["game_build"], "5.0.0-LIVE")
                        self.assertTrue(row["citation"].endswith(f"/{endpoint}/"))
                        self.assertFalse(row["live_state"])
            companion = lookup(GUIDES, "Does Wilma deploy countermeasures?", db_path=self.db)
            self.assertIn("It cannot fly", companion["references"][0]["excerpt"])
            ptu = lookup(GUIDES, "What does the incoming missile warning mean in 5.0 PTU?", db_path=self.db)
            self.assertFalse(any(r.get("game_build") == "5.0.0-LIVE" for r in ptu["references"]))

    def test_hud_words_distinguish_own_controls_warning_lights_and_inventory(self):
        cases = (
            ("What does INBOUND MISSILE mean?", "coming toward your ship"),
            ("What does LAUNCH MISSILE mean?", "your own launch control"),
            ("Is a red radar light a missile warning?", "cannot confirm an inbound missile"),
            ("What’s the difference between RADR and MISL?", "radar and sensors"),
        )
        with patch.object(socket, "socket", side_effect=AssertionError("network access")):
            for question, excerpt in cases:
                for build in (None, "5.0.0-LIVE"):
                    with self.subTest(question=question, build=build):
                        row = lookup(GUIDES, question, build, self.db)["references"][0]
                        self.assertIn(excerpt, row["excerpt"])
                        self.assertTrue(row["citation"].endswith("/vehicleannunciator/"))
                        self.assertFalse(row["live_state"])
            question = "What do the decoy and noise numbers on the Idris mean?"
            example = lookup(GUIDES, question, "5.0-PTU", self.db)["references"][0]
            self.assertIn("grouped digits", example["excerpt"])
            self.assertIn("WLAigVZ1rSA", example["citation"])
            self.assertFalse(example["live_state"])
            live = lookup(GUIDES, question, "5.0.0-LIVE", self.db)
            self.assertFalse(any("DECOY reads 122" in r["excerpt"] for r in live["references"]))

    def test_live_launch_questions_retrieve_reviewed_evidence_offline(self):
        cases = (
            ("Did 5.0 LIVE wipe my progress?", "Long Term Persistence"),
            ("How do I enable Game Telemetry in 5.0 LIVE?", "127.0.0.1:2942"),
            ("Does StarDeck need Game Telemetry Actions in 5.0.0-LIVE?", "Elgato Marketplace"),
            ("Can I track contracts from the Starmap in 5.0 LIVE?", "objective markers"),
            ("Where do I get the Pelican in 5.0 LIVE?", "Deliver tool set to Levski"),
            ("Why did my quantum route go through a star in 5.0 LIVE?", "safe alternative"),
            ("Can naming my ship delete my equipped components in 5.0 LIVE?", "delete equipped items"),
        )
        with patch.object(socket, "socket", side_effect=AssertionError("network access")):
            for question, expected in cases:
                with self.subTest(question=question):
                    answer = lookup(GUIDES, question, "5.0.0-LIVE", self.db)
                    self.assertEqual(answer["status"], "reference")
                    self.assertTrue(answer["references"])
                    for row in answer["references"]:
                        self.assertEqual(row["game_build"], "5.0.0-LIVE")
                        self.assertFalse(row["live_state"])
                    self.assertIn(expected, answer["references"][0]["excerpt"])
            for question in ("How do I enable Game Telemetry in 5.0 PTU?",
                             "Where are the Career Boards in 5.0.0-LIVE.99999999?"):
                answer = lookup(GUIDES, question, db_path=self.db)
                self.assertEqual(answer["status"], "no_matching_evidence")
                self.assertEqual(answer["references"], [])

    def test_channel_and_revision_are_exact_across_notes_and_imports(self):
        from wiki_llm.dependencies.wingman_wiki.snapshots import import_snapshot
        base = "https://wiki.example.org/transport/"
        export = self.db.parent / "other.jsonl"
        builds = ["PTU 5.0", "5.0-LIVE", "5.0", None, "5.0.0-PTU.13429580", "5.0.0-PTU.13429581"]
        export.write_text("\n".join(json.dumps({"url": base + str(i), "game_build": build,
                                               "title": "Railcar", "text": "Steam locomotive."})
                                    for i, build in enumerate(builds)), encoding="utf-8")
        import_snapshot(self.db, export)
        for i, build in enumerate(builds):
            record_note(f"car-{i}", "Railcar", f"Steam observation {i}", status="reviewed",
                        game_build=build, db_path=self.db)
        for question, expected in [("Railcar in Alpha 5.0 PTU", 0), ("Railcar on LIVE 5.0", 1),
                                   ("Railcar in 5.0", 2), ("Railcar in 5.0.0-PTU.13429580", 4)]:
            hits = lookup(GUIDES, question, db_path=self.db, include_star_citizen=False, roots=(base,))["references"]
            self.assertEqual(len(hits), 2)
            self.assertEqual(hits[0]["slug"], f"car-{expected}")
            self.assertEqual(hits[1]["url"], base + str(expected))
        channel = lookup(GUIDES, "Railcar on PTU", db_path=self.db, include_star_citizen=False, roots=(base,))
        self.assertEqual({row["slug"] for row in channel["references"] if "slug" in row},
                         {"car-0", "car-4", "car-5"})
        self.assertEqual({row["url"] for row in channel["references"] if "url" in row},
                         {base + "0", base + "4", base + "5"})

    def test_notes_survive_reopen_drafts_corrections_and_retraction(self):
        options = {"db_path": self.db, "game_build": "4.10.3"}
        def write(text, state, expected):
            return record_note("quasar", "Quasar", text, status=state,
                               previous_revision=expected, **options)
        write("Initial field observation", "draft", 0)
        self.assertFalse(lookup(GUIDES, "Quasar", db_path=self.db)["references"])
        write("Observed value 42", "reviewed", 1)
        write("Unverified value 99", "draft", 2)
        actual = lookup(GUIDES, "Quasar", "4.10.3", self.db)["references"][0]
        self.assertEqual((actual["excerpt"], actual["citation"]), ("Observed value 42", None))
        self.assertEqual(actual["source_kind"], "local_observation")
        with self.assertRaisesRegex(ValueError, "revision 3"):
            write("Stale edit", "reviewed", 2)
        write("Superseded after independent check", "withdrawn", 3)
        self.assertFalse(lookup(GUIDES, "Quasar", db_path=self.db)["references"])
        self.assertEqual(len(note_history("quasar", self.db)), 4)

    def test_note_topics_against_drafts_and_reviewed_history(self):
        record_note("aby-visibility", "Aberdeen visibility", "Visible from the ridge.",
                    status="reviewed", game_build="4.5.0", db_path=self.db)
        record_note("aby-visibility", "Aberdeen visibility", "Fog on another route.",
                    status="draft", previous_revision=1, game_build="4.6.0", db_path=self.db)
        record_note("aby-heat", "Aberdeen heat", "Hot at noon.",
                    status="draft", db_path=self.db)
        record_note("hurston-visibility", "Hurston visibility", "Local haze.",
                    status="withdrawn", db_path=self.db)
        topics = note_topics("Aberdeen visibility", self.db)
        self.assertEqual([entry["slug"] for entry in topics], ["aby-visibility"])
        self.assertEqual({entry["slug"] for entry in note_topics("Aberdeen", self.db)},
                         {"aby-heat", "aby-visibility"})
        self.assertFalse(note_topics("Alkyd survey visibility", self.db))
        self.assertEqual(topics[0], {"slug": "aby-visibility", "title": "Aberdeen visibility",
                                     "revision": 2, "status": "draft", "game_build": "4.6.0", "exact": 1})
        self.assertEqual(note_topics("hurston-visibility", self.db)[0]["status"], "withdrawn")
        private = lookup(GUIDES, "Aberdeen visibility", db_path=self.db, include_star_citizen=False)
        self.assertIn("Visible from the ridge.", private["references"][0]["excerpt"])

    def test_identical_retry_reuses_revision_and_a_later_review_can_reaffirm(self):
        def save(previous, status):
            return record_note("aby-weather", "Aberdeen weather", "Fog by the ridge.",
                               status=status, previous_revision=previous, db_path=self.db)

        self.assertEqual(save(0, "draft")["revision"], 1)
        self.assertTrue(save(0, "draft")["unchanged"])
        self.assertTrue(save(1, "draft")["unchanged"])
        self.assertEqual(save(1, "reviewed")["revision"], 2)
        self.assertTrue(save(1, "reviewed")["unchanged"])
        self.assertEqual(save(2, "reviewed")["revision"], 3)
        self.assertEqual(len(note_history("aby-weather", self.db)), 3)
        with self.assertRaisesRegex(ValueError, "aby-weather already uses that title"):
            record_note("weather-aberdeen", "ABERDEEN WEATHER", "Fog.",
                        status="draft", automatic=True, db_path=self.db)
        self.assertFalse(note_history("weather-aberdeen", self.db))
        with self.assertRaisesRegex(ValueError, "revision 3"):
            save(0, "reviewed")

    def test_spoken_aliases_on_reviewed_markdown_keep_names_sources_and_patches(self):
        notes = self.db.parent / "notes"
        notes.mkdir()
        body = ("# Outpost Eight\n\nReviewed 2026-11-20.\n\nGame build: 5.0-LIVE\n\n"
                "## Approach\n\nArrive before dusk.\n\n## Supplies\n\nFilters in bay five."
                "\n\n[Source](https://example.org/outpost)\n\n## Revision history\n\nObsolete dock.")
        page = notes / "outpost.md"
        def search(query, build="5.0-LIVE"):
            with patch.object(socket, "socket", side_effect=AssertionError("No network")):
                return lookup(GUIDES, query, build, self.db, include_star_citizen=False)["references"]
        for field in ("aliases:\n  - Tin Roof\n  - 'Old Depot'", 'aliases: ["Tin Roof", Old Depot]'):
            page.write_bytes(("\ufeff---\n" + field + "\n---\n\n" + body).replace("\n", "\r\n").encode())
            for query in ("Outpost Eight filters", "Where are my filters at TIN ROOF?", "Old Depot filters"):
                results = search(query)
                self.assertEqual(results[0]["title"], "Outpost Eight")
                self.assertEqual(results[0]["citation"], "https://example.org/outpost")
                self.assertEqual(results[0]["game_build"], "5.0-LIVE")
                self.assertFalse(results[0]["live_state"])
                self.assertNotIn("Obsolete", str(results))
                self.assertNotIn("aliases", str(results))
            for q in ("Tin Roofer", "Roof Tin", "Tin", "Old"):
                self.assertEqual(search(q), [])
            self.assertEqual(search("Tin Roof", "5.0-PTU"), [])
        page.write_text(body, encoding="utf-8")
        self.assertFalse(search("Tin Roof"))
        self.assertTrue(search("Outpost Eight"))

    def test_nickname_conflict_requires_a_title_before_returning_any_text(self):
        notes = self.db.parent / "notes"
        notes.mkdir()
        def save(file, title, build):
            (notes / file).write_text(
                f"---\naliases: [Camp 12]\n---\n# {title}\n\nReviewed 2026-11-13.\n\n"
                f"Game build: {build}\n\n## Storage\n\nPrivate marker for {title}.\n", encoding="utf-8")
        def ask(query, build=None):
            return lookup(GUIDES, query, build, self.db, include_star_citizen=False)
        save("east.md", "Eastern Keep", "5.0-LIVE")
        save("west.md", "Western Keep", "5.0-PTU")
        self.assertEqual(ask("Camp 12", "5.0-LIVE")["references"][0]["title"], "Eastern Keep")
        self.assertFalse(ask("Camp 120")["references"])
        response = ask("What's at Camp 12?")
        self.assertEqual(response["status"], "ambiguous_note_alias")
        self.assertEqual(response["note_titles"], ["Eastern Keep", "Western Keep"])
        self.assertEqual(response["references"], [])
        self.assertNotIn("Private marker", str(response))
        self.assertEqual([x["title"] for x in ask("Western Keep")["references"]], ["Western Keep"])
        save("west.md", "Western Keep", "5.0-LIVE")
        self.assertEqual(ask("Camp 12", "5.0-LIVE")["status"], "ambiguous_note_alias")

    def test_nicknames_never_publish_a_draft_or_read_other_vault_properties(self):
        notes = self.db.parent / "notes"
        notes.mkdir()
        body = "# Frost Lake\n\nReviewed 2026-11-20.\n\n## Shelter\n\nPrivate comment."
        field = "---\naliases:\n  - Snow Hut\n---\n"
        for i, prefix in enumerate((
            "---\naliases: [Snow Hut]\ndraft: true\n---\n",
            "---\naliases: [!other Snow Hut]\n---\n",
            "---\naliases:\n  - Snow Hut\n  - [[Other]]\n---\n",
            "---\naliases: [Snow Hut]\n",
            "---\naliases: [" + ", ".join(["Snow Hut"] * 17) + "]\n---\n",
        )):
            (notes / f"bad{i}.md").write_text(prefix + body, encoding="utf-8")
        (notes / "draft-shelter.md").write_text(field + body, encoding="utf-8")
        (notes / "unreviewed.md").write_text(field + body.replace("Reviewed", "Draft"), encoding="utf-8")
        (notes / "sub").mkdir()
        (notes / "sub" / "shelter.md").write_text(field + body, encoding="utf-8")
        for q in ("Snow Hut", "Frost Lake"):
            self.assertEqual(WikiReference.resolve_notes(notes, q), ([], []))

    def test_existing_markdown_note_uses_its_public_source(self):
        notes = self.db.parent / "notes"
        notes.mkdir()
        (notes / "sample.md").write_text(
            "# Quasar\n\nReviewed 2026-11-20.\n\n## Finding\n\nQuasar visibility"
            "\n\n[Source](https://starcitizen.tools/Aberdeen)\n", encoding="utf-8")
        note = lookup(GUIDES, "Quasar", db_path=self.db)["references"][0]
        self.assertEqual(note["citation"], "https://starcitizen.tools/Aberdeen")

    def test_upstream_change_flags_local_claim_and_preserves_history(self):
        baseline = lookup(GUIDES, "Aberdeen visibility", db_path=self.db)["references"][0]
        self.assertFalse(baseline.get("needs_review"))
        reviewed = datetime.fromisoformat(baseline["reviewed"])
        later = (reviewed + timedelta(days=1)).date().isoformat()
        with closing(sqlite3.connect(self.db)) as conn, conn:
            conn.execute("CREATE TABLE wiki_urls(url TEXT,lastmod TEXT,status TEXT)")
            conn.execute("INSERT INTO wiki_urls VALUES(?,?,?)", (
                "https://starcitizen.tools/Aberdeen", later, "indexed"))
        found = lookup(GUIDES, "Aberdeen visibility", db_path=self.db)["references"][0]
        self.assertTrue(found["needs_review"])
        self.assertEqual(found["changed_sources"][0]["lastmod"], later)

    def test_other_game_search_read_and_status_offline_with_preset_disabled(self):
        from wiki_llm.dependencies.wingman_wiki.snapshots import import_snapshot
        base = "https://wiki.example.org/other/"
        url = base + "Engine"
        export = self.db.parent / "game.jsonl"
        pages = [{"url": url, "title": "Steam engines", "text": "Coal powers the locomotive.", "game_build": "1.0"},
                 {"url": "https://wiki.example.org/hidden/Engine", "title": "Locomotive", "text": "Hidden locomotive"}]
        export.write_text("\n".join(json.dumps(row) for row in pages), encoding="utf-8")
        import_snapshot(self.db, export)
        options = {"include_star_citizen": False, "roots": (base,)}
        with patch.object(socket, "socket", side_effect=AssertionError("network access")):
            self.assertFalse(lookup(GUIDES, "Aberdeen", db_path=self.db, **options)["references"])
            hit = lookup(GUIDES, "What powers a locomotive?", "1.0", self.db, **options)["references"]
            self.assertEqual([r["citation"] for r in hit], [url])
            self.assertIn("Coal", read_page(self.db, url, **options)["text"])
            self.assertEqual(read_page(self.db, pages[1]["url"], **options)["status"], "unavailable")
            status = library_status(self.db, **options)
            self.assertEqual(status["imported_articles"][0]["saved_articles"], 1)
            self.assertEqual(status["coverage_totals"]["star_citizen_preset"], {"enabled": False})
            self.assertEqual(status["coverage_totals"]["all_enabled_local_imports"],
                             {"unique_article_urls": 1})
            self.assertIn("built-in preset is disabled", status["coverage_summary"])
            self.assertIn("Private notes are excluded", status["coverage_summary"])
            self.assertFalse(lookup(GUIDES, "locomotive", db_path=self.db, roots=())["references"])
            self.assertTrue(lookup(GUIDES, "Aberdeen", db_path=self.db, roots=(base,))["references"])
            record_note("my-railway", "My railway", "I named my locomotive Grebe.", status="reviewed", db_path=self.db)
            self.assertTrue(lookup(GUIDES, "Grebe", db_path=self.db, include_star_citizen=False)["references"])

    def test_authorized_rsi_local_import_is_available_without_automatic_acquisition(self):
        from wiki_llm.dependencies.wingman_wiki.snapshots import import_snapshot
        url = "https://robertsspaceindustries.com/comm-link/engineering/12345-Ship"
        export = self.db.parent / "rsi-articles.jsonl"
        export.write_text(json.dumps({"url": url, "title": "Ship engineering",
            "text": "Authorized local export describes the power distribution system."}), encoding="utf-8")
        with patch.object(socket, "socket", side_effect=AssertionError("network access")):
            imported = import_snapshot(self.db, export)
            self.assertEqual(imported["status"], "imported")
            found = lookup(GUIDES, "power distribution", db_path=self.db)["references"]
            self.assertEqual(found[0]["citation"], url)
            self.assertEqual(read_page(self.db, url)["status"], "snapshot")
            status = library_status(self.db)
        assert_source = status["imported_articles"]
        self.assertEqual(assert_source, [{"origin": "https://robertsspaceindustries.com",
                                          "saved_articles": 1, "full_text_articles": 1}])
        official = status["star_citizen_library"]["official"]
        self.assertEqual((official["indexed_titles"], official["saved_excerpts"],
                          official["full_text_articles"]), (0, 0, 0))
        by_name = {row["name"]: row for row in status["last_updates"]}
        self.assertEqual(by_name["official"]["automatic_acquisition"], "local_import_only")
        self.assertEqual(by_name["community"]["automatic_acquisition"], "automatic_paced_excerpts")

    def test_status_separates_cached_titles_excerpts_and_imported_full_text(self):
        from wiki_llm.dependencies.wingman_wiki import corpus, refresh
        from wiki_llm.dependencies.wingman_wiki.snapshots import import_snapshot
        article = corpus.COMMUNITY + "/Coverage"

        class CommunityPublisher:
            def allowed(self, url):
                return True

            def get(self, url, limit=0):
                if url == corpus.SITEMAPS[0]:
                    return ('<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
                            f'<url><loc>{article}</loc></url></urlset>')
                return ('<meta property="og:title" content="Coverage">'
                        '<article><p>This short paragraph provides a cached community wiki excerpt.</p></article>')

        refresh.refresh_once(self.db, publisher=CommunityPublisher(), clock=lambda: 1000,
                             enabled_catalogs=("community",))
        other_catalog_urls = (
            "https://robertsspaceindustries.com/comm-link/engineering/12345-Ship",
            "https://support.robertsspaceindustries.com/hc/en-us/articles/12345-Ship",
            "https://robertsspaceindustries.com/galactapedia/article/abcdefghij-sample",
        )
        with closing(sqlite3.connect(self.db)) as db, db:
            db.executemany("INSERT INTO wiki_urls(url,lastmod,pageid,checked_at,status) "
                           "VALUES(?,NULL,NULL,NULL,'indexed')",
                           ((url,) for url in other_catalog_urls))

        imported_rows = [
            {"url": article, "title": "Coverage",
             "text": "Authorized local export contains the complete article text."},
            {"url": other_catalog_urls[0], "title": "Ship engineering",
             "text": "Authorized RSI local export contains complete article text."},
        ]
        for name, row in (("authorized-community-a", imported_rows[0]),
                          ("authorized-community-b", imported_rows[0]),
                          ("authorized-rsi", imported_rows[1])):
            export = self.db.parent / f"{name}.jsonl"
            export.write_text(json.dumps(row), encoding="utf-8")
            import_snapshot(self.db, export)
        record_note("private-test-note", "Private test note", "This stays outside source coverage.",
                    status="reviewed", db_path=self.db)

        status = library_status(self.db)
        community = status["star_citizen_library"]["community"]
        self.assertEqual((community["indexed_titles"], community["saved_excerpts"],
                          community["full_text_articles"], community["missing_full_text"]), (1, 1, 1, 0))
        self.assertEqual(status["coverage_totals"], {
            "star_citizen_preset": {
                "enabled": True,
                "unique_known_title_urls": 4,
                "saved_community_excerpt_urls": 1,
                "full_text_for_known_urls": 2,
                "missing_full_text_for_known_urls": 2,
            },
            "all_enabled_local_imports": {"unique_article_urls": 2},
            "private_notes": {"included_in_coverage_totals": False},
        })
        self.assertEqual(status["coverage_summary"],
            "Star Citizen built-in preset: 4 unique known title URLs "
            "(community 1; support 1; official 1; galactapedia 1); "
            "1 saved community excerpt URLs; full text for 2 of 4 known URLs, with 2 missing. "
            "Separately, 2 distinct local imported article URLs are enabled across all selected sources "
            "(see imported_articles by origin); imports can overlap known-URL coverage and are not added "
            "to the preset total. Private notes are excluded from coverage totals.")

    def test_new_evidence_marks_note_until_reviewed_again_on_same_day(self):
        url = "https://wiki.example.org/rail/Engine"
        result = record_note("engine", "Steam engine", "Coal", status="reviewed", source=url, db_path=self.db)
        with closing(sqlite3.connect(self.db)) as conn, conn:
            conn.execute("CREATE TABLE source_changes(url PRIMARY KEY,observed_at TEXT,reason TEXT)")
            stamp = note_history("engine", self.db)[0]["recorded_at"]
            from datetime import datetime, timedelta
            when = (datetime.fromisoformat(stamp) + timedelta(microseconds=1)).isoformat()
            conn.execute("INSERT INTO source_changes VALUES(?,?,?)", (url, when, "web_page_changed"))
        self.assertTrue(lookup(GUIDES, "Steam", db_path=self.db)["references"][0]["needs_review"])
        record_note("engine", "Steam engine", "Updated coal evidence", status="reviewed", source=url,
                    previous_revision=result["revision"], db_path=self.db)
        self.assertFalse(lookup(GUIDES, "Steam", db_path=self.db)["references"][0].get("needs_review", False))

    def test_prove_article_text_against_independent_inventory_and_revision(self):
        from wiki_llm.dependencies.wingman_wiki.snapshots import import_snapshot
        base = "https://atlas.example.org/game/"
        manifest, export = (self.db.parent / name for name in ("inventory.jsonl", "articles.jsonl"))
        def write(path, rows):
            path.write_text("\n".join(json.dumps(row) for row in rows), encoding="utf-8")
        expected = [{"url": base+"Orphan", "revision": 4}, {"url": base+"Main", "revision": "b"}]
        write(manifest, expected)
        articles = [dict(item, title="Map", text="Complete location record.") for item in expected]
        write(export, [dict(articles[0], revision=3)])
        import_snapshot(self.db, export)
        opts = {"include_star_citizen": False, "roots": (base,)}
        partial = check_inventory(self.db, manifest, **opts)
        self.assertEqual((partial["missing_text"], partial["revision_unverified"]), (1, 1))
        write(export, articles)
        import_snapshot(self.db, export)
        with patch.object(socket, "socket", side_effect=AssertionError("network access")):
            self.assertEqual(check_inventory(self.db, manifest, **opts)["status"], "matches_inventory")
            self.assertEqual(check_inventory(self.db, manifest, include_star_citizen=False)["disabled"], 2)
