import json
import math
import re
from fractions import Fraction

from core.common import ROOT, digest, ff, require, run
from transcription.whisper import transcribe


def probe(path):
    return json.loads(run(
        "ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", path,
    ).stdout)


def duration_of(stream, container):
    for value in (stream.get("duration"), container.get("duration")):
        if value and value != "N/A":
            duration = float(value)
            if math.isfinite(duration) and duration > 0:
                return duration
    raise ValueError("A duração não está disponível no FFprobe.")


def pick_stream(data, kind):
    candidates = [
        stream for stream in data["streams"] if stream["codec_type"] == kind
        and not stream.get("disposition", {}).get("attached_pic")
    ]
    return max(candidates, key=lambda s: s.get("disposition", {}).get("default", 0), default=None)


def extract_keyframes(path, stream, duration, directory, anchors=None):
    directory.mkdir(exist_ok=True, parents=True)
    offsets = [0, duration * .2, duration * .4, duration * .6, duration * .8]
    offsets += list(anchors or [])
    frames = []
    for index, offset in enumerate(sorted(set(round(t, 3) for t in offsets if 0 <= t < duration))):
        target = directory / f"frame_{index:03}.jpg"
        target.unlink(missing_ok=True)
        ff("-v", "error", "-ss", offset, "-i", path, "-map", f"0:{stream}",
           "-frames:v", 1, "-vf", "scale=480:480:force_original_aspect_ratio=decrease",
           "-q:v", 3, "-threads", 1, target)
        if target.is_file():
            frames.append({"time": offset, "file": str(target.relative_to(ROOT))})
    return frames


def visual_analysis(path, stream, duration, directory):
    result = ff("-loglevel", "info", "-i", path, "-map", f"0:{stream}", "-an", "-vf",
                "scale=320:-2,select='gt(scene,0.32)',showinfo", "-f", "null", "-")
    scenes = [float(x) for x in re.findall(r"\bpts_time:([\d.]+)", result.stderr)]
    sample = scenes if len(scenes) <= 12 else [scenes[round(i * (len(scenes) - 1) / 11)] for i in range(12)]
    frames = extract_keyframes(path, stream, duration, directory, sample)
    motion = []
    try:
        import cv2
    except ImportError:
        return {"scene_candidates": scenes, "frames": frames, "motion_samples": None}
    capture = cv2.VideoCapture(str(path))
    try:
        for entry in frames:
            capture.set(cv2.CAP_PROP_POS_MSEC, entry["time"] * 1000)
            ok_a, first = capture.read()
            ok_b, second = capture.read()
            if ok_a and ok_b:
                gray_a = cv2.cvtColor(cv2.resize(first, (160, 90)), cv2.COLOR_BGR2GRAY)
                gray_b = cv2.cvtColor(cv2.resize(second, (160, 90)), cv2.COLOR_BGR2GRAY)
                score = float(cv2.mean(cv2.absdiff(gray_a, gray_b))[0]) / 255
                motion.append({"time": entry["time"], "interframe_change": round(score, 4)})
    finally:
        capture.release()
    return {"scene_candidates": scenes, "frames": frames, "motion_samples": motion}


def analyze_audio(path, stream):
    result = ff("-loglevel", "info", "-i", path, "-map", f"0:{stream}", "-vn", "-af",
                "aresample=48000:async=1:first_pts=0,silencedetect=n=-42dB:d=0.25,"
                "asetnsamples=n=24000:p=0,astats=metadata=1:reset=1,"
                "ametadata=print:key=lavfi.astats.Overall.Peak_level",
                "-f", "null", "-").stderr
    silences = []
    start = None
    for event, time in re.findall(r"silence_(start|end):\s*(-?[\d.]+)", result):
        if event == "start":
            start = max(float(time), 0)
        elif start is not None:
            silences.append({"start": start, "end": float(time)})
            start = None
    peaks = [
        {"start": float(time), "peak_dbfs": None if level == "-inf" else float(level)}
        for time, level in re.findall(
            r"pts_time:\s*([\d.]+)[^\n]*\n[^\n]*Overall.Peak_level=(-inf|-?[\d.]+)", result,
        )
    ]
    return {"silences": silences, "peaks_0_5s": peaks}


def analyze_media(path, role, directory, model, language):
    signature = digest(path)
    data = probe(path)
    video = pick_stream(data, "video")
    audio = pick_stream(data, "audio")
    require(video if role == "video" else audio, f"{path.name} não tem o stream necessário.")
    container = data["format"]
    result = {
        "file": path.relative_to(ROOT).as_posix(), "sha256": signature, "role": role,
        "container": container, "streams": data["streams"], "video": None, "audio": None,
        "transcription": {"status": "no_audio", "words": []},
    }
    if video and role == "video":
        fps = Fraction(video["avg_frame_rate"])
        require(fps > 0, f"FPS médio indisponível em {path.name}.")
        duration = duration_of(video, container)
        result["video"] = {"index": video["index"], "fps_avg": str(fps),
                           "fps_nominal": video["r_frame_rate"], "duration": duration,
                           "width": video["width"], "height": video["height"],
                           "codec": video["codec_name"]}
        result["visual"] = visual_analysis(path, video["index"], duration, directory / "source_frames")
    if audio:
        result["audio"] = {"index": audio["index"], "duration": duration_of(audio, container),
                           "codec": audio["codec_name"], **analyze_audio(path, audio["index"])}
        if role == "video":
            result["transcription"] = transcribe(path, audio["index"], directory, model, language)
        else:
            result["transcription"] = {"status": "music_asset", "words": []}
    require(signature == digest(path), f"O original mudou durante a ingestão: {path.name}.")
    return result
