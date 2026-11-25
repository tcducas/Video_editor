from core.common import EditError, ff


def transcribe(path, stream, work, model, language):
    try:
        from faster_whisper import WhisperModel
    except ImportError as exc:
        raise EditError("Instale requirements.txt para transcrever fontes com áudio.") from exc

    wav = work / "whisper_input.wav"
    ff("-v", "error", "-i", path, "-map", f"0:{stream}", "-af",
       "aresample=async=1:first_pts=0", "-ac", 1, "-ar", 16000, wav)
    try:
        engine = WhisperModel(model, device="cpu", compute_type="int8")
        segments, info = engine.transcribe(
            str(wav), language=language, word_timestamps=True, vad_filter=True,
        )
        words = [
            {"start": word.start, "end": word.end,
             "text": word.word.strip(), "probability": word.probability}
            for segment in segments for word in (segment.words or [])
            if word.word.strip() and word.end > word.start
        ]
        return {"status": "ok", "model": str(model), "language": info.language, "words": words}
    except Exception as exc:
        raise EditError("Falha no Whisper. Verifique o modelo local ou o acesso para baixá-lo.") from exc
    finally:
        wav.unlink(missing_ok=True)
