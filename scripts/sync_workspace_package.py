"""Copy the reviewed local workspace engine into the installable package.

Only explicit source modules are copied. The public local-mcp snapshot remains
the canonical source; private runtime files are never part of this operation.
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'local-mcp'
TARGET = ROOT / 'src' / 'garmin_local'
MODULES = (
    'athlete_profile', 'dashboard', 'dashboard_defaults', 'dashboard_history',
    'dashboard_page', 'distance_context', 'goal_guidance', 'history', 'menu',
    'prescription', 'readiness', 'report_ui', 'research', 'review_notes', 'run_comparison', 'session_targets',
    'sync', 'training', 'workspace',
)


def package_source(name):
    text = (SOURCE / f'{name}.py').read_text(encoding='utf-8')
    for module in MODULES:
        text = re.sub(rf'(?m)^([ \t]*)from {module} import ',
                      rf'\1from .{module} import ', text)
    return text


def run():
    TARGET.mkdir(parents=True, exist_ok=True)
    for name in MODULES:
        (TARGET / f'{name}.py').write_text(package_source(name), encoding='utf-8')
    (TARGET / 'LICENSE').write_bytes((SOURCE / 'LICENSE').read_bytes())
    print(f'Synced {len(MODULES)} workspace modules and license into package')


if __name__ == '__main__':
    run()
