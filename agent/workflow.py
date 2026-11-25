import json
import re
import shutil
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

from agent.planning import catalog, checked_plan, patch_draft, text, validate_brief
from core.common import ROOT, EditError, canonical_digest, digest, ff, require, run, write
from core.media import analyze_media
from editor.inspection import inspect_output
from editor.render import run_ffmpeg_pipeline
from editor.titles import write_ass


def now():
    return datetime.now(timezone.utc).isoformat()


def relative(path):
    return path.relative_to(ROOT).as_posix()


def source_path(raw):
    candidate = (ROOT / raw).resolve(strict=True)
    require(candidate.is_file() and any(
        candidate.is_relative_to(ROOT / directory) for directory in ("input", "uploads")),
        "A fonte precisa estar em input/ ou uploads/.")
    return candidate


class Project:
    def __init__(self, name):
        require(re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,49}", name), "Identificador de projeto inválido.")
        reserved = {"CON", "PRN", "AUX", "NUL", *(f"COM{x}" for x in range(1, 10)),
                    *(f"LPT{x}" for x in range(1, 10))}
        require(name.upper() not in reserved, "Esse nome está reservado no Windows.")
        self.output = ROOT / "output" if name == "principal" else ROOT / "output" / name
        self.work = ROOT / "temp" / name
        self.output.mkdir(parents=True, exist_ok=True)
        self.work.mkdir(parents=True, exist_ok=True)

    @contextmanager
    def session(self):
        db = sqlite3.connect(self.work / "state.sqlite3", timeout=2)
        try:
            db.execute("BEGIN IMMEDIATE")
            db.execute("CREATE TABLE IF NOT EXISTS workflow (id INTEGER PRIMARY KEY CHECK(id=1), data TEXT)")
            record = db.execute("SELECT data FROM workflow WHERE id=1").fetchone()
            self.state = json.loads(record[0]) if record else {
                "sources": {}, "brief": None, "version": 0, "stage": "ingestao", "history": [],
            }
            yield self
            db.execute("INSERT OR REPLACE INTO workflow VALUES (1, ?)",
                       (json.dumps(self.state, ensure_ascii=False, allow_nan=False),))
            db.commit()
        finally:
            db.close()

    def event(self, name, **details):
        self.state["history"].append({"event": name, "time": now(), **details})

    def invalidate(self, stage):
        for key in ("plan", "draft", "plan_id", "gate1", "candidate", "preview", "gate2", "master"):
            self.state.pop(key, None)
        self.state["stage"] = stage

    def ingest(self, path, role, model, language):
        path = source_path(path)
        name = relative(path)
        existing = self.state["sources"].get(name)
        if existing and existing["sha256"] == digest(path) and existing["role"] == role:
            transcript = existing["transcription"]
            if role == "music" or transcript["status"] == "no_audio" or (
                transcript["model"] == str(model) and (language is None or transcript["language"] == language)
            ):
                return existing
        token = canonical_digest(name)[:12]
        work = self.work / ("source_" + token)
        work.mkdir(exist_ok=True)
        evidence = analyze_media(path, role, work, model, language)
        write(work / "analysis.json", evidence)
        self.state["sources"][name] = evidence
        self.invalidate("planejamento" if self.state["brief"] else "briefing")
        self.event("ingestao", source=name, sha256=evidence["sha256"])
        return evidence

    def brief(self, brief):
        require(any(source["video"] for source in self.state["sources"].values()), "Analise primeiro um vídeo.")
        brief = validate_brief(brief)
        if self.state["brief"] != brief:
            self.invalidate("estilo")
            self.state["brief"] = brief
            write(self.output / "briefing.json", brief)
            self.event("briefing", objective=brief["objective"])
        return brief

    def references(self, source):
        evidence = self.state["sources"].get(source)
        require(evidence and evidence["video"], "Use o identificador de um vídeo ingerido.")
        path = self.source(evidence)
        result = catalog()
        references = self.work / "references"
        references.mkdir(exist_ok=True)
        for name, entry in result.items():
            use_vertical = self.state.get("brief", {}).get("aspect") == "9:16" if self.state.get("brief") else (
                entry["skill"] != "longform"
            )
            size = (360, 640) if use_vertical else (640, 360)
            frame = references / (name + ".jpg")
            write_ass({"width": size[0], "height": size[1], "fps": "30", "style": entry, "captions": "off",
                       "graphics": [{"start_frame": 0, "end_frame": 30, "text": entry["label"],
                                     "position": "top", "motion": "none"}]}, references / "captions.ass")
            ff("-v", "error", "-ss", evidence["video"]["duration"] * .2, "-i", path,
               "-map", f"0:{evidence['video']['index']}", "-frames:v", 1,
               "-vf", f"scale={size[0]}:{size[1]}:force_original_aspect_ratio=decrease,"
                      f"pad={size[0]}:{size[1]}:(ow-iw)/2:(oh-ih)/2,setpts=PTS-STARTPTS,subtitles=captions.ass",
               "-q:v", 3, "-threads", 1, frame, cwd=references)
            entry["still"] = relative(frame)
        return result

    def plan(self, draft, revision=None):
        require(self.state["brief"], "Registre primeiro o briefing.")
        plan = checked_plan(draft, self.state["brief"], self.state["sources"])
        self.verify_sources(plan)
        if canonical_digest(plan) == self.state.get("plan_id"):
            return self.summary()
        version = self.state["version"] + 1
        plan_id = canonical_digest(plan)
        self.invalidate("aguarda_aprovacao_plano")
        self.state.update(plan=plan, draft=draft, plan_id=plan_id, version=version, attempts=0, safe_text=False)
        exported = {"version": version, "plan_id": plan_id, **plan}
        write(self.output / f"edit_plan_v{version}.json", exported)
        write(self.output / "edit_plan.json", exported)
        self.event("plano", version=version, plan_id=plan_id, revision=revision)
        return self.summary()

    def revise(self, operations, feedback):
        require("draft" in self.state, "Crie o plano antes de revisar.")
        old = json.loads(json.dumps(self.state["draft"]))
        return self.plan(patch_draft(old, operations), revision=text(feedback, "o feedback"))

    def summary(self):
        plan = self.state["plan"]
        return {
            "plan_id": self.state["plan_id"], "version": self.state["version"], "stage": self.state["stage"],
            "style": plan["style"]["label"], "proposal": plan["proposal"], "duration": plan["duration"],
            "resolution": [plan["width"], plan["height"]], "fps": plan["fps"],
            "cuts": [
                {k: entry[k] for k in ("source", "src_start_frame", "src_end_frame", "out_start_frame",
                                       "audio", "audio_start_frame", "fit", "zoom", "color")}
                for entry in plan["clips"]
            ], "captions": plan["captions"], "caption_color": plan.get("caption_color"),
            "voice_processing": plan.get("voice_processing"), "music": plan["music"], "graphics": plan["graphics"],
            "manuals": list(plan["manuals"]), "plan_file": relative(self.output / "edit_plan.json"),
        }

    def source(self, evidence):
        path = source_path(evidence["file"])
        require(digest(path) == evidence["sha256"],
                f"A fonte {evidence['file']} mudou. Refaça a ingestão e apresente um novo plano.")
        return path

    def verify_sources(self, plan):
        for evidence in plan["sources"].values():
            self.source(evidence)

    def approve_plan(self, plan_id, confirmation):
        require(self.state["stage"] == "aguarda_aprovacao_plano", "O projeto não aguarda aprovação do plano.")
        require(plan_id == self.state["plan_id"], "A confirmação deve identificar o plano atual.")
        self.verify_sources(self.state["plan"])
        self.state["gate1"] = {"id": plan_id, "confirmation": text(confirmation, "a confirmação do usuário")}
        self.state["stage"] = "plano_aprovado"
        self.event("gate1", **self.state["gate1"])
        return self.summary()

    def rendering(self, preview, correction=None):
        plan = self.state["plan"]
        version = self.state["version"]
        base = self.work / (f"preview_v{version}" if preview else f"master_v{version}")
        base.mkdir(exist_ok=True)
        pending = base / "render.mp4"
        self.verify_sources(plan)
        work_plan = plan
        if self.state["safe_text"]:
            work_plan = {**plan, "style": {**plan["style"], "caption_scale": plan["style"]["caption_scale"] * .83}}
        peak, adjustment = -1.3, 0
        first = self.state["attempts"] if preview else 0
        for attempt in range(first, 3):
            attempt_dir = base / f"attempt_{attempt + 1}"
            attempt_dir.mkdir(exist_ok=True)
            pending.unlink(missing_ok=True)
            if preview:
                self.state["attempts"] = attempt + 1
            try:
                samples = run_ffmpeg_pipeline(work_plan, attempt_dir, pending, preview, attempt, peak, adjustment)
                report = inspect_output(pending, work_plan, samples, attempt_dir / "frames", preview)
            except EditError as exc:
                report = {"issues": ["Falha na execução ou decodificação."], "frames": []}
                (attempt_dir / "diagnostic.log").write_text(str(exc), encoding="utf-8")
            write(attempt_dir / "qa.json", report)
            self.event("inspecao_automatica", version=version, preview=preview,
                       attempt=attempt + 1, issues=report["issues"])
            if not report["issues"]:
                self.verify_sources(plan)
                return {"path": relative(pending), "id": digest(pending), "report": report,
                        "attempt": attempt + 1, "correction": correction}
            measured_peak = report.get("true_peak_dbtp")
            measured_lufs = report.get("integrated_lufs")
            if measured_peak is not None and measured_peak > -1:
                peak = max(-5, peak - (measured_peak + 1) - .25)
            if measured_lufs is not None and abs(measured_lufs + 14) > 1:
                adjustment = min(2, max(-2, adjustment - (measured_lufs + 14)))
            if report.get("black") and not plan["allow_black"]:
                break
        return {"blocked": True, "report": report, "diagnostics": relative(attempt_dir)}

    def preview(self, correction=None, finding=None):
        stage = self.state["stage"]
        require(stage in ("plano_aprovado", "inspecao_preview"), "O preview exige plano aprovado.")
        require(self.state["gate1"]["id"] == self.state["plan_id"], "Registre a aprovação para este plano.")
        require(self.state["attempts"] < 3, "O limite de duas correções foi atingido nesta versão.")
        if stage == "inspecao_preview":
            require(correction == "safe-text", "Informe a correção técnica ou revise o plano.")
            require(not self.state["safe_text"], "O ajuste de margem já foi aplicado.")
            self.event("correcao_visual", finding=text(finding, "o problema observado"), correction=correction)
            self.state["safe_text"] = True
        else:
            require(correction is None, "A correção visual exige um candidato de preview.")
        self.state.pop("candidate", None)
        result = self.rendering(preview=True, correction=correction)
        if result.get("blocked"):
            self.state["stage"] = "bloqueado_preview"
            return result
        self.state["candidate"] = result
        self.state["stage"] = "inspecao_preview"
        return {"preview_id": result["id"], "report": result["report"],
                "candidate_for_inspection": result["path"], "attempt": result["attempt"]}

    def release(self, preview_id, visual, sync, effects):
        require(self.state["stage"] == "inspecao_preview", "Gere e inspecione o candidato antes de liberar.")
        item = self.state["candidate"]
        require(item["id"] == preview_id and digest(ROOT / item["path"]) == preview_id,
                "A inspeção precisa corresponder ao candidato atual.")
        checks = {"visual": text(visual, "a evidência visual"), "sync": text(sync, "a evidência de sincronismo"),
                  "effects": text(effects, "a evidência dos efeitos")}
        version = self.state["version"]
        output = self.output / f"preview_v{version}.mp4"
        shutil.copyfile(ROOT / item["path"], output.with_suffix(".pending"))
        output.with_suffix(".pending").replace(output)
        write(self.output / f"preview_v{version}_qa.json", {**item["report"], "creative_checks": checks})
        self.state["preview"] = {"id": preview_id, "path": relative(output), "checks": checks}
        self.state["stage"] = "aguarda_aprovacao_preview"
        self.event("preview_entregue", preview_id=preview_id, version=version)
        return self.state["preview"]

    def approve_preview(self, preview_id, confirmation):
        require(self.state["stage"] == "aguarda_aprovacao_preview", "Este projeto não aguarda revisão do preview.")
        preview = self.state["preview"]
        require(preview["id"] == preview_id and digest(ROOT / preview["path"]) == preview_id,
                "A confirmação precisa identificar exatamente o preview revisado.")
        self.state["gate2"] = {"id": preview_id, "confirmation": text(confirmation, "a aprovação final do usuário")}
        self.state["stage"] = "preview_aprovado"
        self.event("gate2", **self.state["gate2"])
        return self.state["gate2"]

    def master(self):
        require(self.state["stage"] == "preview_aprovado", "Antes do master, obtenha a aprovação do preview.")
        preview = self.state["preview"]
        require(self.state["gate2"]["id"] == preview["id"] and digest(ROOT / preview["path"]) == preview["id"],
                "O preview foi alterado depois da aprovação.")
        result = self.rendering(preview=False)
        if result.get("blocked"):
            return result
        output = self.output / "final.mp4"
        if output.exists() and self.state.get("delivered_version"):
            previous = self.output / f"final_v{self.state['delivered_version']}.mp4"
            if not previous.exists():
                shutil.copyfile(output, previous)
        shutil.copyfile(ROOT / result["path"], output.with_suffix(".pending"))
        output.with_suffix(".pending").replace(output)
        write(self.output / "final_qa.json", result["report"])
        self.state["master"] = {"id": result["id"], "path": relative(output), "version": self.state["version"]}
        self.state["delivered_version"] = self.state["version"]
        self.state["stage"] = "entregue"
        self.event("master", **self.state["master"])
        return self.state["master"]

    def status(self):
        return {**{k: self.state.get(k) for k in ("stage", "version", "brief", "preview", "master")},
                "sources": sorted(self.state["sources"]), "history": self.state["history"],
                "plan": self.summary() if "plan" in self.state else None}


def doctor():
    return {
        "ffmpeg": run("ffmpeg", "-version").stdout.splitlines()[0],
        "ffprobe": run("ffprobe", "-version").stdout.splitlines()[0],
        "libx264": "libx264" in run("ffmpeg", "-hide_banner", "-encoders").stdout,
        "subtitles_libass": " subtitles " in run("ffmpeg", "-hide_banner", "-filters").stdout,
    }
