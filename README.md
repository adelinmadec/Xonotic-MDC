# Xonotic.MDC for GeniOS

An independent, self-contained Xonotic application packaged in the native GeniOS `.MDC` format.

## Goals

- One complete `Xonotic.MDC` containing the Linux x86-64 game engine, maps, assets, sounds and data.
- No game download, updater or network access required at launch.
- Install and launch through GeniOS' shared MDC application manager.
- Native Linux runtime, using the official Xonotic SDL launcher.
- Reproducible GitHub Actions packaging.

## Build

The workflow downloads the official Xonotic 0.8.6 release, verifies its published SHA-512 checksum, rebuilds the client from the source included in that release, then creates `Xonotic.MDC`.

The official release is about 1182 MiB before packaging. The resulting MDC is therefore a large file; allow several gigabytes of free disk space.

Run **Build Xonotic.MDC** from the Actions tab, or push a change to `main`. The workflow publishes `Xonotic.MDC` as a downloadable Actions artifact.

## GeniOS compatibility

The package manifest declares `TYPE=PYTHON` and `ENTRY=launch.py`. The GTK/WebKit launcher displays the HTML/CSS/JS interface and starts the locally bundled native SDL engine through its JavaScript bridge. GeniOS already supplies Python, GTK and WebKit; the companion MDC engine change supplies the large-archive limits and preserves executable bits.

Target: GeniOS Linux x86-64 with SDL2, OpenGL 2.1+, libcurl, libpng, libvorbisfile and a sufficiently recent glibc. Xonotic upstream lists 4 GB RAM as the minimum.

## Offline behavior

The packaged launcher only starts the local game. It does not run the updater or download game files. Online multiplayer naturally requires a network connection; single-player and local play do not require a game download.

## Upstream

Xonotic is free/open-source software under GPL-3.0-or-later. The game and its original license notices remain in the packaged upstream tree. This repository contains only the GeniOS packaging and integration glue.


Build pipeline initialized on the default branch; see GitHub Actions for the latest package build status.
