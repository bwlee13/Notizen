# Claude Code Team Playbook

**Audience:** engineering teams adopting Claude Code in a large organization.  
**Goal:** make Claude Code useful, predictable, low-token, and shareable across repositories without turning every session into a bloated context window.

---

## 1. Operating principles

1. **Small always-on context.** Keep `CLAUDE.md` short. Use it as a bootloader for invariant behavior, not a codebase encyclopedia.
2. **Context-on-demand.** Put routing and operating protocol in `CONTEXT.md`, but do not import it into `CLAUDE.md` with `@CONTEXT.md`. Tell Claude when to read it.
3. **Rules by scope.** Use `.claude/rules/` for path-specific conventions. Use nested `CLAUDE.md` only for major repository/module boundaries with always-true instructions.
4. **Skills for repeatable procedures.** Put reusable playbooks, checklists, and domain recipes in `.claude/skills/` so full instructions load only when useful.
5. **MCP for live external systems.** Use MCP when Claude needs a tool/data connection, not merely a procedure.
6. **Hooks/settings enforce; CLAUDE.md advises.** Never rely on natural-language instructions to enforce security policy.
7. **Fresh sessions beat giant sessions.** Use handoffs, `/clear`, subagents, and focused prompts instead of letting every task accumulate in one context window.
8. **Minimal file exposure.** Claude should search, grep, and read targeted files. Avoid broad sweeps unless explicitly needed.
9. **Verification is part of the contract.** Every completed implementation should include targeted test/lint/typecheck evidence or explicitly state what was not verified.
10. **Shared defaults, local overrides.** Commit project-level config; keep secrets, local paths, and personal preferences out of the repo.

---

## 2. Recommended repository layout

```text
repo/
  CLAUDE.md                    # small always-on project bootloader
  CONTEXT.md                   # on-demand context routing and work protocol
  .mcp.json                    # shareable MCP server definitions, no secrets
  .claude/
    settings.json              # committed project settings/permissions/hooks
    settings.local.json        # uncommitted local overrides; add to .gitignore
    rules/
      api-typescript.md        # path-scoped rules
      database.md
      frontend.md
    skills/
      handoff/
        SKILL.md
      implementation-plan/
        SKILL.md
      code-review/
        SKILL.md
      token-handoff/
        SKILL.md
    agents/
      repo-researcher.md
      diff-reviewer.md
    hooks/
      block-dangerous.sh
  docs/
    ai/
      handoffs/
```

**Commit:** `CLAUDE.md`, `CONTEXT.md`, `.claude/settings.json`, `.claude/rules/**`, `.claude/skills/**`, `.claude/agents/**`, `.mcp.json`, hook scripts.

**Do not commit:** `.claude/settings.local.json`, `CLAUDE.local.md`, machine-specific configs, credentials, tokens, private MCP endpoints that are not meant for the whole team.

---

## 3. `CLAUDE.md` standard

### Purpose

`CLAUDE.md` is the smallest possible always-on layer. It should contain:

- repo identity and high-level constraints;
- first-move behavior;
- verification expectations;
- context/handoff policy;
- a pointer to `CONTEXT.md` for non-trivial tasks;
- warnings that are always true.

It should not contain:

- long architecture docs;
- file maps that will drift;
- generated dependency lists;
- large examples;
- every team preference;
- anything better expressed as a hook, setting, skill, or path-scoped rule.

### Hard rule

Do **not** write this in `CLAUDE.md`:

```md
@CONTEXT.md
```

That imports `CONTEXT.md` into every session. Use plain text instead:

```md
For any non-trivial task, read `CONTEXT.md` before planning.
```

### Template

```md
# Claude Code Project Instructions

You are operating in this repository. Keep changes narrow, reviewable, and verified.

## First move

- For any non-trivial task, read `CONTEXT.md` before planning.
- For simple one-file fixes, skip `CONTEXT.md` and make the minimal safe change.
- Do not perform broad refactors, dependency upgrades, migrations, or cross-cutting rewrites unless explicitly requested.

## Planning

Use plan mode for:

- multi-file changes;
- unfamiliar code paths;
- auth, payments, security, data, infra, CI/CD, or migrations;
- changes where rollback cost is high.

Before implementation, identify the smallest file set needed.

## Context discipline

- Prefer targeted search/read over broad file loading.
- Use subagents for broad discovery or independent review.
- If corrected twice on the same issue, stop and restart from a smaller prompt or handoff.
- Before compacting or ending a long session, create a handoff with files changed, decisions, tests, failures, and next step.

## Verification

- Run targeted tests first; broaden only when risk justifies it.
- Include commands run and result summaries in the final response.
- If verification was not run, state that clearly.

## Safety

- Never read or print secrets, `.env*`, credentials, private keys, or tokens.
- Never deploy, migrate production data, delete shared resources, or force-push without explicit human approval.
- Prefer read-only access to external systems unless write access is specifically approved.

## Instruction hygiene

Do not add long-lived instructions here unless they apply to almost every session. Move repeatable procedures to `.claude/skills/` and path-specific conventions to `.claude/rules/`.
```

---

## 4. `CONTEXT.md` standard

### Purpose

`CONTEXT.md` is the team’s context router. It tells Claude how to gather the right context for a task without loading the whole repository into the prompt.

Use it for:

- subsystem map;
- context-loading protocol;
- task classification;
- definition of done;
- known architectural boundaries;
- where to find docs/tests/scripts;
- when to invoke skills, subagents, or MCPs.

Avoid turning it into a giant living architecture manual. Link to docs instead.

### Template

```md
# CONTEXT.md

## Agent operating protocol

1. Restate the task in one sentence.
2. Classify the task: bugfix, feature, refactor, test, docs, infra, investigation, release.
3. Identify the smallest affected subsystem.
4. Read only the relevant files/docs listed below.
5. Produce a plan before editing when the task is multi-file, risky, or ambiguous.
6. Implement in focused commits/diffs.
7. Verify with targeted tests and summarize results.
8. Create a handoff if the task is not complete or context is getting large.

## Context loading policy

- Start with targeted search, symbol lookup, and direct file references.
- Do not scan the entire repo unless the user explicitly asks for broad discovery.
- Use `repo-researcher` subagent for discovery that touches more than ~10 files.
- Use the `handoff` skill before `/clear`, `/compact`, or session transfer.
- Use project MCPs only for data that cannot be obtained from local files or standard CLIs.

## Subsystem map

| Subsystem | Start here | Tests | Rules/Skills |
|---|---|---|---|
| API | `src/api/`, `docs/api.md` | `npm run test:api` | `.claude/rules/api-typescript.md` |
| Frontend | `apps/web/`, `docs/frontend.md` | `npm run test:web` | `.claude/rules/frontend.md` |
| Database | `db/`, `docs/database.md` | `npm run test:db` | `.claude/rules/database.md` |
| CI/CD | `.github/workflows/`, `scripts/ci/` | `npm run lint && npm run typecheck` | `implementation-plan` skill |

## Definition of done

A completed implementation includes:

- focused diff only;
- explanation of files changed and why;
- tests/lint/typecheck run, with results;
- known risks or unverified areas;
- rollback or follow-up notes when relevant.

## Handoff trigger

Create `docs/ai/handoffs/YYYY-MM-DD-<slug>.md` when:

- context is above the team threshold;
- the implementation spans multiple sessions;
- the task is blocked;
- the plan changed materially;
- a reviewer should continue from a fresh session.
```

---

## 5. Nested `CLAUDE.md` vs `.claude/rules/`

Prefer `.claude/rules/` for most team conventions because path-scoped rules can load only when relevant.

Use nested `CLAUDE.md` only when all of these are true:

- the directory is a major long-lived boundary, such as `apps/mobile`, `apps/web`, `services/billing`, or `platform/terraform`;
- the instructions are always true for that subtree;
- the file can stay short;
- the subtree has materially different workflow, build, test, or safety constraints.

Use `.claude/rules/` when:

- the rule maps to paths, languages, frameworks, or file types;
- the rule is too specific for top-level `CLAUDE.md`;
- multiple rules should compose;
- the goal is reducing startup context.

Example path-scoped rule:

```md
---
paths:
  - "src/api/**/*.ts"
  - "tests/api/**/*.ts"
---
# API TypeScript Rules

- Preserve existing request/response contract names unless the task explicitly changes API shape.
- Add or update API tests with every behavior change.
- Prefer typed errors over string matching.
- Do not introduce cross-service calls in request handlers without an explicit plan.
```

---

## 6. `.claude/settings.json` standard

### Scope model

Use the narrowest scope that still makes the behavior shareable and enforceable.

| Scope | Use for | Do not use for |
|---|---|---|
| Managed/org | security controls, allowed MCP servers, disabled bypass modes, managed hooks, compliance | repo-specific workflow preferences |
| Project `.claude/settings.json` | team permissions, shared hooks, test/lint command allowlists, project env defaults | secrets, local paths, personal preferences |
| Local `.claude/settings.local.json` | personal project overrides, local dev server ports, temporary experiments | anything required for team operation |
| User `~/.claude/settings.json` | personal defaults across repos | repository policy |

### Project template

Validate this against your Claude Code version with `/status`, `/permissions`, and `claude doctor`.

```json
{
  "permissions": {
    "defaultMode": "plan",
    "deny": [
      "Read(./.env)",
      "Read(./.env.*)",
      "Read(./secrets/**)",
      "Read(./config/credentials.json)",
      "Bash(git push --force*)",
      "Bash(git reset --hard*)",
      "Bash(terraform destroy*)",
      "Bash(kubectl delete*)"
    ],
    "ask": [
      "Bash(curl *)",
      "Bash(wget *)",
      "Bash(git push *)",
      "Bash(gh pr merge *)",
      "Bash(terraform apply*)",
      "Bash(kubectl apply*)",
      "Bash(npm publish*)"
    ],
    "allow": [
      "Bash(git status*)",
      "Bash(git diff*)",
      "Bash(git log*)",
      "Bash(npm test*)",
      "Bash(npm run test*)",
      "Bash(npm run lint*)",
      "Bash(npm run typecheck*)"
    ]
  },
  "autoCompactEnabled": true,
  "includeGitInstructions": true,
  "env": {
    "ENABLE_TOOL_SEARCH": "true",
    "MAX_MCP_OUTPUT_TOKENS": "25000"
  },
  "allowedHttpHookUrls": [
    "https://hooks.company.example/*"
  ],
  "httpHookAllowedEnvVars": [
    "HOOK_TOKEN"
  ]
}
```

### Notes

- `CLAUDE.md` instructions are not policy enforcement. Use settings, permissions, and hooks for enforcement.
- Keep `defaultMode: "plan"` as the project baseline for enterprise repos. Developers can temporarily choose a different mode locally when appropriate.
- Never commit broad `allow` rules for deploys, destructive commands, secret reads, force pushes, or production mutations.
- Prefer `ask` over `allow` for commands with external side effects.
- Treat `auto` as a user/local decision in trusted sandboxes, not a committed project default.

---

## 7. Skills standard

### Use skills for

- reusable implementation procedures;
- release checklists;
- migration recipes;
- debugging playbooks;
- domain-specific review rubrics;
- handoff generation;
- incident response analysis;
- test strategy.

### Do not use skills for

- secrets;
- constantly changing state;
- external system access;
- rules that must always be enforced;
- one-off task prompts.

### Skill naming

Use action-oriented names:

- `handoff`
- `implementation-plan`
- `code-review`
- `debug-production-incident`
- `database-migration-plan`
- `api-contract-review`

### Example: handoff skill

```md
---
name: handoff
summary: Produce a compact handoff for continuing work in a fresh Claude Code session.
description: Use before /clear, /compact, session transfer, or when a task is paused.
disable-model-invocation: true
---

Write `docs/ai/handoffs/YYYY-MM-DD-<slug>.md` with:

1. Goal.
2. Current branch and latest commit.
3. Files changed and why.
4. Decisions made.
5. Commands/tests run and result summary.
6. Known failures, blockers, and risks.
7. Exact next safe step.
8. Restart prompt for the next Claude Code session.

Keep the handoff under 120 lines unless the task is unusually complex.
```

### Example: implementation-plan skill

```md
---
name: implementation-plan
summary: Create a scoped implementation plan before editing code.
description: Use for multi-file, risky, unfamiliar, architectural, security, infra, migration, or production-impacting changes.
---

Produce a plan with:

1. Task restatement.
2. Relevant subsystem and files to inspect.
3. Constraints and non-goals.
4. Proposed diff by file.
5. Test and verification plan.
6. Rollback or safety considerations.
7. Open questions.

Do not edit files until the plan is accepted or the user explicitly says to proceed.
```

---

## 8. MCP standard

### Use MCP when Claude needs

- live GitHub/Jira/Linear issue context;
- Sentry/Datadog/New Relic telemetry;
- read-only database metadata or query access;
- Figma/product artifacts;
- internal docs/search systems;
- controlled actions in external systems.

### Prefer skills or CLIs when

- the task is just a repeatable procedure;
- the data is already in the repo;
- an existing CLI returns compact, scriptable output;
- an external integration would expose too much data or require broad scopes.

### Project `.mcp.json` pattern

```json
{
  "mcpServers": {
    "company-docs": {
      "type": "http",
      "url": "${COMPANY_DOCS_MCP_URL}",
      "headers": {
        "Authorization": "Bearer ${COMPANY_DOCS_MCP_TOKEN}"
      }
    },
    "observability-readonly": {
      "type": "http",
      "url": "${OBSERVABILITY_MCP_URL}",
      "headers": {
        "Authorization": "Bearer ${OBSERVABILITY_MCP_TOKEN}"
      }
    }
  }
}
```

### MCP rules

- Project `.mcp.json` can be committed only if it contains no secrets.
- Use environment variables for credentials.
- Prefer read-only scopes for shared project MCPs.
- Use managed allowlists for enterprise-approved MCP servers.
- Keep MCP server instructions concise.
- Keep tool outputs small and paginated.
- Avoid `alwaysLoad` except for a small number of tools that are genuinely needed in almost every session.
- Pair MCP with a skill when Claude needs domain procedure around the tool.

Example pairing:

- MCP: `observability-readonly` exposes trace/log lookup.
- Skill: `debug-production-incident` explains how to triage, what signals matter, and how to write a safe incident summary.

---

## 9. Hooks standard

Use hooks when behavior must happen deterministically.

Good hook use cases:

- block dangerous commands;
- prevent secret file reads;
- run formatting after edits;
- add audit metadata;
- validate generated files;
- enforce branch naming or protected directories;
- require approval for production mutations.

Do not put security-critical enforcement only in `CLAUDE.md`.

Example hook script placeholder:

```bash
#!/usr/bin/env bash
set -euo pipefail

# Replace with organization-specific enforcement.
# Keep output short; hook output can consume context.
exit 0
```

---

## 10. Token and context strategy

### Session lifecycle

| Situation | Recommended action |
|---|---|
| Unrelated new task | start a new Claude Code session or use `/clear` |
| Broad investigation | use subagent or write a research handoff, then restart clean |
| Multi-file implementation | plan first, then implement only scoped files |
| Context exceeds team threshold | write handoff, then `/compact` or restart |
| Two failed corrections | stop, summarize failure, restart from smaller prompt |
| Before independent review | use a fresh subagent/session with only diff + plan |

### Team threshold

Use a team convention: once `/context` or your status line shows roughly **50-60% context usage** on a long-running task, create a handoff or compact at the next natural boundary. Do not wait until automatic compaction during a fragile edit.

### Prompting policy

Good task prompt:

```text
Task: Fix API pagination bug in `src/api/orders`.
Read `CONTEXT.md`, then inspect only the order API route, pagination helper, and related tests.
Make the smallest behavior-preserving fix.
Run targeted API tests.
Do not refactor unrelated query code.
```

Bad task prompt:

```text
Review the repo and improve pagination everywhere.
```

### Token reduction rules

- Prefer file references and targeted search over pasting large code blocks.
- Use `grep`, `rg`, symbol lookup, and test output filters.
- Pipe only relevant log excerpts, not full logs.
- Ask for a plan before implementation on ambiguous work.
- Keep generated summaries short and structured.
- Avoid broad “improve the codebase” prompts.
- Do not keep chatting in the same session after the task changes.
- Use subagents for high-output exploration and reviews.
- Store durable state in handoff files, not chat history.
- Keep MCP outputs paginated and below warning thresholds.

---

## 11. Permission mode guidance

| Mode | Team use |
|---|---|
| `plan` | recommended committed baseline for enterprise repos |
| default | safe for exploratory work with approvals |
| `acceptEdits` | useful after a reviewed plan for local-only code edits |
| `auto` | local/user-only in trusted sandboxes; do not use as project policy |
| `dontAsk` | constrained automation only with tight allowlists |
| bypass | isolated throwaway container/VM only, if org permits it |

Enterprise default: project config starts in `plan`, with managed settings limiting bypass and unsafe MCPs.

---

## 12. Team governance

### Ownership

Set CODEOWNERS for:

```text
/CLAUDE.md                 @devex @architecture
/CONTEXT.md                @devex @architecture
/.claude/**                @devex @security
/.mcp.json                 @devex @security
/docs/ai/**                @devex
```

### PR checklist for Claude Code config

- Is `CLAUDE.md` still short?
- Did long procedure content move to a skill?
- Did path-specific content move to `.claude/rules/`?
- Are settings safe to commit?
- Are secrets excluded?
- Are MCP servers approved and scoped?
- Are hooks deterministic and concise?
- Are dangerous commands denied or ask-gated?
- Are skill descriptions specific enough to avoid accidental invocation?
- Is the change reusable across the team?

---

## 13. Rollout plan

### Phase 0: Org controls

- Decide authentication model.
- Configure managed settings.
- Disable or restrict bypass modes where required.
- Define approved MCP servers and scopes.
- Publish starter repo scaffold.

### Phase 1: Pilot repositories

- Add `CLAUDE.md`, `CONTEXT.md`, `.claude/settings.json`, `.claude/rules/`, `.claude/skills/`, `.mcp.json`.
- Run with 5-10 experienced engineers.
- Measure task success, review defects, context growth, and friction.

### Phase 2: Reusable skill/rule library

- Extract common skills across repositories.
- Add domain-specific rule templates.
- Standardize handoff format.
- Add internal examples of good prompts.

### Phase 3: Enterprise integrations

- Add managed MCP gateways for GitHub, observability, docs, and ticket systems.
- Prefer read-only by default.
- Add hooks for security-critical enforcement.

### Phase 4: Continuous improvement

- Review Claude config monthly.
- Remove stale instructions.
- Split bloated skills.
- Tighten permissions based on incidents.
- Add evaluation tasks for critical workflows.

---

## 14. Adoption scorecard

Track these metrics per pilot repo:

| Metric | Target |
|---|---|
| Median `CLAUDE.md` length | under 200 lines |
| Sessions with `/clear` or fresh start per task | high |
| Long sessions with handoff before continuation | high |
| Broad repository scans | low except investigations |
| Unverified implementation responses | low |
| Config PRs with security/devex review | 100% |
| MCP token warnings | low |
| Repeated correction loops | decreasing |
| Review defects from Claude-generated code | decreasing |

---

## 15. Default recommendation

For a large organization, start with this baseline:

1. **Managed settings:** security policy, allowed MCPs, bypass restrictions, managed hooks.
2. **Project config:** `CLAUDE.md`, `CONTEXT.md`, `.claude/settings.json`, `.claude/rules/`, `.claude/skills/`, `.claude/agents/`, `.mcp.json`.
3. **User config:** personal preferences only.
4. **Local config:** machine-specific overrides only.
5. **Context discipline:** fresh sessions per ask, handoffs before continuation, manual compact at natural boundaries, subagents for research/review.
6. **Output discipline:** narrow diffs, explicit tests, no broad sweeps unless asked.
