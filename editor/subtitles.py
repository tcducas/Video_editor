from collections import defaultdict
from fractions import Fraction

from core.common import canonical_digest, require


def audio_segments(plan):
    return [{
        "audio_id": clip["clip_id"], "source": clip["audio"],
        "stream_index": plan["sources"][clip["audio"]]["audio"]["index"],
        "src_start_frame": clip["audio_start_frame"],
        "src_end_frame": clip["audio_start_frame"] + clip["frame_count"],
        "out_start_frame": clip["out_start_frame"],
        "continuous_in": clip["audio_continuous_in"],
    } for clip in plan["clips"] if clip["audio"] is not None]


def audio_runs(segments):
    runs = []
    for segment in segments:
        if not segment["continuous_in"]:
            runs.append([])
        runs[-1].append(segment)
    return {segment["audio_id"]: run for run in runs for segment in run}


def projected_words(plan, segments, *, legacy=False):
    fps = Fraction(plan["fps"])
    events = []
    for segment in segments:
        source = segment["source"]
        start = float(segment["src_start_frame"] / fps)
        end = float(segment["src_end_frame"] / fps)
        offset = float((segment["out_start_frame"] - segment["src_start_frame"]) / fps)
        if legacy:
            end = start + float((segment["src_end_frame"] - segment["src_start_frame"]) / fps)
            offset = float(segment["out_start_frame"] / fps) - start
        for index, word in enumerate(plan["sources"][source]["transcription"]["words"]):
            first, last = max(word["start"], start), min(word["end"], end)
            if last <= first:
                continue
            ref = {"audio_id": segment["audio_id"], "source": source, "word_index": index,
                   "source_start": first, "source_end": last}
            previous = events[-1]["references"][-1] if events else None
            same_word = (previous and segment["continuous_in"]
                         and (previous["source"], previous["word_index"]) == (source, index))
            if (events and (legacy or same_word) and events[-1]["text"] == word["text"]
                    and abs(events[-1]["end"] - (first + offset)) < .003):
                events[-1]["end"] = last + offset
                events[-1]["references"].append(ref)
            else:
                events.append({"start": first + offset, "end": last + offset,
                               "text": word["text"], "references": [ref]})
    return events


def grouped_words(words, limit, *, legacy=False):
    chunk = []
    seen = set()
    for word in words:
        if chunk and (word is None or len(chunk) >= limit or word["start"] - chunk[-1]["end"] > .38
                      or word["end"] - chunk[0]["start"] > 2.8 or chunk[-1]["text"].endswith((".", "?", "!"))
                      or (not legacy and bool(seen & word_keys(word)))):
            yield chunk
            chunk = []
            seen.clear()
        if word is not None:
            chunk.append(word)
            seen.update(word_keys(word))
    if chunk:
        yield chunk


def new_event(words):
    return {
        "caption_id": canonical_digest([word["references"] for word in words])[:32],
        "text": " ".join(word["text"] for word in words),
        "words": words, "start_offset": 0, "end_offset": 0, "suppressed": False,
        "start": words[0]["start"], "end": words[-1]["end"], "status": "active",
    }


def word_keys(word):
    return {(ref["source"], ref["word_index"]) for ref in word["references"]}


def match_word(word, words, candidates, old_runs):
    keys = word_keys(word)
    direct = {ref["audio_id"] for ref in word["references"]}
    context = {segment["audio_id"] for audio_id in direct for segment in old_runs.get(audio_id, [])} | direct
    matches = []
    for index in candidates[next(iter(keys))]:
        candidate = words[index]
        if candidate["text"] != word["text"] or word_keys(candidate) != keys:
            continue
        linked = {ref["audio_id"] for ref in candidate["references"]}
        if linked & context:
            matches.append((not bool(linked & direct), index))
    matches.sort()
    if matches and (len(matches) == 1 or matches[0][0] != matches[1][0]):
        return matches[0][1]
    return None


def source_bounds(word):
    bounds = {}
    for ref in word["references"]:
        key = (ref["source"], ref["word_index"])
        first, last = bounds.get(key, (ref["source_start"], ref["source_end"]))
        bounds[key] = (min(first, ref["source_start"]), max(last, ref["source_end"]))
    return bounds


def same_spoken_words(old, new):
    for before, after in zip(old, new):
        old_bounds = source_bounds(before)
        for key, limits in source_bounds(after).items():
            if any(abs(start - end) > 1e-7 for start, end in zip(old_bounds[key], limits)):
                return False
    return True


def position_event(event, words, runs, fps):
    start = words[0]["start"] + event["start_offset"]
    end = words[-1]["end"] + event["end_offset"]
    first = runs[words[0]["references"][0]["audio_id"]][0]
    last = runs[words[-1]["references"][-1]["audio_id"]][-1]
    lower = float(first["out_start_frame"] / fps)
    upper = float((last["out_start_frame"] + last["src_end_frame"] - last["src_start_frame"]) / fps)
    if (lower - 1e-7 <= start < end <= upper + 1e-7
            and start < words[-1]["end"] and end > words[0]["start"]):
        return {**event, "words": words, "start": max(lower, start), "end": min(upper, end), "status": "active"}
    return None


def is_edited(event):
    return (event["suppressed"] or event["start_offset"] or event["end_offset"]
            or event["text"] != " ".join(word["text"] for word in event["words"]))


def compile_events(plan, previous=None, edited_timings=(), *, legacy=False):
    segments = plan["audio_segments"]
    old_events = previous.get("caption_events", []) if previous else []
    if plan["captions"] == "off" and not old_events:
        return []
    words = projected_words(plan, segments, legacy=legacy)
    runs = audio_runs(segments)
    old_runs = audio_runs(previous.get("audio_segments", [])) if previous else {}
    fps = Fraction(plan["fps"])
    candidates = defaultdict(list)
    for index, word in enumerate(words):
        for key in word_keys(word):
            candidates[key].append(index)

    events, occupied = [], set()
    for event in sorted(old_events, key=lambda item: not is_edited(item)):
        edited = is_edited(event)
        if not edited and previous["captions"] != plan["captions"]:
            continue
        indices = [match_word(word, words, candidates, old_runs) for word in event["words"]]
        present = {index for index in indices if index is not None}
        projected = None
        if len(present) == len(indices) and indices == list(range(indices[0], indices[0] + len(indices))):
            matched = [words[index] for index in indices]
            if not (present & occupied) and same_spoken_words(event["words"], matched):
                projected = position_event(event, matched, runs, fps)
        require(projected is not None or event["caption_id"] not in edited_timings,
                f"Tempos da legenda {event['caption_id']} inválidos para o áudio correspondente.")
        if projected is not None:
            events.append(projected)
            occupied.update(present)
        elif edited:
            anchors = [{"text": word["text"], "references": word["references"]} for word in event["words"]]
            events.append({**event, "words": anchors, "start": None, "end": None,
                           "status": "needs_review" if present else "detached"})
            if event["suppressed"]:
                occupied.update(present)

    limit = 4 if plan["captions"] == "dynamic" else 7
    used_ids = {event["caption_id"] for event in events}
    remaining = (None if index in occupied else word for index, word in enumerate(words))
    for group in grouped_words(remaining, limit, legacy=legacy):
        event = new_event(group)
        while event["caption_id"] in used_ids:
            event["caption_id"] = canonical_digest(event["caption_id"])[:32]
        events.append(event)
        used_ids.add(event["caption_id"])
    return sorted(events, key=lambda event: (event["start"] is None, event["start"] or 0))
