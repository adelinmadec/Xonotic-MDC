# Xonotic PSP port workspace

This is a native PSP porting workspace, not a repackaging of the desktop executable.

## Upstream source of truth

The port now acquires source through the official Xonotic superproject:

- Xonotic superproject: https://gitlab.com/xonotic/xonotic
- DarkPlaces engine: fetched by the superproject's own `./all` tool
- Xonotic gamecode and core data: `data/xonotic-data.pk3dir`
- Required build dependencies: `d0_blind_id` and `gmqcc`

The workflow deliberately uses `./all update -l best` rather than independently guessing repository URLs or mixing unrelated forks. It disables optional map/music/editor/website/statistics repositories during the initial engine and gamecode port audit. Exact upstream commit IDs are saved in the workflow artifact.

## Verified milestones

- PSPSDK smoke-test PBP: builds successfully. It is only a toolchain test, not the game.
- Official Xonotic source acquisition: configured in `.github/workflows/psp-source-audit.yml`.
- DarkPlaces compatibility audit: runs against the acquired upstream engine checkout.
- Native PSP engine port: not yet implemented.
- Playable Xonotic PBP / ISO: not yet available.

## Why the port is substantial

DarkPlaces currently uses desktop platform layers and modern rendering/audio/input dependencies. PSP requires a dedicated platform backend, PSP GU renderer path, controller mapping, audio output, filesystem integration, memory-aware asset loading and threading changes. Simply changing compiler flags or renaming a desktop binary cannot produce a PSP game.

## Required implementation milestones

1. Acquire and pin upstream source revisions.
2. Map engine dependencies and identify desktop-only assumptions.
3. Implement PSP platform services (startup, timing, memory, files, input, audio, threads).
4. Implement/adapt a renderer for PSP GU and supported texture/shader features.
5. Build a minimal engine executable and boot a test map in PPSSPP.
6. Integrate Xonotic gamecode and a legally distributable game-data set.
7. Validate menus, maps, movement, weapons, bots/offline play, audio, saving and stability.
8. Package the tested result as PSP homebrew `EBOOT.PBP`. An ISO is only appropriate if a real PSP disc layout is actually created; a PBP must never be renamed to ISO.

The `main` branch and its GeniOS `.MDC` packaging pipeline remain separate.
