import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts'))
import unittest
import gate

class ParseDiffTests(unittest.TestCase):
    def test_quoted_paths_spaces_unicode_rename_delete(self):
        diff = '''diff --git "a/space name.py" "b/space name.py"
similarity index 100%
rename from "space name.py"
rename to "space name.py"
--- "a/space name.py"
+++ "b/space name.py"
@@ -1 +1 @@
-old
+new
diff --git "a/old ü.py" /dev/null
deleted file mode 100644
--- "a/old ü.py"
+++ /dev/null
'''
        parsed, deleted, _ = gate.parse_diff(diff)
        self.assertEqual(set(parsed), {'space name.py'})
        self.assertEqual(deleted, {'old ü.py'})

if __name__ == '__main__':
    unittest.main()
