# qikrelay-coding

Claude Code skill for building QikRelay with the Archon workflows, one folder per skill (it holds its `SKILL.md`), laid out like `archon-skills`.

| Skill | What it does |
|---|---|
| `qikrelay-coding` | Write QikRelay code without blocked commands or retyped boilerplate: run one test, search library source, guard rules |

Install: `cp -R qikrelay-coding ~/.claude/skills/`.

Tests: `uv run --with pytest pytest -q -p no:cacheprovider tests/qikrelay-coding`
