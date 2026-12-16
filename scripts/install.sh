#!/usr/bin/env sh
# Install the Open Marketing Factory skills without a plugin marketplace.
#
#   scripts/install.sh opencode            -> ~/.config/opencode/skills/
#   scripts/install.sh claude              -> ~/.claude/skills/
#   scripts/install.sh agents              -> ~/.agents/skills/ (read by OpenCode and other agents)
#   scripts/install.sh <any directory>     -> that directory
#
# Add --link to symlink instead of copy, so a `git pull` updates the skills.
set -eu

ROOT=$(cd "$(dirname "$0")/.." && pwd)
TARGET=${1:-}
MODE=copy
[ "${2:-}" = "--link" ] && MODE=link

case "$TARGET" in
  opencode) DEST="$HOME/.config/opencode/skills" ;;
  claude)   DEST="$HOME/.claude/skills" ;;
  agents)   DEST="$HOME/.agents/skills" ;;
  "")       echo "usage: $0 opencode|claude|agents|<dir> [--link]" >&2; exit 2 ;;
  *)        DEST="$TARGET" ;;
esac

mkdir -p "$DEST"
for skill in "$ROOT"/skills/*/; do
  name=$(basename "$skill")
  if [ -e "$DEST/$name" ] || [ -L "$DEST/$name" ]; then
    echo "skip   $name (already in $DEST; remove it first to reinstall)"
    continue
  fi
  if [ "$MODE" = link ]; then
    ln -s "${skill%/}" "$DEST/$name"
  else
    cp -R "${skill%/}" "$DEST/$name"
  fi
  echo "added  $name"
done
echo "Installed to $DEST. Start a new session and say: \"marketing manager, set up the factory\"."
