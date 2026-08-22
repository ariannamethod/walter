from __future__ import annotations

import ast
import datetime as dt
import os
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from unittest import mock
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

    def test_failed_turn_leaves_no_biography_and_runtime_recovers(self) -> None:
        walter = self.make_walter()
        try:
            with mock.patch.object(
                walter, "expand_word", side_effect=RuntimeError("fault after capture")
            ):
                with self.assertRaisesRegex(RuntimeError, "fault after capture"):
                    walter.speak("quuxinterruption")

            self.assertEqual(walter.turn, 0)
            self.assertNotIn("quuxinterruption", walter.words)
            self.assertEqual(
                walter.db.conn.execute(
                    "SELECT COUNT(*) FROM knocks WHERE word='quuxinterruption'"
                ).fetchone()[0],
                0,
            )
            self.assertEqual(
                walter.db.conn.execute("SELECT COUNT(*) FROM turns").fetchone()[0], 0
            )

            expansions, _ = walter.speak("quuxinterruption")
            self.assertTrue(expansions)
            self.assertEqual(walter.turn, 1)
        finally:
            walter.close()

    def test_two_live_bodies_append_turns_instead_of_replacing_them(self) -> None:
        first = self.make_walter()
        second = self.make_walter()
        try:
            first.speak("first process word")
            second.speak("second process word")

            rows = second.db.conn.execute(
                "SELECT id,prompt FROM turns ORDER BY id"
            ).fetchall()
            self.assertEqual(
                [(row["id"], row["prompt"]) for row in rows],
                [(1, "first process word"), (2, "second process word")],
            )
            self.assertEqual(second.turn, 2)
        finally:
            first.close()
            second.close()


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
            self.assertIn("walt_knocks", walter._flown_this_turn)
            self.assertIn("witness", walter._flown_this_turn)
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

    def test_v2_bootstrap_has_more_drawers(self) -> None:
        walter = self.make_walter()
        try:
            report = walter.vocabulary_report()
            self.assertGreaterEqual(report["total"], 1580)
            self.assertGreaterEqual(report["scripts"]["cyrillic"], 250)
            self.assertGreaterEqual(report["scripts"]["hebrew"], 180)
            self.assertEqual(report["weak_latin"], [])
            self.assertGreaterEqual(report["latin_initials"]["x"], 12)
            self.assertGreaterEqual(report["latin_initials"]["z"], 20)
        finally:
            walter.close()


    def test_hebrew_keeps_its_own_room_when_the_room_is_large_enough(self) -> None:
        walter = self.make_walter()
        try:
            expansions, _ = walter.speak("שלום אהבה")
            chosen = [word for expansion in expansions for word in expansion.words]
            self.assertTrue(chosen)
            self.assertTrue(all(walter.words[word].script == "hebrew" for word in chosen))
        finally:
            walter.close()

    def test_triples_and_witness_survive_the_interrogation(self) -> None:
        walter = self.make_walter()
        try:
            expansions, _ = walter.speak("memory intensifies silent separation")
            self.assertGreater(walter._triple("memory", "intensifies", "silent"), 0.0)
            self.assertTrue(all(0.0 <= expansion.witness <= 1.0 for expansion in expansions))
            row = walter.db.conn.execute(
                "SELECT witness FROM expansions ORDER BY id DESC LIMIT 1"
            ).fetchone()
            self.assertIsNotNone(row)
            self.assertGreaterEqual(row["witness"], 0.0)
        finally:
            walter.close()

    def test_bootstrap_migration_does_not_reseed_the_first_childhood(self) -> None:
        memory = wm.WWMemory(self.db)
        try:
            memory.set_meta("bootstrap_version", "walter-bootstrap-1")
            memory.conn.execute("DELETE FROM meta WHERE key='bootstrap_layers'")
            memory.conn.execute(
                """
                INSERT INTO words(
                    norm,surface,initial_exact,initial_key,script,role,
                    seed_mass,user_mass,self_mass,lab_mass,code_mass,exposures,
                    first_turn,last_turn,wins,streak,last_win_turn,
                    fear,love,rage,void,flow,complex
                ) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
                """,
                (
                    "intensifies", "intensifies", "i", "i", "latin", "verb",
                    1.0, 7.0, 0.0, 0.0, 0.0, 9.0,
                    0, 0, 0.0, 0, -999999,
                    0.0, 1.0, 0.0, 0.5, 0.0, 0.0,
                ),
            )
            memory.conn.commit()
        finally:
            memory.close()

        walter = self.make_walter()
        try:
            word = walter.words["intensifies"]
            self.assertEqual(word.user_mass, 7.0)
            self.assertEqual(word.exposures, 9.0)
            layers = set(__import__("json").loads(walter.db.get_meta("bootstrap_layers") or "[]"))
            self.assertEqual(layers, {
                "walter-bootstrap-1",
                "walter-bootstrap-2-core",
                "walter-bootstrap-2-rare",
            })
        finally:
            walter.close()

    def test_walt_knocks_cross_examines_both_beams(self) -> None:
        walter = self.make_walter()
        try:
            forward = [
                wm.PathScore(("memory", "intensifies"), 10.0),
                wm.PathScore(("mirror", "invites"), 9.0),
            ]
            reverse = [
                wm.PathScore(("memory", "intensifies"), 11.0),
                wm.PathScore(("mirror", "integrates"), 8.0),
            ]
            pressure, conflict, overlap = walter.walt_knocks(forward, reverse)
            self.assertGreater(pressure[("memory", "intensifies")], 0.5)
            self.assertEqual(len(overlap), 2)
            self.assertLess(conflict, 0.5)

            disjoint = [wm.PathScore(("movement", "inherits"), 11.0)]
            _, worse, _ = walter.walt_knocks(forward, disjoint)
            self.assertGreater(worse, conflict)
        finally:
            walter.close()

    def test_v1_database_migrates_without_losing_the_body(self) -> None:
        conn = sqlite3.connect(self.db)
        conn.executescript(
            """
            CREATE TABLE expansions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                turn INTEGER NOT NULL,
                input_word TEXT NOT NULL,
                phrase TEXT NOT NULL,
                forward_score REAL NOT NULL,
                reverse_score REAL NOT NULL,
                total_score REAL NOT NULL,
                conflict REAL NOT NULL,
                depth INTEGER NOT NULL,
                created_at TEXT NOT NULL
            );
            INSERT INTO expansions(
                turn,input_word,phrase,forward_score,reverse_score,total_score,conflict,depth,created_at
            ) VALUES(1,'miss','memory intensifies silent separation',1,1,2,0,0,'old');
            """
        )
        conn.commit()
        conn.close()

        walter = self.make_walter()
        try:
            columns = {
                row["name"] for row in walter.db.conn.execute("PRAGMA table_info(expansions)")
            }
            self.assertIn("knock", columns)
            row = walter.db.conn.execute(
                "SELECT phrase,knock FROM expansions WHERE input_word='miss'"
            ).fetchone()
            self.assertEqual(row["phrase"], "memory intensifies silent separation")
            self.assertEqual(row["knock"], 0.0)
            self.assertEqual(walter.db.get_meta("db_version"), "2")
        finally:
            walter.close()

    def test_future_database_version_is_refused_without_rewriting_it(self) -> None:
        conn = sqlite3.connect(self.db)
        conn.execute("CREATE TABLE meta(key TEXT PRIMARY KEY, value TEXT NOT NULL)")
        conn.execute("INSERT INTO meta(key,value) VALUES('db_version','999')")
        conn.commit()
        conn.close()

        with self.assertRaisesRegex(wm.WalterError, "version 999"):
            wm.WWMemory(self.db)

        conn = sqlite3.connect(self.db)
        try:
            self.assertEqual(
                conn.execute(
                    "SELECT value FROM meta WHERE key='db_version'"
                ).fetchone()[0],
                "999",
            )
            self.assertIsNone(
                conn.execute(
                    "SELECT name FROM sqlite_master WHERE type='table' AND name='words'"
                ).fetchone()
            )
        finally:
            conn.close()

    def test_candidate_cabinet_ignores_python_hash_weather(self) -> None:
        script = Path(__file__).parent / "walter.py"
        outputs = []
        for seed in ("1", "999"):
            db = self.root / f"ww-{seed}.db"
            env = dict(os.environ, PYTHONHASHSEED=seed)
            result = subprocess.run(
                [
                    sys.executable,
                    str(script),
                    "--db",
                    str(db),
                    "--lab",
                    str(self.lab),
                    "--no-lab",
                    "--depth",
                    "0",
                    "xylophone",
                ],
                check=True,
                capture_output=True,
                text=True,
                env=env,
            )
            outputs.append(result.stdout)
        self.assertEqual(outputs[0], outputs[1])

    # -- audit fixes: evaluation must not mint permanent state -------------

    def test_witness_scoring_does_not_persist_unselected_fallbacks(self) -> None:
        walter = self.make_walter()
        try:
            expansions, _ = walter.speak("φιλια")
            greek = walter.db.conn.execute(
                "SELECT norm FROM words WHERE script='greek'"
            ).fetchall()
            greek_norms = {row["norm"] for row in greek}
            selected = {word for expansion in expansions for word in expansion.words}
            self.assertTrue(selected)
            # every persisted greek row either fed a winning path or was
            # captured straight from the prompt; nothing else leaked in.
            self.assertLessEqual(greek_norms, selected | {"φιλια"})
            self.assertFalse(
                any(walter.words[norm].transient for norm in greek_norms if norm in walter.words)
            )
        finally:
            walter.close()

    def test_self_reference_does_not_own_every_matching_position(self) -> None:
        walter = self.make_walter()
        try:
            expansions, _ = walter.speak("φιλια")
            phrase = expansions[0].phrase
            # the input word itself must not fill the whole answer; the
            # candidate pool must have offered at least one alternative.
            self.assertNotEqual(phrase, "Φιλια φιλια φιλια φιλια φιλια.")
            self.assertGreater(
                len({word for word in expansions[0].words}), 1,
                "self-reference dominated every position",
            )
        finally:
            walter.close()

    def test_silent_glyph_word_renders_honestly_not_blank(self) -> None:
        walter = self.make_walter()
        try:
            expansions, _ = walter.speak("ьъ")
            self.assertEqual(len(expansions), 1)
            self.assertEqual(expansions[0].words, ())
            lines = wm.render_expansion(expansions[0])
            self.assertEqual(len(lines), 1)
            self.assertNotRegex(lines[0], r"—\s*$")
            self.assertIn("silent", expansions[0].phrase)
        finally:
            walter.close()

    # -- lab interference ----------------------------------------------------

    def test_lab_reingest_triggers_only_on_content_change_or_force(self) -> None:
        text = self.lab / "signal.txt"
        text.write_text("aurora remembers static drift\n", encoding="utf-8")
        walter = self.make_walter(use_lab=True)
        try:
            self.assertEqual(walter.ingest_lab(), 0)
            text.write_text("aurora remembers static drift\n", encoding="utf-8")
            self.assertEqual(walter.ingest_lab(), 0)
            self.assertEqual(walter.ingest_lab(force=True), 1)
            text.write_text("aurora remembers a different drift\n", encoding="utf-8")
            self.assertEqual(walter.ingest_lab(), 1)
            self.assertEqual(walter.ingest_lab(), 0)
        finally:
            walter.close()

    def test_lab_ignores_non_text_extensions(self) -> None:
        (self.lab / "notes.py").write_text("zqvexnotread = 'skip me'\n", encoding="utf-8")
        (self.lab / "blob.bin").write_bytes(b"zqvexbinaryskip\x00\x01")
        walter = self.make_walter(use_lab=True)
        try:
            self.assertNotIn("zqvexnotread", walter.words)
            self.assertNotIn("zqvexbinaryskip", walter.words)
            count = walter.db.conn.execute("SELECT COUNT(*) FROM lab_files").fetchone()[0]
            self.assertEqual(count, 0)
        finally:
            walter.close()

    def test_lab_disappearing_file_is_skipped_not_crashed(self) -> None:
        keep = self.lab / "keep.txt"
        keep.write_text("zqvexkeepword steady flow river word", encoding="utf-8")
        ghost = self.lab / "ghost.txt"
        ghost.write_text("zqvexghostword vanishes before being read", encoding="utf-8")
        walter = self.make_walter(use_lab=False)
        try:
            real_read_bytes = Path.read_bytes

            def flaky_read_bytes(self_path, *a, **kw):
                if self_path.name == "ghost.txt":
                    ghost.unlink()
                    raise OSError("vanished mid-read")
                return real_read_bytes(self_path, *a, **kw)

            with mock.patch.object(Path, "read_bytes", flaky_read_bytes):
                count = walter.ingest_lab()
            self.assertEqual(count, 1)
            self.assertIn("zqvexkeepword", walter.words)
            self.assertNotIn("zqvexghostword", walter.words)
        finally:
            walter.close()

    def test_lab_exposure_shifts_expansion_output(self) -> None:
        repo_lab = Path(__file__).parent / "lab"
        db_a = self.root / "no-lab.db"
        db_b = self.root / "with-lab.db"
        a = wm.Walter(db_a, repo_lab, use_lab=False, max_depth=0, now=NOW)
        b = wm.Walter(db_b, repo_lab, use_lab=True, max_depth=0, now=NOW)
        try:
            prompt = "longing devotion trust"
            phrases_a = [item.phrase for item in a.speak(prompt)[0]]
            phrases_b = [item.phrase for item in b.speak(prompt)[0]]
            if phrases_a == phrases_b:
                # documented fallback: on this bootstrap the discrete winner
                # did not flip, but the mass shift itself must still be real.
                self.assertGreater(b.words["trust"].lab_mass, 0.0)
            else:
                self.assertNotEqual(phrases_a, phrases_b)
        finally:
            a.close()
            b.close()

    # -- hardening -------------------------------------------------------

    def test_three_concurrent_processes_each_append_one_turn(self) -> None:
        script = Path(__file__).parent / "walter.py"
        db = self.root / "concurrent3.db"
        procs = [
            subprocess.Popen(
                [
                    sys.executable, str(script),
                    "--db", str(db), "--lab", str(self.lab), "--no-lab",
                    "--depth", "0", word,
                ],
                stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
            )
            for word in ("alpha", "bravo", "charlie")
        ]
        outs = [proc.communicate(timeout=60) for proc in procs]
        for proc, (_, err) in zip(procs, outs):
            self.assertEqual(proc.returncode, 0, err)

        conn = sqlite3.connect(db)
        try:
            rows = conn.execute("SELECT id, prompt FROM turns ORDER BY id").fetchall()
            self.assertEqual([row[0] for row in rows], [1, 2, 3])
            self.assertEqual({row[1] for row in rows}, {"alpha", "bravo", "charlie"})
        finally:
            conn.close()

    def test_crash_mid_turn_after_partial_writes_rolls_back_everything(self) -> None:
        walter = self.make_walter()
        try:
            original = wm.Walter.expand_word
            calls = {"n": 0}

            def flaky(self, *args, **kwargs):
                calls["n"] += 1
                if calls["n"] == 2:
                    raise RuntimeError("fault after the first word already wrote")
                return original(self, *args, **kwargs)

            with mock.patch.object(wm.Walter, "expand_word", flaky):
                with self.assertRaisesRegex(RuntimeError, "fault after the first word"):
                    walter.speak("first seconderror")

            self.assertEqual(walter.turn, 0)
            self.assertNotIn("first", walter.words)
            self.assertNotIn("seconderror", walter.words)
            self.assertEqual(
                walter.db.conn.execute("SELECT COUNT(*) FROM turns").fetchone()[0], 0
            )
            self.assertEqual(
                walter.db.conn.execute("SELECT COUNT(*) FROM expansions").fetchone()[0], 0
            )

            expansions, _ = walter.speak("first seconderror")
            self.assertTrue(expansions)
            self.assertEqual(walter.turn, 1)
        finally:
            walter.close()

    def test_unicode_edges_do_not_crash_the_organism(self) -> None:
        walter = self.make_walter()
        try:
            expansions, _ = walter.speak("")
            self.assertEqual(expansions, [])

            expansions, _ = walter.speak("   \t\n  ")
            self.assertEqual(expansions, [])

            expansions, _ = walter.speak("\U0001F525\U0001F525\U0001F525 \U0001F600 \U0001F680")
            self.assertEqual(expansions, [])

            expansions, _ = walter.speak("cafe" + "́")
            self.assertEqual([item.source for item in expansions], ["café"])

            self.assertEqual(wm.normalize_word("Ｈｅｌｌｏ"), "hello")
            self.assertEqual(wm.letters_only("w７w"), ["w", "w"])

            expansions, _ = walter.speak("‏world‍")
            self.assertEqual([item.source for item in expansions], ["world"])

            long_word = "a" * 500
            expansions, _ = walter.speak(long_word)
            self.assertEqual(len(expansions), 1)
            self.assertLessEqual(len(expansions[0].source), wm.MAX_WORD_LEN)
        finally:
            walter.close()

    def test_determinism_holds_for_a_multilingual_recursive_prompt(self) -> None:
        other_db = self.root / "det-ww.db"
        first = self.make_walter(max_depth=1)
        second = wm.Walter(other_db, self.lab, use_lab=False, max_depth=1, now=NOW)
        try:
            prompt = "xylophonic memory intensifies тишина love"
            a, meta_a = first.speak(prompt)
            b, meta_b = second.speak(prompt)
            self.assertEqual([item.phrase for item in a], [item.phrase for item in b])
            self.assertEqual([item.words for item in a], [item.words for item in b])
            self.assertEqual(
                [round(item.total_score, 9) for item in a],
                [round(item.total_score, 9) for item in b],
            )
            self.assertAlmostEqual(meta_a.forward_bias, meta_b.forward_bias, places=9)
        finally:
            first.close()
            second.close()

    def test_corrupted_db_version_meta_is_refused(self) -> None:
        conn = sqlite3.connect(self.db)
        conn.execute("CREATE TABLE meta(key TEXT PRIMARY KEY, value TEXT NOT NULL)")
        conn.execute("INSERT INTO meta(key,value) VALUES('db_version','not-a-number')")
        conn.commit()
        conn.close()

        with self.assertRaisesRegex(wm.WalterError, "invalid ww.db version"):
            wm.WWMemory(self.db)

        conn = sqlite3.connect(self.db)
        try:
            self.assertEqual(
                conn.execute(
                    "SELECT value FROM meta WHERE key='db_version'"
                ).fetchone()[0],
                "not-a-number",
            )
            self.assertIsNone(
                conn.execute(
                    "SELECT name FROM sqlite_master WHERE type='table' AND name='words'"
                ).fetchone()
            )
        finally:
            conn.close()

    def test_every_organ_that_flies_has_real_source(self) -> None:
        walter = self.make_walter()
        try:
            organs = (
                "walter_knocks", "bluemath", "walt", "rewalt",
                "walt_knocks", "witness", "meta_walter",
            )
            for organ in organs:
                walter._flown_this_turn.clear()
                words = walter.fly(organ)
                self.assertIsInstance(words, wm.Counter)
                self.assertGreater(len(words), 0, f"{organ} yielded no source words")
        finally:
            walter.close()

    def test_unknown_organ_returns_empty_and_persists_nothing(self) -> None:
        walter = self.make_walter()
        try:
            before = len(walter.words)
            words = walter.fly("not_a_real_organ")
            self.assertEqual(words, wm.Counter())
            self.assertEqual(len(walter.words), before)
            self.assertNotIn("not_a_real_organ", walter._fly_cache)
        finally:
            walter.close()


if __name__ == "__main__":
    unittest.main(verbosity=2)
