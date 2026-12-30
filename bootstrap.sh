#!/usr/bin/env bash
# OnePlus 8T NetHunter Guide — Agent 一键获取与 Skill 安装
# 用法：
#   curl -fsSL https://raw.githubusercontent.com/WEIWULUNLUN/oneplus8t-nethunter-agent-guide/main/bootstrap.sh | bash
#   bash bootstrap.sh --install-skill
set -euo pipefail

REPO="https://github.com/WEIWULUNLUN/oneplus8t-nethunter-agent-guide.git"
RAW="https://raw.githubusercontent.com/WEIWULUNLUN/oneplus8t-nethunter-agent-guide/main"
GUIDE_DIR="${GUIDE_DIR:-$HOME/.local/share/op8t-nethunter-guide}"
INSTALL_SKILL=0
for arg in "$@"; do
  case "$arg" in
    --install-skill|-s) INSTALL_SKILL=1 ;;
    -h|--help)
      echo "Usage: bootstrap.sh [--install-skill]"
      echo "  GUIDE_DIR=/custom/path to override install path"
      exit 0 ;;
  esac
done

echo "==> OnePlus 8T NetHunter Agent Guide"
echo "    target: $GUIDE_DIR"

if [ -d "$GUIDE_DIR/.git" ]; then
  echo "==> Existing checkout found, pulling latest..."
  git -C "$GUIDE_DIR" pull --ff-only
else
  mkdir -p "$(dirname "$GUIDE_DIR")"
  git clone --depth 1 "$REPO" "$GUIDE_DIR"
fi

echo "==> Tool check"
for tool in adb fastboot python3 curl; do
  if command -v "$tool" >/dev/null 2>&1; then
    echo "    [OK]   $tool -> $(command -v "$tool")"
  else
    echo "    [MISS] $tool (needed for some steps)"
  fi
done

chmod +x "$GUIDE_DIR"/bootstrap.sh "$GUIDE_DIR"/scripts/*.sh 2>/dev/null || true

echo "==> Entry points"
echo "    AGENTS.md      : $GUIDE_DIR/AGENTS.md"
echo "    SKILL.md       : $GUIDE_DIR/SKILL.md"
echo "    manifest.json  : $GUIDE_DIR/manifest.json"
echo "    verify_device  : bash $GUIDE_DIR/scripts/verify_device.sh"
echo "    raw manifest   : $RAW/manifest.json"

if [ "$INSTALL_SKILL" -eq 1 ]; then
  echo "==> Installing Agent Skill"
  installed=0
  for base in "$HOME/.workbuddy/skills" "$HOME/.claude/skills" "$HOME/.codex/skills"; do
    if [ -d "$(dirname "$base")" ]; then
      mkdir -p "$base/oneplus8t-nethunter"
      cp "$GUIDE_DIR/SKILL.md" "$base/oneplus8t-nethunter/SKILL.md"
      cp "$GUIDE_DIR/AGENTS.md" "$base/oneplus8t-nethunter/AGENTS.md"
      cp "$GUIDE_DIR/manifest.json" "$base/oneplus8t-nethunter/manifest.json"
      echo "    [OK] $base/oneplus8t-nethunter/"
      installed=$((installed + 1))
    fi
  done
  if [ "$installed" -eq 0 ]; then
    mkdir -p "$HOME/.workbuddy/skills/oneplus8t-nethunter"
    cp "$GUIDE_DIR/SKILL.md" "$HOME/.workbuddy/skills/oneplus8t-nethunter/SKILL.md"
    echo "    [OK] $HOME/.workbuddy/skills/oneplus8t-nethunter/SKILL.md (fallback)"
  fi
fi

echo "==> Done. Read AGENTS.md before executing any flashing step."
