import json
import math
import re
from fractions import Fraction

from core.common import ROOT, EditError, ff, require
from editor.titles import write_ass


def video_chain(clip, fps, width, height):
    scale = "decrease" if clip["fit"] == "contain" else "increase"
    filters = [
        "scale=w='if(gt(sar,0),max(2,round(iw*sar/2)*2),iw)':h=ih",
        "setsar=1",
        f"fps={fps}:start_time=0",
        "tpad=stop_mode=clone:stop_duration=0.1",
        f"trim=start_frame={clip['src_start_frame']}:end_frame={clip['src_end_frame']}",
        "setpts=PTS-STARTPTS",
        f"scale={width}:{height}:force_original_aspect_ratio={scale}:force_divisible_by=2",
    ]
    if clip["fit"] == "contain":
        filters.append(f"pad={width}:{height}:(ow-iw)/2:(oh-ih)/2")
    else:
        filters.append(f"crop={width}:{height}:(iw-ow)*{clip['anchor']}:(ih-oh)/2")
    if clip["zoom"] != 1:
        zoom_w = round(width * clip["zoom"] / 2) * 2
        zoom_h = round(height * clip["zoom"] / 2) * 2
        filters.extend([f"scale={zoom_w}:{zoom_h}",
                        f"crop={width}:{height}:(iw-ow)*{clip['anchor']}:(ih-oh)/2"])
    if clip["color"]:
        settings = ":".join(f"{key}={value}" for key, value in clip["color"].items())
        filters.append("eq=" + settings)
    return ",".join([*filters, "setsar=1", "format=yuv420p"])


def audio_chain(clip, count, fps, overlap_in, overlap_out):
    if not clip["audio"]:
        return f"anullsrc=r=48000:cl=stereo,atrim=end_sample={count}"
    source_start = round(clip["audio_start_frame"] * 48000 / fps) - overlap_in
    count += overlap_in
    filters = [
        "aresample=48000:async=1:first_pts=0", "aformat=channel_layouts=stereo",
        f"atrim=start_sample={source_start}:end_sample={source_start + count}",
        "asetpts=PTS-STARTPTS", "apad", f"atrim=end_sample={count}",
    ]
    if clip["audio_gain"]:
        filters.append(f"volume={clip['audio_gain']}dB")
    micro = min(round(4 * 48000 / fps), count // 4)
    if micro and not overlap_in and not clip["audio_continuous_in"] and clip["out_start_frame"]:
        filters.append(f"afade=t=in:ss=0:ns={micro}")
    if micro and not overlap_out and not clip["audio_continuous_out"]:
        filters.append(f"afade=t=out:ss={count - micro}:ns={micro}")
    return ",".join(filters)


def audio_overlaps(plan, fps):
    clips = plan["clips"]
    overlaps = [0] * (len(clips) + 1)
    for index, (prior, clip) in enumerate(zip(clips, clips[1:]), start=1):
        if not prior["audio"] or not clip["audio"] or clip["audio_continuous_in"]:
            continue
        frames = min(4, prior["frame_count"] // 4, clip["frame_count"] // 4)
        if frames < 3 or clip["audio_start_frame"] < frames:
            continue
        start = float((clip["audio_start_frame"] - frames) / fps)
        end = float(clip["audio_start_frame"] / fps)
        words = plan["sources"][clip["audio"]]["transcription"]["words"]
        if not any(start < word["end"] and end > word["start"] for word in words):
            overlaps[index] = round(frames * 48000 / fps)
    return overlaps


def join_audio(graph, audios, overlaps, cleanup):
    current = audios[0]
    for index, following in enumerate(audios[1:], start=1):
        destination = f"joined{index}"
        overlap = overlaps[index]
        effect = f"acrossfade=ns={overlap}:c1=tri:c2=tri" if overlap else "concat=n=2:v=0:a=1"
        graph.append(f"[{current}][{following}]{effect}[{destination}]")
        current = destination
    filters = "asetpts=N/SR/TB"
    if cleanup:
        filters += ",highpass=f=75,acompressor=threshold=0.11:ratio=2.5:attack=15:release=120"
    graph.append(f"[{current}]{filters}[audio]")


def assembly(plan, work, preview, attempt):
    fps = Fraction(plan["fps"])
    width, height = plan["width"], plan["height"]
    sources = plan["sources"]
    positions = {name: index for index, name in enumerate(sources)}
    inputs = []
    for name, source in sources.items():
        if plan["music"] and name == plan["music"]["source"]:
            inputs.extend(["-stream_loop", -1])
        inputs.extend(["-i", ROOT / source["file"]])

    graph, videos, audios = [], [], []
    overlaps = audio_overlaps(plan, fps)
    for index, clip in enumerate(plan["clips"]):
        source = sources[clip["source"]]
        video = f"v{index}"
        audio = f"a{index}"
        videos.append(video)
        audios.append(audio)
        graph.append(f"[{positions[clip['source']]}:{source['video']['index']}]"
                     f"{video_chain(clip, fps, width, height)}[{video}]")
        first = round(clip["out_start_frame"] * 48000 / fps)
        last = round((clip["out_start_frame"] + clip["frame_count"]) * 48000 / fps)
        head = ""
        if clip["audio"]:
            head = f"[{positions[clip['audio']]}:{sources[clip['audio']]['audio']['index']}]"
        chain = audio_chain(clip, last - first, fps, overlaps[index], overlaps[index + 1])
        graph.append(f"{head}{chain}[{audio}]")

    joined = "".join(f"[{name}]" for name in videos)
    graph.append(f"{joined}concat=n={len(videos)}:v=1:a=0[video]")
    join_audio(graph, audios, overlaps, plan.get("voice_processing") == "clean")

    ass = work / "captions.ass"
    samples = write_ass(plan, ass)
    out_filters = [f"setpts=N/({fps}*TB)"]
    if samples:
        out_filters.append("subtitles=filename=captions.ass")
    if preview:
        scale = min(1, 960 / max(width, height))
        out_filters.append(f"scale={round(width * scale / 2) * 2}:{round(height * scale / 2) * 2}")
    graph.append("[video]" + ",".join(out_filters) + "[vout]")

    music = plan["music"]
    if music:
        stream = f"[{positions[music['source']]}:{sources[music['source']]['audio']['index']}]"
        count = round(plan["total_frames"] * 48000 / fps)
        end = max(0, count - 24000)
        fade = count - end
        graph.append(f"{stream}aresample=48000,aformat=channel_layouts=stereo,asetpts=PTS-STARTPTS,"
                     f"atrim=end_sample={count},afade=t=out:ss={end}:ns={fade},volume={music['gain_db']}dB[bed]")
        graph.extend([
            "[audio]asplit=2[voice][side]",
            "[bed][side]sidechaincompress=threshold=0.025:ratio=5:attack=15:release=250[ducked]",
            "[voice][ducked]amix=inputs=2:duration=first:normalize=0[aout]",
        ])
    else:
        graph.append("[audio]anull[aout]")

    # Mux the encoded video only once. Preserve a float PCM mix for loudness measurement.
    script = work / "assembly.ffgraph"
    script.write_text(";\n".join(graph), encoding="utf-8")
    video = work / "encoded.mp4"
    audio = work / "mix.wav"
    arguments = ("-v", "error", "-filter_complex_threads", 1 if attempt else 2, *inputs)
    outputs = ("-map", "[vout]", "-fps_mode", "passthrough", "-c:v", "libx264", "-profile:v", "high",
               "-crf", 23 if preview else 18, "-preset", "veryfast" if preview else "slow",
               "-pix_fmt", "yuv420p", "-threads", 2,
               video.name, "-map", "[aout]", "-c:a", "pcm_f32le", audio.name)
    try:
        ff(*arguments, "-/filter_complex", script.name, *outputs, cwd=work)
    except EditError as exc:
        if "Unrecognized option '/filter_complex'" not in str(exc):
            raise
        ff(*arguments, "-filter_complex_script", script.name, *outputs, cwd=work)
    return video, audio, samples


def measure(path, target_peak=-1.3):
    log = ff("-loglevel", "info", "-i", path, "-vn", "-af",
             f"loudnorm=I=-14:TP={target_peak}:LRA=11:print_format=json", "-f", "null", "-").stderr
    chunks = re.findall(r'\{\s*"input_i".*?\}', log, re.S)
    require(chunks, "Não foi possível medir loudness.")
    return json.loads(chunks[-1])


def loudness_filter(probe, target_peak, adjustment):
    if not math.isfinite(float(probe["input_i"])):
        # Loudness gating cannot measure silence. Very short signals may still have a peak.
        peak = float(probe["input_tp"])
        gain = min(0, target_peak - peak) if math.isfinite(peak) else 0
        return f"volume={gain}dB,aresample=48000"
    keys = {"I": "input_i", "TP": "input_tp", "LRA": "input_lra", "thresh": "input_thresh"}
    measurements = ":".join(f"measured_{key}={probe[value]}" for key, value in keys.items())
    offset = float(probe["target_offset"])
    return (f"loudnorm=I={-14 + adjustment}:TP={target_peak}:LRA=11:"
            f"{measurements}:offset={offset}:linear=true,aresample=48000")


def run_ffmpeg_pipeline(plan, work, destination, preview, attempt, target_peak, adjustment):
    video, audio, samples = assembly(plan, work, preview, attempt)
    loudness = measure(audio, target_peak)
    filters = loudness_filter(loudness, target_peak, adjustment)
    ff("-v", "error", "-i", video, "-i", audio, "-map", "0:v:0", "-map", "1:a:0",
       "-c:v", "copy", "-af", filters, "-c:a", "aac", "-b:a", 160000 if preview else 320000,
       "-ar", 48000, "-movflags", "+faststart", destination)
    return samples
