import json
import shutil
import sqlite3
import subprocess
import sys
import unittest
from xml.etree import ElementTree as ET
from unittest.mock import patch
from uuid import uuid4

from agent.workflow import Project
from core.common import ROOT, EditError, canonical_digest, digest, ff, read, write
from editor.titles import write_ass

BRIEF = {"objective": "Testar a montagem", "deliverable": "MP4 vertical", "platform": "Reels",
         "audience": "Editores", "pace": "Direto", "aspect": "9:16", "max_seconds": 4}


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "FFmpeg/FFprobe ausentes")
class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.name = "teste-" + uuid4().hex[:12]
        self.project = Project(self.name)
        self.uploads = ROOT / "uploads" / self.name
        self.uploads.mkdir(parents=True)
        self.video = self.uploads / "original.mp4"
        self.music = self.uploads / "trilha.wav"
        self.addCleanup(shutil.rmtree, self.uploads, ignore_errors=True)
        self.addCleanup(shutil.rmtree, self.project.work, ignore_errors=True)
        self.addCleanup(shutil.rmtree, self.project.output, ignore_errors=True)

    def make_source(self, audio=False):
        inputs = ["-f", "lavfi", "-i", "testsrc2=size=240x160:rate=30:duration=5"]
        if audio:
            inputs += ["-f", "lavfi", "-i", "sine=frequency=520:duration=5:sample_rate=48000", "-c:a", "aac"]
        ff("-v", "error", *inputs, "-c:v", "libx264", "-threads", 2, self.video)
        return self.video.relative_to(ROOT).as_posix()

    def draft(self, source):
        return {
            "style": "shortform-clean", "proposal": "Teste em duas cenas com título.",
            "width": 270, "height": 480, "fps": "30000/1001",
            "clips": [
                {"source": source, "start": 0.1, "end": 1.6, "fit": "cover"},
                {"source": source, "start": 2.1, "end": 4.1, "zoom": 1.14},
            ],
            "graphics": [{"start": .4, "end": 1.4, "text": "Edição de teste"}],
        }

    def test_render_gates_and_revise(self):
        source = self.make_source()
        original = digest(self.video)
        ff("-v", "error", "-f", "lavfi", "-i", "sine=330:sample_rate=48000:duration=1.25", self.music)
        music = self.music.relative_to(ROOT).as_posix()
        draft = self.draft(source)
        draft["music"] = {"source": music, "gain_db": -26, "rights": "Tom sintético de teste"}
        with self.project.session() as project:
            project.ingest(source, "video", "small", None)
            music_analysis = project.ingest(music, "music", "small", None)
            self.assertTrue(music_analysis["audio"]["peaks_0_5s"])
            project.brief(BRIEF)
            refs = project.references(source)
            self.assertTrue(all((ROOT / option["still"]).is_file() for option in refs.values()))
            plan = project.plan(draft)
            self.assertEqual(plan["cuts"][0]["src_start_frame"], 3)
            with self.assertRaises(EditError):
                project.preview()
        with Project(self.name).session() as project:
            with self.assertRaises(EditError):
                project.approve_plan("id-incorreto", "Confirmação de teste")
            project.approve_plan(plan["plan_id"], "Confirmação simulada do plano")
            candidate = project.preview()
            self.assertNotIn("blocked", candidate, candidate)
            self.assertFalse((project.output / "preview_v1.mp4").exists())
            with self.assertRaises(EditError):
                project.master()
            released = project.release(candidate["preview_id"], "Frames sintéticos legíveis",
                                       "Sem fala na mídia sintética", "Título e duas cenas")
            self.assertTrue((ROOT / released["path"]).is_file())
            new_plan = project.revise([{"op": "replace", "path": "/graphics/0/text", "value": "Título revisto"}],
                                      "Mudança pontual de teste")
            self.assertEqual(new_plan["cuts"], plan["cuts"])
            self.assertEqual(new_plan["version"], 2)
            with self.assertRaises(EditError):
                project.approve_plan(plan["plan_id"], "Aprovação antiga")
            with self.assertRaises(EditError):
                project.approve_preview(candidate["preview_id"], "Aprovação antiga")
            project.approve_plan(new_plan["plan_id"], "Aprovação simulada da revisão")
            next_candidate = project.preview()
            self.assertNotIn("blocked", next_candidate, next_candidate)
            project.release(next_candidate["preview_id"], "Título revisto", "Sem fala", "Duas cenas")
            project.approve_preview(next_candidate["preview_id"], "Aprovação simulada do preview")
            master = project.master()
            self.assertEqual(master["path"].split("/")[-1], "final.mp4")
            self.assertTrue((ROOT / master["path"]).is_file())
            self.assertEqual(project.status()["stage"], "entregue")
            approved = json.loads(json.dumps(project.state))
        roots = (self.project.work, self.project.output, self.uploads)
        before = {path: digest(path) for root in roots for path in root.rglob("*") if path.is_file()}
        with Project(self.name).session() as project:
            report = project.decupagem(source)
            self.assertEqual(report["sources"][0]["fps"], draft["fps"])
            self.assertEqual(project.state, approved)
        after = {path: digest(path) for root in roots for path in root.rglob("*") if path.is_file()}
        self.assertEqual(after.keys(), before.keys(), "A consulta criou ou removeu artefatos.")
        database = self.project.work / "state.sqlite3"
        self.assertEqual({p: h for p, h in after.items() if p != database},
                         {p: h for p, h in before.items() if p != database})
        with sqlite3.connect(database) as db:
            self.assertEqual(json.loads(db.execute("SELECT data FROM workflow").fetchone()[0]), approved)
        self.assertEqual(digest(self.video), original)

    def test_decupagem_reuses_default_stream_analysis_without_opencv_or_dialogue(self):
        self.video = self.uploads / "Mídia com espaços.mp4"
        ff("-v", "error",
           "-f", "lavfi", "-i", "color=black:size=160x90:rate=30000/1001:duration=2",
           "-f", "lavfi", "-i", "color=white:size=160x90:rate=30000/1001:duration=1",
           "-f", "lavfi", "-i", "anullsrc=r=48000:cl=mono:d=2",
           "-f", "lavfi", "-i", "sine=frequency=520:sample_rate=48000:duration=2",
           "-filter_complex", "[0:v]trim=duration=1,setpts=PTS-STARTPTS[black];"
                              "[black][1:v]concat=n=2:v=1:a=0[scene]",
           "-map", "0:v", "-map", "[scene]", "-map", "2:a", "-map", "3:a",
           "-disposition:v:0", "0", "-disposition:v:1", "default",
           "-disposition:a:0", "0", "-disposition:a:1", "default",
           "-c:v", "libx264", "-threads", 1, "-c:a", "aac", self.video)
        source = self.video.relative_to(ROOT).as_posix()
        original = digest(self.video)
        with self.project.session() as project:
            transcript = {"status": "ok", "model": "small", "language": "pt", "words": []}
            with patch.dict(sys.modules, {"cv2": None}), patch("core.media.transcribe", return_value=transcript):
                analysis = project.ingest(source, "video", "small", "pt")
            self.assertEqual((analysis["video"]["index"], analysis["audio"]["index"]), (1, 3))
            self.assertIsNone(analysis["visual"]["motion_samples"])
            report, = project.decupagem(source, fps="30000/1001")["sources"]
            self.assertEqual(report["phrases"], [])
            scene = next(item for item in report["candidates"] if item["type"] == "mudanca_de_cena")
            self.assertAlmostEqual(scene["anchor_time"], 1, delta=.06)
            self.assertEqual(scene["confidence"]["level"], "medium")
            self.assertIsNone(scene["suggested_interval"])
            kinds = {item["type"] for item in scene["evidence"]}
            self.assertEqual(kinds, {"scene_change_candidate", "audio_without_words", "frame_sample"})
            for item in scene["evidence"]:
                if item["type"] == "frame_sample":
                    self.assertTrue((ROOT / item["observed"]["file"]).is_file())
        self.assertEqual(digest(self.video), original)

    def test_word_margin_and_render_dialogue(self):
        source = self.make_source(audio=True)
        draft = self.draft(source)
        draft["captions"] = "dynamic"
        draft["caption_color"] = "#FFCE69"
        draft["voice_processing"] = "clean"
        words = [
            {"start": .45, "end": .85, "text": "Olá", "probability": .98},
            {"start": 1.11, "end": 1.33, "text": "teste", "probability": .98},
            {"start": 2.4, "end": 2.7, "text": "de", "probability": .98},
            {"start": 2.9, "end": 3.2, "text": "edição", "probability": .98},
        ]
        with self.project.session() as project:
            with patch("core.media.transcribe", return_value={
                "status": "ok", "model": "small", "language": "pt", "words": words,
            }):
                project.ingest(source, "video", "small", "pt")
            project.brief(BRIEF)
            draft["clips"][0]["end"] = 1.25
            with self.assertRaisesRegex(EditError, "invade a margem"):
                project.plan(draft)
            draft["clips"][0]["end"] = 1.6
            plan = project.plan(draft)
            project.approve_plan(plan["plan_id"], "Confirmação simulada")
            result = project.preview()
            self.assertNotIn("blocked", result, result)
            self.assertAlmostEqual(result["report"]["integrated_lufs"], -14, delta=1)

    def test_changed_source_invalidates_approved_plan(self):
        source = self.make_source()
        with self.project.session() as project:
            project.ingest(source, "video", "small", None)
            project.brief(BRIEF)
            plan = project.plan(self.draft(source))
            project.approve_plan(plan["plan_id"], "Confirmação simulada")
            with self.video.open("ab") as file:
                file.write(b"fixture change")
            with self.assertRaisesRegex(EditError, "mudou"):
                project.preview()

    def test_revise_clips_by_identity(self):
        source = self.make_source()
        original = digest(self.video)
        draft = self.draft(source)
        draft.pop("graphics")
        draft["clips"] = [{"source": source, "start": 0, "end": 1} for _ in range(3)]
        with self.project.session() as project:
            project.ingest(source, "video", "small", None)
            project.brief(BRIEF)
            first = project.plan(draft)
            self.assertEqual(project.plan(draft), first)
            a, b, c = [clip["clip_id"] for clip in first["cuts"]]
            self.assertEqual(len({a, b, c}), 3)
            project.approve_plan(first["plan_id"], "Plano de teste")
        with self.project.session() as project:
            with self.assertRaisesRegex(EditError, "clip_id"):
                project.revise([{"op": "remove", "path": "/clips/0"}], "Revisão posicional")
            second = project.revise({
                "base_plan_id": first["plan_id"],
                "base_version": first["version"],
                "operations": [
                    {"op": "remove", "path": f"/clips/{b}"},
                    {"op": "move", "path": f"/clips/{c}", "before_clip_id": a},
                    {"op": "replace", "path": f"/clips/{a}/end", "value": .5},
                    {"op": "add", "path": "/clips/-", "value": draft["clips"][0]},
                ],
            }, "Reordenar, remover, ajustar e incluir cortes")
            self.assertEqual([clip["clip_id"] for clip in second["cuts"][:2]], [c, a])
            self.assertEqual([clip["out_start_frame"] for clip in second["cuts"]], [0, 30, 45])
            self.assertNotIn(second["cuts"][2]["clip_id"], {a, b, c})
            with self.assertRaisesRegex(EditError, "desatualizada"):
                project.revise({"base_plan_id": first["plan_id"],
                                "base_version": first["version"],
                                "operations": [{"op": "remove", "path": f"/clips/{a}"}]}, "Revisão antiga")
            with self.assertRaisesRegex(EditError, "desatualizada"):
                project.revise({"base_plan_id": second["plan_id"], "base_version": first["version"],
                                "operations": [{"op": "remove", "path": f"/clips/{a}"}]}, "Número antigo")
            self.assertEqual(project.summary(), second)
        self.assertEqual(digest(self.video), original)

    def test_open_approved_legacy_plan_and_revise(self):
        source = self.make_source()
        draft = self.draft(source)
        with self.project.session() as project:
            project.ingest(source, "video", "small", None)
            project.brief(BRIEF)
            project.plan(draft)
            legacy = project.state
        legacy["plan"]["schema"] = 1
        del legacy["plan"]["audio_segments"]
        del legacy["plan"]["caption_events"]
        for clip in legacy["plan"]["clips"]:
            del clip["clip_id"]
        legacy["draft"] = draft
        legacy_id = canonical_digest(legacy["plan"])
        legacy["plan_id"] = legacy_id
        legacy["stage"] = "plano_aprovado"
        legacy["gate1"] = {"id": legacy_id, "confirmation": "Plano antigo aprovado"}
        with sqlite3.connect(self.project.work / "state.sqlite3") as db:
            db.execute("UPDATE workflow SET data = ?", (json.dumps(legacy),))
            db.execute("DROP TABLE pending_plans")
        artifact = self.project.output / "edit_plan_v1.json"
        write(artifact, {"version": 1, "plan_id": legacy_id, **legacy["plan"]})
        previous = artifact.read_bytes()
        with self.project.session() as project:
            self.assertEqual(project.state, legacy)
            first = project.summary()
            self.assertEqual(project.plan(draft), first)
        with self.project.session() as project:
            clip_id = first["cuts"][1]["clip_id"]
            self.assertEqual(project.summary(), first)
            revised = project.revise({"base_plan_id": legacy_id, "base_version": first["version"], "operations": [
                {"op": "replace", "path": f"/clips/{clip_id}/zoom", "value": 1.2},
            ]}, "Ajuste no plano antigo")
            self.assertEqual(revised["cuts"][1]["clip_id"], clip_id)
            self.assertEqual(revised["stage"], "aguarda_aprovacao_plano")
        self.assertEqual(artifact.read_bytes(), previous)
        self.assertEqual(read(self.project.output / "edit_plan.json")["schema"], 3)

    def test_recovers_publication_without_changing_approved_state(self):
        source = self.make_source()
        current = self.project.output / "edit_plan.json"

        def fail_current(path, data):
            if path == current:
                raise OSError("Falha simulada na publicação")
            write(path, data)

        with patch("agent.workflow.write", side_effect=fail_current):
            with self.assertRaisesRegex(EditError, "Plano salvo no SQLite.*Falha simulada"):
                with self.project.session() as project:
                    project.ingest(source, "video", "small", None)
                    project.brief(BRIEF)
                    plan = project.plan(self.draft(source))
                    project.approve_plan(plan["plan_id"], "Plano de teste aprovado")
                    approved = json.dumps(project.state, sort_keys=True)
        self.assertFalse(current.exists())
        with Project(self.name).session() as project:
            self.assertEqual(json.dumps(project.state, sort_keys=True), approved)
            self.assertEqual(project.summary(), {**plan, "stage": "plano_aprovado"})
            self.assertEqual(read(current), read(self.project.output / "edit_plan_v1.json"))
        current.write_text("{", encoding="utf-8")
        with Project(self.name).session() as project:
            self.assertEqual(json.dumps(project.state, sort_keys=True), approved)
            self.assertEqual(read(current), read(self.project.output / "edit_plan_v1.json"))
        with sqlite3.connect(self.project.work / "state.sqlite3") as db:
            self.assertEqual(db.execute("SELECT count(*) FROM pending_plans").fetchone()[0], 0)
            saved = db.execute("SELECT data FROM workflow").fetchone()[0]
        self.assertEqual(json.dumps(json.loads(saved), sort_keys=True), approved)

    def ingest_words(self, project, source, words):
        evidence = {"status": "ok", "model": "small", "language": "pt", "words": [
            {"start": start, "end": end, "text": text, "probability": 1}
            for start, end, text in words
        ]}
        with patch("core.media.transcribe", return_value=evidence):
            project.ingest(source, "video", "small", "pt")

    def revision(self, plan, *operations):
        return {"base_version": plan["version"], "base_plan_id": plan["plan_id"], "operations": list(operations)}

    def test_premiere_xml_uses_current_schema3_plan(self):
        source = self.make_source(audio=True)
        broll_file = self.uploads / "b-roll & teste.mp4"
        ff("-v", "error", "-f", "lavfi", "-i", "testsrc2=size=320x180:rate=30000/1001:duration=2",
           "-c:v", "libx264", "-threads", 2, broll_file)
        broll = broll_file.relative_to(ROOT).as_posix()
        before = (digest(self.video), digest(broll_file))
        draft = self.draft(source)
        draft.update(captions="phrases", clips=[
            {"source": source, "start": 0, "end": .7},
            {"source": broll, "start": 0, "end": .8, "audio": source, "audio_start": 1},
            {"source": source, "start": 1.2, "end": 2},
        ])
        draft["graphics"] = []
        with self.project.session() as project:
            self.ingest_words(project, source, [
                (.20, .35, "Primeira"), (.40, .55, "segunda"),
            ])
            project.ingest(broll, "video", "small", None)
            project.brief(BRIEF)
            report = project.decupagem(fps=draft["fps"])
            self.assertEqual([item["source"] for item in report["sources"]], [source, broll])
            self.assertEqual([item["fps"] for item in report["sources"]], ["30000/1001"] * 2)
            self.assertEqual(report["sources"][1]["transcription_status"], "no_audio")
            self.assertEqual(report["sources"][1]["phrases"], [])
            bounds = report["sources"][0]["phrases"][0]["suggested_interval"]
            draft["clips"][0].update(start=bounds["start"], end=bounds["end"])
            plan = project.plan(draft)
            clip_id = plan["cuts"][0]["clip_id"]
            plan = project.revise(self.revision(plan, {"op": "replace",
                                  "path": f"/clips/{clip_id}/end", "value": .8}),
                                  "Preservar a pausa no primeiro take")
            project.approve_plan(plan["plan_id"], "Plano aprovado para exportação XML")
            with self.assertRaisesRegex(EditError, "desatualizado"):
                project.export_premiere("id-antigo")
            exported = project.export_premiere()

        result = subprocess.run([
            sys.executable, "-B", "app.py", "--project", self.name, "decupagem", "--source", source,
        ], cwd=ROOT, capture_output=True, encoding="utf-8")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["sources"], report["sources"][:1])
        xml_path = ROOT / exported["xml_path"]
        srt_path = ROOT / exported["srt_path"]
        report = read(ROOT / exported["report_path"])
        root = ET.parse(xml_path).getroot()
        self.assertEqual(root.tag, "xmeml")
        self.assertEqual(root.attrib["version"], "5")
        clips = root.findall(".//video/track/clipitem")
        self.assertEqual(len(clips), 3)
        self.assertIn("b-roll &amp; teste.mp4", ET.tostring(root, encoding="unicode"))
        self.assertEqual(report["plan_id"], plan["plan_id"])
        self.assertEqual(report["version"], plan["version"])
        self.assertFalse(report["premiere_import_confirmed"])
        self.assertTrue(report["xml_validated"])
        self.assertTrue(srt_path.is_file())
        self.assertIn("-->", srt_path.read_text(encoding="utf-8"))
        self.assertEqual((digest(self.video), digest(broll_file)), before)
        with sqlite3.connect(self.project.work / "state.sqlite3") as db:
            saved = json.loads(db.execute("SELECT data FROM workflow").fetchone()[0])
        self.assertEqual(saved["plan_id"], plan["plan_id"])
        self.assertEqual(saved["gate1"]["id"], plan["plan_id"])
        self.assertEqual(saved["draft"]["clips"][0]["end"], .8)

    def test_editable_timeline_acceptance(self):
        source = self.make_source(audio=True)
        original = digest(self.video)
        draft = self.draft(source)
        draft.update(captions="dynamic", clips=[
            {"source": source, "start": start, "end": start + 1} for start in range(3)
        ], graphics=[{"start": 1.3, "end": 1.6, "text": "Título"}])
        with self.project.session() as project:
            self.ingest_words(project, source, [
                (.20, .35, "Ola"), (.43, .58, "mundo."), (1.25, 1.52, "Segundo."), (2.25, 2.50, "Terceiro."),
            ])
            project.brief(BRIEF)
            first = project.plan(draft)
            project.approve_plan(first["plan_id"], "Aprovação sintética da primeira versão")
        approved_file = self.project.output / "edit_plan_v1.json"
        approved_bytes = approved_file.read_bytes()
        first_cue, _, last_cue = first["caption_events"]
        caption_path = "/caption_events/" + first_cue["caption_id"]
        revision_file = self.project.work / "caption-edit.json"
        write(revision_file, self.revision(first, {"op": "replace", "path": caption_path + "/text",
                                                  "value": "Olá, mundo!"}))
        result = subprocess.run([
            sys.executable, "-B", "app.py", "--project", self.name, "revise", str(revision_file),
            "--feedback", "Corrigir a primeira legenda",
        ], cwd=ROOT, capture_output=True, encoding="utf-8")
        self.assertEqual(result.returncode, 0, result.stderr)
        corrected = json.loads(result.stdout)
        self.assertEqual(corrected["caption_events"][0], {**first_cue, "text": "Olá, mundo!"})
        with Project(self.name).session() as project:
            self.assertEqual(project.summary(), corrected)
            before = canonical_digest(project.state)
            report = project.decupagem(source)
            self.assertEqual(report["sources"][0]["fps"], "30000/1001")
            self.assertEqual(canonical_digest(project.state), before)
            middle_id = first["cuts"][1]["clip_id"]
            revised = project.revise(self.revision(corrected, {"op": "remove", "path": f"/clips/{middle_id}"}),
                                     "Remover o segundo take")
            self.assertEqual([cut["clip_id"] for cut in revised["cuts"]],
                             [first["cuts"][i]["clip_id"] for i in (0, 2)])
            self.assertEqual(revised["cuts"][1]["out_start_frame"], 30)
            self.assertEqual(revised["caption_events"][0], corrected["caption_events"][0])
            self.assertEqual(revised["caption_events"][1]["caption_id"], last_cue["caption_id"])
            self.assertAlmostEqual(revised["caption_events"][1]["start"], last_cue["start"] - 1.001)
            self.assertEqual(revised["timeline_warnings"][0]["graphic_index"], 0)
        with Project(self.name).session() as project:
            self.assertEqual(project.summary(), revised)
            self.assertEqual(read(project.output / "edit_plan.json")["caption_events"], revised["caption_events"])
            self.assertTrue(any(event["event"] == "gate1" and event["id"] == first["plan_id"]
                                for event in project.state["history"]))
            project.approve_plan(revised["plan_id"], "Aprovação sintética da versão revisada")
            preview = project.preview()
            self.assertNotIn("blocked", preview, preview)
            ass = next((project.work / "preview_v3").glob("attempt_*/captions.ass")).read_text(encoding="utf-8")
            self.assertIn("Olá,", ass)
            self.assertNotIn("Segundo.", ass)
        self.assertEqual(approved_file.read_bytes(), approved_bytes)
        self.assertEqual(digest(self.video), original)

    def test_continuous_audio_repeated_occurrences_and_caption_timing(self):
        source = self.make_source(audio=True)
        broll_file = self.uploads / "broll.mp4"
        ff("-v", "error", "-f", "lavfi", "-i", "testsrc2=size=240x160:rate=24:duration=2",
           "-c:v", "libx264", "-threads", 2, broll_file)
        broll = broll_file.relative_to(ROOT).as_posix()
        before = (digest(self.video), digest(broll_file))
        draft = self.draft(source)
        draft.update(captions="dynamic", graphics=[], clips=[
            {"source": source, "start": 0, "end": 1},
            {"source": broll, "start": 0, "end": 1, "audio": source, "audio_start": 1},
            {"source": source, "start": 0, "end": 1.3},
        ])
        with self.project.session() as project:
            self.ingest_words(project, source, [(.60, .73, "Boa"), (.86, 1.08, "fala.")])
            project.ingest(broll, "video", "small", None)
            project.brief(BRIEF)
            first = project.plan(draft)
            main, replay = first["caption_events"]
            self.assertNotEqual(main["caption_id"], replay["caption_id"])
            a, b, c = [clip["clip_id"] for clip in first["cuts"]]
            segments = project.state["plan"]["audio_segments"]
            self.assertEqual(segments[1]["source"], source)
            self.assertTrue(segments[1]["continuous_in"])
            self.assertEqual([ref["audio_id"] for ref in main["words"][1]["references"]], [a, b])
            caption = "/caption_events/" + main["caption_id"]
            replay_path = "/caption_events/" + replay["caption_id"]
            with self.assertRaisesRegex(EditError, "Tempos da legenda"):
                project.revise(self.revision(first, {"op": "replace", "path": caption + "/start_offset",
                                                    "value": -1}), "Tempo inválido")
            edited = project.revise(self.revision(first,
                {"op": "replace", "path": caption + "/text", "value": "Boa fala!"},
                {"op": "replace", "path": caption + "/start_offset", "value": -.05},
                {"op": "replace", "path": replay_path + "/suppressed", "value": True},
            ), "Corrigir pontuação, ajustar o tempo e suprimir repetição")
            self.assertAlmostEqual(edited["caption_events"][0]["start"], .55)
            self.assertEqual(edited["caption_events"][0]["words"], main["words"])
            self.assertTrue(edited["caption_events"][1]["suppressed"])
            path = project.work / "edited.ass"
            write_ass(project.state["plan"], path)
            self.assertIn("fala!", path.read_text(encoding="utf-8"))
            self.assertNotIn("fala.", path.read_text(encoding="utf-8"))
            reworked = project.revise(self.revision(edited,
                {"op": "replace", "path": f"/clips/{a}/end", "value": 1.2},
                {"op": "replace", "path": f"/clips/{b}/start", "value": .2},
                {"op": "replace", "path": f"/clips/{b}/audio_start", "value": 1.2},
                {"op": "move", "path": f"/clips/{c}", "before_clip_id": a},
            ), "Mover a repetição e ajustar a troca de imagem")
            self.assertEqual([clip["clip_id"] for clip in reworked["cuts"]], [c, a, b])
            suppressed, moved = reworked["caption_events"]
            self.assertEqual(suppressed["caption_id"], replay["caption_id"])
            self.assertTrue(suppressed["suppressed"])
            self.assertEqual(moved["caption_id"], main["caption_id"])
            self.assertEqual(moved["text"], "Boa fala!")
            self.assertAlmostEqual(moved["start"], .55 + 1.3013)
            self.assertEqual([ref["audio_id"] for ref in moved["words"][1]["references"]], [a])
            fallback = project.revise(self.revision(reworked, {"op": "replace", "path": caption + "/text",
                                                      "value": "Boa fala mesmo!"}), "Reescrever a legenda")
            self.assertEqual(fallback["caption_events"][1]["words"], moved["words"])
            write_ass(project.state["plan"], path)
            rendered = path.read_text(encoding="utf-8")
            self.assertIn("Boa fala mesmo!", rendered)
            self.assertNotIn(r"\1c", rendered)
            project.approve_plan(fallback["plan_id"], "Aprovação sintética do áudio contínuo")
            preview = project.preview()
            self.assertNotIn("blocked", preview, preview)
        self.assertEqual((digest(self.video), digest(broll_file)), before)

    def test_caption_crossing_removed_take_is_flagged(self):
        source = self.make_source(audio=True)
        draft = self.draft(source)
        draft.update(captions="phrases", graphics=[], clips=[
            {"source": source, "start": 0, "end": 1}, {"source": source, "start": 1, "end": 2},
        ])
        with self.project.session() as project:
            self.ingest_words(project, source, [(.65, .79, "Um"), (1.13, 1.3, "dois.")])
            project.brief(BRIEF)
            first = project.plan(draft)
            cue, = first["caption_events"]
            caption_id = cue["caption_id"]
            edited = project.revise(self.revision(first, {"op": "replace",
                "path": f"/caption_events/{caption_id}/text", "value": "Um e dois juntos."}), "Editar frase")
            cut_id = first["cuts"][1]["clip_id"]
            revised = project.revise(self.revision(edited, {"op": "remove", "path": f"/clips/{cut_id}"}),
                                     "Excluir a segunda fala")
            fragment, pending = revised["caption_events"]
            self.assertEqual(fragment["text"], "Um")
            self.assertEqual(pending["caption_id"], caption_id)
            self.assertEqual(pending["text"], "Um e dois juntos.")
            self.assertEqual(pending["status"], "needs_review")
            self.assertIsNone(pending["start"])
            self.assertEqual(revised["timeline_warnings"][0]["caption_id"], caption_id)
            path = project.work / "partial.ass"
            write_ass(project.state["plan"], path)
            self.assertIn("Um", path.read_text(encoding="utf-8"))
            self.assertNotIn("dois", path.read_text(encoding="utf-8"))

    def test_open_approved_schema_two_with_captions(self):
        source = self.make_source(audio=True)
        draft = self.draft(source)
        draft["captions"] = "dynamic"
        with self.project.session() as project:
            self.ingest_words(project, source, [(.45, .68, "Olá"), (.80, 1.1, "mundo.")])
            project.brief(BRIEF)
            plan = project.plan(draft)
            legacy = project.state
            modern_ass = project.work / "modern.ass"
            write_ass(legacy["plan"], modern_ass)
        legacy["plan"]["schema"] = 2
        del legacy["plan"]["audio_segments"]
        del legacy["plan"]["caption_events"]
        legacy_id = canonical_digest(legacy["plan"])
        legacy.update(plan_id=legacy_id, stage="plano_aprovado",
                      gate1={"id": legacy_id, "confirmation": "Plano schema 2 aprovado"})
        with sqlite3.connect(self.project.work / "state.sqlite3") as db:
            db.execute("UPDATE workflow SET data = ?", (json.dumps(legacy),))
        artifact = self.project.output / "edit_plan_v1.json"
        write(artifact, {"version": 1, "plan_id": legacy_id, **legacy["plan"]})
        previous = artifact.read_bytes()
        with Project(self.name).session() as project:
            current = project.summary()
            self.assertEqual(current["stage"], "plano_aprovado")
            self.assertEqual(current["cuts"], plan["cuts"])
            self.assertEqual(project.state["gate1"], legacy["gate1"])
            old_ass = project.work / "legacy.ass"
            write_ass(project.state["plan"], old_ass)
            self.assertEqual(old_ass.read_bytes(), modern_ass.read_bytes())
            event, = current["caption_events"]
            revised = project.revise(self.revision(current, {"op": "replace",
                "path": f"/caption_events/{event['caption_id']}/text", "value": "Olá, mundo!"}), "Pontuação")
            self.assertEqual(revised["caption_events"][0]["text"], "Olá, mundo!")
            self.assertEqual(revised["stage"], "aguarda_aprovacao_plano")
        self.assertEqual(artifact.read_bytes(), previous)


if __name__ == "__main__":
    unittest.main()
