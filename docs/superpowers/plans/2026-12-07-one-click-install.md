# One-file Windows Installer Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** A Windows user downloads one file from GitHub Releases, runs it, and reaches the local API setup window.

**Architecture:** Generate a version-pinned CMD release asset and PowerShell bootstrap after building the wheel and ZIP. Chain SHA-256 checks before running the existing installer. Test the bootstrap with a local ZIP in Windows CI.

**Tech Stack:** Python build scripts, Windows CMD, PowerShell 5.1, pytest, GitHub Actions.

**Spec:** `docs/superpowers/specs/2026-12-07-one-click-install-design.md`

## Global Constraints

- Use only the official `1838337544m-droid/Garmin-Assistant` repository and release version 0.3.3.
- Never read or log credentials, client config, or athlete data in bootstrap tests.
- Keep the existing ZIP and setup UI available.

## Review Focus

- Tampered bootstrap or ZIP fails before execution.
- GitHub download failure gives a readable error.
- Local-archive CI path cannot bypass the ZIP checksum.
- Spaces and Chinese characters in installation paths work.
- Setup exit failure propagates to the launcher.

---

### Task 1: Bootstrap and build assets

**Files:** `installer/Bootstrap.ps1.in`, `installer/OneClick.cmd.in`, `scripts/build_installer.py`, `scripts/release_assets.py`, `tests/test_easy_installer.py`

- [ ] Add failing tests for generated names, pinned URLs, embedded checksums, and tampered archive rejection.
- [ ] Generate the two new assets from the built ZIP and script templates; include both in release checksums.
- [ ] Test the asset builder and checksum list.

### Task 2: Installation smoke check and entry copy

**Files:** `.github/workflows/ci.yml`, `README.md`, `docs/EASY_INSTALL.md`, `docs/INSTALL_WITH_AI.md`, `CHANGELOG.md`, `pyproject.toml`, `src/garmin_assistant/__init__.py`

- [ ] Replace the Windows ZIP-only smoke step with the local-archive bootstrap path and verify the installed workspace.
- [ ] Show the one-file download first, explain what happens after opening it, and distinguish local agents from web chats.
- [ ] Bump version to 0.3.3 and document the change.
- [ ] Run tests, release checks, build, and isolated installation.

### Task 3: Publish and verify

- [ ] Commit and fast-forward public `main`, push it, then create/push `v0.3.3`.
- [ ] Confirm GitHub Actions and Release assets, including the one-file CMD.
- [ ] Download the published CMD on a clean test path and verify the install with setup skipped; report the remaining real-device limitations.
