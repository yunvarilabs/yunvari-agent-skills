# Installation guide

[Türkçe](../tr/kurulum.md)

All commands exist as `NAME.ps1` (Windows) and `NAME.sh` (Linux, macOS) with the same options. They call one Python program, `installer/yas.py`, which uses only the standard library.

## Where files go

| Agent | `--agent` | User level | Project level |
|---|---|---|---|
| Claude Code | `claude-code` | `~/.claude/skills` | `.claude/skills` |
| Codex, Antigravity, Copilot, Gemini CLI, OpenCode, Windsurf / Devin Desktop, Roo Code | `codex`, `antigravity`, `copilot`, `gemini-cli`, `opencode`, `windsurf`, `roo-code` | `~/.agents/skills` | `.agents/skills` |
| Cursor | `cursor` | not confirmed, refused | `.cursor/skills` |

The folders and their sources are in [`adapters/platforms.json`](../../adapters/platforms.json). Antigravity also has a folder of its own, `~/.gemini/config/skills`; the shared one is used so that nothing is installed twice.

## Options

| Option | Meaning |
|---|---|
| `--agent a,b` / `all` | agents, or every agent found on the computer |
| `--package a,b` / `all` | `common`, `video`, `mobile`, `web` |
| `--skill a,b` | single skills |
| `--project FOLDER` | install for one project only |
| `--dry-run` | show the plan and change nothing |
| `--yes` | do not ask |
| `--force` | replace conflicting or changed skills, after a backup |
| `--link` | link to this folder instead of copying; a `git pull` then changes the installed skills at once |

## What the plan shows

`add`, `update`, `same` explain themselves. `keep`: you changed the skill and there is no newer version. `CONFLICT`: another skill has this name, or you changed it and there is a newer version. Conflicts are left alone and the exit code is 2.

## Safety

- Every skill is compared with its checksum in `skills-lock.json` before it is copied, and checked again afterwards.
- Anything that is replaced or removed is moved to `~/.yunvari-agent-skills/backups` first. If one step fails, all steps are undone.
- `rollback` undoes the last change; call it again for the one before. Delete old backup folders yourself when you no longer need them.
- The tool changes only the skill folders above, its own folder `~/.yunvari-agent-skills`, and rule files that a restore profile names and that do not exist yet. It never edits settings of an agent.

## Python packages for the video skills

```
./yas.sh deps                       # what is missing for the installed skills?
./yas.sh deps --package mobile,web  # only for these packages; --skill NAME works too
./yas.sh deps --install             # NumPy, OpenCV, Pillow in ~/.yunvari-agent-skills/venv
./yas.sh deps --install --whisper   # also faster-whisper
```
Your own Python stays unchanged. Run the skill scripts with the Python of that environment. FFmpeg, Node.js and Git come from their official packages; the command to install them is shown. Models are downloaded by the skill that needs them, and only after you start that script.

## Rules for a project

[`templates/project-rules`](../../templates/project-rules) contains short starting points for `AGENTS.md`, `CLAUDE.md` and Antigravity rules. Copy one and fill it in.

## Problems

| Message | Meaning |
|---|---|
| Python 3.9 or newer is required | install Python, then open a new terminal |
| running scripts is disabled | `powershell -ExecutionPolicy Bypass -File install.ps1` |
| files do not match skills-lock.json | the download is incomplete or was edited; clone again |
| the agent does not show the skill | restart it; check `status`; ask it to list its skills |
