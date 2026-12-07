"""Release bootstrap checks use synthetic packages, never athlete state."""
import hashlib
import http.server
import os
import shutil
import subprocess
import sys
import threading
from pathlib import Path

import pytest

from scripts import build_installer


ROOT = Path(__file__).resolve().parents[1]


def _synthetic_release(tmp_path, monkeypatch):
    (tmp_path / 'dist').mkdir()
    (tmp_path / 'installer').mkdir()
    (tmp_path / 'pyproject.toml').write_text('[project]\nversion = "0.3.3"\n', encoding='utf-8')
    for name in ('Install.cmd', 'Install.ps1', 'Bootstrap.ps1.in', 'OneClick.cmd.in'):
        shutil.copyfile(ROOT / 'installer' / name, tmp_path / 'installer' / name)
    (tmp_path / 'dist' / 'garmin_assistant_api-0.3.3-py3-none-any.whl').write_bytes(b'synthetic wheel')
    monkeypatch.setattr(build_installer, 'ROOT', tmp_path)
    build_installer.build()
    return tmp_path / 'dist'


def test_one_file_installer_pins_version_and_both_hashes(tmp_path, monkeypatch):
    dist = _synthetic_release(tmp_path, monkeypatch)
    zip_file = dist / 'Garmin-Assistant-0.3.3-Windows-Installer.zip'
    script_file = dist / 'Garmin-Assistant-0.3.3-Bootstrap.ps1'
    command_file = dist / 'Garmin-Assistant-0.3.3-Install.cmd'
    script = script_file.read_text(encoding='utf-8-sig')
    command = command_file.read_text(encoding='utf-8')
    assert hashlib.sha256(zip_file.read_bytes()).hexdigest().upper() in script.upper()
    assert hashlib.sha256(script_file.read_bytes()).hexdigest().upper() in command.upper()
    assert '/releases/download/v0.3.3/' in script
    assert '/releases/download/v0.3.3/' in command
    assert 'https://github.com/1838337544m-droid/Garmin-Assistant' in command


@pytest.mark.skipif(sys.platform != 'win32', reason='Windows PowerShell bootstrap')
def test_bootstrap_rejects_tampered_local_archive(tmp_path, monkeypatch):
    dist = _synthetic_release(tmp_path, monkeypatch)
    bad = tmp_path / 'tampered.zip'
    bad.write_bytes(b'not the built package')
    result = subprocess.run(
        ['powershell.exe', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File',
         str(dist / 'Garmin-Assistant-0.3.3-Bootstrap.ps1'), '-ArchivePath', str(bad),
         '-InstallRoot', str(tmp_path / 'should-not-exist'), '-SkipSetup', '-SkipShortcuts'],
        capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=30,
    )
    assert result.returncode != 0
    assert 'checksum' in (result.stdout + result.stderr).lower()
    assert not (tmp_path / 'should-not-exist').exists()


def _run_one_click_from_local_server(tmp_path, monkeypatch, served_script, match_hash):
    dist = _synthetic_release(tmp_path, monkeypatch)
    original_script = dist / 'Garmin-Assistant-0.3.3-Bootstrap.ps1'
    command = (dist / 'Garmin-Assistant-0.3.3-Install.cmd').read_text(encoding='utf-8')

    class Handler(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            self.send_response(200)
            self.send_header('Content-Length', str(len(served_script)))
            self.end_headers()
            self.wfile.write(served_script)

        def log_message(self, *_args):
            pass

    server = http.server.ThreadingHTTPServer(('127.0.0.1', 0), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        original_url = 'https://github.com/1838337544m-droid/Garmin-Assistant/releases/download/v0.3.3/Garmin-Assistant-0.3.3-Bootstrap.ps1'
        command = command.replace(original_url, f'http://127.0.0.1:{server.server_port}/bootstrap.ps1')
        if match_hash:
            command = command.replace(hashlib.sha256(original_script.read_bytes()).hexdigest(), hashlib.sha256(served_script).hexdigest())
        launcher = tmp_path / 'one click test.cmd'
        launcher.write_text(command, encoding='ascii')
        return subprocess.run(
            [os.environ['COMSPEC'], '/c', str(launcher)], input='\n',
            capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=30,
        )
    finally:
        server.shutdown()
        thread.join(timeout=5)


@pytest.mark.skipif(sys.platform != 'win32', reason='Windows CMD and PowerShell 5.1')
def test_one_click_rejects_changed_script_before_execution(tmp_path, monkeypatch):
    marker = tmp_path / 'must-not-run.txt'
    script = f"Set-Content -LiteralPath '{marker}' -Value ran\n".encode('utf-8')
    result = _run_one_click_from_local_server(tmp_path, monkeypatch, script, match_hash=False)
    assert result.returncode != 0
    assert 'checksum mismatch' in (result.stdout + result.stderr).lower()
    assert not marker.exists()


@pytest.mark.skipif(sys.platform != 'win32', reason='Windows CMD and PowerShell 5.1')
@pytest.mark.parametrize(('code', 'expected_success'), [(0, True), (7, False)])
def test_one_click_reports_bootstrap_exit(tmp_path, monkeypatch, code, expected_success):
    result = _run_one_click_from_local_server(tmp_path, monkeypatch, f'exit {code}\n'.encode(), match_hash=True)
    assert (result.returncode == 0) is expected_success
