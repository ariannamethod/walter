from __future__ import annotations

import ast
import datetime as dt
import sqlite3
import tempfile
import unittest
from pathlib import Path

import walter as wm


NOW = dt.datetime(2026, 8, 22, 12, 0, tzinfo=dt.timezone.utc)


class WalterTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.db = self.root / "ww.db"
        self.lab = self.root / "lab"
        self.lab.mkdir()

    def tearDown(self) -> None:
        self.temp.cleanup()

    def make_walter(self, **kwargs) -> wm.Walter:
        return wm.Walter(
            self.db,
            self.lab,
            use_lab=kwargs.pop("use_lab", False),
            max_depth=kwargs.pop("max_depth", 0),
            now=NOW,
            **kwargs,
        )

    def test_miss_is_a_complete_acronym_path(self) -> None:
        walter = self.make_walter()
        try:
            expansions, meta = walter.speak("I miss you")
            miss = expansions[1]
            self.assertEqual(miss.phrase, "Memory intensifies silent separation.")
            self.assertEqual(len(miss.words), 4)
            for glyph, chosen in zip(wm.letters_only("miss"), miss.words):
                state = walter.words[chosen]
                self.assertTrue(
                    state.initial_exact == wm.strip_marks(glyph)
                    or state.initial_key == wm.initial_key(glyph)
                )
            self.assertGreaterEqual(meta.forward_bias, 0.0)
            self.assertGreaterEqual(meta.reverse_bias, 0.0)
            self.assertAlmostEqual(meta.forward_bias + meta.reverse_bias, 1.0, places=6)
        finally:
            walter.close()

    def test_experience_changes_the_same_word_without_fresh_rng(self) -> None:
        walter = self.make_walter()
        try:
            first, _ = walter.speak("I miss you")
            first_phrase = first[1].phrase
            before = walter._edge("mirror", "intensifies")
            walter.speak("mirror intensifies silent separation")
            walter.speak("mirror intensifies silent separation")
            after = walter._edge("mirror", "intensifies")
            final, _ = walter.speak("I miss you")
            final_phrase = final[1].phrase
            self.assertEqual(first_phrase, "Memory intensifies silent separation.")
            self.assertEqual(final_phrase, "Mirror intensifies silent separation.")
            self.assertGreater(after, before)
        finally:
            walter.close()

    def test_memory_survives_process_rebirth(self) -> None:
        walter = self.make_walter()
        try:
            walter.speak("mirror intensifies silent separation")
            walter.speak("mirror intensifies silent separation")
        finally:
            walter.close()
        walter = self.make_walter()
        try:
            expansions, _ = walter.speak("I miss you")
            self.assertEqual(expansions[1].phrase, "Mirror intensifies silent separation.")
            self.assertTrue(self.db.exists())
        finally:
            walter.close()


    def test_clean_bodies_make_the_same_first_cut(self) -> None:
        other_db = self.root / "other-ww.db"
        first = self.make_walter()
        second = wm.Walter(other_db, self.lab, use_lab=False, max_depth=0, now=NOW)
        try:
            a, _ = first.speak("I miss you")
            b, _ = second.speak("I miss you")
            self.assertEqual([item.phrase for item in a], [item.phrase for item in b])
        finally:
            first.close()
            second.close()

    def test_a_strong_knock_can_open_one_recursive_door(self) -> None:
        walter = self.make_walter(max_depth=1)
        try:
            expansions, _ = walter.speak("xylophonic abyssal recursion!!!")
            children = [child for item in expansions for child in item.children]
            self.assertTrue(children)
            self.assertTrue(all(child.depth == 1 for child in children))
            self.assertTrue(all(not child.children for child in children))
        finally:
            walter.close()

    def test_fly_reads_only_an_activated_organ(self) -> None:
        walter = self.make_walter()
        try:
            self.assertNotIn("left", walter.words)
            walter.speak("miss")
            self.assertIn("left", walter.words)
            self.assertGreater(walter.words["left"].code_mass, 0.0)
            self.assertIn("walt", walter._flown_this_turn)
            self.assertIn("rewalt", walter._flown_this_turn)
        finally:
            walter.close()

    def test_lab_is_exposure_not_database_storage(self) -> None:
        text = self.lab / "violet.txt"
        text.write_text("nebula remembers violet silence\nпамять хранит синий след\n", encoding="utf-8")
        walter = self.make_walter(use_lab=True)
        try:
            self.assertIn("nebula", walter.words)
            self.assertGreater(walter.words["nebula"].lab_mass, 0.0)
            count = walter.db.conn.execute("SELECT COUNT(*) FROM lab_files").fetchone()[0]
            self.assertEqual(count, 1)
            first_mass = walter.words["nebula"].lab_mass
            self.assertEqual(walter.ingest_lab(), 0)
            self.assertEqual(walter.words["nebula"].lab_mass, first_mass)
            self.assertTrue(text.exists())
        finally:
            walter.close()

    def test_identity_keeps_both_w_s(self) -> None:
        walter = self.make_walter()
        try:
            origin = walter.identity()
            self.assertEqual(origin["origin"], "word attention lexical transmutation emergent resonance")
            walter.speak("mirror intensifies silent separation")
            info = walter.identity()
            self.assertEqual(info["turn"], 1)
            self.assertGreaterEqual(info["ww_gap"], 0.0)
            history = walter.db.conn.execute("SELECT COUNT(*) FROM identities").fetchone()[0]
            self.assertEqual(history, 2)
        finally:
            walter.close()

    def test_russian_soft_sign_does_not_demand_a_fake_initial(self) -> None:
        glyphs = wm.letters_only("любовь")
        self.assertEqual(glyphs, list("любов"))

    def test_source_has_no_transformer_stack(self) -> None:
        tree = ast.parse((Path(__file__).parent / "walter.py").read_text(encoding="utf-8"))
        imported = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imported.update(alias.name.split(".")[0] for alias in node.names)
            elif isinstance(node, ast.ImportFrom) and node.module:
                imported.add(node.module.split(".")[0])
        self.assertFalse({"torch", "numpy", "transformers", "sklearn"} & imported)

    def test_database_is_really_named_ww(self) -> None:
        walter = self.make_walter()
        try:
            walter.speak("walter")
        finally:
            walter.close()
        self.assertEqual(self.db.name, "ww.db")
        conn = sqlite3.connect(self.db)
        try:
            self.assertGreater(conn.execute("SELECT COUNT(*) FROM words").fetchone()[0], 100)
        finally:
            conn.close()


if __name__ == "__main__":
    unittest.main(verbosity=2)
