"""Exercise both reading copies without network or media."""
import contextlib
import io
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

H = Path(__file__).resolve().parents[1] / "skills/history-series-director"
sys.path.insert(0, str(H / "scripts"))
import history


class ScriptTests(unittest.TestCase):
    def setUp(self):
        self.src = H / "references/example/plan.json"
        self.plan = history.read(self.src)
        self.shots = self.plan["chapters"][0]["shots"]

    def test_paragraphs(self):
        self.plan["chapters"][0]["title"] = "迁徙"
        self.shots[1].update(join_previous=True, direction="不送审", say="替读", caption="屏幕文字")
        history.episode(self.plan, None, [])
        lines = history.manuscript(self.plan)
        self.assertIn("## 迁徙", lines)
        self.assertIn(self.shots[0]["line"] + self.shots[1]["line"], lines)
        self.assertNotRegex("".join(lines), "不送审|替读|屏幕文字")

    def test_chapter_boundary_and_types(self):
        for index, value in [(0, True), (1, "false")]:
            self.shots[index]["join_previous"] = value
            with self.assertRaisesRegex(ValueError, "join_previous"):
                history.episode(self.plan, None, [])
            del self.shots[index]["join_previous"]

    def test_rate(self):
        self.plan["chapters"] = [{"shots": [{"line": "一二，三。2026"}]}]
        self.assertIn("3 个汉字", history.pace(self.plan, 180))
        self.assertIn("粗估 1 秒", history.pace(self.plan, 180))
        for rate in (0, -3, float("nan")):
            with self.assertRaises(ValueError):
                history.pace(self.plan, rate)

    def test_exports(self):
        with tempfile.TemporaryDirectory() as td, contextlib.redirect_stdout(io.StringIO()):
            doc, board = Path(td)/"doc.md", Path(td)/"board.md"
            args = ["history.py", "episode", str(self.src), "--manuscript", str(doc), "--report"]
            with patch("sys.argv", args + [str(doc)]), self.assertRaises(ValueError):
                history.main()
            with patch("sys.argv", args + [str(board)]):
                history.main()
                self.assertIn("依据与镜头索引", board.read_text())
                self.assertNotIn("依据与镜头索引", doc.read_text())
                with self.assertRaises(ValueError):
                    history.main()
