import shutil
import unittest
from unittest.mock import patch
from uuid import uuid4

from agent.workflow import Project
from core.common import ROOT, EditError, digest, ff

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


if __name__ == "__main__":
    unittest.main()
