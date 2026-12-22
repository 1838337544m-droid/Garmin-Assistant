# Copyright (c) 2026 1838337544m-droid. All rights reserved.
"""Loopback-only interactive dashboard with per-launch authorization."""
import uuid
import json
import secrets
import threading
import webbrowser
from datetime import date, timedelta
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from .athlete_profile import load_profile, save_profile, PRIMARY_SPORTS
from .report_ui import render_dashboard
from .prescription import SESSION_SPORTS
from .dashboard_defaults import load_defaults, save_defaults
from .dashboard_history import load_latest, save_latest, coverage
from .session_targets import validate_targets, validate_race
from .goal_guidance import validate_benchmark
from .sync import local_today
from .workspace import (WorkspacePreferencesError, build_workspace_data,
                       ensure_sport_order, load_workspace_preferences,
                       save_workspace_preferences)
from .run_comparison import compare_saved


from .dashboard_page import PAGE
from .research import replace_local_file


def make_server(workflow, folder):
    folder=Path(folder).resolve()
    base_folder=folder
    pointer=folder/'dashboard-account'
    def account_workflow(account_folder):
        provider=type(workflow.service.fetch)(account_folder/'api-key',account_folder/'bearer-token.json')
        service=type(workflow.service)(account_folder/'cache.sqlite3',provider)
        return type(workflow)(service,account_folder)
    if pointer.is_file():
        account_id=uuid.UUID(pointer.read_text(encoding='ascii'))
        folder=base_folder/'dashboard-accounts'/account_id.hex
        workflow=account_workflow(folder)
    token=secrets.token_urlsafe(32)
    lock=threading.Lock()
    progress={'phase':'idle','message':''}

    class Handler(BaseHTTPRequestHandler):
        def log_message(self,*args):
            pass  # URLs and results may contain private data.

        def respond(self,status,data,html=False):
            payload=data.encode('utf-8') if html else json.dumps(data,ensure_ascii=False).encode('utf-8')
            self.send_response(status)
            self.send_header('Content-Type','text/html; charset=utf-8' if html else 'application/json; charset=utf-8')
            self.send_header('Cache-Control','no-store')
            self.send_header('Referrer-Policy','no-referrer')
            self.send_header('X-Content-Type-Options','nosniff')
            self.send_header('Content-Length',str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)

        def authorized(self,page=False):
            expected=f'127.0.0.1:{self.server.server_port}'
            if self.headers.get('Host')!=expected:
                return False
            origin=self.headers.get('Origin')
            if origin and origin!='http://'+expected:
                return False
            supplied=(parse_qs(urlsplit(self.path).query).get('key',[''])[0] if page else self.headers.get('X-Dashboard-Key',''))
            return secrets.compare_digest(supplied,token)

        def do_GET(self):
            route=urlsplit(self.path).path
            if not self.authorized(route=='/'):
                return self.respond(403,{'error':'请使用启动时打开的页面。'})
            if route=='/':
                return self.respond(200,PAGE,True)
            if route=='/connection':
                key_file=getattr(getattr(getattr(workflow,'service',None),'fetch',None),'key_file',None)
                return self.respond(200,{'saved':bool(key_file and key_file.is_file())})
            if route=='/progress':
                return self.respond(200,dict(progress))
            if route=='/latest':
                result=load_latest(folder,getattr(workflow,'report_folder',None))
                if result:
                    try:
                        report={key:result[key] for key in ('as_of','target_date','generated_at',
                            'primary_sport','session_sport','goal','decision','recommendation',
                            'prescription','metrics','flags','missing','sync','goal_guidance',
                            'race_context','research') if key in result}
                        return self.respond(200,{'has_result':True,'report':report,
                            'html':render_dashboard(result,show_controls=False),'coverage':coverage(result)})
                    except (ValueError,TypeError,KeyError):
                        return self.respond(200,{'has_result':False,'message':'上次报告无法显示，请更新分析。'})
                return self.respond(200,{'has_result':False,'message':'还没有分析记录。设置目标后点击“生成第一份分析”。'})
            if route=='/profile':
                try:
                    return self.respond(200,{'profile':load_profile(folder),'defaults':load_defaults(folder)})
                except ValueError:
                    return self.respond(200,{'profile':None})
            if route=='/workspace':
                try:
                    end=date.fromisoformat(local_today())
                    start=end-timedelta(days=89)
                    preferences=load_workspace_preferences(folder)
                    defaults=load_defaults(folder)
                    if not (folder/'workspace-preferences.json').exists() and any(
                            key in defaults for key in ('race_plan','sport_targets','running_benchmark')):
                        migration={key:defaults[key] for key in
                                   ('race_plan','sport_targets','running_benchmark') if key in defaults}
                        preferences=save_workspace_preferences(folder,migration)
                    history=workflow.store.load(start.isoformat(),end.isoformat())
                    current={**defaults,'profile':load_profile(folder),'sync':workflow.store.latest()}
                    data=build_workspace_data(history,preferences,current,end.isoformat())
                    ordered=ensure_sport_order(folder,preferences,data['activity_counts'])
                    if ordered!=preferences:
                        preferences=ordered
                        data=build_workspace_data(history,preferences,current,end.isoformat())
                    data['preferences']=preferences
                    return self.respond(200,data)
                except WorkspacePreferencesError as exc:
                    return self.respond(409,{'error':str(exc)})
                except (ValueError,TypeError,OSError):
                    return self.respond(500,{'error':'本机趋势暂时无法读取；原有数据未更改。'})
            self.respond(404,{'error':'页面不存在'})

        def do_POST(self):
            nonlocal workflow,folder
            if not self.authorized():
                return self.respond(403,{'error':'页面授权已失效，请重新打开日报。'})
            if urlsplit(self.path).path=='/close':
                self.respond(200,{'closed':True})
                threading.Thread(target=self.server.shutdown,daemon=True).start()
                return
            route=urlsplit(self.path).path
            if route=='/connect':
                if not lock.acquire(blocking=False):
                    return self.respond(409,{'error':'请等待当前同步完成。'})
                candidate=None
                try:
                    size=int(self.headers.get('Content-Length','0'))
                    if not 0<size<=8192: raise ValueError()
                    key=json.loads(self.rfile.read(size))['key'].strip()
                    if not key or any(c.isspace() for c in key): raise ValueError()
                    ident=uuid.uuid4().hex
                    candidate=base_folder/'dashboard-accounts'/ident
                    candidate.mkdir(mode=0o700,parents=True)
                    with (candidate/'api-key').open('x',encoding='utf8') as stream:
                        stream.write(key)
                    (candidate/'api-key').chmod(0o600)
                    next_workflow=account_workflow(candidate)
                    result=next_workflow.sync(days=93)
                    if result.get('status')!='ok':
                        return self.respond(400,{'error':'新连接同步失败，请检查密钥及网络后重试。'})
                    pending=pointer.with_suffix('.'+ident)
                    try:
                        pending.write_text(ident,encoding='ascii')
                        replace_local_file(pending,pointer)
                    finally:
                        pending.unlink(missing_ok=True)
                    workflow,folder=next_workflow,candidate
                    candidate=None
                    return self.respond(200,{'sync':{'status':'ok'}})
                except Exception:
                    return self.respond(400,{'error':'未能保存新连接。'})
                finally:
                    if candidate is not None:
                        import shutil
                        shutil.rmtree(candidate,ignore_errors=True)
                    lock.release()
            if route=='/run-comparison':
                try:
                    size=int(self.headers.get('Content-Length','0'))
                    if not 0<size<=256:raise ValueError()
                    body=json.loads(self.rfile.read(size))
                    if (not isinstance(body,dict) or set(body)!={'first_id','second_id'} or
                            any(type(body[key]) is not int or body[key]<=0 for key in body)):
                        raise ValueError()
                    result=compare_saved(workflow,folder,local_today(),body['first_id'],body['second_id'])
                    self.respond(400 if 'error' in result else 200,result)
                except (ValueError,TypeError,KeyError,WorkspacePreferencesError):
                    self.respond(400,{'error':'请选择最近 90 天内两条不同的已识别跑步记录。'})
                return
            if route=='/workspace':
                try:
                    size=int(self.headers.get('Content-Length','0'))
                    if not 0<size<=16384:raise ValueError()
                    body=json.loads(self.rfile.read(size))
                    if not isinstance(body,dict) or set(body)-{'preferences','primary_profile'}:
                        raise ValueError()
                    prefs_payload=body.get('preferences',{})
                    if not isinstance(prefs_payload,dict):raise ValueError()
                    profile_input=body.get('primary_profile')
                    if profile_input is not None:
                        if (not isinstance(profile_input,dict) or set(profile_input)-
                            {'primary_sport','goal','goal_date','experience_note'}):raise ValueError()
                        if profile_input.get('primary_sport') not in PRIMARY_SPORTS:raise ValueError()
                        if not isinstance(profile_input.get('goal'),str) or not 0<len(profile_input['goal'].strip())<=500:raise ValueError()
                        if profile_input.get('goal_date') is not None:
                            date.fromisoformat(profile_input['goal_date'])
                        if profile_input.get('experience_note') is not None and (
                                not isinstance(profile_input['experience_note'],str) or len(profile_input['experience_note'])>500):
                            raise ValueError()
                    preferences=save_workspace_preferences(folder,prefs_payload)
                    existing_profile=load_profile(folder)
                    if profile_input is not None and (not existing_profile or any(
                            existing_profile.get(key)!=profile_input.get(key) for key in
                            ('primary_sport','goal','goal_date','experience_note'))):
                        profile=save_profile(folder,profile_input['primary_sport'],profile_input['goal'],
                            profile_input.get('goal_date'),profile_input.get('experience_note'))
                    else:
                        profile=existing_profile
                    current=load_defaults(folder)
                    defaults_changed=False
                    for key in ('race_plan','sport_targets','running_benchmark'):
                        if key in prefs_payload:
                            current[key]=preferences[key]
                            defaults_changed=True
                    if defaults_changed:
                        from .research import atomic_json
                        atomic_json(folder/'dashboard-defaults.json',current)
                    self.respond(200,{'profile':profile,'preferences':preferences,'saved':True})
                except (WorkspacePreferencesError,ValueError,TypeError,KeyError):
                    self.respond(400,{'error':'设置无效，未保存。请检查运动目标、比赛资料与个人档案。'})
                return
            if route=='/sync':
                if not lock.acquire(blocking=False):
                    return self.respond(409,{'error':'已有同步或分析进行中，请等待完成。'})
                try:
                    progress.update(phase='syncing',message='正在读取 Garmin 最近 93 天记录')
                    result=workflow.sync(days=93)
                    phase='complete' if result.get('status')=='ok' else 'failed'
                    progress.update(phase=phase,message=(
                        '93 天本机历史已更新。' if phase=='complete' else
                        '同步不完整；保留已成功写入的区间，并显示缺失情况。'))
                    self.respond(200,{'sync':result})
                except Exception:
                    progress.update(phase='failed',message='Garmin 同步未完成；请检查网络或连接设置。')
                    self.respond(500,{'error':'同步未完成；请检查网络或连接设置后重试。'})
                finally:
                    lock.release()
                return
            if route!='/analyze':
                return self.respond(404,{'error':'页面不存在'})
            if not lock.acquire(blocking=False):
                return self.respond(409,{'error':'已有分析进行中，请等待完成。'})
            try:
                progress.update(phase='preparing',message='正在保存设置')
                size=int(self.headers.get('Content-Length','0'))
                if not 0<size<=8192:
                    raise ValueError()
                body=json.loads(self.rfile.read(size))
                if body.get('session_sport') not in SESSION_SPORTS-{'other'}:
                    raise ValueError()
                profile=load_profile(folder)
                if not profile:
                    return self.respond(400,{'error':'请先在个人档案中保存长期主项和目标。'})
                preferences=load_workspace_preferences(folder)
                goal=preferences.get('sport_goals',{}).get(body['session_sport'],{})
                if not goal.get('enabled') or not goal.get('text'):
                    return self.respond(400,{'error':'先为本次运动保存一个明确目标，再生成训练分析。'})
                if body.get('primary_sport') not in (None,profile['primary_sport']):
                    raise ValueError()
                subjective=body.get('subjective',{})
                allowed={'pain_0_10','fatigue_0_10','illness','pain_with_walking','focal_bone_pain','chest_pain','fainting'}
                if not isinstance(subjective,dict) or set(subjective)-allowed:
                    raise ValueError()
                for k,v in subjective.items():
                    if k.endswith('_0_10'):
                        if type(v) not in (int,float) or not 0<=v<=10: raise ValueError()
                    elif type(v) is not bool: raise ValueError()
                swim=body.get('swimming_safety',{})
                planned=body.get('planned_km')
                if planned is not None and (type(planned) not in (int,float) or not 0<planned<=100):
                    raise ValueError()
                if not isinstance(swim,dict) or set(swim)-{'shoulder_pain','swimming_alone'} or any(type(v) is not bool for v in swim.values()):
                    raise ValueError()
                targets=validate_targets(body.get('sport_targets',preferences.get('sport_targets',{})))
                current_defaults=load_defaults(folder)
                legacy_race=preferences.get('race_plan',{'enabled':False})
                race_plan=preferences.get('race_plans',{}).get(body['session_sport'])
                if race_plan is None:
                    race_plan=legacy_race if legacy_race.get('sport')==body['session_sport'] else {'enabled':False}
                validate_race(race_plan)
                benchmark=preferences.get('running_benchmark')
                validate_benchmark(benchmark)
                saved_body={**body,'primary_sport':profile['primary_sport'],'goal':profile['goal'],
                    'sport_targets':targets,
                    'race_plan':race_plan,
                    'running_benchmark':benchmark}
                saved,subjective,swim=save_defaults(folder,saved_body)
                def update_phase(phase):
                    progress.update(phase=phase)
                result=workflow.assess_session(body['session_sport'],subjective=subjective,swimming_safety=swim,
                    planned_km=planned if body['session_sport']=='running' else None,
                    goal_override=goal['text'],race_plan_override=race_plan,progress=update_phase)
                progress.update(phase='saving')
                html=render_dashboard(result,show_controls=False)
                save_latest(folder,result)
                progress.update(phase='complete')
                self.respond(200,{'html':html,'coverage':coverage(result)})
            except (ValueError,TypeError,KeyError):
                progress.update(phase='failed',message='请检查运动、目标与身体感受，然后重试。')
                self.respond(400,{'error':'输入无效，请检查运动、目标与身体感受。'})
            except Exception:
                progress.update(phase='failed',message='更新未完成；请检查网络与设置中的 Garmin 连接，然后重试。上次结果仍保留。')
                self.respond(500,{'error':'分析未完成。请确认已在设置中配置 Garmin 密钥、网络可用，然后重试。'})
            finally:
                lock.release()

    server=ThreadingHTTPServer(('127.0.0.1',0),Handler)
    server.daemon_threads=True
    return server,f'http://127.0.0.1:{server.server_port}/?key={token}'


def run(workflow,folder):
    server,url=make_server(workflow,folder)
    webbrowser.open(url)
    try:
        server.serve_forever()
    finally:
        server.server_close()
