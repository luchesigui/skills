import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts'))
import unittest
import gather

class GatherHelpersTests(unittest.TestCase):
    def test_thread_ownership_uses_root_and_skips_bots(self):
        threads = [
            {'path':'a.py','line':1,'comments':{'nodes':[{'databaseId':1,'author':{'login':'me'},'body':'mine'}]}},
            {'path':'b.py','line':2,'comments':{'nodes':[{'databaseId':2,'author':{'login':'peer'},'body':'root'},{'author':{'login':'me'},'body':'reply'}]}},
            {'path':'c.py','line':3,'comments':{'nodes':[{'author':{'login':'renovate[bot]'},'body':'bot'}]}},
        ]
        md, ours, peer = gather.build_existing_comments(threads, [], [], 'me')
        self.assertEqual((ours, peer), (1, 1))
        self.assertIn('## Our threads (1)', md)
        self.assertIn('## Other reviewers\' open threads (1)', md)
        self.assertNotIn('renovate[bot]', md)

    def test_changed_files_prefers_full_diff_and_falls_back(self):
        diff='diff --git a/z.py b/z.py\n--- a/z.py\n+++ b/z.py\n@@ -1 +1 @@\n-a\n+b\n'
        self.assertEqual(gather.changed_files(diff, [{'path':'truncated.py'}]), ['z.py'])
        self.assertEqual(gather.changed_files('', [{'path':'fallback.py'}]), ['fallback.py'])

    def test_extract_design_keywords_only_uses_supplied_ui_files(self):
        out = gather.extract_design_keywords('/nonexistent', ['src/CheckoutPage.tsx'])
        self.assertIn('Checkout Page', out)
        self.assertNotIn('README', out)

    def test_extract_designs_includes_review_bodies(self):
        url='https://www.figma.com/design/AbC123/example?node-id=1-2'
        out=gather.extract_designs({}, [], [], [{'body': 'Design '+url}])
        self.assertIn(url, out)
        self.assertIn('node_id: `1:2`', out)

    def test_stale_worktree_predicate_excludes_main_and_current(self):
        self.assertTrue(gather.is_stale_worktree('/tmp/review-123/head', '/repo', '/target/head'))
        self.assertTrue(gather.is_stale_worktree('/tmp/review-pr/old/head', '/repo', '/target/head'))
        self.assertFalse(gather.is_stale_worktree('/repo', '/repo', '/target/head'))
        self.assertFalse(gather.is_stale_worktree('/target/head', '/repo', '/target/head'))
        self.assertFalse(gather.is_stale_worktree('/tmp/ordinary/head', '/repo', '/target/head'))

if __name__ == '__main__':
    unittest.main()
