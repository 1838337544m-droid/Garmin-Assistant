# Copyright (c) 2026 1838337544m-droid. All rights reserved.
"""Display-only comparison of two recorded runs and optional whole-session effort."""


def _card(activity):
    distance = activity.get('distance_m')
    duration = activity.get('duration_seconds')
    pace = activity.get('pace_seconds_per_km')
    effort = activity.get('user_session_effort')
    if isinstance(pace, (int, float)) and pace > 0:
        seconds = round(pace)
        pace_text = f'{seconds // 60}:{seconds % 60:02d}/km'
    else:
        pace_text = '未提供'
    return {
        'activity_id': activity.get('activity_id'),
        'date': activity.get('date') or '日期未知',
        'distance': f'{distance / 1000:.1f} km' if isinstance(distance, (int, float)) and distance > 0 else '未提供',
        'pace': pace_text,
        'duration': f'{duration/60:.1f} min' if isinstance(duration,(int,float)) and duration>0 else '未提供',
        'effort': f'{effort}/10' if type(effort) is int and 0 <= effort <= 10 else '未记录',
        'device_source': 'Garmin 活动摘要',
        'effort_source': '用户课后自评' if type(effort) is int and 0 <= effort <= 10 else '用户未记录',
    }


def build_run_comparison(first, second, sync_status):
    """Return neutral copy for display; never score readiness or training load."""
    if first is second or (first.get('activity_id') is not None and
                            first.get('activity_id') == second.get('activity_id')):
        raise ValueError('Select two distinct runs')
    cards = [_card(first), _card(second)]
    rated = all(card['effort'] != '未记录' for card in cards)
    explanation = (f"两次整堂课用力自评分别为 {cards[0]['effort']} 与 {cards[1]['effort']}；"
                   '设备摘要显示各自的距离、时长和平均配速。' if rated else
                   '两次跑步尚无完整、同口径的整堂课用力自评；今天的疲劳评分不能替代课后自评。')
    boundary = ('距离和平均配速不能证明身体承受的负荷相同；单次感受差异无法确定原因、'
                '判断体能变化或预测伤病。')
    if sync_status != 'ok':
        boundary += ' Garmin 同步不完整，活动记录也可能缺失。'
    return {
        'status': 'rated_pair' if rated else 'rating_missing',
        'cards': cards, 'explanation': explanation, 'boundary': boundary,
        'next_action': '下次长跑结束后，按同一 0–10 口径记录整堂课的用力感受。',
        'source': {'title': 'Foster 等，整堂课主观用力方法',
                   'date': '2001-02', 'url': 'https://pubmed.ncbi.nlm.nih.gov/11708692/'},
    }


def compare_saved(workflow, folder, today, first_id=None, second_id=None):
    from datetime import date, timedelta
    from .workspace import load_workspace_preferences, build_workspace_data
    start = date.fromisoformat(today) - timedelta(days=89)
    history = workflow.store.load(start.isoformat(), today)
    data = build_workspace_data(history, load_workspace_preferences(folder), {}, today)
    runs = {r['activity_id']:r for r in data['sports']['running']['activities']
            if type(r['activity_id']) is int}
    status = (workflow.store.latest() or {}).get('status','unknown')
    if first_id is None and second_id is None:
        return {'runs':[_card(r) for r in runs.values()], 'sync_status':status, 'as_of':today}
    if first_id not in runs or second_id not in runs or first_id == second_id:
        return {'error':'请选择最近 90 天内两条不同的已识别跑步记录。'}
    return build_run_comparison(runs[first_id],runs[second_id],status)
