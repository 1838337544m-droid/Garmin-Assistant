import shutil
import subprocess
from types import SimpleNamespace
import pytest
from prescription import build_prescription
from review_notes import add_notes, intensity_summary
from run_comparison import compare_saved
from test_goal_guidance import fixture
from goal_guidance import build_goal_guidance


def test_unknown_is_not_zero_or_recovery():
    p = build_prescription({'primary_sport':'running'}, 'running', {'decision':'insufficient_data'}, [])
    add_notes({'session_sport':'running','prescription':p}, [])
    assert p['prescription_status']=='insufficient_data'
    assert '未统计' in p['session_count_label']
    assert '恢复不足' not in p['session_action']
    assert p['intensity_coverage']['zone_minutes'] is None
    assert intensity_summary([{}, {f'hrTimeInZone_{i}':60*i for i in range(1,6)}]) == {
        'sessions':2,'zone_sessions':1,'zone_minutes':[1,2,3,4,5]}


def test_race_context_and_comparison(tmp_path):
    p,d,r,a=fixture()
    d['race_plan']={'sport':'running','enabled':True,'date':'2026-12-01'}
    g=build_goal_guidance(p,'running',d,r,a)
    assert '本周含比赛' in g['method']
    assert not any(x['minutes'] for x in g['week_plan'] if x['date']>='2026-12-01')
    for i,row in enumerate(a,1):
        row['activityId']=i
    workflow=SimpleNamespace(store=SimpleNamespace(load=lambda *_:{'activities':a},latest=lambda:{'status':'ok'}))
    assert len(compare_saved(workflow,tmp_path,r['as_of'])['runs'])==len(a)
    assert compare_saved(workflow,tmp_path,r['as_of'],1,2)['cards'][0]['duration']=='30.0 min'
    assert 'error' in compare_saved(workflow,tmp_path,r['as_of'],1,1)


@pytest.mark.skipif(not shutil.which('node'),reason='node unavailable')
def test_calendar_and_ratios():
    subprocess.run(['node','-e',r"""
const assert=require('assert'),src=require('fs').readFileSync('dashboard_page.py','utf8');
eval(src.slice(src.indexOf('function splitRatio'),src.indexOf('function calendarButton')));
assert(splitRatio('8','10','次').includes('80.0%'));
assert(splitRatio('','10','次').includes('待填写'));
assert(splitRatio('9.5','10','次').includes('检查'));
const ics=calendarFile([{id:'race-running',date:'2026-12-31',title:'比赛'.repeat(40)+'\nBEGIN:VEVENT',text:'提醒',hr:12345}]);
assert(!ics.includes('12345'));
assert(ics.includes('DTSTART;VALUE=DATE:20261231'));
assert.equal(ics.split('\r\nBEGIN:VEVENT').length,2);
assert(ics.split('\r\n').every(line=>Buffer.byteLength(line)<=75));
"""],check=True)
