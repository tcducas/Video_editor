"""Evidências consultivas de decupagem, em tempos da fonte."""

import math
import re
import unicodedata
from fractions import Fraction
from itertools import pairwise

from agent.planning import protect_words
from core.common import EditError


RETAKE_CUES = {"pera", "de novo", "vou repetir", "vou falar de novo", "quer dizer"}
NOTE_START = {"nota de edicao", "nota edicao"}
NOTE_END = {"fim da nota", "fim de nota", "fim nota"}


def tokens(text):
    plain = unicodedata.normalize("NFD", text.casefold())
    return tuple(re.findall(r"\w+", "".join(char for char in plain if not unicodedata.combining(char))))


def phrases(words):
    group = []
    for word in words:
        if group and word["start"] - group[-1]["end"] >= .65:
            yield group
            group = []
        group.append(word)
        if word["text"].endswith((".", "!", "?", "…", ";")) or (
            word["text"].endswith(",") and " ".join(tokens(" ".join(w["text"] for w in group))) in RETAKE_CUES
        ):
            yield group
            group = []
    if group:
        yield group


def safe_interval(source, phrase, fps):
    duration = Fraction(str(min(source["video"]["duration"], source["audio"]["duration"])))
    first = max(0, math.floor((Fraction(str(phrase["start"])) - Fraction(8, 100)) * fps))
    last = min(math.floor(duration * fps),
               math.ceil((Fraction(str(phrase["end"])) + Fraction(12, 100)) * fps))
    start, end = float(first / fps), float(last / fps)
    if first >= last or end < phrase["end"]:
        return None
    try:
        protect_words(source, start, end, fps)
    except EditError:
        return None
    return {"start": start, "end": end, "start_frame": first, "end_frame": last}


def edit_notes(words):
    # Match explicit markers across phrase boundaries and keep unmatched notes uncertain.
    normalized = [(token, word) for word in words for token in tokens(word["text"])]
    opened = None
    index = 0
    while index < len(normalized):
        match = next((size for size in (3, 2) if index + size <= len(normalized)
                      and " ".join(token for token, _ in normalized[index:index + size])
                      in NOTE_START | NOTE_END), None)
        if not match:
            index += 1
            continue
        marker = " ".join(token for token, _ in normalized[index:index + match])
        start = normalized[index][1]["start"]
        end = normalized[index + match - 1][1]["end"]
        if marker in NOTE_START:
            if opened is not None:
                yield {"type": "nota_de_edicao", "start": opened, "end": None, "review": True}
            opened = start
        elif opened is not None:
            yield {"type": "nota_de_edicao", "start": opened, "end": end, "review": True}
            opened = None
        index += match
    if opened is not None:
        yield {"type": "nota_de_edicao", "start": opened, "end": None, "review": True}


def complete_candidate(phrase):
    return (not phrase["low_confidence"] and phrase["suggested_interval"] is not None
            and phrase["text"].endswith((".", "!", "?")) and not phrase["text"].endswith("..."))


def analyze(source, fps, pause_seconds, suggest_opening=False):
    transcript = source["transcription"]
    words = sorted(transcript["words"], key=lambda word: (word["start"], word["end"]))
    items = []
    findings = list(edit_notes(words))
    for group in phrases(words):
        item = {"id": len(items) + 1, "text": " ".join(word["text"] for word in group),
                "start": group[0]["start"], "end": max(word["end"] for word in group)}
        item["low_confidence"] = any(word.get("probability", 1) < .55 for word in group)
        item["suggested_interval"] = safe_interval(source, item, fps)
        items.append(item)
        if item["suggested_interval"] is None or item["low_confidence"]:
            findings.append({"type": "conferir_frase", "phrase_id": item["id"], "review": True})

    previous = None
    cue = None
    for item in items:
        current = tokens(item["text"])
        if " ".join(current) in RETAKE_CUES:
            cue = item
            continue
        if previous and item["start"] - previous["end"] <= 8:
            earlier = tokens(previous["text"])
            shared = 0
            for left, right in zip(earlier, current):
                if left != right:
                    break
                shared += 1
            preferred = None
            if shared >= 3 and earlier == current:
                kind = "possivel_repeticao"
                if cue is not None:
                    preferred = next((take["id"] for take in (item, previous) if complete_candidate(take)), None)
            elif shared >= 2 and shared == min(len(earlier), len(current)) and earlier != current:
                kind = "possivel_tomada_incompleta"
                longer = previous if len(earlier) > len(current) else item
                if complete_candidate(longer):
                    preferred = longer["id"]
            elif cue is not None:
                kind = "possivel_correcao"
            else:
                kind = None
            if kind:
                findings.append({"type": kind, "phrase_ids": [previous["id"], item["id"]],
                                 "cue_phrase_id": cue["id"] if cue else None,
                                 "preferred_phrase_id": preferred, "review": True})
        previous, cue = item, None

    audio = source["audio"] or {}
    for left, right in pairwise(items):
        start, end = left["end"], right["start"]
        if end - start >= pause_seconds:
            confirmed = any(min(end, silence["end"]) - max(start, silence["start"]) >= pause_seconds
                            for silence in audio.get("silences", []))
            findings.append({"type": "pausa_longa" if confirmed else "lacuna_entre_frases",
                             "start": start, "end": end, "review": True})

    word_index = 0
    for peak in sorted(audio.get("peaks_0_5s", []), key=lambda peak: peak["start"]):
        start = peak["start"]
        end = min(start + .5, audio["duration"])
        while word_index < len(words) and words[word_index]["end"] <= start:
            word_index += 1
        covered = word_index < len(words) and words[word_index]["start"] < end
        level = peak["peak_dbfs"]
        if not covered and end > start and level is not None and level > -35:
            findings.append({"type": "audio_sem_palavras", "start": start, "end": end, "review": True})

    if suggest_opening and items:
        candidate = next((item for item in items[1:] if item["text"].endswith(("?", "!"))
                          and item["suggested_interval"] and not item["low_confidence"]
                          and len(tokens(item["text"])) >= 5), None)
        if candidate:
            findings.append({"type": "avaliar_abertura", "phrase_id": candidate["id"], "review": True})
    return {"source": source["file"], "transcription_status": transcript["status"],
            "phrases": items, "findings": findings}
