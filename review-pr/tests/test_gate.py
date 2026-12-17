import json, os, subprocess, sys, tempfile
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


class RoundSchemaTests(unittest.TestCase):
    def review(self, **overrides):
        data = {
            'pr': 123, 'round': 1, 'kind': 'review', 'date': '2026-12-17',
            'head': 'abc123', 'session': 'session-123', 'short': 'A change',
            'summary': 'A factual summary.', 'agents': {'general': 'sonnet'},
            'not_verified': [], 'findings': [], 'review_summary': 'Looks good.',
        }
        data.update(overrides)
        return data

    def errors(self, **overrides):
        return gate.check_round_schema(self.review(**overrides))

    def test_clean_review_accepts_omitted_and_valid_gate(self):
        for tally in ('omitted', '0 checked, 0 pass, 0 fail, 0 schema errors',
                      {'checked': 0, 'failed': 0}):
            with self.subTest(tally=tally):
                data = self.review()
                if tally != 'omitted':
                    data['gate'] = tally
                self.assertEqual(gate.check_round_schema(data), [])

    def test_valid_round_variants(self):
        self.assertEqual(self.errors(is_self_pr=True, review_summary=''), [])
        self.assertEqual(self.errors(is_self_pr=True, review_summary=None), [])
        blocked = self.review(blocked='unattended run failed', head='', summary='',
                              agents='', review_summary='', findings=[])
        self.assertEqual(gate.check_round_schema(blocked), [])
        self.assertEqual(self.errors(agents={'inline': 'orchestrator (small diff)',
                                             'design': 'skipped (shallow)'}), [])
        recheck = self.review(kind='recheck', verdict='No new findings', unverified=[])
        self.assertEqual(gate.check_round_schema(recheck), [])

    def test_rejects_empty_required_text_and_bad_agent_metadata(self):
        for key, value in [('summary', ''), ('short', ''), ('head', ''),
                           ('agents', ''), ('agents', {}),
                           ('agents', {'general': ''}), ('not_verified', 'none')]:
            with self.subTest(key=key, value=value):
                self.assertTrue(self.errors(**{key: value}), f'{key}={value!r}')

    def test_rejects_invalid_pr_and_round_numbers(self):
        for key, value in [('pr', '123'), ('pr', 0), ('pr', True),
                           ('round', '1'), ('round', 0), ('round', False)]:
            with self.subTest(key=key, value=value):
                self.assertTrue(self.errors(**{key: value}), f'{key}={value!r}')

    def test_rejects_empty_or_malformed_gate(self):
        for value in ('', {}, [], {'checked': '0', 'failed': 0}):
            with self.subTest(value=value):
                self.assertTrue(self.errors(gate=value))

    def test_rejects_empty_review_summary_on_postable_review(self):
        self.assertTrue(self.errors(review_summary='  '))

    def test_rejects_findings_on_blocked_round_and_missing_recheck_verdict(self):
        finding = {'id': 'F1'}
        self.assertTrue(self.errors(blocked='could not gather', findings=[finding]))
        self.assertTrue(self.errors(kind='recheck', verdict=None))

    def test_rejects_malformed_optional_and_required_fields(self):
        for changes in [
            {'date': ''}, {'session': ''}, {'findings': {}},
            {'is_self_pr': 'false'}, {'gh_repo': ''}, {'review_summary': 3},
            {'gate': None, 'date': None}, {'unverified': 'none'},
        ]:
            with self.subTest(changes=changes):
                self.assertTrue(self.errors(**changes))

    def test_candidate_gate_tally_is_optional_but_validated_when_present(self):
        data = self.review()
        self.assertEqual(gate.check_round_schema(data), [])
        data['candidate_gate'] = {'checked': 1, 'passed': 1, 'failed': 0}
        self.assertEqual(gate.check_round_schema(data), [])
        for tally in ({'checked': True, 'passed': 1, 'failed': 0},
                      {'checked': 1, 'passed': '1', 'failed': 0},
                      {'checked': 1, 'passed': None, 'failed': 0}):
            with self.subTest(tally=tally):
                data['candidate_gate'] = tally
                self.assertTrue(gate.check_round_schema(data))


class CandidateGateCLITests(unittest.TestCase):
    DIFF = 'diff --git a/a.py b/a.py\n--- a/a.py\n+++ b/a.py\n@@ -1 +1 @@\n-old\n+new\n'

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = self.tmp.name
        self.diff = os.path.join(self.root, 'diff')
        self.head = os.path.join(self.root, 'head')
        os.mkdir(self.head)
        with open(self.diff, 'w') as f:
            f.write(self.DIFF)
        self.findings_path = os.path.join(self.root, 'findings.json')
        self.round_path = os.path.join(self.root, 'round.json')
        self.receipt_path = os.path.join(self.root, 'gate.json')
        self.write_json(self.findings_path, [])
        self.write_json(self.round_path, self.review())

    def write_json(self, path, value):
        with open(path, 'w') as f:
            json.dump(value, f)

    def review(self, **overrides):
        data = {
            'pr': 123, 'round': 1, 'kind': 'review', 'date': '2026-12-17',
            'head': 'abc123', 'session': 'session-123', 'short': 'A change',
            'summary': 'A factual summary.', 'agents': {'general': 'sonnet'},
            'not_verified': [], 'findings': [], 'review_summary': 'Looks good.',
        }
        data.update(overrides)
        return data

    def cli(self, path, *args):
        script = os.path.join(os.path.dirname(gate.__file__), 'gate.py')
        return subprocess.run([sys.executable, script, path, '--diff', self.diff,
                               '--head', self.head, *args], capture_output=True, text=True)

    def make_receipt(self, candidates=None):
        self.write_json(self.findings_path, candidates or [])
        result = self.cli(self.findings_path, '--out', self.receipt_path)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_review_requires_candidate_gate_unless_legacy(self):
        result = self.cli(self.round_path, '--validate-round')
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('--candidate-gate', result.stdout)
        legacy = self.cli(self.round_path, '--validate-round', '--allow-legacy')
        self.assertEqual(legacy.returncode, 0, legacy.stdout + legacy.stderr)

    def test_missing_empty_wrong_kind_and_stale_receipts_fail(self):
        result = self.cli(self.round_path, '--validate-round', '--candidate-gate', self.receipt_path)
        self.assertNotEqual(result.returncode, 0)
        for receipt in ({}, {'kind': 'other'}, {'kind': 'candidate_gate', 'diff_sha256': 'wrong',
                      'checked': 0, 'passed': 0, 'failed': 0, 'results': []}):
            with self.subTest(receipt=receipt):
                self.write_json(self.receipt_path, receipt)
                result = self.cli(self.round_path, '--validate-round', '--candidate-gate', self.receipt_path)
                self.assertNotEqual(result.returncode, 0)

    def test_receipt_with_zero_checked_cannot_cover_final_finding(self):
        finding = {'id': 'F1', 'file': 'a.py', 'line': 1, 'severity': 'minor',
                   'category': 'correctness', 'claim': 'claim', 'evidence': 'evidence',
                   'verdict': 'STANDS', 'da_reason': 'reason', 'overlap': 'none',
                   'post': 'new', 'agents': 'general', 'comment': 'comment',
                   'hunk': '@@ -1 +1 @@\n-old\n+new', 'code_context': 'context'}
        self.make_receipt([])
        self.write_json(self.round_path, self.review(findings=[finding]))
        result = self.cli(self.round_path, '--validate-round', '--candidate-gate', self.receipt_path)
        self.assertNotEqual(result.returncode, 0)

    def test_true_clean_and_all_dropped_rounds_pass(self):
        self.make_receipt([])
        with open(self.receipt_path) as f:
            receipt = json.load(f)
        self.assertEqual(receipt['version'], 1)
        self.assertEqual(receipt['kind'], 'candidate_gate')
        self.assertEqual((receipt['checked'], receipt['passed'], receipt['failed']), (0, 0, 0))
        self.assertEqual(receipt['schema_errors'], [])
        self.assertEqual(len(receipt['diff_sha256']), 64)
        self.assertEqual(len(receipt['candidates_sha256']), 64)
        result = self.cli(self.round_path, '--validate-round', '--candidate-gate', self.receipt_path)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.make_receipt([{}])
        result = self.cli(self.round_path, '--validate-round', '--candidate-gate', self.receipt_path)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_recheck_and_blocked_review_skip_candidate_receipt(self):
        self.write_json(self.round_path, self.review(kind='recheck', verdict='No new findings'))
        result = self.cli(self.round_path, '--validate-round')
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.write_json(self.round_path, self.review(blocked='unattended run failed', head='', summary='',
                                                    agents='', review_summary=''))
        result = self.cli(self.round_path, '--validate-round')
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

if __name__ == '__main__':
    unittest.main()
