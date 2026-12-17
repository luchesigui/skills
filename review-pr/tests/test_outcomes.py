import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts'))
import outcomes


class OutcomesHelpersTests(unittest.TestCase):
    def test_matching_helpers(self):
        self.assertEqual(outcomes.norm_text(' Fix\nTHIS  '), 'fix this')
        self.assertEqual(outcomes.similarity('same text', ' SAME\ntext '), 1.0)
        self.assertEqual(outcomes.code_tokens('use `abc` and `xy` and `long_token`'), {'abc', ' and '})
        self.assertEqual(outcomes.agent_names({'agents': 'Alpha role, BETA'}), ['alpha', 'beta'])
        self.assertEqual(outcomes.agent_names({}), ['unknown'])

    def test_aggregation_and_used_rate(self):
        agg = {'by_agent': {}, 'by_category': {}}
        outcomes.aggregate_outcome(agg, {'agents': ['a', 'b'], 'category': 'bug', 'outcome': 'posted'})
        outcomes.aggregate_outcome(agg, {'agents': ['a'], 'category': 'bug', 'outcome': 'pending'})
        outcomes.aggregate_outcome(agg, {'agents': ['a'], 'category': 'bug', 'outcome': 'self-pr'})
        outcomes.finish_aggregates(agg)
        self.assertEqual(agg['by_agent']['a'], {'drafted': 2, 'posted': 1, 'rewritten': 0, 'not posted': 0, 'pending': 1, 'used_rate': 1.0})
        self.assertEqual(agg['by_agent']['b']['drafted'], 1)
        self.assertEqual(agg['by_category']['bug']['drafted'], 2)
        self.assertIsNone(agg['by_category']['bug']['used_rate'] if agg['by_category']['bug']['posted'] == 0 else None)

    def test_invalid_timestamp(self):
        self.assertIsNone(outcomes.parse_ts('not-a-date'))
        self.assertEqual(outcomes.parse_ts(None), None)


if __name__ == '__main__':
    unittest.main()
