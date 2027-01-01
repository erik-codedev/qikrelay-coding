---
name: qikrelay-coding
description: Write QikRelay code without blocked commands or retyped boilerplate. Use for every coding, test-writing or review-fix task in the QikRelay repository (Rust backend and checks, React/TypeScript frontend, Keycloak theme), before running a test, reading a large file or looking up a library.
---

# QikRelay coding

## Use these instead of writing shell pipelines

| To | Run |
|---|---|
| Run one test file | `python3 ${CLAUDE_SKILL_DIR}/scripts/one_test.py <name or path> [filter] [--docker]` |
| Run the task's own checks | the `task-checks` skill |
| Read one function, type or doc section | the `show-code` skill |
| Look up a task, rule, CLAR, decision or contract | the `plan-query` skill |
| Find something in a library's source | `python3 ${CLAUDE_SKILL_DIR}/scripts/dep_source.py <library> [pattern]` |

`one_test.py` sets the macOS build setting itself (never export `SDKROOT`), prints a short result and keeps the full output in `target/one-test.log`. `--docker` includes the tests that need Docker. It runs one file only and never browser tests.

## Commands the guard blocks

- Output with no limit: end with `| head -n 40` or `| tail -n 40`.
- A long `sed -n` range, or `sed`, `cat` or `head` on a large source file: use `grep -n` to find the line, then `show-code` or a short range.
- Any command that could write to a locked file (the task's locked tests), also through `sed -i`, a redirect, a script or a formatter. Read them only. Ask if one is wrong.
- Writing outside the repository, including copies and throwaway versions in `/tmp`.
- Git commands that change anything, and whole test suites.

A refusal is final: do what it says. Do not rephrase the command to get round it.

## This repository

- Rust tests: `backend/tests/` (package `qikrelay-backend`), `infrastructure/checks/tests/` (package `qikrelay-checks`).
- Web: `frontend/`, `ui/`, `keycloak-theme/`, each with `npm run test`.
- `contracts/openapi.json` generates `frontend/src/api/types.ts`: never edit the types by hand; run `cargo run -p qikrelay-checks -- write-contract`.
- A new table goes under its module in `backend/module-rules.toml`. A new outbound connection goes in `infrastructure/connections.json`.
- `AGENTS.md` and `docs/SECURITY.md` are locked by checksum.
