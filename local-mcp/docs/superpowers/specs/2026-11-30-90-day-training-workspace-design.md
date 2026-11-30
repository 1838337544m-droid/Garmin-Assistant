# 90-day multisport training workspace

## Intent

Replace the long, form-first training report page with a clear local workspace that helps an athlete understand recent activity, recovery signals, sport-specific goals, and the next decision. The UI is based on the previously reviewed interactive prototype and borrows interaction patterns from Garmin Connect, COROS, and Oura without copying their branding or implying access to their proprietary scoring.

## Goals

- Use a single local page with persistent navigation for Today, Sports, Capacity, Training decision, Profile, and Energy.
- Use a 90-day lookback for sport frequency and trend charts. Initialize sport order by 90-day activity count once, then preserve the user's order until they edit it.
- Give each supported sport a goal editor using appropriate units and persist it locally. A dynamic recommendation is requested only for a sport with an explicitly saved goal.
- Present only fields returned by Garmin or entered by the user. Mark absent values and unsupported computations as unavailable, with a plain explanation.
- Let users edit profile/body-composition values and subjective state without requiring them to re-enter unchanged settings each time.
- Combine Garmin-returned training-effect and wellness fields with clearly named evidence-based methods only when their required inputs exist. Never claim to reproduce Garmin Firstbeat, COROS EvoLab, or Oura algorithms.
- Keep the UI and saved preferences local, loopback-only, token-authorized, and separate from credentials and the raw health database.

## Non-goals and anti-goals

- No Garmin/Strava/COROS/Oura account connection, third-party platform access, or outbound health-data transfer.
- No invented VO2 max, power zones, training readiness, race prediction, running-economy lab result, body composition, or nutrition intake.
- No automatic goal changes, training-plan writes to Garmin, automatic code updates, or unattended sync when the page opens.
- No medical diagnosis, injury probability, or calorie-deficit prescription.
- No change to the public API-edition dashboard or its history.

## Approved approach

1. **Rebuild the existing local dashboard in place (selected):** retain its loopback server, launch command, authorization token, save locations, and analysis workflow; replace the single long form and report iframe with a responsive workspace and structured JSON endpoints. This keeps one secure local entry point and avoids duplicating Garmin state.
2. Build a second standalone dashboard service: rejected because it duplicates persistence, authorization, and sync behavior and adds another launch path.
3. Restyle the existing form and iframe: rejected because it cannot deliver persistent sport navigation, saved ordering, per-sport trends, or profile modules.

## Experience and data behavior

- **Today:** show last successful local sync and latest analysis date; opening the page never syncs. A deliberate refresh action can sync up to 93 days and show progress, gaps, and errors.
- **Sports:** show all recognized supported sports, 90-day counts and weekly distance/time/frequency from activity summaries. If the stored order is absent and there is activity data, sort by count and save it once; if there is no data yet, wait until a sync provides activities. Provide explicit up/down ordering controls and persist edits; newly recognized sports append after the saved order.
- **Sport detail:** show actual summary fields where present (distance, duration, pace, average heart rate, elevation, Garmin aerobic/anaerobic Training Effect, and power/cadence only when returned). Do not infer missing fields or blend activities from different sports.
- **Goals:** store a separate editable goal per sport, while preserving the existing primary-sport profile and race-plan settings. For structured distance/time goals, compare only an observed same-sport session with a comparable distance and label it as an observed training session, not a race-performance estimate. Preserve the original target; all alternatives are proposals.
- **Capacity and recovery:** display dated HRV, sleep, resting heart rate, steps, stress, Body Battery, and training-effect fields against personal baselines where sufficient history exists. Keep Garmin-native fields separate from local calculations. Describe model inputs and limitations.
- **Training decision:** only enable analysis for a selected sport with a saved goal. Reuse existing safety gates and current analysis pipeline, with a per-session goal override that does not overwrite the primary goal. Show 90-day same-sport frequency/volume beside the result; other-sport sessions are not converted into equivalent load. For non-running sports, label the existing conservative session prescription as a general template, not a validated event-specific plan. Unknown symptoms stay unknown. Show overload concerns before goal alternatives; do not lower safety gates to satisfy a goal.
- **Profile/body:** allow local manual entry of age, height, body mass, body-fat percentage, and muscle mass; use sex constant only when provided for the Mifflin–St Jeor calculation. BMI and resting-energy estimates are labeled derived and approximate, not diagnoses or measured basal metabolism. Missing entries remain empty.
- **Energy/nutrition:** show energy expenditure only when the stored Garmin summary contains it. The current API has no food-intake source or nutrition logger, so show that intake/macros are unavailable and do not generate calorie or macro prescriptions.

## Calls left to the implementer

- Use plain HTML/CSS/JavaScript served by the existing Python standard-library loopback server; no new web framework or external JS runtime.
- Store workspace-only preferences in a new validated JSON file beside the existing local profile/defaults. Continue storing Garmin health/activity records only in the existing SQLite history.
- Build charts from inline SVG/canvas and server-prepared 90-day aggregates so the page has no external assets, analytics, or CDN requests.
- Keep any model comparison explicit: Garmin Training Effect is shown only when returned; this MCP does not reproduce Garmin Firstbeat, COROS EvoLab, or Oura scoring. A fitness–fatigue model is descriptive unless individually fitted; running economy requires oxygen-consumption data; race-time models require valid sport-specific performance tests. Unavailable means no score is rendered, with a clear explanation of the missing inputs.

## Sources reviewed

- Garmin Connect interface organization and customization: https://www.garmin.com/en-US/newsroom/press-release/wearables-health/garmin-connect-gets-a-new-look-simplified-design-provides-a-more-customized-experience/ (Garmin, 2024-02-20).
- Garmin Training Effect description and Firstbeat attribution: https://www8.garmin.com/manuals-apac/webhelp/fenix7series/EN-SG/GUID-6F726699-0535-4A66-8F51-84A31CE81CD5-8601.html (Garmin manual; accessed 2026-11-30).
- COROS activity summary, selectable statistics, and sport-specific details: https://support.coros.com/hc/en-us/articles/15284799576980-Activities-Page-Activity-Summary (COROS Help Center; accessed 2026-11-30).
- COROS training hub trends and time windows: https://support.coros.com/hc/en-us/articles/4412383468180-COROS-Training-Hub-Athlete-Tutorial (COROS Help Center; accessed 2026-11-30).
- Oura Today/Vitals/My Health structure, personal baseline, and missing-data states: https://support.ouraring.com/hc/en-us/articles/360058599753-How-to-Use-the-Oura-App (updated 2026-10-07).
- Running economy requires relating oxygen cost to speed, so pace/HR alone is not a direct measurement: https://bjsm.bmj.com/content/51/10/831 (Kreher, 2017; accessed 2026-11-30).
- Mifflin–St Jeor source population and resting-energy estimate: https://pubmed.ncbi.nlm.nih.gov/2305711/ (Mifflin et al., 1990; accessed 2026-11-30).

## Acceptance criteria

- The local dashboard uses the approved multi-section workspace layout on desktop and mobile.
- Opening it does not read credentials, sync Garmin, or generate analysis; all user data stays local.
- Empty databases, partial syncs, unknown activity types, absent metrics, and invalid saved settings render explicit empty states without exceptions.
- 90-day counts and aggregates are computed from date-bounded activity history; the initial sport sort is saved once and manual reorder survives refresh.
- Profile and per-sport goals survive refresh and can be edited without repeating unchanged entries.
- Only a sport with an explicitly saved goal can start its training analysis.
- Running pace uses min:sec/km; swim pace uses min:sec/100 m; cycling/climbing fields are sport-specific.
- No proprietary third-party score, race prediction, body composition, or nutrition value is displayed without its supported source/input.
- Existing loopback authorization, close action, and report-retention behavior remain intact.
- The source and documentation are synchronized to the public `local-mcp/` snapshot, while API-edition files remain unchanged.
