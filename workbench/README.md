# Build workbench

Everything needed to build this firmware lives in the fork. Clone it recursively
and run the script from here, nothing external to set up.

```sh
git clone --recursive https://github.com/danielknng/unleashed-firmware
cd unleashed-firmware
workbench/build-firmware.sh --local
```

## Layout

```
<fork>/                          the firmware (this repo)
└── workbench/
    ├── build-firmware.sh        run this, from here
    ├── merge-ir-assets.py       merges Flipper-IRDB into the universal assets
    ├── badusb.conf.example      copy to workbench/badusb.conf to enable BadUSB
    ├── apps/
    │   └── coiltap/             own app (submodule), compiled from source
    ├── data/
    │   ├── Flipper-IRDB/            submodule, merged + bundled to SD
    │   └── Flipper-Zero-BadUSB/     submodule, payloads (local builds only)
    └── .out/                    build output and caches (gitignored)
```

The script finds the firmware from its own location, so it works wherever the fork
is cloned. Build packages appear in `workbench/.out/builds/`.

## Commands

```sh
workbench/build-firmware.sh --local     # test build, nothing published
workbench/build-firmware.sh             # public release (newest stable base)
workbench/build-firmware.sh --dev       # nightly (dev base)
workbench/build-firmware.sh --local --no-pull   # build the checkout as-is (reproduce a tag)
```

Flags: `--packs none|base|all` (community app pack), `--clean` (wipe build dir),
`--no-pull` (skip the upstream rebase).

## How a build is assembled

- Rebases the fork's patches onto the chosen upstream base (newest `unlshd-*` tag,
  or `origin/dev` with `--dev`), using git rerere so a conflict is fixed once.
- Compiles own apps from `workbench/apps/`.
- Bundles the community pack as prebuilt `.fap` from all-the-plugins releases,
  matched to the firmware by release date (`PACK_TAG` pins it).
- Merges Flipper-IRDB into the universal remote assets and bundles the IRDB to the
  SD card as Saved Remotes.
- On a public build, tags and pushes the exact source and writes `SOURCES.txt`.

## Config knobs (top of build-firmware.sh)

- `FW_NAME` name in the version string
- `PATCH_REMOTE` / `PATCH_BRANCH` the fork and patch branch
- `SD_CONTENT` files copied to the SD card (source|dest|pattern|excluded dirs)
- `MERGE_IRDB` IRDB submodule merged into the universal assets
- `PACK_TAG` pin the all-the-plugins release (empty = auto-match by date)
- `BADUSB_SOURCE` / `BADUSB_CONFIG` BadUSB payloads and the shared secret file

## BadUSB

`badusb.conf` holds secrets (Discord webhook, etc.), is gitignored, and is used
only on local builds. Enable it with:

```sh
cp workbench/badusb.conf.example workbench/badusb.conf   # then edit
```

Public builds never bundle these payloads. A build with no `badusb.conf` just skips
them.

## Reproducing a specific release

```sh
git checkout koi-097.1 && git submodule update --init --recursive
workbench/build-firmware.sh --local --no-pull
```

Inputs are pinned by submodule commit and the app pack by tag, both recorded in the
release's `SOURCES.txt`.