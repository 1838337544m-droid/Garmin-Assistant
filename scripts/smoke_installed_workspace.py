"""Open the installed CLI dashboard without a Garmin key or network sync."""
import json
import os
import sys
import tempfile
import threading
from urllib.parse import parse_qs, urlsplit
from urllib.request import Request, urlopen


def smoke():
    with tempfile.TemporaryDirectory(prefix='garmin-workspace-smoke-') as folder:
        os.environ['GARMIN_ASSISTANT_HOME'] = folder
        os.environ['GARMIN_ASSISTANT_KEY_FILE'] = os.path.join(folder, 'unused-key')
        from garmin_assistant import cli
        from garmin_local import dashboard

        errors = []
        workers = []

        def browser_open(url):
            def inspect():
                try:
                    html = urlopen(url, timeout=10).read().decode('utf-8')
                    for page in ('today', 'sports', 'capacity', 'decision', 'profile', 'energy'):
                        assert f'id="page-{page}"' in html, page
                    assert '两次长跑对比' in html
                    assert '<iframe' not in html
                    parsed = urlsplit(url)
                    token = parse_qs(parsed.query)['key'][0]
                    base = f'{parsed.scheme}://{parsed.netloc}'
                    headers = {'X-Dashboard-Key': token}
                    workspace = json.load(urlopen(Request(base + '/workspace', headers=headers), timeout=10))
                    assert 'sport_goals' in workspace['preferences']
                    assert 'race_plans' in workspace['preferences']
                    assert 'run_session_effort' in workspace['preferences']
                    urlopen(Request(base + '/close', data=b'{}', headers=headers), timeout=10).read()
                except Exception as exc:
                    errors.append(exc)
            worker = threading.Thread(target=inspect, daemon=True)
            workers.append(worker)
            worker.start()
            return True

        dashboard.webbrowser.open = browser_open
        sys.argv = ['garmin-assistant', 'dashboard']
        cli.main()
        for worker in workers:
            worker.join(timeout=15)
            assert not worker.is_alive(), 'Dashboard browser check timed out'
        if errors:
            raise errors[0]
        assert workers, 'CLI did not open the dashboard'
        print('INSTALLED_WORKSPACE_SIX_PAGES_OK')


if __name__ == '__main__':
    smoke()
