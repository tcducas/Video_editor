import math
import re
from fractions import Fraction
from uuid import uuid4

from core.common import ROOT, canonical_digest, digest, read, require

MANUALS = {
    "shortform": "skill_shortform",
    "longform": "skill_longform_doc",
    "color": "skill_color_vfx",
    "audio": "skill_audio_master",
    "motion": "skill_motion_graphics",
}
BRIEF_FIELDS = ("objective", "deliverable", "platform", "audience", "pace", "aspect")


def catalog():
    return read(ROOT / "templates/styles.json")


def load_skill(name):
    require(name in MANUALS.values(), f"Manual desconhecido: {name}.")
    return (ROOT / "agent/skills" / name / "SKILL.md").read_text(encoding="utf-8")


def number(value, lower, upper, label):
    require(type(value) in (int, float) and math.isfinite(value)
            and lower <= value <= upper, f"{label} deve estar entre {lower} e {upper}.")
    return value


def text(value, label):
    require(isinstance(value, str) and value.strip(), f"Informe {label}.")
    return value.strip()


def validate_brief(brief):
    require(isinstance(brief, dict), "O briefing precisa ser um objeto JSON.")
    for field in BRIEF_FIELDS:
        text(brief.get(field), field)
    require(brief["aspect"] in {"9:16", "16:9", "1:1", "4:5", "custom"}, "Proporção inválida.")
    if brief.get("max_seconds") is not None:
        number(brief["max_seconds"], 0.1, 86400, "Duração máxima")
    return brief


def interval(item, duration, fps):
    start = number(item.get("start"), 0, duration, "Início")
    end = number(item.get("end"), 0, duration, "Fim")
    frames = [round(start * fps), round(end * fps)]
    require(frames[0] < frames[1], "O trecho precisa ocupar pelo menos um frame.")
    return frames


def protect_words(source, start, end, fps):
    for word in source["transcription"]["words"]:
        left, right = word["start"], word["end"]
        if 0 < start and left - .08 < start < right + .12:
            require(False, f"O corte em {start:.3f}s de {source['file']} invade a margem de «{word['text']}».")
        if end < source["audio"]["duration"] - .5 / float(fps) and left - .08 < end < right + .12:
            require(False, f"O corte em {end:.3f}s de {source['file']} invade a margem de «{word['text']}».")


def check_fields(obj, allowed, label):
    require(isinstance(obj, dict), f"{label} precisa ser um objeto JSON.")
    unknown = set(obj).difference(allowed.split())
    require(not unknown, f"Campos sem implementação em {label}: {', '.join(sorted(unknown))}.")


def identify_clips(draft, legacy_plan_id=None):
    clips = draft.get("clips")
    require(isinstance(clips, list) and clips, "Informe os trechos na ordem da timeline.")
    occurrences = {}
    ids = set()
    for clip in clips:
        require(isinstance(clip, dict), "Cada trecho precisa ser um objeto JSON.")
        if "clip_id" not in clip:
            if legacy_plan_id:
                signature = canonical_digest(clip)
                occurrence = occurrences.get(signature, 0)
                occurrences[signature] = occurrence + 1
                clip["clip_id"] = canonical_digest([legacy_plan_id, signature, occurrence])[:32]
            else:
                clip["clip_id"] = uuid4().hex
        clip_id = clip["clip_id"]
        require(isinstance(clip_id, str) and re.fullmatch(r"[a-f0-9]{32}", clip_id),
                "Identificador de corte inválido.")
        require(clip_id not in ids, "Identificador de corte duplicado.")
        ids.add(clip_id)
    return draft


def checked_plan(draft, brief, sources):
    check_fields(draft, "style proposal width height fps clips captions caption_color graphics music allow_black voice_processing", "plano")
    style = draft.get("style")
    styles = catalog()
    require(isinstance(style, str) and style in styles, "Escolha um estilo do catálogo.")
    proposal = text(draft.get("proposal"), "um resumo da proposta criativa")
    fps = Fraction(str(draft.get("fps")))
    require(12 <= fps <= 120, "Use uma taxa de saída de 12 a 120 fps.")
    width, height = draft.get("width"), draft.get("height")
    for dimension in (width, height):
        require(type(dimension) is int and 64 <= dimension <= 4096 and dimension % 2 == 0,
                "Use dimensões pares entre 64 e 4096 px.")
    require(brief["aspect"] == "custom" or Fraction(width, height) == Fraction(brief["aspect"].replace(":", "/")),
            "As dimensões divergem da proporção aprovada no briefing.")

    clips = []
    cursor = 0
    require(isinstance(draft.get("clips"), list) and draft["clips"], "Informe os trechos na ordem da timeline.")
    for clip in draft["clips"]:
        check_fields(clip, "clip_id source start end fit zoom anchor color audio audio_start audio_gain", "trecho")
        source = sources.get(text(clip.get("source"), "a fonte visual"))
        require(source and source["video"], "Use um vídeo já analisado no campo source.")
        first, last = interval(clip, source["video"]["duration"], fps)
        clip_frames = last - first
        fit = clip.get("fit", "contain")
        require(fit in ("contain", "cover"), "Escolha contain ou cover.")
        zoom = number(clip.get("zoom", 1), 1, 2, "Zoom")
        anchor = number(clip.get("anchor", .5), 0, 1, "Âncora horizontal")
        color = clip.get("color", {})
        check_fields(color, "brightness contrast saturation gamma", "cor")
        color_values = {"brightness": (0, -.20, .20), "contrast": (1, .5, 1.5),
                        "saturation": (1, 0, 2), "gamma": (1, .5, 2)}
        color = {key: number(color.get(key, default), low, high, key)
                 for key, (default, low, high) in color_values.items()} if color else {}
        audio_name = clip.get("audio", clip["source"] if source["audio"] else None)
        audio_info = sources.get(audio_name) if isinstance(audio_name, str) else None
        require(audio_name is None or (audio_info and audio_info["audio"] and audio_info["role"] == "video"),
                "Para áudio direto, use uma fonte de vídeo com áudio analisado ou null.")
        require(audio_info or not {"audio_start", "audio_gain"}.intersection(clip),
                "audio_start e audio_gain precisam de uma fonte de áudio direto.")
        start_audio = None
        gain = 0
        if audio_info:
            audio_duration = audio_info["audio"]["duration"]
            start_audio = number(clip.get("audio_start", float(first / fps)), 0, audio_duration, "Início do áudio")
            start_audio = round(start_audio * fps)
            end_audio = float((start_audio + clip_frames) / fps)
            require(end_audio <= audio_duration + max(.12, .5 / float(fps)),
                    "O trecho de áudio ultrapassa a fonte. Ajuste audio_start ou o corte.")
            same_continuous_audio = bool(clips and clips[-1]["audio"] == audio_name
                                         and clips[-1]["audio_start_frame"] + clips[-1]["frame_count"] == start_audio)
            clips.append({"source": clip["source"], "src_start_frame": first, "src_end_frame": last,
                          "out_start_frame": cursor, "frame_count": clip_frames, "fit": fit, "zoom": zoom,
                          "anchor": anchor, "color": color, "audio": audio_name,
                          "audio_start_frame": start_audio,
                          "audio_gain": number(clip.get("audio_gain", 0), -30, 18, "Ganho de áudio"),
                          "audio_continuous_in": same_continuous_audio})
        else:
            clips.append({"source": clip["source"], "src_start_frame": first, "src_end_frame": last,
                          "out_start_frame": cursor, "frame_count": clip_frames, "fit": fit, "zoom": zoom,
                          "anchor": anchor, "color": color, "audio": None, "audio_start_frame": start_audio,
                          "audio_gain": gain, "audio_continuous_in": False})
        cursor += clip_frames
        clips[-1]["clip_id"] = clip["clip_id"]

    for i, clip in enumerate(clips):
        clip["audio_continuous_out"] = i + 1 < len(clips) and clips[i + 1]["audio_continuous_in"]
    for clip in clips:
        if clip["audio"]:
            info = sources[clip["audio"]]
            start = 0 if clip["audio_continuous_in"] else float(clip["audio_start_frame"] / fps)
            end = info["audio"]["duration"] if clip["audio_continuous_out"] else float(
                (clip["audio_start_frame"] + clip["frame_count"]) / fps
            )
            protect_words(info, start, end, fps)

    seconds = float(cursor / fps)
    if brief.get("max_seconds") is not None:
        require(cursor <= Fraction(str(brief["max_seconds"])) * fps, "A timeline excede a duração máxima.")
    captions = draft.get("captions", "off")
    require(captions in ("off", "phrases", "dynamic"), "Legendas aceitas: off, phrases ou dynamic.")
    caption_color = draft.get("caption_color")
    if caption_color is not None:
        require(isinstance(caption_color, str) and re.fullmatch(r"#?[0-9A-Fa-f]{6}", caption_color),
                "Use cor de legenda hexadecimal RGB, por exemplo #FFCE69.")
        caption_color = caption_color.lstrip("#").upper()
    voice_processing = draft.get("voice_processing", "off")
    require(voice_processing in ("off", "clean"), "Tratamento da voz aceito: off ou clean.")
    graphics = draft.get("graphics", [])
    require(isinstance(graphics, list), "graphics precisa ser uma lista de elementos.")
    overlays = []
    for item in graphics:
        check_fields(item, "start end text position motion", "elemento gráfico")
        end = item.get("end")
        require(type(end) not in (int, float) or end <= seconds,
                f"O elemento gráfico «{item.get('text')}» ultrapassa a sequência. Ajuste ou remova seu intervalo.")
        first, last = interval(item, seconds, fps)
        position, motion = item.get("position", "top"), item.get("motion", "fade")
        require(position in ("top", "middle", "lower") and motion in ("none", "fade"),
                "Posições: top, middle, lower. Animações: none, fade.")
        label = text(item.get("text"), "o texto do elemento gráfico")
        require(len(label) <= 150, "Divida textos gráficos com mais de 150 caracteres.")
        overlays.append({"start_frame": first, "end_frame": last, "text": label,
                         "position": position, "motion": motion})

    music = draft.get("music")
    if music is not None:
        check_fields(music, "source gain_db rights", "trilha")
        name = text(music.get("source"), "a fonte musical")
        require(name in sources and sources[name]["role"] == "music", "Analise a trilha como ativo musical.")
        music = {"source": name, "gain_db": number(music.get("gain_db", -27), -45, -12, "Ganho da trilha"),
                 "rights": text(music.get("rights"), "a autorização/licença para a trilha")}

    skill_keys = [styles[style]["skill"], "audio"]
    if any(clip["color"] for clip in clips):
        skill_keys.append("color")
    if overlays or captions == "dynamic":
        skill_keys.append("motion")
    manuals = {}
    for key in dict.fromkeys(skill_keys):
        name = MANUALS[key]
        load_skill(name)
        manuals[name] = digest(ROOT / "agent/skills" / name / "SKILL.md")

    allow_black = draft.get("allow_black", False)
    require(type(allow_black) is bool, "allow_black precisa ser booleano.")
    used = {clip[key] for clip in clips for key in ("source", "audio") if clip[key]}
    if music:
        used.add(music["source"])
    return {
        "schema": 3, "brief": brief, "style_id": style, "style": styles[style],
        "proposal": proposal, "fps": str(fps), "width": width, "height": height,
        "duration": seconds, "total_frames": cursor, "clips": clips, "captions": captions,
        "caption_color": caption_color, "voice_processing": voice_processing,
        "graphics": overlays, "music": music, "allow_black": allow_black, "manuals": manuals,
        "sources": {name: {**sources[name], "evidence_sha256": canonical_digest(sources[name])}
                    for name in sorted(used)},
    }


def graphic_coverage(plan, graphic):
    fps = Fraction(plan["fps"])
    coverage = []
    for clip in plan["clips"]:
        offset = clip["out_start_frame"]
        first = max(offset, graphic["start_frame"])
        last = min(offset + clip["frame_count"], graphic["end_frame"])
        if first < last:
            source = clip["src_start_frame"] - offset
            coverage.append((clip["clip_id"], clip["source"], (source + first) / fps, (source + last) / fps))
    return coverage


def flag_graphics(plan, draft, previous, previous_draft):
    old_graphics = {}
    for item, graphic in zip(previous_draft.get("graphics", []), previous["graphics"]):
        key = (item["start"], item["end"])
        old_graphics.setdefault(key, []).append(graphic)
    for item, graphic in zip(draft.get("graphics", []), plan["graphics"]):
        matches = old_graphics.get((item["start"], item["end"]), [])
        coverage = graphic_coverage(plan, graphic)
        if any(old.get("needs_review") or graphic_coverage(previous, old) != coverage for old in matches):
            graphic["needs_review"] = True


def patch_draft(draft, operations, *, versioned=False, captions=None, edited_timings=None):
    require(isinstance(operations, list) and operations, "Informe uma lista de alterações.")
    for operation in operations:
        check_fields(operation, "op path value before_clip_id", "alteração")
        op = operation.get("op")
        require(op in ("add", "replace", "remove", "move"), "Operação de revisão inválida.")
        path = text(operation.get("path"), "o caminho JSON Pointer")
        require(path.startswith("/"), "O caminho precisa começar com /.")
        parts = [part.replace("~1", "/").replace("~0", "~") for part in path.split("/")[1:]]
        if parts[0] == "caption_events":
            require(versioned, "Revisões de legendas exigem versão-base e caption_id.")
            require(op in ("add", "replace") and len(parts) == 3 and parts[1] in captions,
                    "Indique uma legenda existente e o campo a revisar.")
            event = captions[parts[1]]
            field = parts[2]
            value = operation.get("value")
            if field == "text":
                value = text(value, "o texto da legenda")
                require(not any(char in value for char in "\r\n\x00"), "Use texto em uma linha.")
            elif field == "suppressed":
                require(type(value) is bool, "suppressed precisa ser booleano.")
            else:
                require(field in ("start_offset", "end_offset"), "Campo de legenda não editável.")
                value = number(value, -86400, 86400, "Deslocamento da legenda em segundos")
                edited_timings.add(parts[1])
            event[field] = value
            continue
        if parts[0] == "clips":
            require(versioned, "Revisões de cortes exigem versão-base e identificação por clip_id.")
            require(len(parts) >= 2, "Identifique o corte pelo clip_id.")
            clips = draft["clips"]
            if parts == ["clips", "-"] and op == "add":
                value = operation.get("value")
                require(isinstance(value, dict) and "clip_id" not in value,
                        "Adicione o trecho sem clip_id; o executor gera o identificador.")
                clips.append({"clip_id": uuid4().hex, **value})
                continue
            indices = {clip["clip_id"]: index for index, clip in enumerate(clips)}
            require(parts[1] in indices, f"Corte desconhecido: {parts[1]}.")
            index = indices[parts[1]]
            if op == "move":
                require(len(parts) == 2 and "before_clip_id" in operation,
                        "Informe o corte e before_clip_id (null para mover ao fim).")
                before = operation["before_clip_id"]
                require(before is None or (isinstance(before, str) and before in indices),
                        "Corte de destino desconhecido.")
                if before != parts[1]:
                    destination = len(clips) if before is None else indices[before]
                    clips.insert(destination - (destination > index), clips.pop(index))
                continue
            require(len(parts) > 2 or op == "remove",
                    "Para modificar um corte, indique o campo a alterar.")
            require(len(parts) < 3 or parts[2] != "clip_id", "O clip_id é imutável.")
            parts[1] = str(index)
        require(op != "move", "A operação move é exclusiva para cortes.")
        node = draft
        for part in parts[:-1]:
            node = node[int(part)] if isinstance(node, list) else node[part]
        key = parts[-1]
        if isinstance(node, list):
            key = len(node) if key == "-" and op == "add" else int(key)
            require(0 <= key <= len(node) if op == "add" else 0 <= key < len(node), "Índice inválido.")
            if op == "add":
                node.insert(key, operation["value"])
                continue
        elif op != "add":
            require(key in node, f"Campo não encontrado: {path}.")
        if op == "remove":
            del node[key]
        else:
            node[key] = operation["value"]
    return draft
