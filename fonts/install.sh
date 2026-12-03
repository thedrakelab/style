#!/usr/bin/env bash
# Install the lab fonts (Source Sans 3, Source Serif 4) for the current user.
# macOS: ~/Library/Fonts   Linux: ~/.local/share/fonts   (Windows: right-click the .ttf files > Install)
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
case "$(uname -s)" in
  Darwin) dest="$HOME/Library/Fonts" ;;
  *)      dest="${XDG_DATA_HOME:-$HOME/.local/share}/fonts" ;;
esac
mkdir -p "$dest"
cp "$here"/*.ttf "$dest"/
command -v fc-cache >/dev/null && fc-cache -f "$dest" >/dev/null || true
echo "Installed $(ls "$here"/*.ttf | wc -l | tr -d ' ') fonts to $dest. Restart PowerPoint/Keynote to see them."
