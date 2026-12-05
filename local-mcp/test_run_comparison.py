import unittest

from run_comparison import build_run_comparison


class RunComparisonTests(unittest.TestCase):
    def setUp(self):
        self.first = {'activity_id': 101, 'date': '2026-11-29', 'distance_m': 16000,
                      'pace_seconds_per_km': 360, 'user_session_effort': 7}
        self.second = {'activity_id': 102, 'date': '2026-11-22', 'distance_m': 16000,
                       'pace_seconds_per_km': 360, 'user_session_effort': 4}

    def test_equal_device_summary_with_two_ratings_describes_difference_without_diagnosis(self):
        result = build_run_comparison(self.first, self.second, 'ok')
        self.assertEqual(result['status'], 'rated_pair')
        self.assertEqual(result['cards'][0]['distance'], '16.0 km')
        self.assertEqual(result['cards'][0]['pace'], '6:00/km')
        self.assertEqual(result['cards'][0]['effort'], '7/10')
        self.assertIn('整堂课', result['explanation'])
        self.assertIn('无法确定原因', result['boundary'])
        self.assertNotIn('体能下降', result['explanation'])

    def test_missing_prior_rating_stays_unknown_even_with_today_fatigue(self):
        self.second['user_session_effort'] = None
        result = build_run_comparison(self.first, self.second, 'ok')
        self.assertEqual(result['status'], 'rating_missing')
        self.assertEqual(result['cards'][1]['effort'], '未记录')
        self.assertIn('下次长跑结束后', result['next_action'])

    def test_incomplete_sync_is_disclosed_and_missing_metrics_not_fabricated(self):
        self.second['pace_seconds_per_km'] = None
        result = build_run_comparison(self.first, self.second, 'partial')
        self.assertEqual(result['cards'][1]['pace'], '未提供')
        self.assertIn('同步不完整', result['boundary'])

    def test_same_activity_cannot_be_compared_to_itself(self):
        with self.assertRaises(ValueError):
            build_run_comparison(self.first, self.first, 'ok')


if __name__ == '__main__':
    unittest.main()
