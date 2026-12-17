import json
import os
import subprocess
import sys
import tempfile
import unittest

SCRIPT = os.path.join(os.path.dirname(__file__), "..", "scripts", "changes.py")
DIFF = """diff --git a/a.py b/a.py
--- a/a.py
+++ b/a.py
@@ -1,2 +1,2 @@
-old one
+new one
 keep
@@ -8,1 +8,0 @@
-removed
"""


class ChangesTest(unittest.TestCase):
    def test_concept_rendering_and_invalid_refs(self):
        concepts = [
            {"title": "First", "summary": "First summary", "files": [
                {"path": "a.py", "hunks": [1]}, {"path": "missing.py", "hunks": [1]}]},
            {"title": "Second", "summary": "Second summary", "files": [
                {"path": "a.py", "hunks": [2, 99]}]},
        ]
        with tempfile.TemporaryDirectory() as d:
            diff = os.path.join(d, "pr.diff")
            source = os.path.join(d, "changes.json")
            with open(diff, "w") as f:
                f.write(DIFF)
            with open(source, "w") as f:
                json.dump(concepts, f)
            result = subprocess.run([sys.executable, "-I", SCRIPT, source, "--diff", diff],
                                    check=True, capture_output=True, text=True).stdout
        first, second = result.split("#### 2. Second", 1)
        self.assertIn("+new one", first)
        self.assertNotIn("-removed", first)
        self.assertIn("-removed", second)
        self.assertNotIn("+new one", second)
        self.assertNotIn("missing.py", result)
        self.assertNotIn("99", result)
        self.assertIn("#### 2. Second", result)
        # Unassigned hunks remain available in the external full diff.
        self.assertIn("-removed", DIFF)


if __name__ == "__main__":
    unittest.main()
