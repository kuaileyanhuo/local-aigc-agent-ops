"""Smoke and regression tests for the repository tools.

Run from the repository root:
    python -m unittest discover -s tests -v

Tests create everything inside temporary directories; they never touch the
repository's own files. Tests that need Pillow/FFmpeg are skipped when neither
is available. The junction test only runs on Windows with pwsh.
"""
import base64
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEMO = ROOT / "tools" / "asset-browser-demo"
INIT = ROOT / "tools" / "init_library.py"
LINK = ROOT / "tools" / "link-skills.ps1"
LINK_SH = ROOT / "tools" / "link-skills.sh"
REVIEW = ROOT / "tools" / "review_duplicates.py"

TINY_PNG = base64.b64decode(
    b"iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg=="
)


def have_pillow():
    try:
        from PIL import Image, features  # noqa: F401
        return features.check("webp")
    except Exception:
        return False


def have_ffmpeg():
    return bool(shutil.which("ffmpeg") and shutil.which("ffprobe"))


def run(args, **kwargs):
    return subprocess.run([sys.executable, "-X", "utf8", *map(str, args)],
                          capture_output=True, text=True, encoding="utf-8",
                          errors="replace", **kwargs)


def make_png(width=8, height=8, color=(200, 40, 40)):
    from PIL import Image
    img = Image.new("RGB", (width, height), color)
    return img


def save_png(path, color=(200, 40, 40)):
    path.parent.mkdir(parents=True, exist_ok=True)
    make_png(color=color).save(path)
    return path


class TestInitLibrary(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="ops-test-"))

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_create_and_refuse_existing(self):
        lib = self.tmp / "Vault"
        r = run([INIT, lib])
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        for name in ("asset-browser.html", "refresh_catalog.py", "refresh_catalog.cmd",
                     "README.md", "README.en.md"):
            self.assertTrue((lib / name).is_file(), name)
        for name in ("00-Inbox", "Characters", "Scenes", "Props", "Poses", "Video",
                     "Audio", "_meta/thumbs"):
            self.assertTrue((lib / name).is_dir(), name)
        self.assertEqual(json.loads((lib / "_meta/catalog_meta.json").read_text("utf-8")), [])
        r2 = run([INIT, lib])
        self.assertNotEqual(r2.returncode, 0)
        # Original files were not touched by the refused re-init.
        self.assertTrue((lib / "asset-browser.html").is_file())

    def test_refuse_inside_repository(self):
        r = run([INIT, ROOT / "_should_never_exist"])
        self.assertNotEqual(r.returncode, 0)
        self.assertFalse((ROOT / "_should_never_exist").exists())


@unittest.skipUnless(have_pillow() or have_ffmpeg(), "needs Pillow or FFmpeg for image thumbnails")
class TestAssetRefresh(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="ops-test-"))
        self.lib = self.tmp / "Vault"
        r = run([INIT, self.lib])
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.catalog = self.lib / "_meta/catalog.js"
        self.meta = self.lib / "_meta/catalog_meta.json"

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def refresh(self, *extra):
        r = run([self.lib / "refresh_catalog.py", *extra])
        text = self.catalog.read_text("utf-8") if self.catalog.exists() else ""
        data = json.loads(text.split("=", 1)[1].rstrip(";\n")) if text else None
        return r, data

    def test_incremental_and_verify(self):
        save_png(self.lib / "Characters" / "Alpha" / "alpha.png")
        r, data = self.refresh()
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertEqual(len(data["rows"]), 1)
        r2, _ = self.refresh()
        self.assertEqual(r2.returncode, 0)
        self.assertIn("Hashed / 重算 0", r2.stdout)
        self.assertIn("Decoded / 解码 0", r2.stdout)
        r3, _ = self.refresh("--verify")
        self.assertEqual(r3.returncode, 0)
        self.assertIn("Hashed / 重算 1", r3.stdout)

    def register(self, rel, **extra):
        import hashlib
        p = self.lib / rel
        item = {"rel": rel, "sha256": hashlib.sha256(p.read_bytes()).hexdigest(), **extra}
        self.meta.write_text(json.dumps([item], ensure_ascii=False), "utf-8")

    def test_overwrite_detected_and_no_abs_path(self):
        f = save_png(self.lib / "Characters" / "Beta" / "beta.png")
        self.refresh()
        self.register("Characters/Beta/beta.png")
        save_png(f, color=(10, 200, 10))  # overwrite in place
        r, data = self.refresh()
        self.assertEqual(r.returncode, 2)
        self.assertTrue(any("Content changed" in s for s in data["issues"]), data["issues"])
        self.assertNotIn(str(self.tmp), self.catalog.read_text("utf-8"))

    def test_duplicate_and_hash_filename(self):
        save_png(self.lib / "Characters" / "Beta" / "beta.png")
        shutil.copyfile(self.lib / "Characters/Beta/beta.png",
                        self.lib / "00-Inbox" / "dup.png")
        save_png(self.lib / "Props" / "has # and 中文.png", color=(1, 2, 3))
        r, data = self.refresh()
        self.assertEqual(r.returncode, 2)
        self.assertTrue(any("Duplicate / 同内容" in s for s in data["issues"]), data["issues"])
        rels = {row["rel"] for row in data["rows"]}
        self.assertIn("Props/has # and 中文.png", rels)
        html = (self.lib / "asset-browser.html").read_text("utf-8")
        self.assertIn("encodeURIComponent", html)

    def test_move_keeps_registration(self):
        f = save_png(self.lib / "Characters" / "Gamma" / "gamma.png")
        self.register("Characters/Gamma/gamma.png", title="Gamma sheet",
                      tags=["keep"], aliases=["old_gamma.png"], project="Demo")
        self.refresh()
        new = self.lib / "Props" / "gamma.png"
        new.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(f), str(new))
        r, data = self.refresh()
        self.assertEqual(r.returncode, 2)
        self.assertTrue(any("Confirm move" in s for s in data["issues"]), data["issues"])
        row = data["rows"][0]
        self.assertEqual(row["title"], "Gamma sheet")
        self.assertEqual(row["tags"], ["keep"])
        self.assertEqual(row["rel"], "Props/gamma.png")

    def test_bad_image_does_not_leak_path(self):
        (self.lib / "00-Inbox" / "broken.png").write_bytes(b"not an image")
        r, data = self.refresh()
        self.assertEqual(r.returncode, 2)
        self.assertTrue(data["issues"])
        self.assertNotIn(str(self.tmp), self.catalog.read_text("utf-8"))

    def test_hard_link_break_detected(self):
        if os.name != "nt":
            self.skipTest("hardlink check test is Windows-NTFS specific")
        f = save_png(self.lib / "Characters" / "Delta" / "delta.png", color=(9, 9, 9))
        legacy = self.tmp / "old_project" / "legacy.png"
        legacy.parent.mkdir(parents=True, exist_ok=True)
        os.link(f, legacy)
        self.register("Characters/Delta/delta.png", legacy_rel="../old_project/legacy.png")
        r, data = self.refresh()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        legacy.unlink()
        save_png(legacy, color=(9, 9, 9))  # same bytes, new inode -> broken link
        r, data = self.refresh()
        self.assertEqual(r.returncode, 2)
        self.assertTrue(any("Hard link changed" in s for s in data["issues"]), data["issues"])

    def test_demo_refuses_refresh(self):
        r = run([DEMO / "refresh_catalog.py"])
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("Read-only demo", r.stderr + r.stdout)


class TestReviewDuplicates(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="ops-test-"))
        self.a = self.tmp / "keep"
        self.b = self.tmp / "other"
        self.a.mkdir(); self.b.mkdir()

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_groups_aliases_and_link_count(self):
        (self.a / "one.bin").write_bytes(b"same-content")
        (self.b / "copy.bin").write_bytes(b"same-content")
        os.link(self.a / "one.bin", self.a / "same_file.bin")
        (self.b / "unique.bin").write_bytes(b"other")
        r = run([REVIEW, self.a, self.b])
        self.assertEqual(r.returncode, 0, r.stderr)
        data = json.loads(r.stdout)
        self.assertEqual(len(data["groups"]), 1)
        group = data["groups"][0]
        self.assertTrue(group["proposed_keep"].endswith("one.bin"))
        paths = [q["path"] for q in group["review"]]
        self.assertEqual(len(paths), 1)
        self.assertTrue(paths[0].endswith("copy.bin"))
        self.assertEqual(group["review"][0]["link_count"], 1)
        self.assertEqual(group["review"][0]["bytes"], len(b"same-content"))
        self.assertEqual(len(data["same_file_aliases"]), 1)
        self.assertTrue(data["same_file_aliases"][0]["path"].endswith("same_file.bin"))


@unittest.skipUnless(os.name == "nt" and shutil.which("pwsh"), "Windows + pwsh only")
class TestLinkSkills(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="ops-test-"))

    def tearDown(self):
        # Remove junctions first so rmtree does not walk shared content
        for p in list(self.tmp.rglob("*")):
            if p.is_dir() and (p.name == "skill1" or p.name == "skill2"):
                try:
                    if p.is_junction():
                        os.rmdir(p)
                except OSError:
                    pass
        shutil.rmtree(self.tmp, ignore_errors=True)

    def ps(self, *args):
        return subprocess.run(["pwsh", "-NoProfile", "-File", str(LINK), *args],
                              capture_output=True, text=True, encoding="utf-8",
                              errors="replace")

    def test_dryrun_link_verified_unlink_and_conflict(self):
        shared = self.tmp / "shared"
        for name in ("skill1", "skill2"):
            (shared / name).mkdir(parents=True)
            (shared / name / "SKILL.md").write_text("x", "utf-8")
        target_a = self.tmp / "agentA" / "skills"
        target_b = self.tmp / "agentB" / "skills"
        target_a.mkdir(parents=True); target_b.mkdir(parents=True)
        foreign = self.tmp / "foreign" / "skill1"
        foreign.mkdir(parents=True)
        (foreign / "SKILL.md").write_text("foreign", "utf-8")
        j = target_b / "skill1"
        subprocess.run(["cmd", "/c", "mklink", "/J", str(j), str(foreign)],
                       capture_output=True, check=True)

        r = self.ps("-SharedSkillsDir", str(shared), "-TargetSkillsDirs", str(target_a),
                    "-DryRun")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertIn("[DryRun][Link]", r.stdout)
        self.assertFalse((target_a / "skill1").exists())

        r = self.ps("-SharedSkillsDir", str(shared), "-TargetSkillsDirs", str(target_a))
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertIn("[Linked]", r.stdout)
        self.assertTrue((target_a / "skill1").is_junction())
        self.assertEqual((target_a / "skill1" / "SKILL.md").read_text("utf-8"), "x")

        r = self.ps("-SharedSkillsDir", str(shared), "-TargetSkillsDirs", str(target_a))
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertIn("[Verified]", r.stdout)

        # Foreign same-name junction is preserved as a conflict.
        r = self.ps("-SharedSkillsDir", str(shared), "-TargetSkillsDirs", str(target_b))
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertIn("[Conflict]", r.stdout)
        self.assertEqual((target_b / "skill1" / "SKILL.md").read_text("utf-8"), "foreign")
        self.assertTrue((target_b / "skill2").is_junction())

        # Unlink dry-run then real unlink keeps shared content intact.
        r = self.ps("-SharedSkillsDir", str(shared), "-TargetSkillsDirs", str(target_a),
                    "-Unlink", "-DryRun")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertIn("[DryRun][Unlink]", r.stdout)
        r = self.ps("-SharedSkillsDir", str(shared), "-TargetSkillsDirs", str(target_a),
                    "-Unlink")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertIn("[Unlinked]", r.stdout)
        self.assertFalse((target_a / "skill1").exists())
        self.assertEqual((shared / "skill1" / "SKILL.md").read_text("utf-8"), "x")
        # B's foreign skill1 must still exist after A's unlink.
        self.assertEqual((target_b / "skill1" / "SKILL.md").read_text("utf-8"), "foreign")


@unittest.skipUnless(os.name != "nt" and shutil.which("bash"), "POSIX + bash only")
class TestLinkSkillsSh(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="ops-test-sh-"))

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def sh(self, *args):
        return subprocess.run(["bash", str(LINK_SH), *args],
                              capture_output=True, text=True, encoding="utf-8",
                              errors="replace")

    def test_dryrun_link_verified_unlink_and_conflict(self):
        shared = self.tmp / "shared"
        for name in ("skill1", "skill2"):
            (shared / name).mkdir(parents=True)
            (shared / name / "SKILL.md").write_text("x", "utf-8")
        target_a = self.tmp / "agentA" / "skills"
        target_b = self.tmp / "agentB" / "skills"
        target_a.mkdir(parents=True); target_b.mkdir(parents=True)
        foreign = self.tmp / "foreign" / "skill1"
        foreign.mkdir(parents=True)
        (foreign / "SKILL.md").write_text("foreign", "utf-8")
        os.symlink(foreign, target_b / "skill1")

        r = self.sh("--shared", str(shared), "--target", str(target_a), "--dry-run")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertIn("[DryRun][Link]", r.stdout)
        self.assertFalse((target_a / "skill1").exists())

        r = self.sh("--shared", str(shared), "--target", str(target_a))
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertIn("[Linked]", r.stdout)
        self.assertTrue((target_a / "skill1").is_symlink())
        self.assertEqual((target_a / "skill1" / "SKILL.md").read_text("utf-8"), "x")

        r = self.sh("--shared", str(shared), "--target", str(target_a))
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertIn("[Verified]", r.stdout)

        r = self.sh("--shared", str(shared), "--target", str(target_b))
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertIn("[Conflict]", r.stdout)
        self.assertEqual((target_b / "skill1" / "SKILL.md").read_text("utf-8"), "foreign")
        self.assertTrue((target_b / "skill2").is_symlink())

        r = self.sh("--shared", str(shared), "--target", str(target_a), "--unlink", "--dry-run")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertIn("[DryRun][Unlink]", r.stdout)

        r = self.sh("--shared", str(shared), "--target", str(target_a), "--unlink")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertIn("[Unlinked]", r.stdout)
        self.assertFalse((target_a / "skill1").exists())
        self.assertEqual((shared / "skill1" / "SKILL.md").read_text("utf-8"), "x")


if __name__ == "__main__":
    unittest.main()