import ast
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import lab


class NotesTest(unittest.TestCase):
    def setUp(self):
        self.files = lab.layouts()

    def test_only_indexes_differ(self):
        self.assertEqual(set(self.files["C"]) - set(self.files["B"]), set(lab.MAPS))
        for path, body in self.files["B"].items():
            self.assertEqual(body, self.files["C"][path])

    def test_all_functions_match(self):
        def functions(version):
            return sorted(ast.dump(node) for path, body in self.files[version].items()
                          if path.endswith(".py") for node in ast.parse(body).body
                          if isinstance(node, ast.FunctionDef))

        self.assertEqual(functions("A"), functions("B"))
        self.assertEqual(functions("B"), functions("C"))

    def test_two_definitions_and_one_export(self):
        for v, files in self.files.items():
            hits = list(lab.definitions(files, "normalize_name"))
            self.assertEqual(len(hits), 2)
            target = "export.py" if v == "A" else "export/filename.py"
            answers = [p for p, _, code in hits if '"_".join(words)' in code]
            self.assertEqual(answers, [target])
            self.assertIn(target, lab.READS[v])

    def test_clip_title_is_outside_export(self):
        for files in self.files.values():
            self.assertEqual([p for p, _, _ in lab.definitions(files, "clip_title")], ["text.py"])
            self.assertFalse(list(lab.definitions(files, "unknown")))

    def test_indexes_link_to_real_files(self):
        for path in lab.MAPS:
            links = re.findall(r"\]\(([^)]+)\)", self.files["C"][path])
            self.assertTrue(links)
            for link in links:
                self.assertIn((Path(path).parent / link).as_posix(), self.files["C"])

    def test_clean_workspaces_and_behavior(self):
        checks = """
from app import export_note, preview
assert export_note("My Note", "one\\ntwo", ["Work", "work"]) == (
    "My_Note.md", "# My Note\\n\\none\\n\\ntwo\\n\\n#work\\n"
)
assert export_note("   ", "") == ("untitled.md", "# Untitled\\n")
assert preview("My_Note.md", "") == "My Note"
assert preview("x.md", "# " + "a"*25) == "a"*23 + "…"
assert preview("x.md", "# " + "a"*24) == "a"*24
"""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "trial"
            with patch("lab.tempfile.mkdtemp", return_value=str(root)):
                self.assertEqual(lab.prepare(), root)
            for v, files in self.files.items():
                with self.subTest(version=v):
                    folder = root / v
                    written = {p.relative_to(folder).as_posix() for p in folder.rglob("*") if p.is_file()}
                    self.assertEqual(written, set(files))
                    subprocess.run([sys.executable, "-B", "-c", checks], cwd=folder, check=True)


if __name__ == "__main__":
    unittest.main()
