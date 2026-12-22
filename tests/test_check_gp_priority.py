# SPDX-License-Identifier: GPL-2.0-or-later
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "check_gp_priority.py"


def run(po):
    with tempfile.TemporaryDirectory() as d:
        path = Path(d) / "ja.po"
        path.write_text(po, encoding="utf-8")
        r = subprocess.run([sys.executable, str(SCRIPT), str(path), "--json"],
                           capture_output=True, encoding="utf-8",
                           env={"PYTHONIOENCODING": "utf-8", **__import__("os").environ})
    return r.returncode, json.loads(r.stdout)


class CheckGpPriorityTest(unittest.TestCase):
    def test_changelog_entry(self):
        code, found = run('#. Found in changelog list item.\n#, gp-priority: low\n'
                          'msgid "TWEAK: x"\nmsgstr ""\n')
        self.assertEqual(code, 10)
        self.assertEqual(found[0]["msgid"], "TWEAK: x")
        self.assertEqual(found[0]["line"], 2)
        self.assertFalse(found[0]["translated"])

    def test_combined_flags_and_multiline_msgid(self):
        code, found = run('#, php-format, GP-Priority : LOW\n'
                          'msgid ""\n"a %s "\n"b"\nmsgstr "c %s"\n')
        self.assertEqual(code, 10)
        self.assertEqual(found[0]["msgid"], "a %s b")
        self.assertTrue(found[0]["translated"])

    def test_not_targets(self):
        code, found = run('#, gp-priority: low\nmsgid ""\nmsgstr "header"\n\n'
                          '#, gp-priority: high\nmsgid "a"\nmsgstr ""\n\n'
                          '#, gp-priority: low\n#~ msgid "old"\n#~ msgstr ""\n')
        self.assertEqual((code, found), (0, []))

    def test_missing_file(self):
        r = subprocess.run([sys.executable, str(SCRIPT), "no-such.po"],
                           capture_output=True)
        self.assertEqual(r.returncode, 2)


if __name__ == "__main__":
    unittest.main()
