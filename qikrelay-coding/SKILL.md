---
name: qikrelay-coding
description: Build a QikRelay phase with the Archon workflows (compile-phase-tasks, decompose-phase-subtasks, coding-loop) and handle the pauses that repeat. Use in the QikRelay development repository when planning or building a phase, when one of these workflows pauses, before putting any question or approval to the owner, and before saying a phase is ready. Use together with the coding-loop and archon-cli skills.
---

# QikRelay coding

## Standing rules of the owner

- QikRelay runs on the owner's Mac until the company approves it. Ask no hosting, server, off-site copy or machine-keeper question. Every feature works on the Mac with made-up data.
- IT is trusted and is the protected Owner. Keep security simple; add no extra sign-in or verification step the plan does not require.
- Nothing pretend (accounts, data, looks) outside automatic tests.
- Only the owner decides: risk acceptance, merges, approvals, a change to who can see or do what, money, deleting something.
- No mention of any AI in commits or pull requests. Hooks stay on. Never weaken a check.

The project's documents and CLAUDE.md win over this file.

## Before asking the owner

1. Already decided? Check the project memory, the master map's decision register, the phase document, the CLAR entries in `docs/tasks/`, `docs/adr/` and what the owner said. If so, answer it yourself.
2. Do the standing rules answer it? Then answer it.
3. Only technical (names, layout, which task may edit a file, test mechanics)? Decide it and say so in one line.
4. Otherwise ask one question, in plain words, saying what changes for the owner, with 2 or 3 numbered options and a recommendation. Question last, in its own paragraph. Offer "decide later" only after checking what stops working meanwhile.

## Running a phase

1. `compile-phase-tasks --input phase=XX`. Put earlier owner decisions in the message. Check the recap against what the owner said before starting the compile. The owner approves the task list.
2. `decompose-phase-subtasks --input phase=XX`. Its approval merges planning documents into main: get a yes.
3. `coding-loop --input phase=XX`. Stop the development setup first; tests need its ports (8081).
4. At the approval gate: check requirements, owner decisions and evidence, then ask. Approval commits and pushes; merging is a separate yes.

After a merge, create the follow-up issue for open minor findings if the loop did not.

All three run in the main checkout. A second clone of the same remote is refused by Archon, and compile fails in a git worktree (its preflight writes under `.git/info`).

## Pauses that repeat

Read the pause with the coding-loop skill's `status.py`, answer with `answer.py` (add `--amended` after editing a plan). Check the plan edit is saved first.

| Pause | Fix |
|---|---|
| The placeholder step cannot edit module files | Add `backend/src/lib.rs` and the needed `backend/src/*/mod.rs` to the task's `files` by name, for every remaining task that has `backend/src/*` |
| A new test passes already and should | Remove its `expect_failure` from the plan and answer `passes already: <test name>` |
| A task that only adds tests cannot fail first | Change its `task_type` to `VALIDATION` and say so to the owner |
| Older tests break because a new setting or key is now required | Add those test files to the task's `files`; keep every check |
| A file belongs to a later task | Add it to this task's `files` while the run is paused |
| The final task needs the browser or full check | Run `sh infrastructure/scripts/check.sh browser`, then `... check.sh full`, on the same tree; report date, counts and exit codes exactly. PASS is recorded only from a reported run |
| A rule is rejected as "numbered list inside a rule" | Remove bracketed numbers such as `(60)` from the rule |
| A rule is "too long" | At most two sentences; replace it with `1a: <shorter rule>` |
| Review round limit reached | Read each open finding; fix what has a code fix with `reroute <task>`, take the rest to the owner one at a time |

`reroute` and `reject` read every task id in the text: name only the tasks you mean.

## Before the final check

- Try the browser tests early; do not discover at the end that they cannot run.
- A new code or document change after the last run makes that run stale.
- `AGENTS.md` and `docs/SECURITY.md` are locked by checksum: do not edit them.
- The secret scan runs on push over the history. A made-up test key needs the owner's approval before it goes into `.gitleaksignore`.

## Local setup

`sh infrastructure/scripts/dev.sh` needs `.env` (from `.env.example`) and a server key file in `SERVER_KEY_FILE`, both ignored by Git and readable only by the owner. Never print or commit their values. When a phase adds a required key or setting, add it to the owner's files after that phase is merged.
