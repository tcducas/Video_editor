import math
import re
from fractions import Fraction

from core.common import ff
from core.media import duration_of, extract_keyframes, pick_stream, probe
from editor.render import measure


def finite(value):
    value = float(value)
    return value if math.isfinite(value) else None


def inspect_output(path, plan, samples, directory, preview):
    data = probe(path)
    video, audio = pick_stream(data, "video"), pick_stream(data, "audio")
    issues = []
    if not video or not audio:
        return {"issues": ["O MP4 precisa conter vídeo e áudio."], "frames": []}

    fps = Fraction(plan["fps"])
    width, height = plan["width"], plan["height"]
    if preview:
        scale = min(1, 960 / max(width, height))
        width, height = round(width * scale / 2) * 2, round(height * scale / 2) * 2
    required = (width, height, "h264", "High", "yuv420p")
    actual = tuple(video.get(key) for key in ("width", "height", "codec_name", "profile", "pix_fmt"))
    if actual != required or Fraction(video["r_frame_rate"]) != fps:
        issues.append("Configuração de vídeo divergente do plano.")
    if audio["codec_name"] != "aac" or int(audio["sample_rate"]) != 48000:
        issues.append("O stream de saída precisa ser AAC a 48 kHz.")
    if int(video.get("nb_frames", 0)) != plan["total_frames"]:
        issues.append("Quantidade de frames diferente do plano.")
    duration = duration_of(video, data["format"])
    audio_duration = duration_of(audio, data["format"])
    if abs(duration - audio_duration) > max(.05, 1 / float(fps)):
        issues.append("Duração dos streams indica desalinhamento A/V.")

    decoded = ff("-loglevel", "info", "-xerror", "-i", path, "-map", "0:v:0", "-map", "0:a:0",
                 "-vf", "blackdetect=d=0.15:pix_th=0.10:pic_th=0.98", "-f", "null", "-")
    black = [
        {"start": float(start), "end": float(end)}
        for start, end in re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", decoded.stderr)
    ]
    if black and not plan["allow_black"]:
        issues.append("Tela preta detectada. Verifique se é uma escolha aprovada.")
    loudness = measure(path)
    integrated, peak = finite(loudness["input_i"]), finite(loudness["input_tp"])
    if peak is not None and peak > -1.0:
        issues.append("True Peak acima de -1.0 dBTP após a codificação AAC.")
    if integrated is not None and abs(integrated + 14) > 1.0:
        issues.append("Loudness integrado se afastou do alvo de -14 LUFS.")
    cuts = [float(clip["out_start_frame"] / fps) for clip in plan["clips"][1:]]
    anchors = sorted(set(cuts + samples))
    if len(anchors) > 18:
        anchors = [anchors[round(i * (len(anchors) - 1) / 17)] for i in range(18)]
    frames = extract_keyframes(path, video["index"], duration, directory, anchors)
    if not frames:
        issues.append("Nenhum frame pôde ser extraído para conferência visual.")

    return {"issues": issues, "duration": duration, "audio_duration": audio_duration,
            "video": {"width": width, "height": height, "fps": str(fps), "frames": video.get("nb_frames")},
            "integrated_lufs": integrated, "true_peak_dbtp": peak, "black": black, "frames": frames}
