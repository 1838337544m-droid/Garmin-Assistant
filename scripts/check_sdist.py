"""Confirm source archives can rebuild the published Windows assets."""
import tarfile
import tomllib
from pathlib import Path


root = Path(__file__).resolve().parents[1]
version = tomllib.loads((root / 'pyproject.toml').read_text(encoding='utf-8'))['project']['version']
archive = root / 'dist' / f'garmin_assistant_api-{version}.tar.gz'
prefix = f'garmin_assistant_api-{version}/installer/'
required = {prefix + name for name in ('Install.cmd', 'Install.ps1', 'OneClick.cmd.in', 'Bootstrap.ps1.in')}
with tarfile.open(archive, 'r:gz') as package:
    actual = set(package.getnames())
missing = required - actual
if missing:
    raise SystemExit('Source archive is missing installer files: ' + ', '.join(sorted(missing)))
print('Source archive contains all Windows installer files')
