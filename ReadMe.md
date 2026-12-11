# koi

A custom build of Unleashed firmware for the Flipper Zero.

Modified version of Unleashed, under GPL-3.0 (see [LICENSE](/LICENSE)). Not affiliated
with Flipper Devices or the Unleashed team.

> [!WARNING]
> Experimental, lawful use only. Upstream Unleashed caveats apply.

## Added on top of Unleashed

- **Universal remote categories** the stock app lacks: Monitors (monitors,
  touchscreen displays, digital signage), Fireplaces, Cameras.
- **Bigger universal database.** Flipper-IRDB codes are merged into every universal
  category (`tv`, `audio`, `projectors`, `fans`, `leds`, `ac`) on each build.
- **Flipper-IRDB on the SD card** under `infrared/IRDB/`, as per-device Saved Remotes
  with full button sets.
- **BadUSB payloads** (Jakoby). A local build fills one shared config for webhook and
  tokens, or ships editable placeholders when there is none.

## Install

Not served by the Unleashed web installer. Grab a release package:

- **qFlipper:** Install from file, pick `flipper-z-f7-update-koi-*.tgz`.
- **SD card:** copy the `f7-update-koi-*` folder into `update/`, run it from the
  Flipper's file browser.

Versions: `koi-097.1` (stable, on Unleashed `unlshd-097`), `koi-dev-<hash>` (nightly).

## Build

```
git clone --recursive https://github.com/danielknng/unleashed-firmware
cd unleashed-firmware
workbench/build-firmware.sh --local.
```
See [workbench/README.md](/workbench/README.md).

## Credits

- [Unleashed](https://github.com/DarkFlippers/unleashed-firmware), this is a fork of it.
- OFW: [flipperdevices/flipperzero-firmware](https://github.com/flipperdevices/flipperzero-firmware).
- `@amec0e` and the Unleashed team, universal IR assets.
- [xMasterX/all-the-plugins](https://github.com/xMasterX/all-the-plugins), community app pack.
- [UberGuidoZ/Flipper-IRDB](https://github.com/UberGuidoZ/Flipper-IRDB), IR database (CC0).
- [I-Am-Jakoby](https://github.com/I-Am-Jakoby/Flipper-Zero-BadUSB), BadUSB payloads.

Support upstream: [patreon.com/mmxdev](https://patreon.com/mmxdev),
[boosty.to/mmxdev](https://boosty.to/mmxdev).

## License

GPL-3.0, from Unleashed (see [LICENSE](/LICENSE)). The corresponding source for a
public release is this repo at the release tag plus the inputs listed in that
release's `SOURCES.txt`.
