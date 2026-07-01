#!/usr/bin/env python3
"""
Claude Code PreToolUse hook guard for BigQuery.

Purpose:
- Permit the curated Skill wrapper: bq_table_context.py
- Permit metadata-only bq show and Dataplex metadata lookups
- Block raw data-changing BigQuery commands
- Block raw bq query execution except dry runs, so Claude uses the wrapper that
  always dry-runs first, uses GoogleSQL, caps bytes billed, and limits rows.
"""

from __future__ import annotations

import json
import re
import sys


def deny(reason: str) -> None:
    print(
        json.dumps(
            {
                "hookSpecificOutput": {
                    "hookEventName": "PreToolUse",
                    "permissionDecision": "deny",
                    "permissionDecisionReason": reason,
                }
            }
        )
    )
    raise SystemExit(0)


def main() -> None:
    try:
        payload = json.load(sys.stdin)
    except Exception:
        raise SystemExit(0)

    command = payload.get("tool_input", {}).get("command", "") or ""
    low = command.lower()

    # Only inspect shell commands that mention the BigQuery/Dataplex tooling.
    if not any(token in low for token in ["bq ", "bq\n", "gcloud dataplex", "bq_table_context.py"]):
        raise SystemExit(0)

    # The curated wrapper is the intended path for Claude-driven metadata work.
    if "bq_table_context.py" in command:
        raise SystemExit(0)

    # Allow metadata-only Dataplex commands.
    if re.search(r"(^|[\s;&|])gcloud\s+dataplex\s+", low):
        raise SystemExit(0)

    # Block data/resource mutations and IAM changes through bq.
    destructive = r"(^|[\s;&|])bq\s+(rm|update|load|mk|cp|extract|insert|cancel|set-iam-policy|add-iam-policy-binding|remove-iam-policy-binding)\b"
    if re.search(destructive, low):
        deny("Blocked raw bq mutation/IAM/export command. Use the gcp-bigquery-metadata Skill wrapper for read-only metadata access.")

    # bq show / head are metadata-or-small-read commands; allow but prefer wrapper.
    if re.search(r"(^|[\s;&|])bq\s+([^\n]*\s)?(show|head|ls)\b", low):
        raise SystemExit(0)

    # Raw bq query is allowed only for validation/dry-run. Actual SELECTs should go through the wrapper.
    if re.search(r"(^|[\s;&|])bq\s+.*\bquery\b", low, flags=re.DOTALL):
        if "--dry_run" in low or "--dry-run" in low or "--dry_run=true" in low:
            raise SystemExit(0)
        deny("Blocked raw bq query. Use bq_table_context.py select/distinct so queries are dry-run first, byte-capped, and row-limited.")

    # Unknown bq surface area is blocked by default for this project.
    if re.search(r"(^|[\s;&|])bq\b", low):
        deny("Blocked unrecognized raw bq command. Use the gcp-bigquery-metadata Skill wrapper or explicitly review the command.")


if __name__ == "__main__":
    main()
