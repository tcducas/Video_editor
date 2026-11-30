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
