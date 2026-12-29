# Adapters

There is one source of every skill: `skills/`. An adapter is only an entry in [`platforms.json`](platforms.json): where a tool looks for skills, how to recognise it, its rules file, and the documentation that proves it.

| Tool | Start a skill by hand | Rules file |
|---|---|---|
| Claude Code | `/skill-name` | `CLAUDE.md` (can include `@AGENTS.md`) |
| Codex | `$skill-name` or `/skills` | `AGENTS.md` |
| Antigravity | `/skill-name` | `AGENTS.md`, `.agents/rules/*.md` |
| Copilot in VS Code | `/skill-name` | `AGENTS.md`, `.github/copilot-instructions.md` |
| OpenCode | `@skill-name` | `AGENTS.md` |

Normally you do not need this: agents choose skills by their description.

Fields that only one tool understands do not belong in `SKILL.md`. To add a tool, add an entry with a link to its official documentation. If there is none, it is not supported.
