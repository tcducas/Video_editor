import argparse
import json
import os
import sqlite3
import sys

from agent.planning import catalog, load_skill
from agent.workflow import Project, doctor
from core.common import EditError, read


def parser():
    root = argparse.ArgumentParser(description="Agente local de pós-produção com dois gates de aprovação.")
    root.add_argument("--project", default="principal", help="Identificador do projeto de edição.")
    commands = root.add_subparsers(dest="command", required=True)
    commands.add_parser("doctor")
    commands.add_parser("status")
    decupagem = commands.add_parser("decupagem", help="Sugere pontos de revisão editorial.")
    decupagem.add_argument("--source", help="ID da fonte analisada. Por padrão, analisa todos os vídeos.")
    decupagem.add_argument("--fps", help="FPS de saída. Por padrão, usa o plano vigente ou o FPS da fonte.")
    decupagem.add_argument("--pause-seconds", type=float, help="Duração mínima de pausa para sinalizar.")
    decupagem.add_argument("--suggest-opening", action="store_true", help="Procura uma abertura alternativa.")
    styles = commands.add_parser("styles")
    styles.add_argument("--source", help="Gera exemplos visuais usando uma fonte analisada.")
    skill = commands.add_parser("load-skill")
    skill.add_argument("name")
    ingest = commands.add_parser("ingest")
    ingest.add_argument("file")
    ingest.add_argument("--role", choices=("video", "music"), default="video")
    ingest.add_argument("--model", default=os.getenv("WHISPER_MODEL", "small"))
    ingest.add_argument("--language", default=os.getenv("WHISPER_LANGUAGE"))
    for name in ("brief", "plan", "revise"):
        sub = commands.add_parser(name)
        sub.add_argument("file", help="JSON com base_plan_id, base_version e operations para revisar cortes e legendas."
                         if name == "revise" else None)
        if name == "revise":
            sub.add_argument("--feedback", required=True)
    for name in ("approve-plan", "approve-preview"):
        sub = commands.add_parser(name)
        sub.add_argument("id")
        sub.add_argument("--confirmation", required=True)
    export = commands.add_parser("export-premiere")
    export.add_argument("--plan-id")
    export_xml = commands.add_parser("export-xml")
    export_xml.add_argument("--plan-id")
    render = commands.add_parser("render-preview")
    render.add_argument("--correction", choices=("safe-text",))
    render.add_argument("--finding")
    release = commands.add_parser("release-preview")
    release.add_argument("id")
    for check in ("visual", "sync", "effects"):
        release.add_argument("--" + check, required=True)
    commands.add_parser("render-final")
    return root


def perform(args):
    name = args.command
    if name == "doctor":
        return doctor()
    if name == "load-skill":
        return load_skill(args.name)
    if name == "styles" and not args.source:
        return catalog()
    with Project(args.project).session() as project:
        actions = {
            "status": lambda: project.status(),
            "decupagem": lambda: project.decupagem(args.source, args.fps, args.pause_seconds,
                                                   args.suggest_opening),
            "styles": lambda: project.references(args.source),
            "ingest": lambda: project.ingest(args.file, args.role, args.model, args.language),
            "brief": lambda: project.brief(read(args.file)),
            "plan": lambda: project.plan(read(args.file)),
            "revise": lambda: project.revise(read(args.file), args.feedback),
            "approve-plan": lambda: project.approve_plan(args.id, args.confirmation),
            "render-preview": lambda: project.preview(args.correction, args.finding),
            "release-preview": lambda: project.release(args.id, args.visual, args.sync, args.effects),
            "approve-preview": lambda: project.approve_preview(args.id, args.confirmation),
            "export-premiere": lambda: project.export_premiere(args.plan_id),
            "export-xml": lambda: project.export_xml(args.plan_id),
            "render-final": lambda: project.master(),
        }
        result = actions[name]()
        if name == "ingest":
            # Keep the full transcript and peak map on disk for targeted inspection.
            result = {
                "source": result["file"], "video": result["video"],
                "transcription": result["transcription"]["status"],
                "word_count": len(result["transcription"]["words"]),
                "analysis": next(
                    path.relative_to(project.work.parent.parent).as_posix()
                    for path in project.work.glob("source_*/analysis.json")
                    if read(path)["file"] == result["file"]
                ),
                "frames": result.get("visual", {}).get("frames", []),
            }
        return result


def main():
    try:
        if hasattr(sys.stdout, "reconfigure"):
            sys.stdout.reconfigure(encoding="utf-8")
            sys.stderr.reconfigure(encoding="utf-8")
        result = perform(parser().parse_args())
        if isinstance(result, str):
            print(result)
        else:
            print(json.dumps(result, ensure_ascii=False, indent=2))
        return 2 if isinstance(result, dict) and result.get("blocked") else 0
    except (EditError, OSError, ValueError, ArithmeticError, KeyError, IndexError, TypeError, sqlite3.Error) as exc:
        print(f"Erro: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
