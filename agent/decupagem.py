"""Evidências consultivas de decupagem, em tempos da fonte."""

import math
import re
import unicodedata
from bisect import bisect_left, bisect_right
from fractions import Fraction
from itertools import pairwise

from agent.planning import protect_words
from core.common import EditError


RETAKE_CUES = {"pera", "de novo", "vou repetir", "vou falar de novo", "quer dizer"}
NOTE_START = {"nota de edicao", "nota edicao"}
NOTE_END = {"fim da nota", "fim de nota", "fim nota"}
REVIEW_MARGIN = .5
EDITORIAL_REASONS = {
    "trecho_de_fala": "Avaliar a frase como unidade de montagem.",
    "possivel_repeticao": "Comparar as tomadas e preservar repetições expressivas.",
    "possivel_tomada_incompleta": "Comparar a completude das tomadas antes de escolher.",
    "possivel_correcao": "Conferir qual versão preserva o sentido em contexto.",
    "nota_de_edicao": "Conferir se a fala é uma instrução de montagem e onde termina.",
    "pausa_longa": "Avaliar se a duração da pausa cumpre uma função na cena.",
    "lacuna_entre_frases": "Escutar a lacuna entre as falas antes de considerar uma redução.",
    "audio_sem_palavras": "Identificar o som e sua função na passagem.",
    "avaliar_abertura": "Avaliar se a frase funciona como abertura com contexto suficiente.",
    "mudanca_de_cena": "Inspecionar a passagem como possível borda de montagem.",
    "silencio": "Conferir se a espera, ação ou reação durante o silêncio deve ser preservada.",
}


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
    audio = source.get("audio") or {}
    if audio.get("duration") is None:
        return None
    duration = Fraction(str(min(source["video"]["duration"], audio["duration"])))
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


def evidence_index(entries):
    """Index source intervals while retaining their original references."""
    entries.sort(key=lambda entry: entry[0])
    starts = []
    ends = []
    furthest = -math.inf
    for start, end, _ in entries:
        starts.append(start)
        furthest = max(furthest, end)
        ends.append(furthest)
    return entries, starts, ends


def nearby_evidence(index, start, end):
    entries, starts, ends = index
    first = bisect_left(ends, start - REVIEW_MARGIN)
    last = bisect_right(starts, end + REVIEW_MARGIN)
    matches = (entry for entry in entries[first:last] if entry[1] >= start - REVIEW_MARGIN)
    nearest = sorted(matches, key=lambda entry: min(
        max(entry[0] - boundary, boundary - entry[1], 0) for boundary in (start, end)
    ))[:2]
    return [observation for _, _, observation in nearest]


def finite_number(value):
    return type(value) in (int, float) and math.isfinite(value)


def observed_signals(source, findings, silences, peaks):
    visual = source.get("visual") or {}
    activity_windows = {item["start"]: item["end"] for item in findings
                        if item["type"] == "audio_sem_palavras"}
    groups = {kind: [] for kind in ("scene_change_candidate", "frame_sample", "motion_sample",
                                    "silence", "audio_without_words")}
    for index, time in enumerate(visual.get("scene_candidates") or []):
        if not finite_number(time) or not 0 <= time < source["video"]["duration"]:
            continue
        groups["scene_change_candidate"].append((time, time, {
            "type": "scene_change_candidate", "observed": {"time": time},
            "ref": f"visual.scene_candidates[{index}]",
        }))
    for field, kind in (("frames", "frame_sample"), ("motion_samples", "motion_sample")):
        for index, sample in enumerate(visual.get(field) or []):
            if not isinstance(sample, dict):
                continue
            time = sample.get("time")
            if not finite_number(time) or not 0 <= time < source["video"]["duration"]:
                continue
            if field == "frames" and not (isinstance(sample.get("file"), str) and sample["file"].strip()):
                continue
            if field == "motion_samples" and not finite_number(sample.get("interframe_change")):
                continue
            groups[kind].append((time, time, {
                "type": kind, "observed": sample, "ref": f"visual.{field}[{index}]",
            }))
    for index, silence in silences:
        groups["silence"].append((silence["start"], silence["end"], {
            "type": "silence", "observed": silence, "ref": f"audio.silences[{index}]",
        }))
    for index, peak in peaks:
        start = peak["start"]
        if start in activity_windows and peak.get("peak_dbfs") is not None and peak["peak_dbfs"] > -35:
            end = activity_windows[start]
            groups["audio_without_words"].append((start, end, {
                "type": "audio_without_words", "observed": {**peak, "end": end},
                "ref": f"audio.peaks_0_5s[{index}]",
            }))
    return {kind: evidence_index(entries) for kind, entries in groups.items()}


def corroborates_scene(evidence, anchor):
    scene_times = [item["observed"]["time"] for item in evidence
                   if item["type"] == "scene_change_candidate"]
    if anchor is not None:
        scene_times = [anchor]
    audio_spans = [item["observed"] for item in evidence
                   if item["type"] in ("silence", "audio_without_words")]
    return any(span["start"] - REVIEW_MARGIN <= time <= span["end"] + REVIEW_MARGIN
               for time in scene_times for span in audio_spans)


def cut_candidates(source, items, findings, pause_seconds, silences, peaks):
    duration = source["video"]["duration"]
    signals = observed_signals(source, findings, silences, peaks)
    phrases_by_id = {item["id"]: item for item in items}
    phrase_gaps = {(left["end"], right["start"]): [left, right] for left, right in pairwise(items)}
    phrase_observations = {
        item["id"]: {"type": "transcript_phrase", "observed": {
            field: item[field] for field in ("start", "end", "text", "low_confidence")
        }, "ref": f"phrases[{item['id'] - 1}]"} for item in items
    }
    phrase_index = evidence_index([(item["start"], item["end"], phrase_observations[item["id"]])
                                   for item in items])
    seeds = [{"type": "trecho_de_fala", "phrase_id": item["id"]} for item in items]
    seeds.extend(item for item in findings if item["type"] != "conferir_frase")
    seeds.extend({"type": "mudanca_de_cena", "start": time - REVIEW_MARGIN,
                  "end": time + REVIEW_MARGIN, "anchor_time": time}
                 for time, _, _ in signals["scene_change_candidate"][0])
    if not items:
        seeds.extend({"type": "silencio", "start": start, "end": end}
                     for start, end, _ in signals["silence"][0] if end - start >= pause_seconds)

    for seed in seeds:
        kind = seed["type"]
        ids = seed.get("phrase_ids", [])
        if "phrase_id" in seed:
            ids = [seed["phrase_id"]]
        related = [phrases_by_id[identifier] for identifier in ids]
        if kind in ("pausa_longa", "lacuna_entre_frases"):
            related = phrase_gaps[(seed["start"], seed["end"])].copy()
        if seed.get("cue_phrase_id") is not None:
            related.append(phrases_by_id[seed["cue_phrase_id"]])
        start = seed["start"] if "start" in seed else min(item["start"] for item in related)
        end = seed.get("end") if "start" in seed else max(item["end"] for item in related)
        start = max(0, start)
        end = min(duration, end) if end is not None else None
        if start >= duration or (end is not None and end <= start):
            continue

        evidence = [phrase_observations[item["id"]] for item in related]
        anchor = seed.get("anchor_time")
        if anchor is not None:
            evidence.extend(nearby_evidence(phrase_index, anchor, anchor))
        window = (anchor, anchor) if anchor is not None else (start, end if end is not None else start)
        for index in signals.values():
            evidence.extend(nearby_evidence(index, *window))

        bounds = related[0]["suggested_interval"] if kind in ("trecho_de_fala", "avaliar_abertura") else None
        review = ["Inspecionar a imagem e, quando houver áudio, escutar antes e depois da emenda.",
                  "Preservar gesto, ação, reação e contexto necessários à passagem."]
        if not bounds:
            review.append("Confirmar as bordas na grade de saída antes de aplicar o trecho.")
        if anchor is not None and any(
            item["observed"]["start"] <= anchor < item["observed"]["end"]
            for item in evidence if item["type"] == "transcript_phrase"
        ):
            review.append("A âncora visual coincide com uma frase. Conferir as palavras e a continuidade do áudio.")
        if any(item["observed"].get("low_confidence") for item in evidence
               if item["type"] == "transcript_phrase"):
            confidence = {"level": "low", "reason": "A transcrição inclui palavras de baixa confiança."}
            review.append("Conferir no original as palavras e o sentido da fala.")
        elif kind == "trecho_de_fala" and bounds is None:
            confidence = {"level": "low", "reason": "O trecho de fala não tem bordas seguras calculadas."}
        elif end is None:
            confidence = {"level": "low", "reason": "O fim da possível nota de edição não foi localizado."}
        elif corroborates_scene(evidence, anchor):
            confidence = {"level": "medium",
                          "reason": "Há indícios sonoros próximos à mudança visual. A passagem requer revisão."}
        else:
            confidence = {"level": "low",
                          "reason": "As observações localizam o trecho para revisão editorial."}
        candidate = {"type": kind, "source": source["file"], "source_sha256": source.get("sha256"),
                     "source_interval": {"start": start, "end": end}, "evidence": evidence,
                     "editorial_reason": EDITORIAL_REASONS[kind], "confidence": confidence,
                     "human_review": review, "suggested_interval": bounds}
        if anchor is not None:
            candidate["anchor_time"] = anchor
        yield candidate


def analyze(source, fps, pause_seconds, suggest_opening=False):
    transcript = source.get("transcription") or {}
    words = sorted(transcript.get("words") or [], key=lambda word: (word["start"], word["end"]))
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

    audio = source.get("audio") or {}
    silences = [(index, item) for index, item in enumerate(audio.get("silences") or [])
                if isinstance(item, dict) and finite_number(item.get("start"))
                and finite_number(item.get("end")) and 0 <= item["start"] < item["end"]]
    peaks = [(index, item) for index, item in enumerate(audio.get("peaks_0_5s") or [])
             if isinstance(item, dict) and finite_number(item.get("start")) and item["start"] >= 0
             and "peak_dbfs" in item and (item["peak_dbfs"] is None or finite_number(item["peak_dbfs"]))]
    for left, right in pairwise(items):
        start, end = left["end"], right["start"]
        if end - start >= pause_seconds:
            confirmed = any(min(end, silence["end"]) - max(start, silence["start"]) >= pause_seconds
                            for _, silence in silences)
            findings.append({"type": "pausa_longa" if confirmed else "lacuna_entre_frases",
                             "start": start, "end": end, "review": True})

    word_index = 0
    for _, peak in sorted(peaks, key=lambda entry: entry[1]["start"]):
        start = peak["start"]
        end = min(start + .5, audio.get("duration") or source["video"]["duration"])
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
    return {"source": source["file"], "transcription_status": transcript.get("status", "unavailable"),
            "phrases": items, "findings": findings,
            "candidates": list(cut_candidates(source, items, findings, pause_seconds, silences, peaks))}
