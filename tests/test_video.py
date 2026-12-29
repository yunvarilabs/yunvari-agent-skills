"""The video scripts, run on material that is generated here. Needs FFmpeg, NumPy, OpenCV and Pillow."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
try:
    import cv2
    import numpy as np
    import PIL  # noqa: F401
    READY = bool(shutil.which("ffmpeg") and shutil.which("ffprobe"))
except ImportError:
    READY = False
V = Path(__file__).resolve().parent.parent / "skills/video-production"
RIG = V / "animation/character-animation-2d/examples"


def run(script, *a):
    r = subprocess.run([sys.executable, "-B", "-X", "utf8", str(V / script), *map(str, a)], capture_output=True, text=True, encoding="utf-8", errors="replace")
    return r.returncode, r.stdout + r.stderr


def ff(*a):
    subprocess.run(["ffmpeg", "-y", "-v", "error", *map(str, a)], check=True)


@unittest.skipUnless(READY, "FFmpeg, NumPy, OpenCV or Pillow is missing")
class Video(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory(prefix="yas görsel ")
        self.d = Path(self.t.name)

    def tearDown(self):
        self.t.cleanup()

    def picture(self, w, h, seed):
        r = np.random.default_rng(seed)
        im = cv2.resize(r.integers(0, 255, (9, 16, 3), np.uint8), (w, h), interpolation=cv2.INTER_CUBIC)
        for _ in range(60):
            p = (int(r.integers(0, w)), int(r.integers(0, h)))
            cv2.circle(im, p, int(r.integers(4, max(5, h // 12))), [int(c) for c in r.integers(0, 255, 3)], -1, cv2.LINE_AA)
        return im

    def save(self, name, im):
        cv2.imencode(".png", im)[1].tofile(str(self.d / name))
        return self.d / name

    def speech(self, name, parts=((.0, 1.0), (1.4, 1.2)), total=3.0):
        """Syllable-like noise bursts with pauses between them."""
        n = int(total * 48000)
        t, x = np.arange(n) / 48000, np.zeros(n)
        for a, d in parts:
            m = (t >= a) & (t < a + d)
            x[m] = (np.sin(2 * np.pi * 180 * t[m]) + .5 * np.sin(2 * np.pi * 900 * t[m])) * (.15 + .25 * np.abs(np.sin(2 * np.pi * 3 * (t[m] - a))))
        (self.d / "raw").write_bytes(x.astype("<f4").tobytes())
        ff("-f", "f32le", "-ar", 48000, "-ac", 1, "-i", self.d / "raw", self.d / name)
        return self.d / name

    def test_grid(self):
        A = "photoreal/image-grid-splitter/scripts/split_grid.py"
        cells = [self.picture(320, 180, i) for i in range(9)]
        X, grid = [0, 331, 650, 960], np.zeros((540, 960, 3), np.uint8)       # uneven columns: equal division would cut wrongly
        for i, c in enumerate(cells):
            r, k = divmod(i, 3)
            grid[r * 180:(r + 1) * 180, X[k]:X[k + 1]] = cv2.resize(c, (X[k + 1] - X[k], 180))
        g = self.save("grid.png", grid)
        code, out = run(A, g, self.d / "out", "--rows", 3, "--cols", 3)
        self.assertEqual(code, 0, out)
        rep = json.loads((self.d / "out/grid_report.json").read_text("utf-8"))
        self.assertEqual(rep["borders"]["vertical"], ["seam", "seam"])
        self.assertLessEqual(abs(rep["cells"][1]["box"][0] - 331), 3)
        self.assertEqual(len(list((self.d / "out").glob("cell_*.png"))), 9)
        self.assertIn("already exist", run(A, g, self.d / "out", "--rows", 3, "--cols", 3)[1])
        self.assertIn("would stretch", run(A, g, self.d / "o2", "--rows", 3, "--cols", 3, "--size", "100x100")[1])

    def test_camera(self):
        A = "photoreal/cinematic-camera-motion/scripts/camera_move.py"
        im = self.save("s.png", self.picture(1600, 900, 5))
        for move in ("slow_push", "pull_out", "pan_left", "tilt_up", "ken_burns", "handheld"):
            out = self.d / f"{move}.mp4"
            code, log = run(A, im, out, "--move", move, "--seconds", 1, "--size", "640x360", "--focus", ".9,.1")
            self.assertEqual(code, 0, log)
            self.assertNotIn("black edge", log)
            c = cv2.VideoCapture(str(out))
            frames = []
            while (f := c.read())[0]:
                frames.append(cv2.cvtColor(f[1], cv2.COLOR_BGR2GRAY).astype(np.float32))
            c.release()
            self.assertEqual(len(frames), 30)
            if move == "pan_left":                                             # speed changes softly: no stall, no jump
                s = np.array([cv2.phaseCorrelate(a, b, cv2.createHanningWindow((640, 360), cv2.CV_32F))[0][0] for a, b in zip(frames, frames[1:])])
                self.assertGreater(abs(s.sum()), 60)
                self.assertLess(np.abs(np.diff(s)).max(), 1.2)

    def test_parallax(self):
        A = "photoreal/cinematic-camera-motion/scripts/camera_move.py"
        far = self.save("far.png", self.picture(960, 540, 1))
        near = np.zeros((540, 960, 4), np.uint8)
        cv2.circle(near, (480, 300), 120, (30, 60, 220, 255), -1, cv2.LINE_AA)
        near = self.save("near.png", near)
        code, log = run(A, self.d / "p.mp4", "--move", "parallax", "--layer", f"{far}:0", "--layer", f"{near}:1", "--seconds", 1, "--size", "640x360")
        self.assertEqual(code, 0, log)
        self.assertIn("transparent holes", run(A, self.d / "q.mp4", "--move", "parallax", "--layer", f"{near}:0", "--layer", f"{far}:1")[1])

    def test_mix_and_measure(self):
        A = "core/audio-mixing/scripts/mix_audio.py"
        sp = self.speech("v.wav", ((.2, 2), (3, 2.5)), 6)
        ff("-f", "lavfi", "-i", "anoisesrc=color=pink:amplitude=0.4:duration=3", self.d / "m.wav")
        ff("-f", "lavfi", "-i", "sine=600:duration=0.2", self.d / "e.wav")
        code, out = run(A, "mix", "--speech", sp, "--music", self.d / "m.wav", "--effect", f"{self.d / 'e.wav'}@2.5@-10", "--out", self.d / "mix.wav", "--credits", "generated")
        self.assertEqual(code, 0, out)
        r = json.loads((self.d / "mix_audio_report.json").read_text("utf-8"))
        self.assertAlmostEqual(r["result"]["lufs"], -15, delta=1)
        self.assertLessEqual(r["result"]["true_peak_dbtp"], -1.3)
        self.assertAlmostEqual(r["music_below_speech_db"], 16, delta=1.5)
        self.assertAlmostEqual(r["result"]["seconds"], 6, delta=.05)

    def test_subtitles(self):
        A = "core/subtitle-sync/scripts/subtitles.py"
        self.speech("a.wav")
        text = "Kapıyı açtı, içeride kimse yoktu. Ama masanın üstünde iki bardak çay, hâlâ sıcak, onu bekliyordu; biri de kendi bardağıydı."
        w = [{"w": x, "start": round(.2 * i, 2), "end": round(.2 * i + .15, 2)} for i, x in enumerate(text.split())]
        (self.d / "w.json").write_text(json.dumps({"words": w}), "utf-8")
        (self.d / "plan.json").write_text(json.dumps([{"audio": "a.wav", "text": text.split(".")[0] + ".", "start": 1.0}, {"audio": "a.wav", "text": "Kimse var mı?"}]), "utf-8")
        for extra in ([], ["--vertical"]):
            code, out = run(A, "make", self.d / "plan.json", "--out", self.d / "s", *extra)
            self.assertEqual(code, 0, out)
        srt = (self.d / "s.srt").read_text("utf-8")
        self.assertIn("00:00:01,000 -->", srt)
        self.assertIn("00:00:04,000 -->", srt)
        (self.d / "bad.srt").write_text("1\n00:00:00,000 --> 00:00:02,000\n" + "uzun " * 60 + "\n\n2\n00:00:01,000 --> 00:00:03,000\nb\n", "utf-8")
        code, out = run(A, "check", self.d / "bad.srt")
        self.assertEqual(code, 1)
        for x in ("overlaps", "safe area", "too fast"):
            self.assertIn(x, out)
        (self.d / "late.srt").write_text("1\n00:00:01,000 --> 00:00:03,000\nKapıyı açtı, içeride kimse yoktu.\n", "utf-8")
        self.assertIn("+1.00 s away", run(A, "check", self.d / "late.srt", "--words", self.d / "w.json")[1])

    def make_video(self, name, size="640x360", vf="null", audio=True):
        im = self.save("scene.png", self.picture(1280, 720, 3))
        run("photoreal/cinematic-camera-motion/scripts/camera_move.py", im, self.d / "c.mp4", "--move", "push_in", "--seconds", 4, "--size", "640x360", "--overwrite")
        self.speech("v.wav", ((0, 4),), 4)
        a = ["-i", self.d / "v.wav", "-af", "loudnorm=I=-15:TP=-2", "-ar", 48000, "-c:a", "aac"] if audio else []
        ff("-i", self.d / "c.mp4", *a, "-vf", f"{vf},scale={size.replace('x', ':')}", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-t", 4, self.d / name)
        return self.d / name

    def test_quality(self):
        A = "core/video-quality-control/scripts/check_video.py"
        v = self.make_video("ok.mp4")
        (self.d / "plan.json").write_text(json.dumps([{"start": 0, "end": 4, "image": "scene.png"}]), "utf-8")
        (self.d / "a.srt").write_text("1\n00:00:00,500 --> 00:00:02,500\nMerhaba\n", "utf-8")
        args = ["--size", "640x360", "--seconds", 4, "--scenes", self.d / "plan.json", "--srt", self.d / "a.srt", "--lufs=-19,-12"]
        code, out = run(A, v, *args)
        self.assertEqual(code, 0, out)
        self.assertIn("RESULT: PASS", out)
        b = self.make_video("bad.mp4", vf="drawbox=enable='between(t,0.8,1.3)':color=black:t=fill", audio=False)
        self.save("scene.png", self.picture(1280, 720, 99))                    # the plan now names another picture
        code, out = run(A, b, *args)
        self.assertEqual(code, 1)
        for x in ("NO AUDIO", "CHECK Black frames", "CHECK Missing scenes"):
            self.assertIn(x, out)
        (self.d / "broken.mp4").write_bytes(v.read_bytes()[:3000])
        self.assertEqual(run(A, self.d / "broken.mp4")[0], 1)

    def test_short(self):
        A = "core/shorts-optimization/scripts/check_short.py"
        code, out = run(A, self.make_video("s.mp4", audio=False))
        self.assertEqual(code, 0, out)
        self.assertIn("no audio track", out)
        self.assertIn("should be 1080x1920", out)

    def test_character(self):
        A = "animation/character-animation-2d/scripts/animate.py"
        self.assertEqual(run(A, "check", RIG / "rig.json")[0], 0, run(A, "check", RIG / "rig.json")[1])
        sp = self.speech("v.wav")
        code, out = run(A, "lipsync", sp, "--out", self.d / "m.json")
        self.assertEqual(code, 0, out)
        m = json.loads((self.d / "m.json").read_text())["shapes"]
        self.assertEqual({*m[33:41]}, {"rest"})                                # the pause
        self.assertTrue({*m[3:28]} & {"A", "O", "E"})
        self.assertEqual({*m[-8:]}, {"rest"})
        code, out = run(A, "render", RIG / "rig.json", self.d / "o.mp4", "--audio", sp, "--motion", RIG / "motion.json")
        self.assertEqual(code, 0, out)
        r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,nb_frames", "-of", "csv=p=0", str(self.d / "o.mp4")], capture_output=True, text=True).stdout
        self.assertIn("video,90", r)
        self.assertIn("audio", r)
        bad = json.loads((RIG / "rig.json").read_text())
        bad["parts"][3]["parent"] = "mouth"
        bad["parts"][1]["image"] = "none.png"
        shutil.copytree(RIG, self.d / "rig")
        (self.d / "rig/rig.json").write_text(json.dumps(bad))
        code, out = run(A, "check", self.d / "rig/rig.json")
        self.assertEqual(code, 1)
        self.assertIn("forms a loop", out)
        self.assertIn("missing", out)

    def test_script_comparison(self):
        sys.path.insert(0, str(V / "core/speech-transcription/scripts"))
        import transcribe
        W = [{"w": w, "start": i, "end": i + 1} for i, w in enumerate("Bin dokuz yüz seksen beş yazında İstanbul'a geldik".split())]
        self.assertEqual(transcribe.compare("1985 yazında İstanbul'a geldik.", W)["differences"], [])
        r = transcribe.compare("1985 yazında annemle İstanbul'a geldik.", W)
        self.assertEqual([(d["kind"], d["script"]) for d in r["differences"]], [("missing", "annemle")])

    @unittest.skipUnless(os.environ.get("YAS_FACE_MODELS"), "set YAS_FACE_MODELS to test the face check")
    def test_faces_model_loading(self):
        (self.d / "ref").mkdir()
        self.save("ref/K01.png", self.picture(320, 320, 1))
        self.assertIn("no usable reference face", run("photoreal/character-consistency/scripts/check_characters.py", "--ref", self.d / "ref", "--scenes", self.d / "ref", "--out", self.d / "r")[1])


if __name__ == "__main__":
    unittest.main()
