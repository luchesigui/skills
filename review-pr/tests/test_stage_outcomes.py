import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts'))
import unittest
import stage

class StageHelpersTests(unittest.TestCase):
    def test_build_payload(self):
        findings=[{'file':'a.py','line':8,'start_line':6,'comment':'fix'},{'file':'b.py','line':2,'comment':'note'}]
        self.assertEqual(stage.build_payload(findings,'abc','summary',post=True), {'commit_id':'abc','comments':[{'path':'a.py','line':8,'side':'RIGHT','body':'fix','start_line':6,'start_side':'RIGHT'},{'path':'b.py','line':2,'side':'RIGHT','body':'note'}],'body':'summary','event':'COMMENT'})

    def test_select_findings(self):
        fs=[{'id':'a'},{'id':'b'}]
        self.assertEqual(stage.select_findings(fs,['b'],[]), ([fs[1]], []))
        picked, errors=stage.select_findings(fs,['missing'],[])
        self.assertIsNone(picked)
        self.assertIn('unknown finding ids', errors[0])

    def test_stageable_errors(self):
        errors=stage.stageable_errors([{'id':'x','post':'reply to #2'}])
        self.assertEqual(len(errors),2)
        self.assertIn('no file and line',errors[0])
        self.assertIn('drafted as a reply',errors[1])

    def test_moved_hunk_warnings(self):
        finding={'id':'x','file':'a.py','line':2,'hunk':'old hunk'}
        diff='diff --git a/a.py b/a.py\n--- a/a.py\n+++ b/a.py\n@@ -1 +1 @@\n-a\n+b\n'
        self.assertEqual(len(stage.moved_hunk_warnings([finding],diff)),1)
        finding['hunk']=stage.gate.extract_hunk(stage.gate.parse_diff(diff)[2],'a.py',2)
        self.assertEqual(stage.moved_hunk_warnings([finding],diff),[])

    def test_staged_review_existing_pending_and_submitted_refused(self):
        for state in ('PENDING', 'COMMENTED'):
            reason=stage.staged_review_error({'review_id':17,'url':'old'}, lambda _: ({'state':state,'html_url':'https://example/review'}, None))
            self.assertIn(state, reason)
            self.assertIn('https://example/review', reason)

    def test_staged_review_deleted_allows_restage(self):
        self.assertIsNone(stage.staged_review_error({'review_id':17}, lambda _: (None, None)))

    def test_staged_review_without_id_or_lookup_error_refuses(self):
        self.assertIn('no usable review id', stage.staged_review_error({'url':'old'}, lambda _: self.fail('lookup should not run')))
        self.assertIn('refusing', stage.staged_review_error({'review_id':17}, lambda _: (None, 'HTTP 401')))

if __name__ == '__main__':
    unittest.main()
