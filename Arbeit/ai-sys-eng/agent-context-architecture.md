# Agent Context Architecture

Agent Context Architecture is the project setup pattern for making a repository
understandable to agents without forcing them to scan the whole workspace.

The core idea:

```text
AGENTS.md defines the operating rule.
CONTEXT.md defines the routing map.
Structured Markdown files define durable knowledge.
```

This guide focuses only on two parts of that architecture:

1. The philosophy behind context routing for projects.
2. Front matter Markdown document designs for durable project docs, especially
   database schemas and table references.

It does not define implementation workflows, review gates, CI rules, or full
agent orchestration.

## Why Context Routing Exists

Agents fail when they are asked to infer a project from an unbounded directory
tree. They waste tokens reading unrelated files, miss local conventions, and
make broad assumptions from partial evidence - all while bloating the context window leading to degraded outputs.

Context routing solves that by turning the repository into a navigable system.
Instead of telling the agent everything, the project tells the agent where to
look.

The goal is not to maximize context. The goal is to route to the right context
at the right time.

Good context routing should make these questions explicit:

| Question                     | Routing Answer                                              |
| ---------------------------- | ----------------------------------------------------------- |
| What is this repository?     | The root `AGENTS.md` and root `CONTEXT.md`.                 |
| Where should this task go?   | The path routing table in the nearest relevant context map. |
| What must be read first?     | Required docs listed by the applicable `CONTEXT.md`.        |
| What should be ignored?      | Unrelated paths, archives, old drafts, and broad scans.     |
| Which skills should be used? | The skill column in nested routing tables when present.     |
| Where should output live?    | The routed project, product, docs, or stage directory.      |

The routing layer makes context selection inspectable. A human can review the
same maps the agent follows and improve them when the agent loads too much,
loads too little, or misses an important project boundary.

## The Root Contract

Every project should have a root `AGENTS.md` that tells agents the first rule:

```markdown
## First Step

Before performing any task, ALWAYS read `CONTEXT.md`.

`CONTEXT.md` is the routing map for this repository and defines:

- Where relevant context lives
- Which documents must be read
- Which skills to use
- Which additional `CONTEXT.md` files must be followed

Do not explore the repository broadly. Follow the routing instructions provided
by the applicable `CONTEXT.md` files. As you navigate into nested directories,
always read the `CONTEXT.md` if available.
```

This makes `AGENTS.md` an execution contract rather than a large prompt. It
does not need to repeat every project detail. Its job is to force the agent into
the routing system before work begins.

## Root CONTEXT.md

The root `CONTEXT.md` is the project map. It should answer two questions:

1. What are the major areas of the repository?
2. Which path should an agent enter for a given kind of work?

A root `CONTEXT.md` should usually include:

- A short repository purpose.
- A `Repository Structure` section.
- A `Path Routing` section.
- Any global notes about nested `CONTEXT.md` files.

The root routing table may or may not include a skills column. At the root, the
main job is usually path selection. Skill selection can be deferred to nested
context maps where the task is more specific.

Example root shape:

````markdown
# CONTEXT

## Purpose

This repository is the operating system for the project.

## Repository Structure

```text
.
├── apps/
├── build/
└── docs/
```

## Path Routing

When working in any directory, read that directory's `CONTEXT.md` first if it
exists.

| Directory | Go here when you need to                      |
| --------- | --------------------------------------------- |
| `apps/`   | Build or modify application code.             |
| `docs/`   | Read or update durable project documentation. |
| `build/`  | Ignore - Do not go here                       |
````

The root map should be concise. If it becomes long, that usually means it is
absorbing details that belong in nested context maps.

## Nested CONTEXT.md

Nested `CONTEXT.md` files provide local routing. They should exist wherever a
directory contains multiple kinds of work, multiple durable document types, or
special local rules.

Nested context maps should include a `Path Routing` section with an applicable
skills column.

Example nested shape:

```markdown
# CONTEXT

## Purpose

Use this directory for durable project documentation that agents can cite,
cross-link, and update.

## Path Routing

| Path          | Go here when you need to                          | Skill     |
| ------------- | ------------------------------------------------- | --------- |
| `CONTENTS.md` | Find the documentation index and canonical files. |           |
| `HLADS/`      | Work on HLADS database and dataset documentation. | db-schema |
| `runbooks/`   | Work on operational procedures and playbooks.     |           |
```

The nested file does not need to restate the whole repository. It should only
describe the local area clearly enough that an agent can choose the next file or
subdirectory without guessing.

## Routing Philosophy

Context routing works best when it follows a few constraints.

### Context Is Pulled, Not Pushed

Do not pack every instruction into the root prompt. The root should route, not
explain everything.

Each level of the repository should reveal the next level of relevant context.
An agent reads the root `CONTEXT.md`, enters the correct path, reads the nested
`CONTEXT.md`, then reads only the files required for the task.

### Directories Are Semantic Boundaries

Folders are not only storage. They are boundaries of meaning.

A good directory tells the agent:

- What kind of work happens here.
- Which docs are canonical.
- Which docs are examples, drafts, archives, or references.
- Which local rules apply.

When a folder mixes too many concerns, the context map becomes vague and the
agent must infer intent from filenames. That is a sign the folder needs clearer
subdirectories or stronger routing.

### Routing Tables Replace Broad Exploration

Broad exploration is expensive and unreliable. A routing table should remove
the need for the agent to run repository-wide searches unless the task actually
requires discovery.

The agent should be able to say:

```text
This task belongs in docs/.
docs/CONTEXT.md routes database schema work to docs/HLADS/.
docs/HLADS/CONTEXT.md routes sanitized table docs to 01-dataset-sanitized/.
```

That path is better than asking the agent to inspect every file and infer the
architecture from scratch.

### Skills Belong Near the Work

The root `CONTEXT.md` can include a skills column, but it does not have to.
Nested context maps should include skills when the directory has local work that
requires specialized handling.

Examples:

| Path                 | Skill         |
| -------------------- | ------------- |
| `docs/db_schemas/`   | db-schema     |
| `docs/architecture/` | arch-design   |
| `apps/frontend/`     | playwright    |
| `presentations/`     | presentations |
| `docs/contracts/`    | documents     |

Skills should not be listed as decoration. They should be listed when the agent
must use a specific capability or process to work safely in that path.

### Context Files Should Stay Small

A `CONTEXT.md` file is a map, not a manual. If the file starts explaining the
full details of every asset, move those details into linked documents.

Good context maps point to durable docs. They do not duplicate them.

## Recommended Project Shape

A project using Agent Context Architecture should have a root `docs/` directory
for durable project knowledge.

Example:

```text
project/
├── AGENTS.md
├── CONTEXT.md
├── apps/
│   └── CONTEXT.md
├── docs/
│   ├── CONTEXT.md
│   ├── db_schemas/
│   │   └── hlads/
│   │       ├── CONTEXT.md
│   │       ├── db_schema_overview.md
│   │       ├── 01-dataset-sanitized/
│   │       │   ├── t_shaw_accounts.md
│   │       │   └── t_shaw_brwr.md
│   │       └── 02-dataset-conformed/
│   │           └── t_he_loans.md
│   └── architecture/
│       ├── CONTEXT.md
│       └── hlads/
│           ├── CONTEXT.md
│           ├── feat-1-arch.md
│           └── feat-2-arch.md
```

This shape separates routing from knowledge:

- `CONTEXT.md` files tell the agent where to go.
- Schema and table Markdown files hold durable domain knowledge.
- Backlinks connect related docs so agents can move through the knowledge graph
  intentionally.

## docs/CONTEXT.md

The `docs/CONTEXT.md` file should route durable documentation work.

Example:

```markdown
# CONTEXT

## Purpose

Use this directory for durable project documentation that should be readable by
humans, parseable by agents, and safe to cite across sessions.

## Path Routing

| Path            | Go here when you need to                                              | Skill     |
| --------------- | --------------------------------------------------------------------- | --------- |
| `db_schemas/`   | Reference databases, datasets, and tables schemas and docs.           | hlads-sql |
| `architecture/` | Reference or update architecture decisions, designs, implementations. |           |

## Notes

- Some notes...
```

## Structured Markdown Documentation

Durable docs should use Markdown for the human-readable body and YAML front
matter for quick agent-readable identity.

This makes each file:

- Easy for humans to read, review, and edit in a normal editor.
- Easy for agents to select by `type`, `tags`, `system`, `dataset`, etc.
- Easy to link from related files.

The pattern is:

```markdown
---
type: BigQuery Table
title: Home Equity Accounts
dataset: servicing_nonsar_sanitized
tablename: t_shaw_accounts
description: SHAW Home Equity accounts deatils. One row per loan_id.
tags: [HLADS, home equity, shaw, servicing_nonsar_sanitized]
---

# Schema

| Column      | Type   | Description                                                        |
| ----------- | ------ | ------------------------------------------------------------------ |
| `acct_id`   | STRING | Globally unique account identifier.                                |
| `loan_id`   | STRING | Globally unique loan identifier.                                   |
| `brwr_id`   | STRING | borrower identifier. FK to [Home Equity Borrower](t_shaw_brwr.md). |
| `orig_date` | DATE   | Origination Date of the loan.                                      |

## Joins

| Table                                  | Join Key  | Relationship                    |
| -------------------------------------- | --------- | ------------------------------- |
| [Home Equity Borrower](t_shaw_brwr.md) | `brwr_id` | Many `loan_id` to one borrower. |

## Backlinks

- Dataset: [servicing_nonsar_sanitized](../db_schema_overview.md)
- Related table: [Home Equity Borrower](t_shaw_brwr.md)
```

The front matter gives the file identity. The body gives the working knowledge.
The backlinks tell the agent what nearby files matter and why.

## Front Matter Design Principles

Front matter should be stable, boring, and queryable.

Use fields that help an agent answer:

- What kind of document is this?
- What system does it belong to?
- What is the grain or purpose?
- What tags should route to it?
- What docs are related?

Avoid fields that are hard to maintain or likely to rot. If a field will not be
used for routing, filtering, ownership, audit, or documentation quality, do not
add it.

Recommended base fields:

| Field         | Purpose                                                      |
| ------------- | ------------------------------------------------------------ |
| `type`        | Stable document kind, such as `BigQuery Dataset` or `Table`. |
| `title`       | Human-readable name.                                         |
| `dataset`     | Dataset, schema, namespace, or domain grouping when useful.  |
| `tablename`   | Tablename used in the DB.                                    |
| `description` | Short concise summary.                                       |
| `tags`        | Controlled routing and search tags.                          |

Do not require every field on every file. The schema should be strict enough to
route and loose enough to stay maintainable.

## Database Documentation Shape

Database documentation should make data assets understandable without requiring
the agent to inspect the warehouse directly.

Recommended shape:

```text
├── docs/
│   ├── CONTEXT.md
│   └── db_schemas/
│       └── hlads/
│           ├── CONTEXT.md
│           ├── db_schema_overview.md
│           ├── 01-dataset-sanitized/
│           │   ├── t_shaw_accounts.md
│           │   └── t_shaw_brwr.md
│           └── 02-dataset-conformed/
│               └── t_he_loans.md
```

Use one Markdown file per durable database object:

- One database or dataset overview file.
- One table file per table.
- One optional context map per dataset folder.
- Backlinks from tables to dataset overview.
- Links from dataset overview to table files.
- Links between tables where joins matter.

This gives the agent a small, navigable graph:

```text
docs/CONTEXT.md -> db_schemas/hlads/CONTEXT.md -> db_schema_overview.md -> t_shaw_accounts.md -> t_shaw_brwr.md
```

## Database Context Example

Example `docs/db_schemas/hlads/CONTEXT.md`:

```markdown
# CONTEXT

## Purpose

Use this directory for HLADS database documentation.

## Path Routing

| Path                    | Go here when you need to                        | Skill     |
| ----------------------- | ----------------------------------------------- | --------- |
| `db_schema_overview.md` | Understand HLADS datasets and canonical tables. | hlads-sql |
| `01-dataset-sanitized/` | Work on sanitized dataset table documentation.  | hlads-sql |
| `02-dataset-conformed/` | Work on conformed dataset table documentation.  | hlads-sql |
```

Example `docs/db_schemas/hlads/01-dataset-sanitized/CONTEXT.md`:

```markdown
# CONTEXT

## Purpose

Use this directory for sanitized HLADS table documentation.

- Read `../db_schema_overview.md` before creating or changing table docs.

## Path Routing

| Path                 | Go here when you need to                      | Skill     |
| -------------------- | --------------------------------------------- | --------- |
| `t_shaw_accounts.md` | Understand SHAW Home Equity account records.  | hlads-sql |
| `t_shaw_brwr.md`     | Understand SHAW Home Equity borrower records. | hlads-sql |
```

## Dataset Overview Design

A dataset overview file should describe the dataset and link to canonical table
files.

Example `docs/db_schemas/hlads/db_schema_overview.md`:

```markdown
---
type: BigQuery Datasets
title: HLADS BigQuery tables
description: All tables in hlads bigquery.
tags: [HLADS]
---

# Tables

| Dataset                    | Table             | Description                         | File                                                            |
| -------------------------- | ----------------- | ----------------------------------- | --------------------------------------------------------------- |
| servicing_nonsar_sanitized | `t_shaw_accounts` | SHAW Home Equity account records.   | [Home Equity Accounts](01-dataset-sanitized/t_shaw_accounts.md) |
| servicing_nonsar_sanitized | `t_shaw_brwr`     | SHAW Home Equity borrower records.  | [Home Equity Borrower](01-dataset-sanitized/t_shaw_brwr.md)     |
| servicing_nonsar_conformed | `t_he_loans`      | Conformed Home Equity loan records. | [Home Equity Loans](02-dataset-conformed/t_he_loans.md)         |
```

The overview is the entrypoint. It should not duplicate every table
schema. It should route agents to the right table file.

## Table Documentation Design

A table file should define the table's grain, schema, joins, and backlinks.

Example `docs/db_schemas/hlads/01-dataset-sanitized/t_shaw_accounts.md`:

```markdown
---
type: BigQuery Table
title: Home Equity Accounts
dataset: servicing_nonsar_sanitized
tablename: t_shaw_accounts
description: SHAW Home Equity account details. One row per loan_id.
tags: [HLADS, home equity, shaw, servicing_nonsar_sanitized]
---

# Home Equity Accounts

## Schema

| Column      | Type   | Description                                                        |
| ----------- | ------ | ------------------------------------------------------------------ |
| `acct_id`   | STRING | Globally unique account identifier.                                |
| `loan_id`   | STRING | Globally unique loan identifier.                                   |
| `brwr_id`   | STRING | Borrower identifier. FK to [Home Equity Borrower](t_shaw_brwr.md). |
| `orig_date` | DATE   | Origination date of the loan.                                      |

## Joins

| Table                                  | Join Key  | Relationship                    |
| -------------------------------------- | --------- | ------------------------------- |
| [Home Equity Borrower](t_shaw_brwr.md) | `brwr_id` | Many `loan_id` to one borrower. |

## Backlinks

- Dataset: [servicing_nonsar_sanitized](../db_schema_overview.md)
- Related table: [Home Equity Borrower](t_shaw_brwr.md)
```

The table file should be specific enough that an agent can use it to answer
schema questions, write SQL, or understand join paths without loading every
database doc.

## Backlink Rules

Backlinks are part of the architecture. They let agents traverse docs by
relationship instead of by search.

Use backlinks for:

- Parent docs, such as dataset overview or documentation index.
- Related tables, such as join targets.
- Source docs, such as data dictionaries or warehouse exports.
- Canonical strategy or business definitions when they affect interpretation.

Keep backlinks intentional. A backlink should tell the agent, "this file is
likely relevant next."

For database docs, each table file should usually link back to:

- Its dataset overview.
- The docs index.
- Tables it joins to.

Each dataset overview should link to:

- The docs index.
- All canonical table files in that dataset.

## Link Style

Prefer relative links inside the repository:

```markdown
[Home Equity Borrower](t_shaw_brwr.md)
[Dataset Overview](../db_schema_overview.md)
```

Relative links are portable across local editors, GitHub, and agent tools. Use
absolute repository-root links only when the environment consistently resolves
them.

## What Good Looks Like

A project is set up well when an agent can complete this path without broad
exploration:

```text
Read AGENTS.md.
Read root CONTEXT.md.
Route to docs/.
Read docs/CONTEXT.md.
Route to docs/db_schemas/hlads/.
Read docs/db_schemas/hlads/CONTEXT.md.
Read db_schema_overview.md.
Open only the SHAW table docs needed for the task.
```

The system is working when:

- The agent can find the right context before acting.
- The agent can explain why it read each file.
- Humans can inspect and improve the routing path.
- Durable docs have front matter that supports filtering and routing.
- Database docs have backlinks that reveal parent and join relationships.
- New docs fit the existing map instead of becoming isolated files.

The point of Agent Context Architecture is not to document everything. It is to
make the project navigable enough that agents can work with less guessing, less
context waste, and more reliable alignment to the repository's actual structure.
