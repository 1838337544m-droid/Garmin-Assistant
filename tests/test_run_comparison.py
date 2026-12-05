"""The installed workspace keeps device data and optional self-report separate."""
from garmin_local.run_comparison import build_run_comparison
from garmin_local.workspace import build_workspace_data, _empty_preferences


def test_package_compares_two_recorded_runs_without_changing_training_decision():
    history = {'activities': [
        {'activityId': 101, 'startTimeLocal': '2026-12-04 06:00:00',
         'activityType': {'typeKey': 'running'}, 'distance': 16000, 'duration': 5760},
        {'activityId': 102, 'startTimeLocal': '2026-11-27 06:00:00',
         'activityType': {'typeKey': 'running'}, 'distance': 16000, 'duration': 5760},
    ]}
    preferences = _empty_preferences()
    preferences['run_session_effort'] = {'101': 7}
    workspace = build_workspace_data(history, preferences, {}, '2026-12-05')
    runs = workspace['sports']['running']['activities']
    result = build_run_comparison(runs[0], runs[1], 'partial')
    assert result['cards'][0]['effort'] == '7/10'
    assert result['cards'][1]['effort'] == '未记录'
    assert result['cards'][0]['pace'] == '6:00/km'
    assert '同步不完整' in result['boundary']
    assert '训练判定' not in result
