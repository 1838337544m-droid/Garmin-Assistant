# 90-day Training Workspace Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Replace the form-first local training page with a 90-day multisport workspace that saves goals/profile/order and uses only source-supported Garmin data.

**Architecture:** Keep the current token-authorized loopback server and `TrainingWorkflow`. Add a small workspace-data module for validated local preferences and date-bounded aggregates; expose it through authenticated JSON routes. Rebuild the inline page as a responsive, dependency-free navigation shell that renders those fields and calls the existing analysis route only after a sport goal is saved.

**Tech Stack:** Python 3, existing standard-library HTTP server, local JSON/SQLite, inline HTML/CSS/JavaScript/SVG, pytest.

**Spec:** `docs/superpowers/specs/2026-11-30-90-day-training-workspace-design.md`

## Global Constraints

- Dashboard HTTP listener stays bound to `127.0.0.1` with per-launch token authorization.
- Loading the page never triggers Garmin sync, report generation, or third-party network requests.
- Only 90-day local activity summaries and existing history records feed charts.
- Missing, stale, or unsupported data remains unknown and is visibly labeled.
- Preferences contain profile/body fields, sport order, and per-sport goals only; never store keys, tokens, reports, or raw Garmin history there.
- Training decisions preserve existing symptom safety rules and only run for a sport with a saved goal.
- Preserve existing local API behavior and keep the public API edition unchanged.
- Public updates include source, tests, license, and documentation only; exclude private health data, config, reports, and worktrees.

## Review Focus

- Empty/partial/invalid history — empty states and valid data-only charts.
- Unknown or malformed sport/metric fields — omit from aggregates and preserve unknown coverage.
- Corrupt preferences JSON — return a clear error or safe empty state without overwriting the file.
- Missing body/profile or sport goals — no fabricated calculations or training decision.
- Token/Origin/Host failures — protected routes reject requests as before.

---

### Task 1: Validated workspace preferences and 90-day data model

**Files:**
- Create: `workspace.py`
- Create: `test_workspace.py`
- Modify: `dashboard_defaults.py` only if existing validation helpers are required (prefer a separate workspace file).

**Interfaces:**
- Consumes: `HistoryStore.load(start_date, end_date)`, existing profile/default files.
- Produces: `load_workspace_preferences(folder)`, `save_workspace_preferences(folder, payload)`, `build_workspace_data(history, preferences, defaults, as_of)`.
- Return JSON contains `as_of`, 90-day coverage, activity summaries/weekly aggregates by sport, saved sport order, body-derived BMI/REE where valid, per-sport goals, the existing race plan, metric availability, and source/model notes.

- [x] Test corrupt or absent preference storage, strict input validation, BMI/REE prerequisites and units, count-sorted initial ordering only after activity data exists, and manual ordering persistence.
- [x] Implement atomic local preference storage without touching Garmin DB or credential paths.
- [x] Build 90-day sport summaries from recognized activity rows only; preserve raw units, append newly recognized sports after saved ordering, and compute simple pace only from valid distance/duration.
- [x] Run the focused `unittest` suite and confirm only supported values appear.

### Task 2: Authenticated dashboard data and preference routes

**Files:**
- Modify: `dashboard.py`
- Modify: `test_dashboard.py`
- Add/update: `test_dashboard_workspace.py`

**Interfaces:**
- `GET /workspace` returns the prepared dashboard payload from cached local history without syncing.
- `POST /workspace` saves validated profile/body values, per-sport goals, sport order, and the existing editable race plan.
- Existing `POST /analyze` remains the one analysis entry point, rejects a sport lacking a saved, explicit goal, and passes a per-session goal override without overwriting the primary profile goal or changing Garmin records.

- [x] Add route tests for valid auth, denied host/origin/token, no sync on GET, and malformed JSON/fields.
- [x] Add server routes that use existing auth/size safeguards and the new workspace module; never overwrite corrupt preference storage on read.
- [x] Update `training.py`/`goal_guidance.py` only as needed for a validated per-session goal override; other-sport recommendations must retain the existing conservative safety template and disclose that it is not a validated event-specific plan.
- [x] Preserve `/latest`, `/profile`, `/progress`, `/close`, and prior report retention.
- [x] Run focused dashboard tests and verify page load requests no third-party resources.

### Task 3: Responsive multisport workspace UI

**Files:**
- Modify: `dashboard.py` inline `PAGE`.
- Modify: `README.md` usage guide.

**Interfaces:**
- Navigation sections: Today, Sports, Capacity, Training decision, Profile, Energy.
- Use `/workspace` for rendering; use `/workspace` POST for saved edits; use `/analyze` only for an explicitly targeted sport.
- Sport order controls update saved order; defaults are count-sorted only once.

- [x] Replace the single long form and iframe with the reviewed workspace shell, dense metrics, SVG trends, sport tabs, explicit empty states, and collapsed edit controls.
- [x] Add run/bike/swim/climb-specific labels/units and per-sport target fields.
- [x] Display Garmin Training Effect separately from local baseline/trend interpretations; use existing 14-valid-day readiness minimums for baseline displays and explain why unsupported models remain blank.
- [x] Add profile/body-formula and nutrition-source disclosures; do not show invented intake, energy, or predictions. Show intake unavailable because this API has no nutrition input source.
- [x] Document first-use navigation and how to update profile, reorder sports, save a goal, refresh Garmin, and generate analysis.
- [x] Run focused tests and a local synthetic browser smoke check at desktop and phone sizes; capture no real health data.

### Task 4: Private merge and public snapshot sync

**Files:**
- Modify public `local-mcp/` source, tests, docs, license snapshot only.
- Do not change public `src/garmin_assistant/`, API dashboard, installer, credentials, or health data.

- [ ] Review private diff and run the full private test suite plus release checks.
- [ ] Merge feature branch into private `main` and push private `origin/main` without force.
- [ ] Copy tracked source/tests/docs/license into public `local-mcp/`, preserving API-edition files/history.
- [ ] Run the public snapshot's tests and source checks.
- [ ] Commit and push public `main` without force; report exact commit IDs and both push results.
