# Xonotic PSP port workspace

This directory is the first native PSP target workspace. The current program is **only a PSPSDK toolchain smoke test**, not Xonotic and not a playable game. It verifies that the selected compiler can produce a valid PSP homebrew PBP before the engine port begins.

## Build locally

Use the official PSPDEV toolchain (https://github.com/pspdev/pspdev):

```sh
export PSPDEV=/path/to/pspdev
export PATH="$PSPDEV/bin:$PATH"
cd psp
make
```

Expected output: `EBOOT.PBP` (the CI workflow moves it into `build/EBOOT.PBP` for artifact upload).

## Port milestones

1. Toolchain smoke test: compile and package a minimal PSP application.
2. Engine source audit: identify all platform, renderer, audio, input, threading, filesystem and memory dependencies in the exact Xonotic/DarkPlaces source revision.
3. PSP platform layer: replace desktop SDL/OS dependencies with PSPDEV APIs or a verified PSP-compatible SDL port.
4. Minimal engine boot: initialize video, input, filesystem and audio; load a tiny test map.
5. Xonotic game data: package a legally redistributable, memory-budgeted content set and boot the actual Xonotic game code.
6. Playability: controls, weapons, bots, offline match, audio, save/config, stability and performance tested in PPSSPP.
7. Disc image: only after the actual game is playable, construct and validate a PSP-compatible ISO layout.

No step may label the smoke-test PBP as Xonotic. No placeholder ISO is generated. The final ISO job must require a real game payload and fail if the engine/game validation marker is missing.
