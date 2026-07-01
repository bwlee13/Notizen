#!/usr/bin/env bash
set -euo pipefail

TARGET_REPO="${1:-.}"
PKG_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TARGET_DIR="$(cd "$TARGET_REPO" && pwd)/.claude"

mkdir -p "$TARGET_DIR"
cp -R "$PKG_DIR/claude/"* "$TARGET_DIR/"
chmod +x "$TARGET_DIR/skills/gcp-bigquery-metadata/scripts/bq_table_context.py"
chmod +x "$TARGET_DIR/hooks/bq_guard.py"

if [[ ! -f "$TARGET_DIR/settings.json" ]]; then
  cp "$TARGET_DIR/settings.example.json" "$TARGET_DIR/settings.json"
  echo "Created $TARGET_DIR/settings.json from settings.example.json"
else
  echo "Existing $TARGET_DIR/settings.json preserved. Merge hooks.PreToolUse from settings.example.json if needed."
fi

echo "Installed Claude Code BigQuery metadata Skill under $TARGET_DIR"
echo "Use: /gcp-bigquery-metadata <project> <dataset> <table> [bq_location] [dataplex_location]"
