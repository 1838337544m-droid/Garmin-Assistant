# Copyright (c) 2026 1838337544m-droid. All rights reserved.
from math import isfinite


def intensity_summary(rows):
    totals = [0.0] * 5
    covered = 0
    for row in rows:
        zones = [row.get(f'hrTimeInZone_{i}') for i in range(1, 6)]
        if not all(type(v) in (int, float) and isfinite(v) and v >= 0 for v in zones):
            continue
        if sum(zones) <= 0:
            continue
        covered += 1
        totals = [x+y for x, y in zip(totals, zones)]
    return {'sessions': len(rows), 'zone_sessions': covered,
            'zone_minutes': [round(x/60, 1) for x in totals] if covered else None}


def add_notes(report, activities):
    from .prescription import classify_activity
    p = report['prescription']
    sport = report['session_sport']
    rows = [a for a in activities if isinstance(a, dict) and classify_activity(a) == sport]
    count = p.get('same_sport_sessions')
    if not count and (sport == 'other' or not report.get('sync', {}).get('fresh') or
                      not activities or any(classify_activity(a)=='unknown' for a in activities)):
        p.pop('same_sport_sessions', None)
        count = None
    p['session_count_label'] = ('近期同项目记录：未统计或覆盖不足。' if count is None else
                                f'近93天同项目记录：{count} 次（仅已识别记录）。')
    notes = ['单晚深睡变化不能单独判定恢复不足。结合总睡眠、近期 HRV、静息心率和自评查看，缺测不按异常计。',
             '伤后仅按已获许可的项目、时长和强度活动。允许步行不代表可以跑步，允许慢跑也不代表可以间歇或参赛。范围不清先复核。']
    if sport == 'running':
        stats = intensity_summary(rows)
        p['intensity_coverage'] = stats
        minutes = stats['zone_minutes']
        detail = ('Z1–Z5 分钟：' + ' / '.join(map(str, minutes)) +
                  f"（完整分区覆盖 {stats['zone_sessions']}/{len(rows)} 次）" if minutes else '缺少完整的五区时长，分钟占比未知')
        notes.extend(['80/20 统计口径：按课次看整堂课主目的，按时间看各区累计分钟。未标注课次主目的，课次占比未知。'+detail+'。不把五区直接折算为两类，也不据此补强度。',
                      '轻松跑若在目标配速下无法完整交谈，先降速或走跑，仍不适就停止。无需追回配速。'])
        comparison = report.get('distance_comparison', {})
        if comparison.get('display_zh'):
            notes.append(comparison['display_zh']+' 比较的是单次距离，不是周总量。')
    p['review_notes'] = notes
