# Restore after formatting or on a new computer

[Türkçe](../tr/geri-yukleme.md)

## Before: save your setup
```
./yas.sh export --out my-setup.json
```
The file lists agents, skills and project folders. Keep it with your backups, for example in a **private** repository. It may contain folder names of your projects.

You can extend it by hand; [`templates/restore/profile.example.json`](../../templates/restore/profile.example.json) shows project rules, models and variables such as `${PROJECTS}` for folders that differ per computer.

## After: rebuild it
1. Install Git, Python and your AI agents. Start each agent once and sign in.
2. Clone the library. For the same version as before: `git clone --branch v0.2.0 https://github.com/YunvariLabs/yunvari-agent-skills`
3. Copy your project folders back from their own backup.
4. Preview: `./restore.sh --profile my-setup.json --dry-run`
5. Restore: `./restore.sh --profile my-setup.json --report report.md`
   Different folders: add `--set PROJECTS=/new/place`. Other agents: `--agent codex`.
6. `./yas.sh deps`, then `./yas.sh deps --install` if you use the video skills.
7. Read `report.md`. Everything marked SKIPPED or MISSING still needs you. Run the command again afterwards; finished parts stay as they are.

## Not included
Source code, media, databases, signing keys, passwords and agent settings. They need their own backup. A lost Android signing key cannot be restored by any script.
