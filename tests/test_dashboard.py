import json
import threading
from urllib.request import Request, urlopen
from urllib.error import HTTPError
import pytest
from garmin_local.dashboard import make_server


def test_dashboard_authorization_and_analysis(tmp_path):
    class Workflow:
        class Store:
            def load(self, start, end):
                return {'activities': [], 'daily_summaries': [], 'sleep_summaries': [],
                        'hrv_summaries': [], 'steps': [], 'stress': [], 'body_battery': []}
            def latest(self): return None
        store = Store()
        def assess_session(self,sport,**kwargs):
            assert sport=='cycling'
            return {'session_sport':sport,'primary_sport':'running','goal':'耐力',
                    'recommendation':'结果已生成','metrics':{},'missing':[]}
    server,url=make_server(Workflow(),tmp_path)
    thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
    root=url.split('/?')[0]; token=url.split('key=')[1]
    try:
        page=urlopen(url).read().decode('utf-8')
        assert 'id="page-sports"' in page
        assert 'id="page-profile"' in page
        assert 'id="page-decision"' in page
        assert '<iframe' not in page
        with pytest.raises(HTTPError) as denied:
            urlopen(root+'/profile')
        assert denied.value.code==403
        headers={'X-Dashboard-Key':token,'Content-Type':'application/json'}
        profile=json.dumps({'primary_profile':{'primary_sport':'running','goal':'耐力'},
            'preferences':{'sport_goals':{'cycling':{'enabled':True,'text':'100公里骑行目标'}},
                'sport_targets':{'cycling':{'minutes':30,'watts_low':90,'watts_high':120}},
                'race_plans':{'cycling':{'enabled':True,'sport':'cycling','date':'2026-12-01','distance_km':100}}}}).encode()
        urlopen(Request(root+'/workspace',data=profile,headers=headers))
        body=json.dumps({'primary_sport':'running','session_sport':'cycling','subjective':{},
            'swimming_safety':{},'planned_km':None}).encode()
        req=Request(root+'/analyze',data=body,headers=headers)
        result=json.load(urlopen(req))
        assert '结果已生成' in result['html']
        saved=json.load(urlopen(Request(root+'/profile',headers=headers)))['defaults']
        assert saved['sport_targets']['cycling']['watts_high']==120
        assert saved['race_plan']['distance_km']==100
        invalid=json.dumps({'primary_sport':'running','session_sport':'cycling',
            'sport_targets':{'cycling':{'hr_low':150,'hr_high':120}}}).encode()
        with pytest.raises(HTTPError) as bad:
            urlopen(Request(root+'/analyze',data=invalid,headers=headers))
        assert bad.value.code==400
        assert json.load(urlopen(Request(root+'/profile',headers=headers)))['profile']['goal']=='耐力'
        with pytest.raises(HTTPError) as cross:
            urlopen(Request(root+'/analyze',data=body,headers={**headers,'Origin':'https://example.com'}))
        assert cross.value.code==403
    finally:
        server.shutdown();server.server_close();thread.join()
