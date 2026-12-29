---
name: skill-authoring
description: "Creates, improves and validates Agent Skills (SKILL.md) that work across Claude Code, Codex, Antigravity and other agents. Use when writing a new skill, fixing one that triggers too often or never, or checking a skill folder against the specification."
license: MIT
compatibility: "Requires Python 3.9+."
metadata:
  author: Yunvari Labs
  version: "0.1.0"
  requires: "python"
---

# Skill authoring

## Is a skill needed?
Yes, if the agent lacks knowledge (a rule, a tool, a check) or repeats the same steps often. No, if a good general model already does it well, or if an existing skill can take two more lines.

## Write
```
skill-name/
  SKILL.md        required: what to do
  scripts/        code that must behave the same every time
  references/     details read only when needed
```
- **name**: lowercase, hyphens, same as the folder. Avoid the names of built-in commands of the agents.
- **description** decides whether the skill is loaded. Say what it does, then "Use when ..." with the words people really type. Name the neighbouring skill if they are easy to confuse. At most 1024 characters; quote the value.
- **body**: the order of steps, the decisions with their criteria, the traps, how to verify. Leave out what the model knows anyway. Below 500 lines; long tables go to `references/`.
- **portable**: no tool names of one agent, no personal paths, no secrets. Give script paths relative to the skill folder. Say what to do if a tool is missing.
- **scripts**: `--help`, clear errors, exit code, never overwrite input, tested on the operating systems you claim.

## Validate and test
```
python scripts/validate_skill.py PATH/TO/skill-name
```
Then test in a real agent, in a new session:
1. Three requests that should load it, in natural words without its name.
2. Two similar requests that should not.
3. The result with and without the skill. No visible difference means the skill is not worth its tokens.

Third-party skill: check licence, read every script before running it, keep its `LICENSE` and credit, and record source and commit.
