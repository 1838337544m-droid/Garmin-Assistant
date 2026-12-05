import tempfile
import unittest
from pathlib import Path

from workspace import (
    WorkspacePreferencesError,
    build_workspace_data,
    ensure_sport_order,
    load_workspace_preferences,
    save_workspace_preferences,
)


class WorkspaceTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.folder = Path(self.temp.name)

    def tearDown(self):
        self.temp.cleanup()

    def test_absent_preferences_are_empty_and_corrupt_file_is_not_overwritten(self):
        self.assertEqual(load_workspace_preferences(self.folder)['body'], {})
        path = self.folder / 'workspace-preferences.json'
        path.write_text('{broken', encoding='utf-8')
        with self.assertRaises(WorkspacePreferencesError):
            load_workspace_preferences(self.folder)
        self.assertEqual(path.read_text(encoding='utf-8'), '{broken')

    def test_body_metrics_require_valid_inputs_and_use_documented_units(self):
        preferences = save_workspace_preferences(self.folder, {
            'body': {'age_years': 35, 'height_cm': 175, 'weight_kg': 70,
                     'sex_constant': 'male', 'body_fat_percent': 15,
                     'muscle_mass_kg': 32},
        })
        result = build_workspace_data({}, preferences, {}, '2026-11-30')
        self.assertEqual(result['body']['bmi'], 22.86)
        self.assertEqual(result['body']['resting_energy_kcal_day'], 1624)
        self.assertEqual(result['body']['body_fat_percent'], 15)
        self.assertEqual(result['body']['muscle_mass_kg'], 32)

    def test_invalid_preference_fields_are_rejected(self):
        with self.assertRaises(WorkspacePreferencesError):
            save_workspace_preferences(self.folder, {'body': {'bmi': 21}})
        with self.assertRaises(WorkspacePreferencesError):
            save_workspace_preferences(self.folder, {'sport_goals': {
                'running': {'enabled': True, 'text': '   '},
            }})
        self.assertFalse((self.folder / 'workspace-preferences.json').exists())

    def test_specialist_targets_and_running_benchmark_are_preserved(self):
        prefs = save_workspace_preferences(self.folder, {
            'sport_targets': {'running': {'minutes': 40, 'pace_fast': 330, 'pace_slow': 360}},
            'running_benchmark': {'date': '2026-11-20', 'kind': 'race',
                                  'distance_km': 10, 'time_minutes': 55},
        })
        self.assertEqual(prefs['sport_targets']['running']['pace_fast'], 330)
        self.assertEqual(prefs['running_benchmark']['time_minutes'], 55)
        result = build_workspace_data({}, prefs, {}, '2026-11-30')
        self.assertEqual(result['sports']['running']['training_targets']['minutes'], 40)
        self.assertEqual(result['running_benchmark']['distance_km'], 10)

    def test_whole_session_effort_is_saved_per_activity_and_not_inferred_from_daily_fatigue(self):
        prefs = save_workspace_preferences(self.folder, {
            'run_session_effort': {'101': 7, '102': 4},
        })
        self.assertEqual(load_workspace_preferences(self.folder)['run_session_effort'],
                         {'101': 7, '102': 4})
        history = {'activities': [
            {'activityId': 101, 'startTimeLocal': '2026-11-29 06:00:00',
             'activityType': {'typeKey': 'running'}, 'distance': 16000, 'duration': 5760},
            {'activityId': 102, 'startTimeLocal': '2026-11-22 06:00:00',
             'activityType': {'typeKey': 'running'}, 'distance': 16000, 'duration': 5760},
        ]}
        data = build_workspace_data(history, prefs, {'subjective': {'fatigue_0_10': 9}},
                                    '2026-11-30')
        self.assertEqual([a['user_session_effort'] for a in data['sports']['running']['activities']],
                         [7, 4])

    def test_whole_session_effort_rejects_invalid_activity_ids_and_values(self):
        for value in ({'bad-id': 5}, {'101': 11}, {'101': -1}, {'101': '7'},
                      {str(i): 5 for i in range(1, 258)}):
            with self.subTest(value=value), self.assertRaises(WorkspacePreferencesError):
                save_workspace_preferences(self.folder, {'run_session_effort': value})

    def test_run_comparison_can_select_an_older_run_after_fifty_newer_records(self):
        history = {'activities': [
            {'activityId': i, 'startTimeLocal': '2026-11-29 06:00:00',
             'activityType': {'typeKey': 'running'}, 'distance': 5000, 'duration': 1800}
            for i in range(1, 52)
        ]}
        result = build_workspace_data(history, load_workspace_preferences(self.folder),
                                      {}, '2026-11-30')
        self.assertEqual(len(result['sports']['running']['activities']), 51)
        self.assertEqual(result['sports']['running']['activities'][-1]['activity_id'], 1)

    def test_count_sort_is_created_once_only_after_activity_data_exists(self):
        prefs = load_workspace_preferences(self.folder)
        initial = ensure_sport_order(self.folder, prefs, {})
        self.assertEqual(initial['sport_order'], [])
        self.assertEqual(build_workspace_data({}, prefs, {}, '2026-11-30')['sport_order'],
                         ['running', 'cycling', 'swimming', 'climbing'])
        self.assertFalse((self.folder / 'workspace-preferences.json').exists())
        history = {'activities': [
            {'activityId': 1, 'startTimeLocal': '2026-11-29 06:00:00',
             'activityType': {'typeKey': 'running'}, 'distance': 5000, 'duration': 1800},
            {'activityId': 2, 'startTimeLocal': '2026-11-28 06:00:00',
             'activityType': {'typeKey': 'running'}, 'distance': 5000, 'duration': 1800},
            {'activityId': 3, 'startTimeLocal': '2026-11-28 07:00:00',
             'activityType': {'typeKey': 'cycling'}, 'distance': 20000, 'duration': 3600},
        ]}
        data = build_workspace_data(history, prefs, {}, '2026-11-30')
        saved = ensure_sport_order(self.folder, prefs, data['activity_counts'])
        self.assertEqual(saved['sport_order'], ['running', 'cycling', 'swimming', 'climbing'])
        next_prefs = save_workspace_preferences(self.folder, {
            **saved, 'sport_order': ['cycling', 'running'],
            'sport_order_user_defined': True,
        })
        updated = ensure_sport_order(self.folder, next_prefs,
                                     {'running': 9, 'cycling': 1, 'swimming': 1})
        self.assertEqual(updated['sport_order'], ['cycling', 'running', 'swimming', 'climbing'])

    def test_90_day_aggregates_use_recognized_sport_rows_and_ignore_out_of_window_data(self):
        history = {'activities': [
            {'activityId': 1, 'startTimeLocal': '2026-11-29 06:00:00',
             'activityType': {'typeKey': 'running'}, 'distance': 5000, 'duration': 1800,
             'averageHR': 145, 'aerobicTrainingEffect': 2.4,
             'vO2MaxValue': 48.6, 'averageRunningCadenceInStepsPerMinute': 172,
             'groundContactTime': 245},
            {'activityId': 2, 'startTimeLocal': '2026-09-02 06:00:00',
             'activityType': {'typeKey': 'running'}, 'distance': 10000, 'duration': 3600},
            {'activityId': 3, 'startTimeLocal': '2026-09-01 06:00:00',
             'activityType': {'typeKey': 'running'}, 'distance': 50000, 'duration': 12000},
            {'activityId': 4, 'startTimeLocal': '2026-11-28 06:00:00',
             'activityType': {'typeKey': 'road_biking'}, 'distance': 20000, 'duration': 3600,
             'averagePower': 145},
            {'activityId': 5, 'startTimeLocal': '2026-11-27 06:00:00',
             'activityType': {'typeKey': 'unsupported_sport'}, 'distance': 1000, 'duration': 300},
        ]}
        preferences = save_workspace_preferences(self.folder, {'sport_goals': {
            'running': {'enabled': True, 'text': '5 公里 30 分钟',
                        'distance_m': 5000, 'time_seconds': 1800},
        }})
        result = build_workspace_data(history, preferences, {}, '2026-11-30')
        self.assertEqual(result['coverage']['start_date'], '2026-09-02')
        self.assertEqual(result['sports']['running']['count'], 2)
        self.assertEqual(result['sports']['running']['distance_km'], 15)
        self.assertEqual(result['sports']['running']['activities'][0]['pace_seconds_per_km'], 360)
        self.assertEqual(result['sports']['running']['activities'][0]['average_hr_bpm'], 145)
        self.assertEqual(result['sports']['running']['activities'][0]['vo2_max'], 48.6)
        self.assertEqual(result['sports']['running']['latest_vo2_max'], 48.6)
        self.assertEqual(result['sports']['running']['activities'][0]['average_cadence'], 172)
        self.assertEqual(result['sports']['cycling']['activities'][0]['average_power_watts'], 145)
        self.assertEqual(result['sports']['running']['goal_comparison']['status'],
                         'observed_training_comparison')
        self.assertIn('不是比赛等效成绩', result['sports']['running']['goal_comparison']['note'])
        self.assertEqual(result['coverage']['unknown_activity_count'], 1)

    def test_zero_steps_stress_body_battery_and_activity_calories_are_recorded(self):
        history = {
            'activities': [{'startTimeLocal': '2026-11-29 06:00:00',
                'activityType': {'typeKey': 'running'}, 'distance': 1000,
                'duration': 300, 'activeKilocalories': 0}],
            'steps': [{'calendarDate': '2026-11-29', 'steps': 0}],
            'stress': [{'calendarDate': '2026-11-29', 'averageStressLevel': 0}],
            'body_battery': [{'calendarDate': '2026-11-29', 'charged': 0}],
        }
        prefs = load_workspace_preferences(self.folder)
        result = build_workspace_data(history, prefs, {}, '2026-11-30')
        self.assertEqual(result['wellness']['steps']['valid_days'], 1)
        self.assertEqual(result['wellness']['steps']['points'][-2]['value'], 0)
        self.assertEqual(result['wellness']['stress']['points'][-2]['value'], 0)
        self.assertEqual(result['wellness']['body_battery']['points'][-2]['value'], 0)
        self.assertEqual(result['energy']['active_calories'], [0.0])


if __name__ == '__main__':
    unittest.main()
