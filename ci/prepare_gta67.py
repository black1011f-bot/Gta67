#!/usr/bin/env python3
"""Apply GTA67's Android profile, Dark Glass UI and bundled Latin/Cyrillic font."""
from __future__ import annotations

import re
import tempfile
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GAME = ROOT / "GtaSaPS2Recompiled"
FONT_COMMIT = "ba5b6e57f9ba58c967fbe54dafb5eaa12fcc77c9"
FONT_BASE = f"https://raw.githubusercontent.com/google/fonts/{FONT_COMMIT}/ofl"

def require_file(path: Path) -> str:
    if not path.is_file():
        raise FileNotFoundError(f"Required upstream file is missing: {path}")
    return path.read_text(encoding="utf-8")

def write(path: Path, text: str) -> None:
    path.write_text(text, encoding="utf-8", newline="\n")

def set_palette(path: Path, marker: str, values: dict[str, str]) -> None:
    text = require_file(path)
    start = text.find(marker)
    if start < 0:
        raise RuntimeError(f"Palette marker not found in {path}: {marker}")
    end = text.find("\n    };", start)
    if end < 0:
        raise RuntimeError(f"Palette end not found in {path}: {marker}")
    end += len("\n    };")
    block = text[start:end]
    for field, value in values.items():
        pattern = rf"(\.{re.escape(field)}\s*=\s*)rgb\([^)]+\)"
        block, count = re.subn(pattern, rf"\g<1>{value}", block, count=1)
        if count != 1:
            raise RuntimeError(f"Expected exactly one .{field} in {path}, got {count}")
    write(path, text[:start] + block + text[end:])

def replace_once(path: Path, old: str, new: str) -> None:
    text = require_file(path)
    count = text.count(old)
    if count == 0:
        if new in text:
            return
        raise RuntimeError(f"Expected source block not found in {path}: {old[:100]!r}")
    if count != 1:
        raise RuntimeError(f"Expected one source block in {path}, got {count}")
    write(path, text.replace(old, new, 1))

def set_value_in_block(path: Path, marker: str, key: str, value: int) -> None:
    text = require_file(path)
    start = text.find(marker)
    if start < 0:
        raise RuntimeError(f"Cannot find {marker} in {path}")
    end = text.find("\n        };", start)
    if end < 0:
        raise RuntimeError(f"Cannot find end of {marker} in {path}")
    block = text[start:end]
    pattern = rf'(\{{"{re.escape(key)}",\s*)\d+(\}},?)'
    updated, count = re.subn(pattern, rf"\g<1>{value}\2", block, count=1)
    if count != 1:
        raise RuntimeError(f"Expected one {key} in {marker}, got {count}")
    write(path, text[:start] + updated + text[end:])

def patch_upstream() -> None:
    set_palette(GAME / "launcher/ui/theme.h", "inline constexpr Palette kDarkPalette{", {
        "night": "rgb(0x050505)",
        "base": "rgb(0x141414)",
        "surface": "rgb(0x141414)",
        "surfaceHi": "rgb(0x202020)",
        "surfaceTop": "rgb(0x292929)",
        "text": "rgb(0xFFFFFF)",
        "dim": "rgb(0xBDBDBD)",
        "faint": "rgb(0x858585)",
        "pink": "rgb(0xFFFFFF)",
        "pinkHi": "rgb(0xEAEAEA)",
        "onPink": "rgb(0x050505)",
        "teal": "rgb(0xBDBDBD)",
        "amber": "rgb(0xFFFFFF)",
        "red": "rgb(0xE27B7B)",
        "second": "rgb(0x292929)",
        "secondHi": "rgb(0x353535)",
        "secondLine": "rgb(0xBDBDBD, 80)",
        "secondText": "rgb(0xFFFFFF)",
        "ink": "rgb(0xBDBDBD, 80)",
        "shadow": "rgb(0x000000, 150)",
        "scrim": "rgb(0x050505, 220)",
        "errorFill": "rgb(0x241414)",
        "doneFill": "rgb(0x1B1B1B)",
        "dangerFill": "rgb(0x351818)",
        "dangerFillHi": "rgb(0x451F1F)",
        "dangerText": "rgb(0xFFDADA)",
        "logFill": "rgb(0x080808)",
        "well": "rgb(0x141414)",
        "wellBottom": "rgb(0x0B0B0B)",
        "wellGlow": "rgb(0x242424)",
        "wellGlowBottom": "rgb(0x1A1A1A)",
        "sky": "rgb(0x050505)",
        "sea": "rgb(0x050505)",
        "horizon": "rgb(0x141414)",
        "skyline": "rgb(0x050505)",
        "cloud": "rgb(0x101010)",
        "lights": "rgb(0xBDBDBD)",
        "contrail": "rgb(0xBDBDBD)",
    })

    overlay_theme = GAME / "src/ui/theme.cpp"
    text = require_file(overlay_theme)
    pattern = r"const Palette kSunset = \{.*?\n        \};"
    dark_glass = """const Palette kSunset = {
            /*fps*/ hex(0xFFFFFF),
            /*panel*/ rgba(20, 20, 20, 0.94f), /*header*/ rgba(20, 20, 20, 0.98f), /*surface*/ rgba(20, 20, 20, 0.92f), /*control*/ rgba(41, 41, 41, 0.96f),
            /*controlLine*/ rgba(189, 189, 189, 0.28f),
            /*text*/ hex(0xFFFFFF), /*textSel*/ hex(0xFFFFFF), /*dim*/ hex(0xBDBDBD), /*faint*/ hex(0x858585), /*help*/ hex(0xBDBDBD),
            /*accent*/ hex(0xFFFFFF), /*accentHi*/ hex(0xEAEAEA), /*onAccent*/ hex(0x050505), /*green*/ hex(0xBDBDBD),
            /*gold*/ hex(0xFFFFFF), /*red*/ hex(0xE27B7B), /*section*/ hex(0xFFFFFF),
            /*edge*/ rgba(189, 189, 189, 0.26f), /*separator*/ rgba(189, 189, 189, 0.13f), /*track*/ rgba(189, 189, 189, 0.18f),
        };"""
    updated, count = re.subn(pattern, dark_glass, text, count=1, flags=re.S)
    if count != 1 and "/*panel*/ rgba(20, 20, 20, 0.94f)" not in text:
        raise RuntimeError("Could not replace the in-game overlay palette")
    if count == 1:
        write(overlay_theme, updated)

    touch_overlay = GAME / "src/platform/touch/touch_overlay.cpp"
    replace_once(touch_overlay,
        "constexpr uint32_t kGlass = 0x19141E, kOrange = 0xFF8A2A, kGreen = 0x4CC27A, kGold = 0xF2D04B, kInk = 0xF7F2EC;",
        "constexpr uint32_t kGlass = 0x141414, kOrange = 0xBDBDBD, kGreen = 0xBDBDBD, kGold = 0xFFFFFF, kInk = 0xFFFFFF;")
    replace_once(touch_overlay,
        "constexpr uint32_t kBody = 0x070912, kNeonTri = 0x2BFFA0, kNeonCircle = 0xFF4A3D, kNeonCross = 0x4C9DFF, kNeonSquare = 0xFF4FD8,\n"
        "                           kNeonL1 = 0x1EE8FF, kNeonL2 = 0x9C7CFF, kNeonR1 = 0xB6FF3C, kNeonR2 = 0xFFD23C, kNeonL3 = 0x7CFFE4,\n"
        "                           kNeonR3 = 0xFFA6F2, kNeonBoth = 0xE4EAFF, kNeonDpad = 0x63E6FF, kNeonStick = 0x1EE8FF, kNeonWhite = 0xF2F6FF;",
        "constexpr uint32_t kBody = 0x141414, kNeonTri = 0xBDBDBD, kNeonCircle = 0xBDBDBD, kNeonCross = 0xBDBDBD, kNeonSquare = 0xBDBDBD,\n"
        "                           kNeonL1 = 0xBDBDBD, kNeonL2 = 0xBDBDBD, kNeonR1 = 0xBDBDBD, kNeonR2 = 0xBDBDBD, kNeonL3 = 0xBDBDBD,\n"
        "                           kNeonR3 = 0xBDBDBD, kNeonBoth = 0xBDBDBD, kNeonDpad = 0xBDBDBD, kNeonStick = 0xBDBDBD, kNeonWhite = 0xFFFFFF;")

    touch_header = GAME / "src/platform/touch/touch.h"
    replace_once(touch_header, "int topScale = 100, topOpacity = 100;", "int topScale = 100, topOpacity = 75;")
    replace_once(touch_header, "int style = 0;     // 0 Classic, 1 Minimal, 2 Outline (touch_overlay.cpp)",
                 "int style = 1;     // 0 Neon, 1 Minimal, 2 Outline: monochrome glass is the default")
    replace_once(touch_header, "int lookSens = 8;", "int lookSens = 7;")

    touch_settings = GAME / "src/ui/touch_settings.cpp"
    replace_once(touch_settings,
        's = cameraDrag.spec("touch.look_sens", "Camera sensitivity",\n                            "How far the camera turns when you drag.",\n                            settings::Type::Integer, 8);',
        's = cameraDrag.spec("touch.look_sens", "Camera sensitivity",\n                            "How far the camera turns when you drag.",\n                            settings::Type::Integer, 7);')

    replace_once(touch_settings,
        'settings::Type::Integer, 100);\n        s.min = 20;\n        s.max = 100;\n        s.format = "%d %%";\n        addBound(s, [] { return touch::settings().topOpacity;',
        'settings::Type::Integer, 75);\n        s.min = 20;\n        s.max = 100;\n        s.format = "%d %%";\n        addBound(s, [] { return touch::settings().topOpacity;')
    replace_once(touch_settings,
        's = controls.spec("touch.style", "Style",\n                          "The look of the touch buttons.",\n                          settings::Type::Choice, 0);',
        's = controls.spec("touch.style", "Style",\n                          "The look of the touch buttons.",\n                          settings::Type::Choice, 1);')

    battery = GAME / "src/game/sa_profile_pick.cpp"
    set_value_in_block(battery, "const std::vector<Value> kBatteryValues = {", "graphics.view_distance", 80)
    set_value_in_block(battery, "const std::vector<Value> kBatteryValues = {", "graphics.lod_distance", 80)
    set_value_in_block(battery, "const std::vector<Value> kBatteryValues = {", "game.traffic_density", 75)
    set_value_in_block(battery, "const std::vector<Value> kBatteryValues = {", "game.ped_density", 75)
    set_value_in_block(battery, "const std::vector<Value> kBatteryValues = {", "game.spawn_distance", 75)

    ui_font = GAME / "src/platform/ui_font.cpp"
    replace_once(ui_font,
        '// See ui_font.h. The font file is launcher/fonts/Inter-Regular.ttf (Inter 4.001, SIL Open\n// Font License 1.1; THIRD_PARTY_NOTICES.md), embedded by embed_font.cmake.',
        '// See ui_font.h. GTA67 replaces the bundled font at build time with Baloo 2 Latin + Noto Sans Cyrillic\n// (both SIL Open Font License 1.1); the generated font is embedded by embed_font.cmake.')
    replace_once(ui_font, 'std::snprintf(cfg.Name, sizeof cfg.Name, "Inter");',
                         'std::snprintf(cfg.Name, sizeof cfg.Name, "GTA67 Rounded UI");')
    replace_once(GAME / "launcher/core/bundled_font.h",
        '// The UI font that travels inside the launcher (docs/LAUNCHER.md, "A bundled font"): Inter, SIL Open Font License 1.1\n// (THIRD_PARTY_NOTICES.md), the file the game\'s menus use. A desktop finds its text font installed; a phone has no\n// fontconfig (Android) or no say over the system font (a stable look), so its launcher carries one. Null when the build\n// does not bundle it (LAUNCHER_BUNDLED_FONT=OFF, the desktop\'s default).',
        '// The UI font embedded in the Android build: GTA67 Rounded UI (Baloo 2 Latin with Noto Sans Cyrillic fallback).\n// Desktop builds use system fonts. The bytes are produced by ci/prepare_gta67.py before the Android build.')

def download(url: str, destination: Path) -> None:
    """Download a pinned build input, retrying transient CDN/network failures."""
    request = urllib.request.Request(
        url,
        headers={
            "User-Agent": "GTA67-build/1.0",
            "Accept": "application/octet-stream",
        },
    )
    retryable_statuses = {408, 425, 429, 500, 502, 503, 504}
    last_error: Exception | None = None

    for attempt in range(6):
        try:
            with urllib.request.urlopen(request, timeout=90) as response:
                data = response.read()
            if not data:
                raise RuntimeError(f"Empty download: {url}")
            if destination.suffix.lower() == ".ttf" and not (
                data.startswith(b"\\x00\\x01\\x00\\x00")
                or data.startswith(b"OTTO")
                or data.startswith(b"ttcf")
            ):
                raise RuntimeError(f"Downloaded file is not a TrueType/OpenType font: {url}")
            destination.write_bytes(data)
            return
        except urllib.error.HTTPError as error:
            if error.code not in retryable_statuses:
                raise
            last_error = error
        except (urllib.error.URLError, TimeoutError, ConnectionError, OSError) as error:
            last_error = error

        if attempt < 5:
            delay = min(2 ** attempt * 2, 30)
            print(
                f"Temporary download error for {url}: {last_error}; "
                f"retrying in {delay}s ({attempt + 2}/6)",
                flush=True,
            )
            time.sleep(delay)

    raise RuntimeError(f"Could not download {url} after 6 attempts: {last_error}") from last_error

def make_subset(font, unicodes: set[int], destination: Path) -> None:
    from fontTools.subset import Options, Subsetter
    options = Options()
    options.layout_closure = True
    options.recalc_bounds = True
    subsetter = Subsetter(options=options)
    subsetter.populate(unicodes=sorted(unicodes))
    subsetter.subset(font)
    font.save(destination)

def build_merged_font() -> None:
    from fontTools.ttLib import TTFont
    from fontTools.varLib.instancer import instantiateVariableFont
    from fontTools.merge import Merger

    font_dir = GAME / "launcher/fonts"
    font_dir.mkdir(parents=True, exist_ok=True)
    output = font_dir / "Inter-Regular.ttf"
    urls = {
        "baloo": f"{FONT_BASE}/baloo2/Baloo2%5Bwght%5D.ttf",
        "noto": f"{FONT_BASE}/notosans/NotoSans%5Bwdth%2Cwght%5D.ttf",
    }

    with tempfile.TemporaryDirectory(prefix="gta67-font-") as tmp:
        tmp_path = Path(tmp)
        baloo_file, noto_file = tmp_path / "baloo.ttf", tmp_path / "noto.ttf"
        baloo_subset, noto_subset = tmp_path / "baloo-subset.ttf", tmp_path / "noto-subset.ttf"
        download(urls["baloo"], baloo_file)
        download(urls["noto"], noto_file)
        baloo = instantiateVariableFont(TTFont(baloo_file), {"wght": 500}, inplace=True)
        noto = instantiateVariableFont(TTFont(noto_file), {"wdth": 100, "wght": 400}, inplace=True)

        latin = set(range(0x0020, 0x0250)) | set(range(0x1E00, 0x1F00)) | set(range(0x2000, 0x2070)) \
                | set(range(0x20A0, 0x20D0)) | set(range(0x2100, 0x2150)) | set(range(0x2190, 0x2200))
        cyrillic = set(range(0x0400, 0x0530)) | set(range(0x2DE0, 0x2E00)) \
                   | set(range(0xA640, 0xA6A0)) | {0x2116, 0x20BD}
        make_subset(baloo, latin, baloo_subset)
        make_subset(noto, cyrillic, noto_subset)

        merged = Merger().merge([str(baloo_subset), str(noto_subset)])
        names = {1: "GTA67 Rounded UI", 2: "Regular", 4: "GTA67 Rounded UI Regular",
                 6: "GTA67RoundedUI-Regular", 16: "GTA67 Rounded UI", 17: "Regular"}
        if "name" in merged:
            for record in merged["name"].names:
                if record.nameID in names:
                    record.string = names[record.nameID].encode(record.getEncoding(), errors="replace")
        if "OS/2" in merged:
            merged["OS/2"].usWeightClass = 500
        merged.save(output)

        check = TTFont(output)
        cmap = set()
        for table in check["cmap"].tables:
            cmap.update(table.cmap)
        required = {ord("A"), ord("Z"), ord("a"), ord("0"), ord("Ж"), ord("я"), ord("Ё"), ord("ё")}
        missing = required - cmap
        if missing:
            raise RuntimeError("Merged font is missing glyphs: " +
                               ", ".join(f"U+{cp:04X}" for cp in sorted(missing)))

    assets = GAME / "android/app/src/main/assets/third_party"
    assets.mkdir(parents=True, exist_ok=True)
    # Keep legal notices in the repository: the build must not make extra network
    # requests for license text after the font files have already been fetched.
    write(assets / "Baloo2-OFL.txt", require_file(ROOT / "ci/licenses/Baloo2-OFL.txt"))
    write(assets / "NotoSans-OFL.txt", require_file(ROOT / "ci/licenses/NotoSans-OFL.txt"))

def main() -> None:
    if not GAME.is_dir():
        raise SystemExit("GtaSaPS2Recompiled submodule is missing. Clone with --recurse-submodules.")
    patch_upstream()
    build_merged_font()
    print("GTA67 Dark Glass, A16 low profile, touch HUD and Baloo 2/Cyrillic font are ready.")

if __name__ == "__main__":
    main()
