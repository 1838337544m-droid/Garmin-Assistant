# Copyright (c) 2026 1838337544m-droid. All rights reserved.
"""Local workspace preferences and source-limited 90-day dashboard data."""
import json
import math
from datetime import date, timedelta
from pathlib import Path
from statistics import median

from .prescription import SPORT_LABELS, classify_activity
from .goal_guidance import validate_benchmark
from .research import atomic_json
from .session_targets import validate_race, validate_targets


SPORT_ORDER = ('running', 'cycling', 'swimming', 'climbing')
PREFS_FILE = 'workspace-preferences.json'
BODY_FIELDS = {'age_years', 'height_cm', 'weight_kg', 'sex_constant',
               'body_fat_percent', 'muscle_mass_kg'}
GOAL_FIELDS = {'enabled', 'text', 'distance_m', 'time_seconds', 'target_date', 'grade'}


class WorkspacePreferencesError(ValueError):
    """Raised when local workspace preferences cannot be trusted."""


def _empty_preferences():
    return {'schema_version': 1, 'body': {}, 'sport_goals': {}, 'sport_order': [],
            'sport_order_user_defined': False, 'race_plan': {'enabled': False},
            'race_plans': {}, 'sport_targets': {}, 'running_benchmark': None,
            'run_session_effort': {}}


def _validate_run_session_effort(value):
    if not isinstance(value, dict) or len(value) > 256:
        raise WorkspacePreferencesError('Invalid run session effort')
    result = {}
    for activity_id, effort in value.items():
        if (not isinstance(activity_id, str) or not activity_id.isascii() or
                not activity_id.isdecimal() or int(activity_id) <= 0 or
                str(int(activity_id)) != activity_id or type(effort) is not int or
                not 0 <= effort <= 10):
            raise WorkspacePreferencesError('Invalid run session effort')
        result[activity_id] = effort
    return result


def _validate_race_plans(value):
    if not isinstance(value, dict) or set(value) - set(SPORT_ORDER):
        raise WorkspacePreferencesError('Invalid sport race plans')
    result = {}
    for sport, plan in value.items():
        validated = validate_race(plan)
        if validated and validated.get('enabled') and validated['sport'] != sport:
            raise WorkspacePreferencesError(f'{sport} race plan has another sport')
        result[sport] = validated or {'enabled': False}
    return result


def _path(folder):
    return Path(folder) / PREFS_FILE


def _finite_number(value, low, high, label):
    if (type(value) not in (int, float) or not math.isfinite(value) or
            not low <= value <= high):
        raise WorkspacePreferencesError(f'Invalid {label}')
    return value


def _validate_body(value):
    if not isinstance(value, dict) or set(value) - BODY_FIELDS:
        raise WorkspacePreferencesError('Invalid body profile fields')
    result = {}
    limits = {'age_years': (1, 120), 'height_cm': (80, 250),
              'weight_kg': (20, 400), 'body_fat_percent': (1, 75),
              'muscle_mass_kg': (1, 200)}
    for key, bounds in limits.items():
        if key in value and value[key] is not None:
            number = _finite_number(value[key], *bounds, key)
            if key == 'age_years' and number != int(number):
                raise WorkspacePreferencesError('age_years must be an integer')
            result[key] = int(number) if key == 'age_years' else float(number)
    if 'sex_constant' in value and value['sex_constant'] is not None:
        if value['sex_constant'] not in {'male', 'female'}:
            raise WorkspacePreferencesError('sex_constant must be male or female')
        result['sex_constant'] = value['sex_constant']
    return result


def _validate_goals(value):
    if not isinstance(value, dict) or set(value) - set(SPORT_ORDER):
        raise WorkspacePreferencesError('Invalid sport goals')
    result = {}
    for sport, goal in value.items():
        if not isinstance(goal, dict) or set(goal) - GOAL_FIELDS:
            raise WorkspacePreferencesError(f'Invalid {sport} goal fields')
        enabled = goal.get('enabled', False)
        text = goal.get('text', '')
        if type(enabled) is not bool or not isinstance(text, str) or len(text) > 240:
            raise WorkspacePreferencesError(f'Invalid {sport} goal')
        if enabled and not text.strip():
            raise WorkspacePreferencesError(f'{sport} goal must include a description')
        item = {'enabled': enabled, 'text': text.strip()}
        for key, bounds in (('distance_m', (1, 2_000_000)),
                            ('time_seconds', (1, 1_000_000))):
            if key in goal and goal[key] is not None:
                item[key] = float(_finite_number(goal[key], *bounds, f'{sport}.{key}'))
        if ('distance_m' in item) != ('time_seconds' in item):
            raise WorkspacePreferencesError(f'{sport} goal needs both distance and time')
        if 'target_date' in goal and goal['target_date'] is not None:
            raw = goal['target_date']
            try:
                parsed = date.fromisoformat(raw)
            except (ValueError, TypeError):
                raise WorkspacePreferencesError(f'Invalid {sport} target date') from None
            if parsed.isoformat() != raw:
                raise WorkspacePreferencesError(f'Invalid {sport} target date')
            item['target_date'] = raw
        if 'grade' in goal and goal['grade'] is not None:
            if not isinstance(goal['grade'], str) or len(goal['grade']) > 60:
                raise WorkspacePreferencesError(f'Invalid {sport} grade')
            item['grade'] = goal['grade'].strip()
        result[sport] = item
    return result


def _validate_order(value, user_defined):
    if (not isinstance(value, list) or len(value) > len(SPORT_ORDER) or
            any(sport not in SPORT_ORDER for sport in value) or len(set(value)) != len(value)):
        raise WorkspacePreferencesError('Invalid sport order')
    if type(user_defined) is not bool:
        raise WorkspacePreferencesError('sport_order_user_defined must be boolean')
    return list(value), user_defined


def load_workspace_preferences(folder):
    path = _path(folder)
    if not path.exists():
        return _empty_preferences()
    try:
        value = json.loads(path.read_text(encoding='utf-8'))
        if not isinstance(value, dict) or value.get('schema_version') != 1:
            raise ValueError('unsupported preference schema')
        if set(value) - {'schema_version', 'body', 'sport_goals', 'sport_order',
                         'sport_order_user_defined', 'race_plan', 'sport_targets',
                         'running_benchmark', 'race_plans', 'run_session_effort'}:
            raise ValueError('unknown preference fields')
        body = _validate_body(value.get('body', {}))
        goals = _validate_goals(value.get('sport_goals', {}))
        order, user_defined = _validate_order(value.get('sport_order', []),
                                               value.get('sport_order_user_defined', False))
        race = validate_race(value.get('race_plan', {'enabled': False}))
        race_plans = _validate_race_plans(value.get('race_plans', {}))
        targets = validate_targets(value.get('sport_targets', {}))
        benchmark = validate_benchmark(value.get('running_benchmark'))
        run_session_effort = _validate_run_session_effort(value.get('run_session_effort', {}))
        return {'schema_version': 1, 'body': body, 'sport_goals': goals,
                'sport_order': order, 'sport_order_user_defined': user_defined,
                'race_plan': race or {'enabled': False}, 'race_plans': race_plans, 'sport_targets': targets,
                'running_benchmark': benchmark, 'run_session_effort': run_session_effort}
    except (ValueError, TypeError, OSError):
        raise WorkspacePreferencesError(
            'Workspace preferences are invalid; existing file was left unchanged.') from None


def save_workspace_preferences(folder, payload):
    if not isinstance(payload, dict) or set(payload) - {
            'schema_version', 'body', 'sport_goals', 'sport_order',
            'sport_order_user_defined', 'race_plan', 'race_plans', 'sport_targets',
            'running_benchmark', 'run_session_effort'}:
        raise WorkspacePreferencesError('Invalid workspace preference fields')
    if 'schema_version' in payload and payload['schema_version'] != 1:
        raise WorkspacePreferencesError('Unsupported preference schema')
    previous = load_workspace_preferences(folder)
    body = _validate_body(payload.get('body', previous['body']))
    goals = _validate_goals(payload.get('sport_goals', previous['sport_goals']))
    order, user_defined = _validate_order(
        payload.get('sport_order', previous['sport_order']),
        payload.get('sport_order_user_defined', previous['sport_order_user_defined']))
    race = validate_race(payload.get('race_plan', previous['race_plan'])) or {'enabled': False}
    race_plans = _validate_race_plans(payload.get('race_plans', previous['race_plans']))
    targets = validate_targets(payload.get('sport_targets', previous['sport_targets']))
    benchmark = validate_benchmark(payload.get('running_benchmark', previous['running_benchmark']))
    run_session_effort = _validate_run_session_effort(
        payload.get('run_session_effort', previous['run_session_effort']))
    result = {'schema_version': 1, 'body': body, 'sport_goals': goals,
              'sport_order': order, 'sport_order_user_defined': user_defined,
              'race_plan': race, 'race_plans': race_plans, 'sport_targets': targets,
              'running_benchmark': benchmark, 'run_session_effort': run_session_effort}
    atomic_json(_path(folder), result)
    return result


def _ordered_sports(preferences, counts):
    existing = [sport for sport in preferences.get('sport_order', []) if sport in SPORT_ORDER]
    remaining = [sport for sport in SPORT_ORDER if sport not in existing]
    if not existing and not preferences.get('sport_order_user_defined'):
        return sorted(remaining, key=lambda sport: (-counts.get(sport, 0), SPORT_ORDER.index(sport)))
    return existing + sorted(remaining, key=lambda sport: (-counts.get(sport, 0), SPORT_ORDER.index(sport)))


def ensure_sport_order(folder, preferences, counts):
    """Persist the first activity-count order once; later new sports append."""
    if (not preferences.get('sport_order') and
            not preferences.get('sport_order_user_defined') and
            not any(counts.get(sport, 0) for sport in SPORT_ORDER)):
        return preferences
    order = _ordered_sports(preferences, counts)
    if order != preferences.get('sport_order', []):
        return save_workspace_preferences(folder, {'sport_order': order,
            'sport_order_user_defined': preferences.get('sport_order_user_defined', False)})
    return preferences


def _number(*values, allow_zero=False):
    for value in values:
        if (type(value) in (int, float) and math.isfinite(value) and
                (value >= 0 if allow_zero else value > 0)):
            return float(value)
    return None


def _date(value):
    try:
        raw = str(value or '')[:10]
        parsed = date.fromisoformat(raw)
        return parsed if parsed.isoformat() == raw else None
    except (ValueError, TypeError):
        return None


def _body_summary(body):
    height = body.get('height_cm')
    mass = body.get('weight_kg')
    bmi = round(mass / (height / 100) ** 2, 2) if height and mass else None
    age = body.get('age_years')
    sex = body.get('sex_constant')
    ree = None
    if age is not None and 19 <= age <= 78 and height and mass and sex:
        constant = 5 if sex == 'male' else -161
        ree = round(10 * mass + 6.25 * height - 5 * age + constant)
    return {'height_cm': height, 'weight_kg': mass, 'bmi': bmi,
            'body_fat_percent': body.get('body_fat_percent'),
            'muscle_mass_kg': body.get('muscle_mass_kg'),
            'age_years': age, 'resting_energy_kcal_day': ree,
            'resting_energy_method': 'Mifflin–St Jeor estimate; research sample age 19–78. Not a measured metabolism.'}


def _goal_comparison(sport, goal, rows):
    if not goal.get('enabled') or not goal.get('distance_m') or not goal.get('time_seconds'):
        return {'status': 'not_structured',
                'note': '填写同专项目标距离和时间后，才可与可比训练记录进行算术对照。'}
    target_distance = goal['distance_m']
    candidates = [row for row in rows if row.get('distance_m') and row.get('duration_seconds')
                  and abs(row['distance_m'] - target_distance) / target_distance <= 0.05]
    if not candidates:
        return {'status': 'no_comparable_session',
                'note': '90 天内没有距离相差不超过 5% 的同专项记录；不从其他距离外推成绩。'}
    observed = min(candidates, key=lambda row: row['duration_seconds'])
    target_rate = goal['time_seconds'] / target_distance
    observed_rate = observed['duration_seconds'] / observed['distance_m']
    return {'status': 'observed_training_comparison', 'date': observed['date'],
        'activity_id': observed.get('activity_id'), 'distance_m': observed['distance_m'],
        'duration_seconds': observed['duration_seconds'],
        'note': '只对照同专项、距离 ±5% 的已记录训练；这不是比赛等效成绩或未来预测。',
        'target_rate': round(target_rate, 4), 'observed_rate': round(observed_rate, 4),
        'rate_difference_percent': round((observed_rate - target_rate) / target_rate * 100, 1),
        'metric': {'running': 'seconds_per_km', 'cycling': 'seconds_per_metre',
                   'swimming': 'seconds_per_100m', 'climbing': 'seconds_per_metre'}[sport]}


def _metric(activity, keys, allow_zero=False):
    return _number(*(activity.get(key) for key in keys), allow_zero=allow_zero)


def _activity_view(activity, sport, row_date):
    distance = _metric(activity, ('distance', 'distanceInMeters'))
    duration = _metric(activity, ('duration', 'durationInSeconds'))
    pace_run = round(duration / (distance / 1000)) if sport == 'running' and distance and duration else None
    pace_swim = round(duration / (distance / 100)) if sport == 'swimming' and distance and duration else None
    speed_bike = round((distance / 1000) / (duration / 3600), 2) if sport == 'cycling' and distance and duration else None
    typ = activity.get('activityType') or {}
    return {
        'activity_id': activity.get('activityId'), 'date': row_date.isoformat(),
        'name': activity.get('activityName') or activity.get('name') or SPORT_LABELS[sport],
        'type_key': typ.get('typeKey') if isinstance(typ, dict) else None,
        'distance_m': distance, 'duration_seconds': duration,
        'pace_seconds_per_km': pace_run, 'pace_seconds_per_100m': pace_swim,
        'speed_kph': speed_bike,
        'average_hr_bpm': _metric(activity, ('averageHR', 'avgHR', 'averageHeartRateInBeatsPerMinute')),
        'max_hr_bpm': _metric(activity, ('maxHR', 'maxHeartRateInBeatsPerMinute')),
        'elevation_gain_m': _metric(activity, ('elevationGain', 'totalElevationGain')),
        'aerobic_training_effect': _metric(activity, ('aerobicTrainingEffect',)),
        'anaerobic_training_effect': _metric(activity, ('anaerobicTrainingEffect',)),
        'average_power_watts': _metric(activity, ('averagePower', 'avgPower')),
        'normalized_power_watts': _metric(activity, ('normalizedPower', 'normalizedPowerInWatts')),
        'average_cadence': _metric(activity, ('averageRunningCadenceInStepsPerMinute',
                                                'averageCadence', 'averageBikeCadenceInRPM')),
        'vo2_max': _metric(activity, ('vO2MaxValue', 'vo2MaxValue', 'vo2Max')),
        'average_stride_length_cm': _metric(activity, ('averageStrideLength', 'avgStrideLength')),
        'ground_contact_time_ms': _metric(activity, ('groundContactTime', 'averageGroundContactTime')),
        'vertical_oscillation_mm': _metric(activity, ('verticalOscillation', 'averageVerticalOscillation')),
        'average_swolf': _metric(activity, ('averageSwolf', 'avgSwolf')),
        'stroke_count': _metric(activity, ('strokes', 'strokeCount')),
        'active_calories': _metric(activity, ('activeKilocalories', 'activeCalories'), allow_zero=True),
    }


def _wellness_series(history, start, end):
    by_day = {}
    for kind, rows in history.items():
        for row in rows if isinstance(rows, list) else []:
            d = _date(row.get('calendarDate'))
            if d is None or not start <= d <= end:
                continue
            value = None
            if kind == 'hrv_summaries':
                value = _number(row.get('lastNightAvg'))
            elif kind == 'sleep_summaries':
                seconds = _number(row.get('sleepTimeSeconds'))
                value = round(seconds / 3600, 2) if seconds else None
            elif kind == 'daily_summaries':
                heart = row.get('heartRate') if isinstance(row.get('heartRate'), dict) else {}
                value = _number(heart.get('restingValue'))
            elif kind == 'steps':
                value = _number(row.get('steps'), allow_zero=True)
            elif kind == 'stress':
                value = _number(row.get('averageStressLevel'), row.get('avgStressLevel'), allow_zero=True)
            elif kind == 'body_battery':
                value = _number(row.get('charged'), row.get('bodyBatteryMostRecentValue'),
                                row.get('bodyBattery'), allow_zero=True)
            if kind in {'hrv_summaries', 'sleep_summaries', 'daily_summaries', 'steps', 'stress', 'body_battery'}:
                by_day.setdefault(kind, {})[d.isoformat()] = value
    definitions = [
        ('hrv_summaries', 'hrv_ms', 'HRV', '毫秒'),
        ('sleep_summaries', 'sleep_hours', '睡眠时长', '小时'),
        ('daily_summaries', 'resting_hr_bpm', '静息心率', 'bpm'),
        ('steps', 'steps', '步数', '步'),
        ('stress', 'stress', '压力', 'Garmin 单位'),
        ('body_battery', 'body_battery', 'Body Battery', 'Garmin 分值'),
    ]
    output = {}
    for kind, key, label, unit in definitions:
        values = by_day.get(kind, {})
        valid = [value for value in values.values() if value is not None]
        output[key] = {'label': label, 'unit': unit, 'points': [
            {'date': (start + timedelta(days=i)).isoformat(),
             'value': values.get((start + timedelta(days=i)).isoformat())}
            for i in range((end - start).days + 1)],
            'baseline_median': round(median(valid), 2) if len(valid) >= 14 else None,
            'valid_days': len(valid), 'baseline_minimum_days': 14}
    return output


def build_workspace_data(history, preferences, defaults, as_of):
    """Prepare a UI-safe snapshot from already stored records; never fetch data."""
    end = _date(as_of)
    if end is None:
        raise ValueError('as_of must be YYYY-MM-DD')
    start = end - timedelta(days=89)
    activities = []
    unknown = 0
    for activity in history.get('activities', []) if isinstance(history, dict) else []:
        if not isinstance(activity, dict):
            unknown += 1
            continue
        d = _date(activity.get('startTimeLocal'))
        if d is None or not start <= d <= end:
            continue
        sport = classify_activity(activity)
        if sport not in SPORT_ORDER:
            unknown += 1
            continue
        activities.append(_activity_view(activity, sport, d))
    activities.sort(key=lambda row: (row['date'], row.get('activity_id') or 0), reverse=True)
    counts = {sport: 0 for sport in SPORT_ORDER}
    rows_by_sport = {sport: [] for sport in SPORT_ORDER}
    for activity in activities:
        sport = classify_activity({'activityType': {'typeKey': activity['type_key']}})
        if sport == 'running':
            activity['user_session_effort'] = preferences.get('run_session_effort', {}).get(
                str(activity['activity_id']))
        counts[sport] += 1
        rows_by_sport[sport].append(activity)
    weekly = {sport: [] for sport in SPORT_ORDER}
    for index in range(13):
        bucket_start = start + timedelta(days=7 * index)
        bucket_end = min(bucket_start + timedelta(days=6), end)
        for sport in SPORT_ORDER:
            rows = [row for row in rows_by_sport[sport]
                    if bucket_start.isoformat() <= row['date'] <= bucket_end.isoformat()]
            distances = [row['distance_m'] for row in rows if row['distance_m'] is not None]
            durations = [row['duration_seconds'] for row in rows if row['duration_seconds'] is not None]
            hearts = [row['average_hr_bpm'] for row in rows if row['average_hr_bpm'] is not None]
            weekly[sport].append({'start_date': bucket_start.isoformat(),
                'end_date': bucket_end.isoformat(), 'count': len(rows),
                'distance_m': round(sum(distances), 1) if distances else None,
                'duration_seconds': round(sum(durations), 1) if durations else None,
                'average_hr_bpm': round(sum(hearts) / len(hearts), 1) if hearts else None})
    sports = {}
    for sport in SPORT_ORDER:
        rows = rows_by_sport[sport]
        distances = [row['distance_m'] for row in rows if row['distance_m'] is not None]
        durations = [row['duration_seconds'] for row in rows if row['duration_seconds'] is not None]
        hearts = [row['average_hr_bpm'] for row in rows if row['average_hr_bpm'] is not None]
        effects = [row['aerobic_training_effect'] for row in rows if row['aerobic_training_effect'] is not None]
        total_distance = round(sum(distances), 1) if distances else None
        sports[sport] = {'label': SPORT_LABELS[sport], 'count': counts[sport],
            'distance_m': total_distance,
            'distance_km': round(total_distance / 1000, 2) if total_distance is not None else None,
            'duration_seconds': round(sum(durations), 1) if durations else None,
            'average_hr_bpm': round(sum(hearts) / len(hearts), 1) if hearts else None,
            'average_aerobic_training_effect': round(sum(effects) / len(effects), 2) if effects else None,
            'latest_vo2_max': next((row['vo2_max'] for row in rows if row['vo2_max'] is not None), None),
            'weekly': weekly[sport], 'activities': rows if sport == 'running' else rows[:50],
            'goal': preferences.get('sport_goals', {}).get(sport, {'enabled': False, 'text': ''}),
            'race_plan': preferences.get('race_plans', {}).get(sport, {'enabled': False}),
            'training_targets': preferences.get('sport_targets', {}).get(sport, {})}
        sports[sport]['goal_comparison'] = _goal_comparison(sport, sports[sport]['goal'], rows)
    order = _ordered_sports(preferences, counts)
    sync = history.get('sync') if isinstance(history, dict) else None
    if sync is None:
        sync = defaults.get('sync') if isinstance(defaults, dict) else None
    return {
        'as_of': end.isoformat(), 'coverage': {'start_date': start.isoformat(), 'end_date': end.isoformat(),
            'activity_count': len(activities), 'unknown_activity_count': unknown,
            'recognized_sport_count': sum(1 for value in counts.values() if value),
            'sync': sync or None},
        'activity_counts': counts, 'sport_order': order, 'sports': sports,
        'body': _body_summary(preferences.get('body', {})),
        'primary_profile': defaults.get('profile') if isinstance(defaults, dict) else None,
        'race_plan': preferences.get('race_plan', {'enabled': False}),
        'race_plans': preferences.get('race_plans', {}),
        'running_benchmark': preferences.get('running_benchmark'),
        'wellness': _wellness_series(history if isinstance(history, dict) else {}, start, end),
        'energy': {'active_calories': [row['active_calories'] for row in activities
                                      if row['active_calories'] is not None],
            'intake_available': False,
            'note': '当前 Garmin 接口未提供饮食摄入记录；未生成热量或宏量营养素建议。'},
        'models': [
            {'id': 'garmin_training_effect', 'status': 'field_dependent',
             'source': 'Garmin 官方用户手册',
             'url': 'https://www8.garmin.com/manuals-apac/webhelp/fenix7series/EN-SG/GUID-6F726699-0535-4A66-8F51-84A31CE81CD5-8601.html',
             'note': '仅显示 Garmin 活动记录实际返回的 Aerobic/Anaerobic Training Effect；不代表本 MCP 复刻 Firstbeat。'},
            {'id': 'fitness_fatigue', 'status': 'descriptive_only',
             'note': '可用近期活动量及 HRV、睡眠、静息心率作趋势解释；未拟合个人模型参数，不生成适能/疲劳分数。'},
            {'id': 'running_economy', 'status': 'unavailable',
             'source': 'Kreher 2017 · BJSM',
             'url': 'https://bjsm.bmj.com/content/51/10/831',
             'note': '跑步经济性需要标准化亚最大强度氧耗测量；配速与心率仅可作趋势线索，不能代替实验室指标。'},
            {'id': 'performance_prediction', 'status': 'test_required',
             'note': '当前未实现 Garmin 私有比赛预测；没有有效、近期的同项目能力测试时不生成成绩预测。'},
        ],
    }
