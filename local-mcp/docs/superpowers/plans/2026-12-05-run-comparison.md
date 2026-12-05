# Two-run comparison plan

1. Add failing tests for saving and reloading bounded per-activity whole-session effort ratings, rejecting malformed input, and surfacing ratings in the 90-day running activity projection. Implement in `workspace.py`.
2. Add failing tests for a pure comparison formatter that distinguishes Garmin observations, user ratings, missing prior ratings, today-only fatigue, and incomplete sync. Implement `run_comparison.py`; do not change `training.py` decisions.
3. Add failing route/UI integration checks using a temporary dashboard and synthetic activities. Add a running-only selection panel in `dashboard_page.py` with responsive two-column cards, explicit sources, optional per-activity rating entry, and an expand-to-detail interaction. Save through existing authenticated `/workspace` route and refresh the local projection.
4. Run relevant tests, full available test suite, inspect the rendered UI, then merge into private main. Push private main, synchronize only tracked source/tests/docs/license into public `Garmin-Assistant/local-mcp/`, test public snapshot, push public main without force, and verify both remotes.

Review focus: duplicate/absent activity IDs, malformed rating values, same run selected twice, missing distance or pace, incomplete sync, mobile stacking, and any effect on training dose.
