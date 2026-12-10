# Build workbench

Clone the fork recursively and run the script from here.

```sh
git clone --recursive https://github.com/danielknng/unleashed-firmware
cd unleashed-firmware
workbench/build-firmware.sh --local
```

## Requirements

- git, python3, curl
- Linux or macOS. fbt downloads its own ARM toolchain on the first build.

## Layout

```
<fork>/                      the firmware (this repo)
└── workbench/
    ├── build-firmware.sh    run this
    ├── merge-ir-assets.py   called by build-firmware.sh
    ├── badusb.conf.example  copy to workbench/badusb.conf to enable BadUSB
    ├── apps/coiltap/        own app (submodule), compiled from source
    ├── data/
    │   ├── Flipper-IRDB/           submodule, merged + bundled to SD
    │   └── Flipper-Zero-BadUSB/    submodule, payloads (local builds only)
    └── .out/                build output and caches (gitignored)
```

Paths derive from the script's location, so the fork builds wherever it is cloned.
Packages land in `workbench/.out/builds/`.

## Commands

```sh
workbench/build-firmware.sh                    # public release, newest stable base
workbench/build-firmware.sh --local            # test build, nothing published
workbench/build-firmware.sh --dev              # nightly, dev base
workbench/build-firmware.sh --local --no-pull  # build the checkout as-is
```

Flags: `--packs none|base|all`, `--clean`, `--no-pull`.

## What a build does

- Rebases the fork's patches onto the chosen base (newest `unlshd-*` tag, or
  `origin/dev` with `--dev`); git rerere replays conflict fixes.
- Compiles own apps from `apps/`.
- Bundles the all-the-plugins pack as prebuilt `.fap`, matched to the firmware by
  release date (`PACK_TAG` pins it).
- Merges Flipper-IRDB into the universal assets, dropping signals the firmware would
  reject, and bundles the IRDB to the SD card.
- Public build: tags and pushes the source, writes `SOURCES.txt`.

## Config (top of build-firmware.sh)

- `FW_NAME` version-string name
- `PATCH_REMOTE` / `PATCH_BRANCH` fork and patch branch
- `SD_CONTENT` SD files: `source|dest|pattern|excluded dirs`
- `MERGE_IRDB` IRDB submodule to merge
- `PACK_TAG` pin the app-pack release (empty = date-match)
- `BADUSB_SOURCE` / `BADUSB_CONFIG` payloads and secret file

## BadUSB

A local build fills secrets from `badusb.conf` when it exists,
otherwise it ships the placeholders to edit on the device:

```sh
cp workbench/badusb.conf.example workbench/badusb.conf   # then edit
```

`badusb.conf` holds secrets and is gitignored.

## Reproduce a release

```sh
git checkout koi-097.1 && git submodule update --init --recursive
workbench/build-firmware.sh --local --no-pull
```

Submodule commits and the pack tag are recorded in the release's `SOURCES.txt`.