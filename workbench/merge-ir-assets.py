"""Merge Flipper-IRDB codes into the firmware's universal remote assets.

Reads each universal asset already in the firmware tree as the base, appends the
matching, de-duplicated codes from the IRDB clone, and writes the result back in
place. Categories without a base file (monitors) are generated from scratch for a
patched-in universal scene. Run on every build so upstream IRDB additions flow in;
the build script reverts the tree afterwards, so nothing derived gets committed.
"""

import argparse
import re
from pathlib import Path

# (address_length, command_length) in bits, from the firmware's protocol variants.
# The firmware rejects a parsed signal whose address or command overflows these, and
# one rejected signal aborts the whole universal category, so match it exactly here.
PROTOCOL_BITS = {
    "NEC": (8, 8), "NECext": (16, 16), "NEC42": (13, 8), "NEC42ext": (26, 16),
    "Samsung32": (8, 8), "RC5": (5, 6), "RC5X": (5, 7), "RC6": (8, 8),
    "SIRC": (5, 7), "SIRC15": (8, 7), "SIRC20": (13, 7),
    "Kaseikyo": (26, 10), "RCA": (4, 8), "Pioneer": (8, 8),
}

POWER = {"power": "Power", "pwr": "Power"}
MUTE = {"mute": "Mute"}
VOLUME = {
    "vol_up": "Vol_up", "vol+": "Vol_up", "volume_up": "Vol_up", "volume+": "Vol_up", "vol_plus": "Vol_up",
    "vol_dn": "Vol_dn", "vol-": "Vol_dn", "vol_down": "Vol_dn", "volume_down": "Vol_dn", "vol_minus": "Vol_dn",
}
CHANNEL = {
    "ch_next": "Ch_next", "ch+": "Ch_next", "ch_up": "Ch_next", "channel_up": "Ch_next", "ch_plus": "Ch_next",
    "ch_prev": "Ch_prev", "ch-": "Ch_prev", "ch_down": "Ch_prev", "channel_down": "Ch_prev", "ch_minus": "Ch_prev",
}
PLAYBACK = {"play": "Play", "pause": "Pause"}

TV_ALIASES = {**POWER, **MUTE, **VOLUME, **CHANNEL}

CATEGORIES = {
    "tv.ir": {"sources": ["TVs"], "aliases": TV_ALIASES},
    "audio.ir": {
        "sources": ["Audio_and_Video_Receivers", "SoundBars", "Speakers", "Streaming_Devices",
                    "Blu-Ray", "DVD_Players", "CD_Players", "Multimedia", "MiniDisc"],
        "aliases": {**POWER, **MUTE, **VOLUME, **PLAYBACK,
                    "next": "Next", "prev": "Prev", "previous": "Prev"},
    },
    "projectors.ir": {"sources": ["Projectors"], "aliases": {**POWER, **MUTE, **VOLUME, **PLAYBACK}},
    "fans.ir": {
        "sources": ["Fans", "Air_Purifiers", "Heaters", "Humidifiers"],
        "aliases": {**POWER, "timer": "Timer", "mode": "Mode",
                    "rotate": "Rotate", "rotation": "Rotate", "oscillate": "Rotate",
                    "oscillation": "Rotate", "osc": "Rotate", "swing": "Rotate",
                    "speed_up": "Speed_up", "fan_up": "Speed_up", "faster": "Speed_up", "fan+": "Speed_up",
                    "speed_dn": "Speed_dn", "speed_down": "Speed_dn", "fan_down": "Speed_dn",
                    "slower": "Speed_dn", "fan-": "Speed_dn"},
    },
    "leds.ir": {
        "sources": ["LED_Lighting"],
        "aliases": {"on": "Power_on", "power_on": "Power_on", "off": "Power_off", "power_off": "Power_off",
                    "brightness_up": "Brightness_up", "brighter": "Brightness_up", "bright_up": "Brightness_up",
                    "brightness_dn": "Brightness_dn", "brightness_down": "Brightness_dn",
                    "dimmer": "Brightness_dn", "darker": "Brightness_dn", "dim": "Brightness_dn",
                    "red": "Red", "green": "Green", "blue": "Blue", "white": "White"},
    },
    "ac.ir": {"sources": ["ACs"], "aliases": {"off": "Off", "power_off": "Off"}},
    # New categories below: no upstream base, generated for patched-in scenes.
    "monitors.ir": {
        "sources": ["Monitors", "Touchscreen_Displays", "Digital_Signs"],
        "aliases": {**POWER, **MUTE, **VOLUME,
                    "source": "Source", "input": "Source", "menu": "Menu"},
    },
    "fireplaces.ir": {
        "sources": ["Fireplaces"],
        "aliases": {**POWER, "on_off": "Power", "power_on_off": "Power",
                    "power_on": "Power", "power_off": "Power",
                    "timer": "Timer",
                    "temp_up": "Temp_up", "temp+": "Temp_up", "tempature_up": "Temp_up",
                    "temp_down": "Temp_dn", "temp-": "Temp_dn", "temp_dwn": "Temp_dn",
                    "tempature_down": "Temp_dn",
                    "flame": "Flame", "fire": "Flame"},
    },
    "cameras.ir": {
        "sources": ["Cameras"],
        "aliases": {"shutter": "Shutter", "shoot": "Shutter", "capture": "Shutter",
                    "zoom_+_slow": "Zoom_in", "zoom_+_fast": "Zoom_in", "zoom+": "Zoom_in", "zoom_in": "Zoom_in",
                    "zoom_-_slow": "Zoom_out", "zoom_-_fast": "Zoom_out", "zoom-": "Zoom_out", "zoom_out": "Zoom_out"},
    },
}

PARSED_FIELDS = ("protocol", "address", "command")
RAW_FIELDS = ("frequency", "duty_cycle", "data")


class Signal:
    def __init__(self, name):
        self.name = name
        self.fields = {}

    @property
    def kind(self):
        return self.fields.get("type", "").lower()

    def key(self):
        if self.kind == "parsed":
            return (self.name, "parsed", *(self.fields[f].upper() for f in PARSED_FIELDS))
        return (self.name, "raw", *(self.fields[f] for f in RAW_FIELDS))

    def complete(self):
        required = {"parsed": PARSED_FIELDS, "raw": RAW_FIELDS}.get(self.kind)
        return required is not None and all(self.fields.get(f) for f in required)

    def render(self):
        required = PARSED_FIELDS if self.kind == "parsed" else RAW_FIELDS
        lines = [f"name: {self.name}", f"type: {self.kind}"]
        lines += [f"{f}: {self.fields[f]}" for f in required]
        return "\n".join(lines)


def parse_ir(path):
    signals, current = [], None
    for line in path.read_text(encoding="utf-8-sig", errors="replace").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or ":" not in line:
            continue
        key, value = (p.strip() for p in line.split(":", 1))
        key = key.lower()
        if key == "name":
            current = Signal(value)
            signals.append(current)
        elif current is not None:
            current.fields[key] = re.sub(r"\s+", " ", value)
    return signals


def alias_key(name):
    return re.sub(r"\s+", "_", name.strip().lower())


def le_value(hex_bytes):
    value = 0
    for i, byte in enumerate(hex_bytes.split()[:4]):
        value |= int(byte, 16) << (8 * i)
    return value


# Mirrors the firmware's is_valid: known protocol, and address/command within the
# protocol's bit width. A signal that fails this bricks its whole universal category.
def parsed_in_range(signal):
    bits = PROTOCOL_BITS.get(signal.fields["protocol"])
    if bits is None:
        return False
    address_bits, command_bits = bits
    try:
        return not (le_value(signal.fields["address"]) >> address_bits
                    or le_value(signal.fields["command"]) >> command_bits)
    except ValueError:
        return False


def collect(irdb, config, known, include_raw):
    aliases, added = config["aliases"], []
    for folder in config["sources"]:
        for path in sorted((irdb / folder).rglob("*.ir")):
            for signal in parse_ir(path):
                target = aliases.get(alias_key(signal.name))
                if target is None:
                    continue
                signal.name = target
                if not signal.complete():
                    continue
                if signal.kind == "raw" and not include_raw:
                    continue
                if signal.kind == "parsed" and not parsed_in_range(signal):
                    continue
                if signal.key() in known:
                    continue
                known.add(signal.key())
                added.append(signal)
    return added


def merge_category(name, config, assets_dir, irdb, include_raw):
    base = assets_dir / name
    header = "Filetype: IR library file\nVersion: 1\n#\n"
    if base.is_file():
        existing = [s for s in parse_ir(base) if s.complete()]
        original = base.read_text(encoding="utf-8")
    else:
        existing, original = [], header
    known = {s.key() for s in existing}

    added = collect(irdb, config, known, include_raw)
    with base.open("w", encoding="utf-8", newline="\n") as handle:
        handle.write(original if original.endswith("\n") else original + "\n")
        for signal in added:
            handle.write(f"#\n{signal.render()}\n")
    return len(existing), len(added)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--assets", type=Path, required=True, help="firmware infrared assets dir (written in place)")
    parser.add_argument("--irdb", type=Path, required=True, help="Flipper-IRDB clone")
    parser.add_argument("--include-raw", action="store_true", help="also add raw signals (slower sweep)")
    args = parser.parse_args()

    args.assets.mkdir(parents=True, exist_ok=True)
    for name, config in CATEGORIES.items():
        base, added = merge_category(name, config, args.assets, args.irdb, args.include_raw)
        print(f"{name}: {base} base + {added} new")


if __name__ == "__main__":
    main()