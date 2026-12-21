import tempfile
from pathlib import Path
from zipfile import ZipFile
import unittest
from skills.threadcarry.scripts.bundle import DOCS, check, pack


class HandoffTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name) / "对话"
        self.folder.mkdir()
        for name in DOCS:
            (self.folder / name).write_text("继续工作", encoding="utf8")

    def test_roundtrip(self):
        target = pack(self.folder)
        self.assertEqual(check(target), check(self.folder))
        with self.assertRaises(ValueError):
            pack(self.folder)

    def test_change(self):
        pack(self.folder)
        (self.folder / "MEMORY.md").write_text("changed")
        with self.assertRaises(ValueError):
            check(self.folder)

    def test_traversal(self):
        target = pack(self.folder)
        with ZipFile(target, "a") as archive:
            archive.writestr("files/../outside", "bad")
        with self.assertRaises(ValueError):
            check(target)

    def test_missing(self):
        (self.folder / "MEMORY.md").write_text("")
        with self.assertRaises(ValueError):
            pack(self.folder)

    def test_three_saves(self):
        initial = pack(self.folder)
        previous = initial
        for i in (2, 3):
            folder = self.folder.parent / str(i)
            folder.mkdir()
            for doc in DOCS:
                (folder / doc).write_text(f"decision {i} {doc}", encoding="utf8")
            previous = pack(folder, previous)
        result = check(previous)
        self.assertIn("继续工作", result["HISTORY.md"].decode())
        self.assertIn(b"decision 2 MEMORY.md", result["HISTORY.md"])
        self.assertNotIn(b"decision 2", result["RESUME.md"])
        self.assertIn(b"decision 3", result["RESUME.md"])
        self.assertEqual(check(initial)["MEMORY.md"].decode(), "继续工作")

    def test_sensitive_content(self):
        for token in ["sk-" + "a"*18, "password=" + "private", "密钥：" + "123456"]:
            (self.folder / "MEMORY.md").write_text(token, encoding="utf8")
            with self.assertRaises(ValueError) as e:
                pack(self.folder)
            self.assertNotIn(token, str(e.exception))
            self.assertFalse((self.folder / "MANIFEST.json").exists())

    def test_review(self):
        (self.folder / "files").mkdir()
        (self.folder / "files/a.bin").write_bytes(b"\x00")
        (self.folder / "MEMORY.md").write_text("demo@example.org")
        result = check(pack(self.folder))
        self.assertIn(b"unscanned", result["PRIVACY.md"])
        self.assertIn(b"contact", result["PRIVACY.md"])
        self.assertNotIn(b"demo@", result["PRIVACY.md"])

    def test_dangerous_name(self):
        (self.folder / "files").mkdir()
        (self.folder / "files/.env").write_text("example")
        with self.assertRaises(ValueError):
            pack(self.folder)

    def test_anchors(self):
        (self.folder / "MEMORY.md").write_text("[G1 active] offline")
        old = pack(self.folder)
        new = self.folder.parent / "next"
        new.mkdir()
        for name in DOCS:
            (new / name).write_text("new")
        with self.assertRaisesRegex(ValueError, "Missing active"):
            pack(new, old)
        (new / "MEMORY.md").write_text("[G1 active] online")
        with self.assertRaisesRegex(ValueError, "Changed active"):
            pack(new, old)
        (new / "MEMORY.md").write_text("[G1 superseded by G2] offline\n[G2 active] online")
        self.assertIn(b"offline", check(pack(new, old))["HISTORY.md"])

    def test_focus(self):
        from skills.threadcarry.scripts.bundle import focus
        content = b"[G1 active] No network\n[D1 superseded] CSV\n[V1 verified] Parser\n[T1 next] Unicode"
        self.assertEqual(focus(content), "ACTIVE G1 | No network\nVERIFIED V1 | Parser\nNEXT T1 | Unicode")
