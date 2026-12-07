# One-file Windows installer design

## Intent

A new user who receives the GitHub repository URL should find a single Windows download. Running that file should fetch the matching published package, verify it, install a private runtime, and open the existing local setup window for their own Garmin API key. A link pasted into a web chat cannot by itself run software on the user's device; the README must say this at the entry point.

## Approach

Keep the versioned ZIP installer and its setup UI. Add a small release asset, `Garmin-Assistant-<version>-Install.cmd`, as the primary Windows download. It downloads a version-pinned PowerShell bootstrap asset, verifies its build-time SHA-256, and runs it. The bootstrap downloads the same release's ZIP, verifies its build-time SHA-256, extracts it, and invokes the existing `Install.ps1`. The existing setup window handles private API-key entry and client selection.

The alternative of distributing a standalone unsigned EXE adds signing and packaging complexity without avoiding Windows or organization prompts. An AI-only prompt cannot install from an ordinary web chat. Both remain documented alternatives, with the one-file download as the default path.

## Boundaries and checks

- Official repository and fixed release tag only. No arbitrary repository URL executes code.
- Verify both downloaded script and ZIP before execution. Keep process-scoped PowerShell policy only.
- No API key, Garmin password, client config, or health record enters the bootstrap or its logs.
- On failure, show the stage and a local troubleshooting URL. Do not claim installation succeeded.
- Support a local-archive test path to run the bootstrap in CI without depending on a published release.
- Windows 10/11 interactive setup remains required; Python 3.12/3.13 with Tk is installed or requested by the existing installer.
- Bump the public package to 0.3.3, test the one-file flow, publish a new GitHub Release, and keep the older ZIP as a fallback.
