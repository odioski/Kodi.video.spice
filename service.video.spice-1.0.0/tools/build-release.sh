#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
ROOT_DIR=$(cd "$SCRIPT_DIR/.." && pwd)
DIST_DIR="$ROOT_DIR/dist"
TMP_DIR=$(mktemp -d)

cleanup() {
    rm -rf "$TMP_DIR"
}

trap cleanup EXIT

cd "$ROOT_DIR"

if ! command -v python3 >/dev/null 2>&1; then
    printf 'Error: python3 is required to read addon.xml.\n' >&2
    exit 1
fi

if ! command -v zip >/dev/null 2>&1; then
    printf 'Error: zip is required to build the release archive.\n' >&2
    exit 1
fi

ADDON_INFO=$(python3 - <<'PY'
import xml.etree.ElementTree as ET
import re
import sys

try:
    root = ET.parse("addon.xml").getroot()
    addon_id = root.attrib["id"]
    version = root.attrib["version"]
except (ET.ParseError, KeyError) as error:
    print(f"Error: invalid addon.xml: {error}", file=sys.stderr)
    raise SystemExit(1)

if not re.fullmatch(r"[a-z0-9_.-]+", addon_id):
    print("Error: addon id contains invalid characters.", file=sys.stderr)
    raise SystemExit(1)

if not re.fullmatch(r"[0-9]+(?:\.[0-9]+)*(?:[-+~][A-Za-z0-9.-]+)?", version):
    print("Error: addon version has an invalid format.", file=sys.stderr)
    raise SystemExit(1)

print(addon_id)
print(version)
PY
)

mapfile -t addon_info <<<"$ADDON_INFO"
ADDON_ID=${addon_info[0]}
ADDON_VERSION=${addon_info[1]}
STAGE_DIR="$TMP_DIR/$ADDON_ID"
ZIP_PATH="$DIST_DIR/$ADDON_ID-$ADDON_VERSION.zip"
CHANGELOG_FILE="changelog-$ADDON_VERSION.txt"

required_files=(
    addon.xml
    service.py
    next_spice.py
    resources/media/ELVIRA_ADD.gif
    resources/media/FILM_GATE.gif
    resources/media/FILM_GATE.png
    icon.png
    fanart.jpg
    LICENSE.txt
    resources/__init__.py
    resources/settings.xml
    resources/lib/__init__.py
    resources/lib/overlay.py
    resources/lib/rotation.py
    resources/language/resource.language.en_gb/strings.po
)

missing_files=()
for required_file in "${required_files[@]}"; do
    if [[ ! -f "$ROOT_DIR/$required_file" ]]; then
        missing_files+=("$required_file")
    fi
done

if (( ${#missing_files[@]} > 0 )); then
    printf 'Error: missing required add-on files:\n' >&2
    printf '  %s\n' "${missing_files[@]}" >&2
    exit 1
fi

mkdir -p "$DIST_DIR" "$STAGE_DIR/resources/lib" "$STAGE_DIR/resources/media" \
    "$STAGE_DIR/resources/language/resource.language.en_gb"

cp addon.xml service.py next_spice.py icon.png fanart.jpg LICENSE.txt "$STAGE_DIR/"
cp resources/media/ELVIRA_ADD.gif resources/media/FILM_GATE.gif resources/media/FILM_GATE.png \
    "$STAGE_DIR/resources/media/"
cp resources/__init__.py resources/settings.xml "$STAGE_DIR/resources/"
cp resources/lib/__init__.py resources/lib/overlay.py resources/lib/rotation.py "$STAGE_DIR/resources/lib/"
cp resources/language/resource.language.en_gb/strings.po "$STAGE_DIR/resources/language/resource.language.en_gb/"

if [[ -f "$CHANGELOG_FILE" ]]; then
    cp "$CHANGELOG_FILE" "$STAGE_DIR/"
fi

rm -f "$ZIP_PATH"

(
    cd "$TMP_DIR"
    zip -qr "$ZIP_PATH" "$ADDON_ID"
)

if ! zip -Tq "$ZIP_PATH"; then
    printf 'Error: the generated ZIP failed its integrity check.\n' >&2
    exit 1
fi

printf 'Built %s\n' "$ZIP_PATH"

if [[ $(basename "$ROOT_DIR") != "$ADDON_ID" ]]; then
    printf 'Note: source folder name does not match add-on id; the zip uses the correct %s/ root.\n' "$ADDON_ID"
fi
