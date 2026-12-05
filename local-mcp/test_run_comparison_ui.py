"""Exercise the real embedded JavaScript when Node is available."""
import shutil
import subprocess
from pathlib import Path

import pytest


@pytest.mark.skipif(not shutil.which('node'), reason='Node is unavailable')
def test_selection_or_effort_edits_clear_a_previous_comparison():
    script = r'''
const fs=require('fs'),vm=require('vm');
let js=fs.readFileSync('dashboard_page.py','utf8').match(/<script>([\s\S]*?)<\/script>/)[1].replace(/boot\(\);\s*$/,'');
const context={document:{getElementById:()=>({}),querySelectorAll:()=>[]},location:{search:''},URLSearchParams,window:{},setTimeout:()=>{},setInterval:()=>{}};
vm.createContext(context);vm.runInContext(js,context);
vm.runInContext('workspace={preferences:{run_session_effort:{"101":7,"102":4}}}',context);
const first={value:'101'},second={value:'102'},a={value:''},b={value:''},output={innerHTML:'',textContent:''},button={};
const items={'[data-run-select="first"]':first,'[data-run-select="second"]':second,
 '[data-run-effort="first"]':a,'[data-run-effort="second"]':b,
 '[data-run-result]':output,'[data-compare-runs]':button};
const panel={querySelector:key=>items[key]};
context.panel=panel;context.runs=[{activity_id:101},{activity_id:102},{activity_id:103}];
vm.runInContext('setupRunComparison(panel,{activities:runs})',context);
output.innerHTML='OLD RESULT';second.value='103';second.onchange();
if(output.innerHTML)throw Error('stale result after activity selection');
output.innerHTML='OLD RESULT';a.value='8';a.oninput();
if(output.innerHTML)throw Error('stale result after rating edit');
'''
    result = subprocess.run(['node', '-e', script], cwd=Path(__file__).parent,
                            capture_output=True, text=True)
    assert result.returncode == 0, result.stderr


@pytest.mark.skipif(not shutil.which('node'), reason='Node is unavailable')
def test_expired_ratings_are_dropped_before_new_save():
    script = r'''
const fs=require('fs'),vm=require('vm');
let js=fs.readFileSync('dashboard_page.py','utf8').match(/<script>([\s\S]*?)<\/script>/)[1].replace(/boot\(\);\s*$/,'');
const context={document:{getElementById:()=>({}),querySelectorAll:()=>[]},location:{search:''},URLSearchParams,window:{},setTimeout:()=>{},setInterval:()=>{}};
vm.createContext(context);vm.runInContext(js,context);
const result=vm.runInContext('retainedRunEffort({"1":5,"101":7},[{activity_id:101},{activity_id:102}])',context);
if(JSON.stringify(result)!=='{"101":7}')throw Error('expired effort retained');
'''
    result = subprocess.run(['node', '-e', script], cwd=Path(__file__).parent,
                            capture_output=True, text=True)
    assert result.returncode == 0, result.stderr


@pytest.mark.skipif(not shutil.which('node'), reason='Node is unavailable')
def test_edit_during_pending_save_cannot_render_an_old_pair():
    script = r'''
const fs=require('fs'),vm=require('vm');
let js=fs.readFileSync('dashboard_page.py','utf8').match(/<script>([\s\S]*?)<\/script>/)[1].replace(/boot\(\);\s*$/,'');
const context={document:{getElementById:()=>({}),querySelectorAll:()=>[]},location:{search:''},URLSearchParams,window:{},setTimeout:()=>{},setInterval:()=>{},pending:{},calls:[]};
vm.createContext(context);vm.runInContext(js,context);
vm.runInContext('workspace={preferences:{run_session_effort:{"101":7,"102":4}}};savePreferences=()=>new Promise(resolve=>pending.resolve=resolve);api=async()=>{calls.push(1);return {ok:true,data:{cards:[],explanation:"OLD",boundary:"",next_action:"",source:{}}}}',context);
const first={value:'101'},second={value:'102'},a={value:''},b={value:''},output={innerHTML:'',textContent:''},button={disabled:false};
const items={'[data-run-select="first"]':first,'[data-run-select="second"]':second,
 '[data-run-effort="first"]':a,'[data-run-effort="second"]':b,
 '[data-run-result]':output,'[data-compare-runs]':button};
context.panel={querySelector:key=>items[key]};context.runs=[{activity_id:101},{activity_id:102},{activity_id:103}];
vm.runInContext('setupRunComparison(panel,{activities:runs})',context);
a.value=String(a.value);b.value=String(b.value);
(async()=>{const task=button.onclick();second.value='103';second.onchange();context.pending.resolve();await task;
 if(output.innerHTML||context.calls.length)throw Error('old request rendered after selection changed');
})().catch(error=>{console.error(error);process.exitCode=1});
'''
    result = subprocess.run(['node', '-e', script], cwd=Path(__file__).parent,
                            capture_output=True, text=True)
    assert result.returncode == 0, result.stderr
