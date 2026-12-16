#!/usr/bin/env sh
# Build one .zip per skill for upload in the Claude app (Settings > Capabilities > Skills).
# Output: dist/claude-ai/<skill>.zip
set -eu
ROOT=$(cd "$(dirname "$0")/.." && pwd)
OUT="$ROOT/dist/claude-ai"
rm -rf "$OUT"; mkdir -p "$OUT"
cd "$ROOT/skills"
for skill in */; do
  name=${skill%/}
  python3 - "$name" "$OUT/$name.zip" <<'PY'
import sys, zipfile, pathlib
name, out = sys.argv[1], sys.argv[2]
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    for p in sorted(pathlib.Path(name).rglob("*")):
        if p.is_file() and "__pycache__" not in p.parts:
            z.write(p, p.as_posix())
PY
  echo "built  dist/claude-ai/$name.zip"
done
