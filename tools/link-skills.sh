#!/usr/bin/env bash
# Link or safely unlink individual shared skill directories via symlinks (macOS / Linux).
# Never replaces the whole skills/ directory, preserves existing non-matching skills as conflicts,
# and never runs recursive deletion on symlinks.
#
# Usage:
#   ./tools/link-skills.sh --shared /path/to/_shared/skills --target ~/.claude/skills [--target ~/.codex/skills] [--dry-run]
#   ./tools/link-skills.sh --shared /path/to/_shared/skills --target ~/.claude/skills --unlink [--dry-run]

set -euo pipefail

SHARED_DIR=""
TARGETS=()
UNLINK=0
DRY_RUN=0

usage() {
  echo "Usage: $0 --shared <shared_skills_dir> --target <agent_skills_dir> [--target <dir2> ...] [--unlink] [--dry-run]" >&2
  exit 1
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --shared)
      [[ $# -ge 2 ]] || usage
      SHARED_DIR="$2"
      shift 2
      ;;
    --target)
      [[ $# -ge 2 ]] || usage
      TARGETS+=("$2")
      shift 2
      ;;
    --unlink)
      UNLINK=1
      shift
      ;;
    --dry-run)
      DRY_RUN=1
      shift
      ;;
    -h|--help)
      usage
      ;;
    *)
      echo "[Error] Unknown argument: $1" >&2
      usage
      ;;
  esac
done

[[ -n "$SHARED_DIR" && ${#TARGETS[@]} -gt 0 ]] || usage

if [[ ! -d "$SHARED_DIR" || -L "$SHARED_DIR" ]]; then
  echo "[Error] Shared skills directory must be a real directory (not a symlink): $SHARED_DIR" >&2
  exit 1
fi

SHARED_REAL="$(cd "$SHARED_DIR" && pwd -P)"

# Collect valid skills (real directories containing SKILL.md)
SKILLS=()
for entry in "$SHARED_REAL"/*; do
  [[ -d "$entry" && ! -L "$entry" ]] || continue
  if [[ -f "$entry/SKILL.md" ]]; then
    SKILLS+=("$(basename "$entry")")
  fi
done

if [[ ${#SKILLS[@]} -eq 0 ]]; then
  echo "[Warn] No skill folders with SKILL.md found under $SHARED_REAL"
  exit 0
fi

for target_raw in "${TARGETS[@]}"; do
  if [[ ! -d "$target_raw" || -L "$target_raw" ]]; then
    echo "[Error] Target skills directory must exist as a real directory: $target_raw" >&2
    exit 1
  fi
  TARGET_REAL="$(cd "$target_raw" && pwd -P)"

  if [[ "$TARGET_REAL" == "$SHARED_REAL" || "$TARGET_REAL" == "$SHARED_REAL"/* || "$SHARED_REAL" == "$TARGET_REAL"/* ]]; then
    echo "[Error] Shared and target directories cannot overlap: $SHARED_REAL <-> $TARGET_REAL" >&2
    exit 1
  fi

  for skill in "${SKILLS[@]}"; do
    src="$SHARED_REAL/$skill"
    dst="$TARGET_REAL/$skill"

    if [[ $UNLINK -eq 1 ]]; then
      if [[ -L "$dst" ]]; then
        dest_real="$(cd "$(dirname "$dst")" && cd "$(readlink "$dst")" 2>/dev/null && pwd -P || true)"
        if [[ "$dest_real" == "$src" ]]; then
          if [[ $DRY_RUN -eq 1 ]]; then
            echo "[DryRun][Unlink] $dst -> $src"
          else
            rm "$dst"
            echo "[Unlinked] $dst"
          fi
        else
          echo "[Conflict] Symlink points elsewhere, skipping: $dst"
        fi
      elif [[ -e "$dst" ]]; then
        echo "[Conflict] Non-symlink item exists, skipping: $dst"
      fi
    else
      if [[ -L "$dst" ]]; then
        dest_real="$(cd "$(dirname "$dst")" && cd "$(readlink "$dst")" 2>/dev/null && pwd -P || true)"
        if [[ "$dest_real" == "$src" ]]; then
          echo "[Verified] $dst -> $src"
        else
          echo "[Conflict] Symlink points elsewhere, preserving: $dst"
        fi
      elif [[ -e "$dst" ]]; then
        echo "[Conflict] Existing item preserved: $dst"
      else
        if [[ $DRY_RUN -eq 1 ]]; then
          echo "[DryRun][Link] $dst -> $src"
        else
          ln -s "$src" "$dst"
          echo "[Linked] $dst -> $src"
        fi
      fi
    fi
  done
done
