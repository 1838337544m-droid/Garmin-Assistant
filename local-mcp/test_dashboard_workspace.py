import json
import tempfile
import threading
from datetime import date, timedelta
from pathlib import Path
import unittest
from urllib.error import HTTPError
from urllib.request import Request, urlopen
from unittest.mock import patch

from dashboard import make_server
from athlete_profile import load_profile, save_profile
from dashboard_history import save_latest
from sync import local_today
from training import TrainingWorkflow


class Store:
    def __init__(self):
        self.load_calls = []
        self.sync_calls = 0
        yesterday = (date.fromisoformat(local_today()) - timedelta(days=1)).isoformat()
        self.activities = [
            {'activityId': 1, 'startTimeLocal': yesterday + ' 06:00:00',
             'activityType': {'typeKey': 'running'}, 'distance': 5000, 'duration': 1800,
             'averageHR': 145},
        ]

    def load(self, start, end):
        self.load_calls.append((start, end))
        return {'daily_summaries': [], 'sleep_summaries': [], 'hrv_summaries': [],
                'steps': [], 'stress': [], 'body_battery': [],
                'activities': self.activities}

    def latest(self):
        return {'status': 'ok', 'fetched_at': '2026-11-30T04:00:00+00:00'}


class Workflow:
    def __init__(self):
        self.store = Store()
        self.assess_calls = []

    def assess_session(self, sport, **kwargs):
        self.assess_calls.append((sport, kwargs))
        return {'session_sport': sport, 'primary_sport': 'running', 'goal': kwargs['goal_override'],
                'recommendation': '合成测试结果', 'metrics': {}, 'missing': []}

    def sync(self, days=93):
        self.store.sync_calls += 1
        return {'status': 'ok', 'days': days, 'requests': 8}


class DashboardWorkspaceRouteTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.workflow = Workflow()
        self.server, self.url = make_server(self.workflow, self.temp.name)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.root = self.url.split('/?')[0]
        self.token = self.url.split('key=')[1]
        self.headers = {'X-Dashboard-Key': self.token, 'Content-Type': 'application/json'}

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join()
        self.temp.cleanup()

    def get_json(self, path):
        return json.load(urlopen(Request(self.root + path, headers=self.headers)))

    def post_json(self, path, body):
        request = Request(self.root + path, data=json.dumps(body).encode(), headers=self.headers)
        return json.load(urlopen(request))

    def test_workspace_get_uses_local_90_day_history_without_sync_and_requires_token(self):
        with self.assertRaises(HTTPError) as denied:
            urlopen(self.root + '/workspace')
        self.assertEqual(denied.exception.code, 403)
        data = self.get_json('/workspace')
        self.assertEqual(data['sports']['running']['count'], 1)
        expected_start = (date.fromisoformat(local_today()) - timedelta(days=89)).isoformat()
        self.assertEqual(data['coverage']['start_date'], expected_start)
        self.assertEqual(self.workflow.store.sync_calls, 0)
        self.assertEqual(len(self.workflow.store.load_calls), 1)

    def test_dashboard_serves_local_multisport_workspace_with_first_use_path(self):
        from urllib.request import urlopen
        html = urlopen(self.url).read().decode('utf-8')
        self.assertIn('id="page-sports"', html)
        self.assertIn('id="page-profile"', html)
        self.assertIn('id="page-decision"', html)
        self.assertIn('首次使用 · 4 步开始', html)
        self.assertIn('近期赛事计划', html)
        self.assertIn('同步近 90 天', html)
        self.assertIn('不自动同步', html)
        self.assertNotIn('<iframe', html)
        self.assertNotIn('src="http', html)

    def test_run_comparison_uses_saved_session_effort_and_displays_source_boundaries(self):
        day = (date.fromisoformat(local_today()) - timedelta(days=1)).isoformat()
        self.workflow.store.activities = [
            {'activityId': 101, 'startTimeLocal': day + ' 06:00:00',
             'activityType': {'typeKey': 'running'}, 'distance': 16000, 'duration': 5760},
            {'activityId': 102, 'startTimeLocal': day + ' 07:00:00',
             'activityType': {'typeKey': 'running'}, 'distance': 16000, 'duration': 5760},
        ]
        self.post_json('/workspace', {'preferences': {'run_session_effort': {'101': 7}}})
        result = self.post_json('/run-comparison', {'first_id': 101, 'second_id': 102})
        self.assertEqual(result['status'], 'rating_missing')
        self.assertEqual(result['cards'][0]['effort'], '7/10')
        self.assertEqual(result['cards'][1]['effort'], '未记录')
        self.assertIn('疲劳评分不能替代', result['explanation'])
        self.assertIn('无法确定原因', result['boundary'])
        html = urlopen(self.url).read().decode('utf-8')
        self.assertIn('两次长跑对比', html)
        self.assertIn('data-run-comparison', html)

    def test_run_comparison_rejects_same_or_unknown_activity(self):
        for body in ({'first_id': 1, 'second_id': 1},
                     {'first_id': 1, 'second_id': 99999}):
            request = Request(self.root + '/run-comparison',
                              data=json.dumps(body).encode(), headers=self.headers)
            with self.assertRaises(HTTPError) as error:
                urlopen(request)
            self.assertEqual(error.exception.code, 400)

    def test_workspace_rejects_wrong_host_origin_and_malformed_payload(self):
        with self.assertRaises(HTTPError) as wrong_host:
            urlopen(Request(self.root + '/workspace', headers={
                **self.headers, 'Host': 'example.invalid'}))
        self.assertEqual(wrong_host.exception.code, 403)
        with self.assertRaises(HTTPError) as wrong_origin:
            urlopen(Request(self.root + '/workspace', headers={
                **self.headers, 'Origin': 'https://example.invalid'}))
        self.assertEqual(wrong_origin.exception.code, 403)
        request = Request(self.root + '/workspace', data=b'{broken',
                          headers=self.headers)
        with self.assertRaises(HTTPError) as malformed:
            urlopen(request)
        self.assertEqual(malformed.exception.code, 400)

    def test_explicit_sync_route_requests_90_days(self):
        result = self.post_json('/sync', {})
        self.assertEqual(result['sync']['status'], 'ok')
        self.assertEqual(result['sync']['days'], 93)
        self.assertEqual(self.workflow.store.sync_calls, 1)

    def test_corrupt_preferences_are_not_overwritten_on_dashboard_read(self):
        path = Path(self.temp.name) / 'workspace-preferences.json'
        path.write_text('{broken', encoding='utf-8')
        with self.assertRaises(HTTPError) as error:
            self.get_json('/workspace')
        self.assertEqual(error.exception.code, 409)
        self.assertEqual(path.read_text(encoding='utf-8'), '{broken')

    def test_latest_exposes_structured_report_for_the_new_page(self):
        report = {'as_of': local_today(), 'target_date': local_today(),
            'generated_at': '2026-11-30T04:00:00+00:00', 'session_sport': 'running',
            'primary_sport': 'running', 'goal': '跑步目标', 'decision': 'easy_if_well',
            'recommendation': '轻松跑', 'prescription': {}, 'metrics': {}, 'flags': [],
            'missing': [], 'sync': {'status': 'ok', 'fresh': True}}
        save_latest(Path(self.temp.name), report)
        with patch('dashboard.render_dashboard', return_value='<main>报告</main>'):
            data = self.get_json('/latest')
        self.assertTrue(data['has_result'])
        self.assertEqual(data['report']['recommendation'], '轻松跑')

    def test_workspace_preferences_and_primary_profile_persist_locally(self):
        saved = self.post_json('/workspace', {
            'primary_profile': {'primary_sport': 'running', 'goal': '10 公里 60 分钟'},
            'preferences': {'body': {'height_cm': 175, 'weight_kg': 70},
                'sport_goals': {'cycling': {'enabled': True, 'text': '骑行耐力目标'}},
                'sport_order': ['cycling', 'running'], 'sport_order_user_defined': True},
        })
        self.assertEqual(saved['profile']['goal'], '10 公里 60 分钟')
        data = self.get_json('/workspace')
        self.assertEqual(data['preferences']['body']['height_cm'], 175)
        self.assertEqual(data['sport_order'][:2], ['cycling', 'running'])
        self.assertTrue(data['sports']['cycling']['goal']['enabled'])

    def test_race_and_benchmark_preferences_can_be_saved_and_cleared(self):
        race = {'enabled': True, 'name': 'Dubai 10K', 'sport': 'running',
                'date': '2027-01-10', 'distance_km': 10, 'goal_minutes': 55,
                'elevation_m': 30, 'priority': 'A', 'notes': 'flat course'}
        benchmark = {'kind': 'race', 'date': '2026-11-01',
                     'distance_km': 5, 'time_minutes': 26}
        saved = self.post_json('/workspace', {'preferences': {
            'race_plan': race, 'running_benchmark': benchmark}})
        self.assertEqual(saved['preferences']['race_plan']['name'], 'Dubai 10K')
        self.assertEqual(saved['preferences']['running_benchmark']['distance_km'], 5)
        self.post_json('/workspace', {'preferences': {
            'race_plan': {'enabled': False}, 'running_benchmark': None}})
        cleared = self.get_json('/workspace')['preferences']
        self.assertEqual(cleared['race_plan'], {'enabled': False})
        self.assertIsNone(cleared['running_benchmark'])

    def test_analyze_requires_a_saved_goal_and_passes_it_without_rewriting_primary_goal(self):
        self.post_json('/workspace', {
            'primary_profile': {'primary_sport': 'running', 'goal': '跑步长期目标'},
            'preferences': {'sport_goals': {}},
        })
        body = {'session_sport': 'cycling', 'subjective': {}, 'swimming_safety': {}}
        with self.assertRaises(HTTPError) as missing_goal:
            self.post_json('/analyze', body)
        self.assertEqual(missing_goal.exception.code, 400)
        race = {'enabled': True, 'name': '年末骑行', 'sport': 'cycling',
                'date': (date.fromisoformat(local_today()) + timedelta(days=30)).isoformat(),
                'distance_km': 100, 'priority': 'A'}
        self.post_json('/workspace', {'preferences': {'sport_goals': {
            'cycling': {'enabled': True, 'text': '100 公里骑行目标'},
        }, 'race_plan': race}})
        with patch('dashboard.render_dashboard', return_value='<main>合成分析结果</main>'):
            result = self.post_json('/analyze', body)
        self.assertIn('合成分析结果', result['html'])
        sport, kwargs = self.workflow.assess_calls[-1]
        self.assertEqual(sport, 'cycling')
        self.assertEqual(kwargs['goal_override'], '100 公里骑行目标')
        self.assertEqual(kwargs['race_plan_override'], race)
        self.assertEqual(self.get_json('/profile')['profile']['goal'], '跑步长期目标')

    def test_multiple_long_term_sports_use_their_own_goals_and_races(self):
        self.post_json('/workspace', {'primary_profile': {
            'primary_sport': 'running', 'goal': '跑步长期目标'},
            'preferences': {'sport_goals': {
                'running': {'enabled': True, 'text': '10 公里 55 分钟'},
                'climbing': {'enabled': True, 'text': '完成 V4 抱石', 'grade': 'V4'}},
                'race_plans': {
                    'running': {'enabled': True, 'sport': 'running', 'date': '2027-02-01', 'name': '10K'},
                    'climbing': {'enabled': True, 'sport': 'climbing', 'date': '2027-03-01', 'name': '抱石赛'}}}})
        data = self.get_json('/workspace')
        self.assertEqual(data['sports']['climbing']['goal']['grade'], 'V4')
        self.assertEqual(data['sports']['running']['race_plan']['name'], '10K')
        self.assertEqual(data['sports']['climbing']['race_plan']['name'], '抱石赛')
        with patch('dashboard.render_dashboard', return_value='<main>结果</main>'):
            self.post_json('/analyze', {'session_sport': 'climbing', 'subjective': {}, 'swimming_safety': {}})
        sport, kwargs = self.workflow.assess_calls[-1]
        self.assertEqual(sport, 'climbing')
        self.assertEqual(kwargs['goal_override'], '完成 V4 抱石')
        self.assertEqual(kwargs['race_plan_override']['name'], '抱石赛')
        with self.assertRaises(HTTPError) as invalid:
            self.post_json('/workspace', {'preferences': {'race_plans': {
                'climbing': {'enabled': True, 'sport': 'running', 'date': '2027-03-01'}}}})
        self.assertEqual(invalid.exception.code, 400)


class TrainingGoalOverrideTests(unittest.TestCase):
    def test_session_goal_override_does_not_replace_saved_primary_profile(self):
        with tempfile.TemporaryDirectory() as folder:
            save_profile(folder, 'cycling', '长期骑行目标')
            workflow = TrainingWorkflow(None, Path(folder))
            safety = {'as_of': local_today(),
                'target_date': (date.fromisoformat(local_today()) + timedelta(days=1)).isoformat(),
                'decision': 'easy_if_well', 'recommendation': '轻松活动',
                'flags': [], 'missing': [], 'metrics': {}, 'sync': {'status': 'ok', 'fresh': True},
                'distance_comparison': {'planned_km': None}, 'suggested_easy_minutes': 25}
            with patch.object(workflow, 'tomorrow', return_value=safety), \
                    patch('training.render_session_report', return_value=''), \
                    patch('training.render_dashboard', return_value=''), \
                    patch('training.atomic_json'):
                result = workflow.assess_session('running', goal_override='5 公里 25 分钟',
                                                  race_plan_override={'enabled': False})
            self.assertEqual(result['goal'], '5 公里 25 分钟')
            self.assertEqual(result['goal_guidance']['original_goal'], '5 公里 25 分钟')
            self.assertEqual(load_profile(folder)['goal'], '长期骑行目标')


if __name__ == '__main__':
    unittest.main()
