import json
from copy import deepcopy
from fractions import Fraction
from pathlib import Path
from urllib.parse import quote
from xml.etree import ElementTree as ET

from core.common import ROOT, EditError, require


XML_VARIANT = "Final Cut Pro XML (FCP XML 1.10 / xmeml version 5)"


def _fraction(value):
    return Fraction(str(value))


def _rate(value):
    fps = _fraction(value)
    integer = fps.denominator == 1
    return fps, (fps.numerator // fps.denominator if integer else round(float(fps))), not integer


def _seconds_to_ms(value):
    ms = round(float(value) * 1000)
    require(0 <= ms, "O tempo da legenda não pode ser negativo.")
    return ms


def _srt_time(ms):
    ms = int(ms)
    hours, ms = divmod(ms, 3600000)
    minutes, ms = divmod(ms, 60000)
    seconds, milliseconds = divmod(ms, 1000)
    return f"{hours:02}:{minutes:02}:{seconds:02},{milliseconds:03}"


def _file_url(path):
    absolute = path.resolve().as_posix()
    if absolute.startswith("/"):
        return "file://" + quote(absolute)
    return "file:///" + quote(absolute, safe="/:")


def _rate_element(parent, fps, ntsc, tag="rate"):
    rate = ET.SubElement(parent, tag)
    ET.SubElement(rate, "timebase").text = str(fps)
    ET.SubElement(rate, "ntsc").text = "TRUE" if ntsc else "FALSE"
    return rate


def _source_start(source, clip, output_fps):
    seconds = Fraction(clip["src_start_frame"], 1) / output_fps
    source_fps = _fraction(source["video"]["fps_avg"])
    return round(float(seconds * source_fps)), source_fps


def export_premiere_xml(project, plan_id=None, destination=None):
    """Export the currently approved schema-3 plan as Premiere-compatible FCP XML."""
    require("plan" in project.state, "Crie e aprove um plano antes da exportação.")
    require(project.state["stage"] not in ("aguarda_aprovacao_plano",), "A exportação exige o plano aprovado.")
    gate = project.state.get("gate1")
    require(gate and gate["id"] == project.state["plan_id"], "A exportação exige aprovação do plano vigente.")
    if plan_id is not None:
        require(plan_id == project.state["plan_id"], "A exportação foi rejeitada: o plano solicitado está desatualizado.")

    plan = project.state["plan"]
    require(plan.get("schema") == 3, "A exportação XML exige o schema 3 vigente.")
    project.verify_sources(plan)

    version = project.state["version"]
    version_plan_id = project.state["plan_id"]
    if destination is None:
        destination = project.output / f"premiere_v{version}.xml"
    destination = Path(destination)
    if not destination.is_absolute():
        destination = ROOT / destination
    destination.parent.mkdir(parents=True, exist_ok=True)

    output_fps = _fraction(plan["fps"])
    sequence_fps, sequence_timebase, sequence_ntsc = _rate(plan["fps"])
    duration = int(plan["total_frames"])

    root = ET.Element("xmeml", {"version": "5"})
    sequence = ET.SubElement(root, "sequence", {"id": f"sequence-{version_plan_id[:12]}"})
    ET.SubElement(sequence, "uuid").text = version_plan_id
    ET.SubElement(sequence, "name").text = f"{project.output.name}-v{version}"
    ET.SubElement(sequence, "duration").text = str(duration)
    _rate_element(sequence, sequence_timebase, sequence_ntsc)
    timecode = ET.SubElement(sequence, "timecode")
    _rate_element(timecode, sequence_timebase, sequence_ntsc)
    ET.SubElement(timecode, "string").text = "00:00:00:00"
    ET.SubElement(timecode, "frame").text = "0"
    ET.SubElement(timecode, "displayformat").text = "NDF"

    media = ET.SubElement(sequence, "media")
    video = ET.SubElement(media, "video")
    video_format = ET.SubElement(video, "format")
    video_char = ET.SubElement(video_format, "samplecharacteristics")
    _rate_element(video_char, sequence_timebase, sequence_ntsc)
    ET.SubElement(video_char, "width").text = str(plan["width"])
    ET.SubElement(video_char, "height").text = str(plan["height"])
    ET.SubElement(video_char, "pixelaspectratio").text = "square"
    ET.SubElement(video_char, "fielddominance").text = "none"
    video_track = ET.SubElement(video, "track")

    audio = ET.SubElement(media, "audio")
    audio_format = ET.SubElement(audio, "format")
    audio_char = ET.SubElement(audio_format, "samplecharacteristics")
    ET.SubElement(audio_char, "depth").text = "16"
    ET.SubElement(audio_char, "samplerate").text = "48000"
    audio_track = ET.SubElement(audio, "track")

    file_nodes = {}
    source_names = {}

    def file_node(source_name):
        if source_name in file_nodes:
            return file_nodes[source_name]
        evidence = plan["sources"][source_name]
        path = project.source(evidence)
        file_id = "file-" + str(len(file_nodes) + 1)
        file_node_element = ET.Element("file", {"id": file_id})
        ET.SubElement(file_node_element, "name").text = path.name
        ET.SubElement(file_node_element, "pathurl").text = _file_url(path)
        media_section = ET.SubElement(file_node_element, "media")
        if evidence.get("video"):
            video_media = ET.SubElement(media_section, "video")
            duration_node = ET.SubElement(video_media, "duration")
            source_fps = _fraction(evidence["video"]["fps_avg"])
            duration_node.text = str(round(float(evidence["video"]["duration"]) * source_fps))
            source_characteristics = ET.SubElement(video_media, "samplecharacteristics")
            source_timebase = round(float(source_fps))
            _rate_element(source_characteristics, source_timebase,
                          source_fps.denominator != 1)
            ET.SubElement(source_characteristics, "width").text = str(evidence["video"]["width"])
            ET.SubElement(source_characteristics, "height").text = str(evidence["video"]["height"])
        if evidence.get("audio"):
            audio_media = ET.SubElement(media_section, "audio")
            ET.SubElement(audio_media, "channelcount").text = "2"
        file_nodes[source_name] = file_node_element
        source_names[file_id] = source_name
        return file_node_element

    for clip in plan["clips"]:
        visual = file_node(clip["source"])
        item = ET.SubElement(video_track, "clipitem", {"id": "clip-" + clip["clip_id"]})
        ET.SubElement(item, "name").text = visual.findtext("name")
        ET.SubElement(item, "enabled").text = "TRUE"
        ET.SubElement(item, "duration").text = str(clip["frame_count"])
        _rate_element(item, sequence_timebase, sequence_ntsc)
        start = clip["out_start_frame"]
        end = start + clip["frame_count"]
        ET.SubElement(item, "start").text = str(start)
        ET.SubElement(item, "end").text = str(end)
        source_visual = plan["sources"][clip["source"]]
        source_start, source_fps = _source_start(source_visual, clip, output_fps)
        source_end = _source_start(source_visual, {
            "src_start_frame": clip["src_end_frame"],
        }, output_fps)[0]
        ET.SubElement(item, "in").text = str(source_start)
        ET.SubElement(item, "out").text = str(source_end)
        ET.SubElement(item, "pproTicksIn").text = str(source_start)
        ET.SubElement(item, "pproTicksOut").text = str(source_end)
        ET.SubElement(item, "file").append(deepcopy(visual))

        if clip["audio"]:
            audio_file = file_node(clip["audio"])
            audio_item = ET.SubElement(audio_track, "clipitem", {"id": "audio-" + clip["clip_id"]})
            ET.SubElement(audio_item, "name").text = audio_file.findtext("name")
            ET.SubElement(audio_item, "enabled").text = "TRUE"
            ET.SubElement(audio_item, "duration").text = str(clip["frame_count"])
            _rate_element(audio_item, sequence_timebase, sequence_ntsc)
            ET.SubElement(audio_item, "start").text = str(start)
            ET.SubElement(audio_item, "end").text = str(end)
            audio_source = plan["sources"][clip["audio"]]
            audio_seconds = Fraction(clip["audio_start_frame"], 1) / output_fps
            audio_fps = _fraction(audio_source["audio"] and audio_source["video"]["fps_avg"])
            audio_in = round(float(audio_seconds * audio_fps))
            audio_out = audio_in + round(float(clip["frame_count"] / output_fps * audio_fps))
            ET.SubElement(audio_item, "in").text = str(audio_in)
            ET.SubElement(audio_item, "out").text = str(audio_out)
            ET.SubElement(audio_item, "pproTicksIn").text = str(audio_in)
            ET.SubElement(audio_item, "pproTicksOut").text = str(audio_out)
            if clip["audio_gain"]:
                filter_node = ET.SubElement(audio_item, "filter")
                effect = ET.SubElement(filter_node, "effect")
                ET.SubElement(effect, "name").text = "Volume"
                param = ET.SubElement(effect, "parameter")
                ET.SubElement(param, "parameterid").text = "level"
                ET.SubElement(param, "value").text = str(clip["audio_gain"])
            ET.SubElement(audio_item, "file").append(deepcopy(audio_file))

    markers = ET.SubElement(sequence, "markers")
    srt_lines = []
    limitations = []
    for event in sorted(plan.get("caption_events", []), key=lambda item: (
        item.get("start") is None, item.get("start", 0),
    )):
        if event.get("suppressed") or event["status"] != "active" or event.get("start") is None:
            continue
        end = event.get("end")
        start_ms = _seconds_to_ms(event["start"])
        end_ms = _seconds_to_ms(end)
        require(start_ms < end_ms, "Tempos SRT inválidos: início deve preceder o fim.")
        marker = ET.SubElement(markers, "marker")
        ET.SubElement(marker, "name").text = event["text"]
        ET.SubElement(marker, "comment").text = "caption"
        marker_frame = round(float(event["start"]) * float(output_fps))
        ET.SubElement(marker, "in").text = str(marker_frame)
        ET.SubElement(marker, "out").text = str(marker_frame)
        srt_lines.append((start_ms, end_ms, event["text"]))

    srt_index = 1
    srt_parts = []
    for start_ms, end_ms, text in srt_lines:
        srt_parts.extend([
            str(srt_index),
            f"{_srt_time(start_ms)} --> {_srt_time(end_ms)}",
            text,
            "",
        ])
        srt_index += 1

    for evidence in plan["sources"].values():
        video = evidence.get("video")
        if video:
            nominal = _fraction(video["fps_nominal"].replace("/", "/"))
            average = _fraction(video["fps_avg"])
            if nominal != average:
                limitations.append(
                    f"VFR ou FPS nominal diferente em {evidence['file']}: "
                    f"{video['fps_nominal']} nominal, {video['fps_avg']} médio; "
                    "o XML usa uma grade CFR explícita e pode divergir em timestamps físicos."
                )
    if plan.get("music"):
        limitations.append("A trilha musical e ducking não são representados como efeitos editáveis no XML.")
    if any(not clip["audio"] or clip["audio_continuous_in"] is False
           for clip in plan["clips"] if clip["audio"] is None):
        limitations.append("Trechos sem áudio são silêncio ou foram omitidos da trilha de áudio do XML.")
    if plan["clips"]:
        limitations.append("Microfades e crossfades de áudio calculados pelo renderer não são garantidos no XML.")

    tree = ET.ElementTree(root)
    ET.indent(tree, space="  ")
    tree.write(destination, encoding="utf-8", xml_declaration=True)

    srt_path = destination.with_suffix(".srt")
    srt_path.write_text("\n".join(srt_parts).rstrip() + ("\n" if srt_parts else ""), encoding="utf-8")

    report = {
        "variant": XML_VARIANT,
        "compatibility": "Estruturalmente válido como FCP XML/xmeml; importação editável no Adobe Premiere não foi validada externamente.",
        "premiere_import_confirmed": False,
        "plan_id": version_plan_id,
        "version": version,
        "plan_sha256": project.state["plan_id"],
        "xml_path": destination.relative_to(ROOT).as_posix(),
        "srt_path": srt_path.relative_to(ROOT).as_posix(),
        "xml_validated": True,
        "srt_events": len(srt_lines),
        "limitations": sorted(set(limitations)),
    }
    report_path = destination.with_suffix(".report.json")
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    return {**report, "report_path": report_path.relative_to(ROOT).as_posix()}
