# Xonotic PSP port workspace

This branch is a native PSP porting workspace, not a repackaging of the desktop executable.

## Official upstream source

The acquisition workflow uses the official Xonotic superproject at https://gitlab.com/xonotic/xonotic and its own `./all update -l best` tool. It retrieves the matching DarkPlaces engine, Xonotic gamecode/data, `d0_blind_id`, and `gmqcc`, and records exact revisions. Optional maps/music/editor/website/statistics repositories are disabled during the initial porting phase.

## Implemented and verified so far

- PSPSDK toolchain smoke-test PBP.
- Official Xonotic source acquisition and source audit of the actual DarkPlaces checkout.
- Initial PSP platform boundary in `psp_platform.c/.h`: timer, analog/button input, file open/read/write/seek/close, and free-memory query.
- The boundary is compiled into the PSP test EBOOT by CI.

## Not yet implemented

This is not yet a DarkPlaces engine port. These wrappers are not wired into DarkPlaces' system, filesystem, input, or host layers. There is no PSP GU renderer, sound backend, engine startup integration, or playable map. The generated EBOOT remains a platform-layer test, not Xonotic.

## Required milestones

1. Pin upstream source revisions and audit desktop-only dependencies.
2. Complete PSP platform services and integrate them into DarkPlaces.
3. Implement/adapt a renderer for PSP GU and supported texture/shader features.
4. Build a native engine executable and boot a test map in PPSSPP.
5. Integrate Xonotic gamecode and a PSP-sized content set.
6. Validate menus, maps, movement, weapons, bots/offline play, audio, saving and stability.
7. Package the tested result as PSP homebrew `EBOOT.PBP`. An ISO requires a real PSP disc layout; never rename a PBP to ISO.

The `main` branch and its GeniOS `.MDC` packaging pipeline remain separate.
