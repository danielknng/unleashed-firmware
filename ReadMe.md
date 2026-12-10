# koi Firmware (Flipper Zero)

A personal, custom-branded build of [Unleashed](https://github.com/DarkFlippers/unleashed-firmware) for the Flipper Zero.

This is a **modified version of Unleashed firmware**, licensed under GPL-3.0 (see [LICENSE](/LICENSE)). It is not affiliated with Flipper Devices or the Unleashed team. All Unleashed and OFW attribution is kept intact.

> [!WARNING]
> For experimental and lawful use only. Same caveats as upstream Unleashed apply.

## What this build adds on top of Unleashed

Everything below is this fork's own work; the rest of the firmware is upstream Unleashed, unchanged.

**Extra universal remote categories.** The built-in Infrared app gains three categories beyond the stock six (TVs, Audio, Projectors, Fans, LEDs, ACs):

- **Monitors** (covers computer monitors, touchscreen displays and digital signage)
- **Fireplaces** (Power, Timer, Temp, Flame)
- **Cameras** (Shutter, Zoom)

**Larger universal remote database.** On every build, codes from [Flipper-IRDB](https://github.com/UberGuidoZ/Flipper-IRDB) are merged into the universal assets (`tv.ir`, `audio.ir`, `projectors.ir`, `fans.ir`, `leds.ir`, `ac.ir`) and into the new category files, so the universal sweep covers far more devices than stock. The merge runs fresh each build, so new IRDB additions flow in automatically.

**Full IRDB on the SD card.** The Flipper-IRDB tree is bundled under `infrared/IRDB/` as browsable Saved Remotes, with full per-device button sets. The `_Converted_` folder is excluded, and over-long filenames are shortened to fit the firmware's resource-path limit.

**BadUSB payloads with one shared config** (local builds only). The [I-Am-Jakoby](https://github.com/I-Am-Jakoby/Flipper-Zero-BadUSB) payloads are bundled with their shared secrets (Discord webhook, etc.) filled in once from a single config file instead of editing each `.txt`. Public builds never bundle these, to avoid shipping personal secrets.

**Reproducible, upstream-tracking build tooling** (`workbench/`). One script builds the whole update package: it rebases this fork's patches onto the latest upstream, bundles own apps and the community app pack, and produces a self-update package. See [Building](#building).

## Install

This fork is not served by the Unleashed web installer. Install a release package yourself:

- **qFlipper:** Install from file, select `flipper-z-f7-update-koi-*.tgz`.
- **SD card:** copy the `f7-update-koi-*` folder into `update/` on the card, then run the update from the Flipper's file browser.

Version strings look like `koi-097.1` (stable, based on Unleashed `unlshd-097`) or `koi-dev-<hash>` (nightly).

## Building

The build tooling lives in [`workbench/`](/workbench) and runs from a workbench layout outside this repo. In short, one script:

- fetches the latest upstream Unleashed (stable release tag by default, dev with `--dev`) and rebases this fork's `custom` branch on top, using git `rerere` so a conflict is resolved once and replayed on later builds,
- compiles own apps from source and bundles the [all-the-plugins](https://github.com/xMasterX/all-the-plugins) community pack as prebuilt `.fap` files, matched to the firmware by release date (pinnable),
- merges Flipper-IRDB into the universal assets and stages the IRDB and SD content,
- builds the self-update package, and for a public build tags and pushes the exact source plus a `SOURCES.txt` listing every input, as GPL-3.0 requires.

```sh
build-firmware.sh --local   # private test build
build-firmware.sh           # public release (tags + publishes source)
build-firmware.sh --dev     # nightly base
```

For building Unleashed itself, see upstream [HowToBuild](/documentation/HowToBuild.md).

## Credits

- [DarkFlippers/unleashed-firmware](https://github.com/DarkFlippers/unleashed-firmware) and the Unleashed team, this firmware is a fork of their work.
- The original (OFW) [flipperdevices/flipperzero-firmware](https://github.com/flipperdevices/flipperzero-firmware).
- `@amec0e` and the Unleashed team for the universal IR assets.
- [xMasterX/all-the-plugins](https://github.com/xMasterX/all-the-plugins) for the community app pack.
- [UberGuidoZ/Flipper-IRDB](https://github.com/UberGuidoZ/Flipper-IRDB) for the infrared database (CC0).
- [I-Am-Jakoby](https://github.com/I-Am-Jakoby/Flipper-Zero-BadUSB) for the BadUSB payloads.

Please support the upstream developers who do the heavy lifting: [patreon.com/mmxdev](https://patreon.com/mmxdev) and [boosty.to/mmxdev](https://boosty.to/mmxdev).

## License

GPL-3.0, inherited from Unleashed. See [LICENSE](/LICENSE). The corresponding source for every public release is this repository at the release's tag, together with the inputs recorded in that release's `SOURCES.txt`.