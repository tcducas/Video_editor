import unittest
from fractions import Fraction

from agent.decupagem import analyze
from agent.planning import interval, protect_words


def report(*phrases, silences=(), peaks=(), opening=False, fps="30000/1001"):
    words = []
    for start, text in phrases:
        for index, token in enumerate(text.split()):
            timestamp = round(start + index * .2, 3)
            words.append({"start": timestamp, "end": round(timestamp + .12, 3),
                          "text": token, "probability": .9})
    source = {"file": "uploads/sintetico.mp4", "video": {"duration": 20},
              "audio": {"duration": 20, "silences": silences, "peaks_0_5s": peaks},
              "transcription": {"status": "ok", "words": words}}
    return source, analyze(source, Fraction(fps), 1.2, opening)


class DecupagemTests(unittest.TestCase):
    def test_two_alternate_takes_are_flagged_without_assuming_emphasis_is_an_error(self):
        _, result = report((1, "Hoje mostramos o produto."), (2.1, "Hoje mostramos o produto."))
        self.assertEqual(result["findings"], [
            {"type": "possivel_repeticao", "phrase_ids": [1, 2], "cue_phrase_id": None,
             "preferred_phrase_id": None, "review": True},
        ])

    def test_incomplete_last_take_prefers_complete_previous_take(self):
        _, result = report((1, "Hoje mostramos o produto."), (2.1, "Hoje mostramos..."))
        self.assertEqual(result["findings"][0]["type"], "possivel_tomada_incompleta")
        self.assertEqual(result["findings"][0]["preferred_phrase_id"], 1)

    def test_false_start_inside_sentence_with_no_safe_boundary_is_flagged(self):
        _, result = report((1, "Hoje mostramos... hoje mostramos o produto."))
        finding = next(item for item in result["findings"] if item["type"] == "possivel_tomada_incompleta")
        self.assertEqual(finding["phrase_ids"], [1, 2])
        # The two takes abut without enough room for both phoneme margins.
        self.assertIsNone(finding["preferred_phrase_id"])
        self.assertTrue(finding["review"])

    def test_explicit_retake_prefers_latest_complete_candidate(self):
        _, result = report((1, "Hoje mostramos o produto."), (2.2, "Vou repetir,"),
                           (3.1, "Hoje mostramos o produto."))
        finding = next(item for item in result["findings"] if item["type"] == "possivel_repeticao")
        self.assertEqual(finding["preferred_phrase_id"], 3)
        self.assertTrue(finding["review"])

    def test_explicit_correction_keeps_changed_meaning_for_review(self):
        _, result = report((1, "O prazo é de dez dias."), (2.4, "Quer dizer."),
                           (3.1, "O prazo é de oito dias."))
        self.assertIn({"type": "possivel_correcao", "phrase_ids": [1, 3], "cue_phrase_id": 2,
                       "preferred_phrase_id": None, "review": True}, result["findings"])

    def test_natural_pause_preserved_and_excessive_pause_flagged(self):
        _, result = report((1, "Certo."), (1.7, "Seguimos."), (4, "Chegamos."),
                           silences=[{"start": 1.12, "end": 1.7}, {"start": 1.82, "end": 4}])
        self.assertEqual(result["findings"], [
            {"type": "pausa_longa", "start": 1.82, "end": 4, "review": True},
        ])

    def test_fractional_frame_bounds_protect_word_or_flag_for_review(self):
        source, result = report((.013, "Começo."), (1.01, "Antes. Depois."), (19.84, "Fim."))
        fps = Fraction("30000/1001")
        first, before, after, last = result["phrases"]
        self.assertEqual(first["suggested_interval"]["start_frame"], 0)
        self.assertIsNone(before["suggested_interval"])
        self.assertIsNone(after["suggested_interval"])
        self.assertIn({"type": "conferir_frase", "phrase_id": 2, "review": True}, result["findings"])
        bounds = last["suggested_interval"]
        self.assertGreaterEqual(bounds["end"], last["end"])
        self.assertLessEqual(bounds["end"], 20)
        self.assertEqual(interval(bounds, 20, fps), [bounds["start_frame"], bounds["end_frame"]])
        protect_words(source, bounds["start"], bounds["end"], fps)

    def test_notes_and_sound_without_words_are_only_review_evidence(self):
        _, result = report((1, "Nota de edição: manter a reação. Fim da nota."), (5, "Nota edição."),
                           peaks=[{"start": 8, "peak_dbfs": -20}, {"start": 9, "peak_dbfs": None}])
        notes = [item for item in result["findings"] if item["type"] == "nota_de_edicao"]
        self.assertEqual(len(notes), 2)
        self.assertIsNotNone(notes[0]["end"])
        self.assertIsNone(notes[1]["end"])
        self.assertIn({"type": "audio_sem_palavras", "start": 8, "end": 8.5, "review": True},
                      result["findings"])

    def test_opening_is_opt_in_and_preserves_source_order(self):
        data = ((1, "Agora vamos começar."), (3, "Você já viu isso acontecer antes?"))
        _, ordinary = report(*data)
        _, suggested = report(*data, opening=True)
        self.assertEqual(ordinary["phrases"], suggested["phrases"])
        self.assertEqual(suggested["findings"][:-1], ordinary["findings"])
        self.assertEqual(suggested["findings"][-1],
                         {"type": "avaliar_abertura", "phrase_id": 2, "review": True})

    def test_pause_combines_existing_sources_without_prescribing_a_cut(self):
        source, original = report((1, "Antes."), (4, "Depois."),
                                  silences=[{"start": 1.2, "end": 3.9}],
                                  peaks=[{"start": 2, "peak_dbfs": -20}])
        source["sha256"] = "a" * 64
        source["visual"] = {
            "scene_candidates": [2.4, 12],
            "frames": [{"time": 2.4, "file": "temp/source_frames/frame_001.jpg"}],
            "motion_samples": [{"time": 2.4, "interframe_change": .08}],
        }
        result = analyze(source, Fraction("30000/1001"), 1.2)
        self.assertEqual(result["findings"], original["findings"])
        self.assertEqual(result["phrases"], original["phrases"])
        pause = next(item for item in result["candidates"] if item["type"] == "pausa_longa")
        self.assertEqual(pause["source"], source["file"])
        self.assertEqual(pause["source_sha256"], source["sha256"])
        self.assertEqual(pause["source_interval"], {"start": 1.12, "end": 4})
        self.assertIsNone(pause["suggested_interval"])
        self.assertTrue(pause["editorial_reason"])
        self.assertTrue(pause["human_review"])
        self.assertEqual(pause["confidence"]["level"], "medium")
        observations = {item["ref"]: item["observed"] for item in pause["evidence"]}
        self.assertEqual(observations["visual.scene_candidates[0]"], {"time": 2.4})
        self.assertNotIn("visual.scene_candidates[1]", observations)
        self.assertEqual(observations["visual.frames[0]"], source["visual"]["frames"][0])
        self.assertEqual(observations["visual.motion_samples[0]"], source["visual"]["motion_samples"][0])
        self.assertEqual(observations["audio.silences[0]"], source["audio"]["silences"][0])
        self.assertEqual(observations["audio.peaks_0_5s[0]"]["peak_dbfs"], -20)
        self.assertEqual(observations["phrases[0]"]["text"], "Antes.")

    def test_old_analysis_keeps_findings_and_unsafe_speech_remains_consultive(self):
        source, result = report((1.01, "Antes. Depois."))
        self.assertNotIn("visual", source)
        self.assertEqual(len(result["findings"]), 2)
        self.assertEqual(len(result["candidates"]), 2)
        for candidate in result["candidates"]:
            self.assertIsNone(candidate["suggested_interval"])
            self.assertEqual(candidate["confidence"]["level"], "low")
            self.assertEqual([item["type"] for item in candidate["evidence"]], ["transcript_phrase"])

    def test_visual_candidate_without_audio_or_motion(self):
        source = {"file": "uploads/sem_faixa.mp4", "video": {"duration": 2},
                  "visual": {"scene_candidates": [1.9], "motion_samples": None}}
        result = analyze(source, Fraction("30000/1001"), 1.2)
        self.assertEqual(result["transcription_status"], "unavailable")
        self.assertEqual(result["findings"], [])
        candidate, = result["candidates"]
        self.assertEqual(candidate["source_interval"], {"start": 1.4, "end": 2})
        self.assertEqual(candidate["anchor_time"], 1.9)
        self.assertIsNone(candidate["suggested_interval"])
        self.assertEqual(candidate["confidence"]["level"], "low")

    def test_scene_in_speech_exposes_conflict_without_suggesting_a_boundary(self):
        source, _ = report((1, "Antes. Depois."))
        source["visual"] = {"scene_candidates": [1.05]}
        result = analyze(source, Fraction("30000/1001"), 1.2)
        scene = next(item for item in result["candidates"] if item["type"] == "mudanca_de_cena")
        words = [item["observed"] for item in scene["evidence"] if item["type"] == "transcript_phrase"]
        self.assertTrue(any(item["start"] < scene["anchor_time"] < item["end"] for item in words))
        self.assertIsNone(scene["suggested_interval"])
        self.assertEqual(scene["confidence"]["level"], "low")
        self.assertTrue(any("coincide com uma frase" in note for note in scene["human_review"]))

    def test_distant_audio_and_scene_in_same_gap_do_not_raise_confidence(self):
        source, _ = report((1, "Antes."), (11, "Depois."),
                           peaks=[{"start": 2, "peak_dbfs": -15}])
        source["visual"] = {"scene_candidates": [10]}
        result = analyze(source, Fraction("30000/1001"), 1.2)
        gap = next(item for item in result["candidates"] if item["type"] == "lacuna_entre_frases")
        self.assertTrue({"scene_change_candidate", "audio_without_words"} <=
                        {item["type"] for item in gap["evidence"]})
        self.assertEqual(gap["confidence"]["level"], "low")

    def test_incomplete_observations_do_not_hide_valid_evidence_or_legacy_findings(self):
        source, original = report((1, "Antes."), (4, "Depois."),
                                  silences=[{"start": 1.2, "end": 3.9}],
                                  peaks=[{"start": 2, "peak_dbfs": -20}])
        source["audio"]["silences"].insert(0, {"start": 1.2})
        source["audio"]["peaks_0_5s"].insert(0, {"start": 2})
        source["visual"] = {
            "scene_candidates": [None, 2.4],
            "frames": [{"file": "temp/sem_tempo.jpg"}, {"time": 2.4, "file": "temp/frame.jpg"}],
            "motion_samples": [{"time": 2.4}, {"time": 2.4, "interframe_change": .08}],
        }
        result = analyze(source, Fraction("30000/1001"), 1.2)
        self.assertEqual(result["findings"], original["findings"])
        self.assertEqual(result["phrases"], original["phrases"])
        pause = next(item for item in result["candidates"] if item["type"] == "pausa_longa")
        self.assertEqual(pause["confidence"]["level"], "medium")
        refs = {item["ref"] for item in pause["evidence"]}
        self.assertEqual(refs, {"phrases[0]", "phrases[1]", "visual.scene_candidates[1]",
                                "visual.frames[1]", "visual.motion_samples[1]",
                                "audio.silences[1]", "audio.peaks_0_5s[1]"})
