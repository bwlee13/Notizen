#!/usr/bin/env python3
"""
Claude Code helper for safe BigQuery + Dataplex metadata lookup.

Uses the Google Cloud SDK `bq` and `gcloud dataplex` commands. Intended to be
called by Claude Code through the gcp-bigquery-metadata Skill, not directly by
untrusted prompts.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shlex
import subprocess
import sys
from typing import Any, Iterable

DEFAULT_MAX_BYTES = int(os.environ.get("BQ_METADATA_MAX_BYTES", "100000000"))  # 100 MB
DEFAULT_MAX_ROWS = int(os.environ.get("BQ_METADATA_MAX_ROWS", "100"))
DEFAULT_DISTINCT_LIMIT = int(os.environ.get("BQ_METADATA_DISTINCT_LIMIT", "50"))

PROJECT_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]{1,62}$")
BQ_ID_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]{0,1023}$")
COLUMN_PATH_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*(\.[A-Za-z_][A-Za-z0-9_]*)*$")
READ_ONLY_START_RE = re.compile(r"^\s*(select|with)\b", re.IGNORECASE | re.DOTALL)
DANGEROUS_SQL_RE = re.compile(
    r"\b(insert|update|delete|merge|create|alter|drop|truncate|export|load|grant|revoke|call|execute|begin|commit|rollback)\b",
    re.IGNORECASE,
)


class UserError(Exception):
    pass


def emit(payload: dict[str, Any], exit_code: int = 0) -> None:
    print(json.dumps(payload, indent=2, sort_keys=True, default=str))
    raise SystemExit(exit_code)


def fail(message: str, *, command: list[str] | None = None, stdout: str = "", stderr: str = "", exit_code: int = 2) -> None:
    emit(
        {
            "ok": False,
            "error": message,
            "command": command,
            "stdout": stdout[-4000:] if stdout else "",
            "stderr": stderr[-4000:] if stderr else "",
        },
        exit_code=exit_code,
    )


def validate_project(project: str) -> str:
    if not PROJECT_RE.match(project):
        raise UserError(f"Invalid project id: {project!r}")
    return project


def validate_bq_id(value: str, kind: str) -> str:
    if not BQ_ID_RE.match(value):
        raise UserError(f"Invalid BigQuery {kind}: {value!r}; only simple identifiers are allowed by this helper")
    return value


def validate_column_path(column: str) -> str:
    if not COLUMN_PATH_RE.match(column):
        raise UserError(
            f"Invalid column path: {column!r}; use simple identifiers like status or borrower.address.state"
        )
    return column


def validate_location(location: str | None) -> str | None:
    if not location:
        return None
    if not re.match(r"^[A-Za-z0-9_-]+$", location):
        raise UserError(f"Invalid location: {location!r}")
    return location


def bq_resource(project: str, dataset: str, table: str) -> str:
    return f"{project}:{dataset}.{table}"


def sql_table(project: str, dataset: str, table: str) -> str:
    return f"`{project}.{dataset}.{table}`"


def sql_info_schema(project: str, dataset: str, view: str) -> str:
    return f"`{project}.{dataset}.INFORMATION_SCHEMA.{view}`"


def quote_field_path(path: str) -> str:
    # BigQuery field paths can be rendered as `a`.`b`.`c` for nested fields.
    validate_column_path(path)
    return ".".join(f"`{part}`" for part in path.split("."))


def bq_base(project: str, location: str | None) -> list[str]:
    cmd = ["bq", "--quiet", f"--project_id={project}", "--format=json"]
    if location:
        cmd.append(f"--location={location}")
    return cmd


def run(cmd: list[str], *, stdin: str | None = None, parse_json: bool = True) -> Any:
    try:
        proc = subprocess.run(cmd, input=stdin, text=True, capture_output=True, check=False)
    except FileNotFoundError as exc:
        raise UserError(f"Required executable not found: {cmd[0]!r}. Install/configure Google Cloud SDK.") from exc

    if proc.returncode != 0:
        fail("Command failed", command=cmd, stdout=proc.stdout, stderr=proc.stderr, exit_code=proc.returncode)

    out = proc.stdout.strip()
    if parse_json and out:
        try:
            return json.loads(out)
        except json.JSONDecodeError:
            return {"raw_stdout": out, "raw_stderr": proc.stderr.strip()}
    return out


def dry_run_query(project: str, location: str | None, sql: str, max_bytes: int) -> Any:
    cmd = bq_base(project, location) + [
        "query",
        "--use_legacy_sql=false",
        "--dry_run=true",
        f"--maximum_bytes_billed={max_bytes}",
        "--label=tool:claude_code",
        "--label=purpose:metadata_lookup",
        sql,
    ]
    return run(cmd, parse_json=True)


def run_query(project: str, location: str | None, sql: str, max_rows: int, max_bytes: int) -> Any:
    # Validate before actual query. Dry run also fails if bytes exceed cap.
    dry = dry_run_query(project, location, sql, max_bytes)
    cmd = bq_base(project, location) + [
        "query",
        "--use_legacy_sql=false",
        f"--maximum_bytes_billed={max_bytes}",
        f"--max_rows={max_rows}",
        "--label=tool:claude_code",
        "--label=purpose:metadata_lookup",
        sql,
    ]
    rows = run(cmd, parse_json=True)
    return {"dry_run": dry, "rows": rows}


def validate_read_only_select(sql: str) -> str:
    stripped = sql.strip().rstrip(";").strip()
    if not READ_ONLY_START_RE.match(stripped):
        raise UserError("Only SELECT or WITH queries are allowed")
    if ";" in stripped:
        raise UserError("Multiple statements are not allowed")
    if "--" in stripped or "/*" in stripped or "*/" in stripped:
        raise UserError("SQL comments are not allowed in this helper")
    if DANGEROUS_SQL_RE.search(stripped):
        raise UserError("Only read-only SELECT queries are allowed; DDL/DML keywords were found")
    return stripped


def validate_where(where: str | None) -> str:
    if not where:
        return ""
    w = where.strip()
    if not w:
        return ""
    if ";" in w or "--" in w or "/*" in w or "*/" in w:
        raise UserError("Unsafe WHERE clause; comments and semicolons are not allowed")
    if DANGEROUS_SQL_RE.search(w):
        raise UserError("Unsafe WHERE clause; DDL/DML keywords are not allowed")
    return w


def add_common_table_args(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--project", required=True, help="GCP project id containing the BigQuery table")
    parser.add_argument("--dataset", required=True, help="BigQuery dataset id")
    parser.add_argument("--table", required=True, help="BigQuery table id")
    parser.add_argument("--location", default=os.environ.get("BQ_LOCATION"), help="BigQuery location, e.g. US or us-east4")


def normalize_table_args(args: argparse.Namespace) -> None:
    args.project = validate_project(args.project)
    args.dataset = validate_bq_id(args.dataset, "dataset")
    args.table = validate_bq_id(args.table, "table")
    args.location = validate_location(args.location)


def cmd_schema(args: argparse.Namespace) -> None:
    normalize_table_args(args)
    cmd = bq_base(args.project, args.location) + ["show", "--schema=true", bq_resource(args.project, args.dataset, args.table)]
    data = run(cmd)
    emit({"ok": True, "kind": "bigquery_schema", "resource": bq_resource(args.project, args.dataset, args.table), "data": data})


def cmd_table_def(args: argparse.Namespace) -> None:
    normalize_table_args(args)
    cmd = bq_base(args.project, args.location) + ["show", bq_resource(args.project, args.dataset, args.table)]
    data = run(cmd)
    emit({"ok": True, "kind": "bigquery_table_definition", "resource": bq_resource(args.project, args.dataset, args.table), "data": data})


def cmd_ddl(args: argparse.Namespace) -> None:
    normalize_table_args(args)
    sql = f"""
    SELECT table_catalog, table_schema, table_name, table_type, ddl
    FROM {sql_info_schema(args.project, args.dataset, "TABLES")}
    WHERE table_name = '{args.table}'
    LIMIT 1
    """.strip()
    data = run_query(args.project, args.location, sql, max_rows=1, max_bytes=args.max_bytes)
    emit({"ok": True, "kind": "bigquery_information_schema_table_ddl", "resource": bq_resource(args.project, args.dataset, args.table), "data": data})


def cmd_column_defs_db(args: argparse.Namespace) -> None:
    normalize_table_args(args)
    sql = f"""
    SELECT
      c.ordinal_position,
      fp.column_name,
      fp.field_path,
      fp.data_type,
      c.is_nullable,
      c.is_partitioning_column,
      c.clustering_ordinal_position,
      fp.description,
      fp.policy_tags
    FROM {sql_info_schema(args.project, args.dataset, "COLUMN_FIELD_PATHS")} AS fp
    LEFT JOIN {sql_info_schema(args.project, args.dataset, "COLUMNS")} AS c
      ON c.table_catalog = fp.table_catalog
     AND c.table_schema = fp.table_schema
     AND c.table_name = fp.table_name
     AND c.column_name = fp.column_name
    WHERE fp.table_name = '{args.table}'
    ORDER BY c.ordinal_position, fp.field_path
    """.strip()
    data = run_query(args.project, args.location, sql, max_rows=args.max_rows, max_bytes=args.max_bytes)
    emit({"ok": True, "kind": "bigquery_information_schema_column_definitions", "resource": bq_resource(args.project, args.dataset, args.table), "data": data})


def cmd_distinct(args: argparse.Namespace) -> None:
    normalize_table_args(args)
    column = quote_field_path(args.column)
    where = validate_where(args.where)
    limit = max(1, min(int(args.limit), 500))
    max_rows = max(limit, min(DEFAULT_MAX_ROWS, 500))
    clauses = [f"{column} IS NOT NULL"]
    if where:
        clauses.append(f"({where})")
    where_sql = " AND ".join(clauses)
    sql = f"""
    SELECT
      TO_JSON_STRING({column}) AS value_json,
      COUNT(1) AS row_count
    FROM {sql_table(args.project, args.dataset, args.table)}
    WHERE {where_sql}
    GROUP BY value_json
    ORDER BY row_count DESC, value_json
    LIMIT {limit}
    """.strip()
    data = run_query(args.project, args.location, sql, max_rows=max_rows, max_bytes=args.max_bytes)
    emit(
        {
            "ok": True,
            "kind": "bigquery_distinct_values",
            "resource": bq_resource(args.project, args.dataset, args.table),
            "column": args.column,
            "where": where or None,
            "data": data,
        }
    )


def cmd_select(args: argparse.Namespace) -> None:
    project = validate_project(args.project)
    location = validate_location(args.location)
    sql = args.sql or sys.stdin.read()
    if not sql.strip():
        raise UserError("Provide --sql or pipe SQL on stdin")
    sql = validate_read_only_select(sql)
    max_rows = max(1, min(int(args.max_rows), 1000))
    wrapped = f"SELECT * FROM ({sql}) LIMIT {max_rows}"
    data = run_query(project, location, wrapped, max_rows=max_rows, max_bytes=args.max_bytes)
    emit({"ok": True, "kind": "bigquery_safe_select", "project": project, "location": location, "data": data})


def gcloud_base(project: str, output_format: str | None = "json") -> list[str]:
    cmd = ["gcloud", f"--project={project}"]
    if output_format:
        cmd.append(f"--format={output_format}")
    return cmd


def dataplex_fqn(project: str, dataset: str, table: str) -> str:
    return f"bigquery:{project}.{dataset}.{table}"


def cmd_dataplex_entry(args: argparse.Namespace) -> None:
    normalize_table_args(args)
    dataplex_location = validate_location(args.dataplex_location or args.location or os.environ.get("DATAPLEX_LOCATION"))
    if not dataplex_location:
        raise UserError("Provide --dataplex-location or set DATAPLEX_LOCATION")
    entry = args.entry or dataplex_fqn(args.project, args.dataset, args.table)
    cmd = gcloud_base(args.project) + [
        "dataplex",
        "entries",
        "lookup",
        entry,
        f"--location={dataplex_location}",
        f"--view={args.view}",
    ]
    data = run(cmd)
    emit({"ok": True, "kind": "dataplex_entry", "entry": entry, "dataplex_location": dataplex_location, "data": data})


def run_optional_json(cmd: list[str]) -> dict[str, Any] | None:
    try:
        proc = subprocess.run(cmd, text=True, capture_output=True, check=False)
    except FileNotFoundError:
        return None
    if proc.returncode != 0 or not proc.stdout.strip():
        return None
    try:
        parsed = json.loads(proc.stdout)
    except json.JSONDecodeError:
        return None
    return parsed if isinstance(parsed, dict) else None


def lookup_dataplex_entry_name(project: str, dataplex_location: str, fqn: str) -> str | None:
    cmd = gcloud_base(project) + [
        "dataplex",
        "entries",
        "lookup",
        fqn,
        f"--location={dataplex_location}",
        "--view=basic",
    ]
    data = run_optional_json(cmd)
    if isinstance(data, dict):
        return data.get("name")
    return None


def cmd_dataplex_context(args: argparse.Namespace) -> None:
    normalize_table_args(args)
    dataplex_location = validate_location(args.dataplex_location or args.location or os.environ.get("DATAPLEX_LOCATION"))
    if not dataplex_location:
        raise UserError("Provide --dataplex-location or set DATAPLEX_LOCATION")

    resource = args.resource
    if not resource:
        fqn = dataplex_fqn(args.project, args.dataset, args.table)
        resource = lookup_dataplex_entry_name(args.project, dataplex_location, fqn) or fqn

    cmd = gcloud_base(args.project, output_format=None) + [
        "dataplex",
        "context",
        "lookup",
        f"--location={dataplex_location}",
        f"--resources={resource}",
        "--all-schema-fields",
        "--context-format=json",
    ]
    # context lookup controls its own output via --context-format, so parse stdout as JSON if possible.
    data = run(cmd, parse_json=True)
    emit({"ok": True, "kind": "dataplex_context", "resource": resource, "dataplex_location": dataplex_location, "data": data})


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Safe BigQuery/Dataplex metadata helper for Claude Code")
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("schema", help="Get BigQuery table schema via bq show --schema")
    add_common_table_args(p)
    p.set_defaults(func=cmd_schema)

    p = sub.add_parser("table-def", help="Get full BigQuery table definition via bq show")
    add_common_table_args(p)
    p.set_defaults(func=cmd_table_def)

    p = sub.add_parser("ddl", help="Get table DDL from INFORMATION_SCHEMA.TABLES")
    add_common_table_args(p)
    p.add_argument("--max-bytes", type=int, default=DEFAULT_MAX_BYTES)
    p.set_defaults(func=cmd_ddl)

    p = sub.add_parser("column-defs-db", help="Get column definitions/descriptions from BigQuery INFORMATION_SCHEMA")
    add_common_table_args(p)
    p.add_argument("--max-rows", type=int, default=1000)
    p.add_argument("--max-bytes", type=int, default=DEFAULT_MAX_BYTES)
    p.set_defaults(func=cmd_column_defs_db)

    p = sub.add_parser("distinct", help="Get likely/potential values for one column")
    add_common_table_args(p)
    p.add_argument("--column", required=True, help="Simple column or nested field path, e.g. status or borrower.state")
    p.add_argument("--where", help="Optional read-only filter expression; no semicolons/comments/DDL/DML")
    p.add_argument("--limit", type=int, default=DEFAULT_DISTINCT_LIMIT)
    p.add_argument("--max-bytes", type=int, default=DEFAULT_MAX_BYTES)
    p.set_defaults(func=cmd_distinct)

    p = sub.add_parser("select", help="Run a bounded read-only SELECT/WITH query after dry run")
    p.add_argument("--project", required=True)
    p.add_argument("--location", default=os.environ.get("BQ_LOCATION"))
    p.add_argument("--sql", help="Read-only SELECT/WITH query. If omitted, SQL is read from stdin.")
    p.add_argument("--max-rows", type=int, default=DEFAULT_MAX_ROWS)
    p.add_argument("--max-bytes", type=int, default=DEFAULT_MAX_BYTES)
    p.set_defaults(func=cmd_select)

    p = sub.add_parser("dataplex-entry", help="Lookup the Dataplex/Knowledge Catalog entry for a BigQuery table")
    add_common_table_args(p)
    p.add_argument("--dataplex-location", help="Dataplex/Knowledge Catalog location, e.g. us-central1")
    p.add_argument("--entry", help="Optional explicit entry id, FQN, or full entry resource name")
    p.add_argument("--view", choices=["basic", "full", "all", "custom"], default="all")
    p.set_defaults(func=cmd_dataplex_entry)

    p = sub.add_parser("dataplex-context", help="Lookup Dataplex context for an LLM/agent")
    add_common_table_args(p)
    p.add_argument("--dataplex-location", help="Dataplex/Knowledge Catalog location, e.g. us-central1")
    p.add_argument("--resource", help="Optional Dataplex entry resource name or supported resource identifier")
    p.set_defaults(func=cmd_dataplex_context)

    return parser


def main(argv: Iterable[str] | None = None) -> None:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        args.func(args)
    except UserError as exc:
        fail(str(exc), exit_code=2)


if __name__ == "__main__":
    main()
