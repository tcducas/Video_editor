import textwrap
from fractions import Fraction

from editor.subtitles import audio_segments, compile_events


def stamp(seconds):
    centiseconds = max(0, round(seconds * 100))
    minutes, remainder = divmod(centiseconds, 6000)
    hours, minutes = divmod(minutes, 60)
    return f"{hours}:{minutes:02}:{remainder // 100:02}.{remainder % 100:02}"


def safe_text(value):
    # ASS backslashes and braces can open override sequences.
    return value.translate(str.maketrans({"\\": "＼", "{": "｛", "}": "｝"}))


def events_for_render(plan):
    if "caption_events" in plan:
        return plan["caption_events"]
    clips = [{**clip, "clip_id": clip.get("clip_id", str(index))} for index, clip in enumerate(plan["clips"])]
    legacy = {**plan, "clips": clips}
    legacy["audio_segments"] = audio_segments(legacy)
    return compile_events(legacy, legacy=True)


def write_ass(plan, path):
    width, height = plan["width"], plan["height"]
    vertical = height > width
    fps = Fraction(plan["fps"])
    style = plan["style"]
    size = round(min(width, height) * style["caption_scale"])
    accent = style["accent"]
    accent = accent[4:6] + accent[2:4] + accent[:2]
    rgb = plan.get("caption_color")
    custom_color = rgb[4:6] + rgb[2:4] + rgb[:2] if rgb else None
    caption_primary = custom_color if plan["captions"] == "phrases" and custom_color else "FFFFFF"
    highlight = custom_color or accent
    left, right = round(width * .10), round(width * (.15 if vertical else .10))
    top, lower = round(height * .175), round(height * (.27 if vertical else .12))
    x = round((left + width - right) / 2)
    max_chars = max(10, int((width - left - right) / (size * .66)))
    caption_y = round(height * (.66 if vertical else .82))
    header = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {width}
PlayResY: {height}
WrapStyle: 0
ScaledBorderAndShadow: yes
[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: Caption,{style["font"]},{size},&H00{caption_primary},&H00{highlight},&H00202020,&H90000000,-1,0,0,0,100,100,0,0,1,2,1,2,{left},{right},{lower},1
Style: Title,{style["font"]},{round(size * 1.2)},&H00{accent},&H00FFFFFF,&H00202020,&H90000000,-1,0,0,0,100,100,0,0,1,2,1,8,{left},{right},{top},1
[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text
"""
    samples = []
    lines = []

    def add(layer, start, end, style_name, content):
        if stamp(start) != stamp(end):
            lines.append(f"Dialogue: {layer},{stamp(start)},{stamp(end)},{style_name},,0,0,0,,{content}")
            samples.append((start + end) / 2)

    if plan["captions"] != "off":
        for event in events_for_render(plan):
            if event["suppressed"] or event["status"] != "active":
                continue
            start, end = event["start"], event["end"]
            chunk = event["words"]
            original = [word["text"] for word in chunk]
            tokens = original if event["text"] == " ".join(original) else event["text"].split()
            position = rf"{{\an2\pos({x},{caption_y})}}"
            if plan["captions"] == "dynamic" and len(tokens) == len(chunk):
                # Keep word positions stable while changing only the active word's color.
                words = [safe_text(token) for token in tokens]
                breaks = set()
                used = 0
                for index, word in enumerate(words):
                    if used and used + len(word) + 1 > max_chars:
                        breaks.add(index)
                        used = 0
                    used += len(word) + bool(used)
                for active, word in enumerate(chunk):
                    first = start if active == 0 else max(start, word["start"])
                    until = min(end, chunk[active + 1]["start"]) if active + 1 < len(chunk) else end
                    if first >= until:
                        continue
                    highlighted = words.copy()
                    highlighted[active] = rf"{{\1c&H{highlight}&}}{words[active]}{{\1c&HFFFFFF&}}"
                    content = "".join(
                        (r"\N" if index in breaks else " " if index else "") + word
                        for index, word in enumerate(highlighted)
                    )
                    add(0, first, until, "Caption", position + content)
            else:
                content = r"\N".join(textwrap.wrap(safe_text(event["text"]), max_chars))
                add(0, start, end, "Caption", position + content)

    for graphic in plan["graphics"]:
        coordinates = {"top": (8, top), "middle": (5, height // 2), "lower": (2, height - lower)}
        alignment, y = coordinates[graphic["position"]]
        first = float(graphic["start_frame"] / fps)
        last = float(graphic["end_frame"] / fps)
        fade = min(160, int((last - first) * 250))
        motion = rf"\fad({fade},{fade})" if graphic["motion"] == "fade" else ""
        position = rf"{{\an{alignment}\pos({x},{y}){motion}}}"
        content = r"\N".join(textwrap.wrap(safe_text(graphic["text"]), max(8, round(max_chars / 1.2))))
        add(1, first, last, "Title", position + content)

    if lines:
        path.write_text(header + "\n".join(lines) + "\n", encoding="utf-8")
    return samples
