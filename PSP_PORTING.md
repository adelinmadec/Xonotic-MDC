# Xonotic PSP port — technical status

## Target

This branch investigates a native PlayStation Portable port of Xonotic for PPSSPP. It is deliberately separate from `main`, which remains the existing GeniOS `.MDC` packaging project.

## Important format distinction

A native PSP homebrew build is normally delivered as:

```
PSP/GAME/XONOTIC/EBOOT.PBP
```

PPSSPP can launch this homebrew directly. A PSP `.ISO` is a UMD-disc image and is not created by renaming or wrapping a desktop executable. ISO generation is a later packaging step only if a valid PSP disc boot layout is implemented. The first executable milestone is therefore a working PSP `EBOOT.PBP`; an ISO must not be published until it boots and passes emulator tests.

## Current feasibility finding

The current `Xonotic-MDC` pipeline downloads Xonotic 0.8.6 and builds the desktop Linux SDL client. That output is an x86-64 Linux executable and cannot run in PPSSPP.

Xonotic uses the DarkPlaces engine. Upstream build documentation describes desktop SDL builds and does not document a PSP target. A PSP port therefore requires engine work, not a change to the archive extension:

- establish a PSP SDK toolchain and a minimal PSP executable;
- replace or port the desktop SDL/platform layer to PSP system APIs;
- implement PSP graphics, input, audio, filesystem and timing backends;
- audit unsupported C/C++ features, libraries, threading and memory use;
- port or replace renderer features that exceed PSP hardware capabilities;
- reduce assets and establish a PSP-sized content set;
- create a PSP game entry point, configuration and controls;
- build `EBOOT.PBP`, then test it in PPSSPP with logs and repeatable smoke tests;
- investigate UMD/ISO packaging only after the PBP build runs correctly.

## Non-negotiable validation

The pipeline must fail rather than upload a fake ISO, desktop binary, empty disc image, or renamed PBP. A release can be called playable only after PPSSPP actually starts the game, renders a level, accepts controls, plays audio, and completes a basic offline match.

## Scope

This branch does not remove or overwrite the existing GeniOS MDC workflow on `main`. No claim is made that Xonotic currently runs on PSP. The next engineering gate is a minimal PSPSDK toolchain build and a measured compatibility audit of DarkPlaces before attempting the full engine port.
