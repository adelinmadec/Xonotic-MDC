# Xonotic PSP port workspace

This directory is the native PSP port workspace. The existing toolchain test only proves that PSPSDK can package a small homebrew program; it is **not Xonotic**.

## Current verified milestone

- PSPSDK smoke-test PBP: builds successfully.
- DarkPlaces compatibility audit: automated source inventory is being added.
- Actual Xonotic engine port: not yet implemented.
- Playable game / final ISO: not yet available.

## Run the source audit

The workflow `.github/workflows/psp-source-audit.yml` clones the public upstream DarkPlaces source, records the exact source revision, inventories platform API references, and publishes a JSON report.

Locally:

```sh
git clone --depth 1 https://github.com/xonotic/darkplaces.git upstream-darkplaces
git -C upstream-darkplaces rev-parse HEAD
python3 psp/tools/audit_darkplaces.py upstream-darkplaces > darkplaces-psp-audit.json
```

The report is a textual dependency inventory, not proof of PSP compatibility. It is used to prioritize the real port work.

## Required port milestones

1. PSPSDK toolchain and executable startup.
2. DarkPlaces source audit and exact revision tracking.
3. PSP platform layer for timing, threads, filesystem, input, audio and networking.
4. Renderer adaptation to PSP GU / supported hardware features.
5. Engine boot and a minimal test map.
6. Xonotic game code and a deliberately reduced, legally redistributable data set.
7. PPSSPP validation: menu, level rendering, movement, aiming, weapons, bots/offline match, audio, saving and stability.
8. Only after a working game PBP passes those tests, assess whether a PSP-compatible ISO layout is needed.

## Important output distinction

PPSSPP runs PSP homebrew from `PSP/GAME/<folder>/EBOOT.PBP`. A PSP ISO is a disc image and is not produced by renaming a PBP. No placeholder ISO or renamed desktop executable will be published as a game.

The `main` branch and its GeniOS `.MDC` packaging workflow are kept separate from this PSP port branch.
