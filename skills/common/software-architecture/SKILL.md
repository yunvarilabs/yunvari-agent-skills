---
name: software-architecture
description: "Designs or simplifies the structure of a system - boundaries, dependencies, data ownership, trade-offs and decision records. Use when starting a project, choosing between approaches, splitting or merging modules, planning a large refactoring, or when the code has become too complex to change."
license: MIT
metadata:
  author: Yunvari Labs
  version: "0.1.0"
---

# Software architecture

## Decide in this order
1. **Forces.** Users, data size, read/write ratio, latency, offline use, team size, budget, deadline. Ask for the numbers that would change the design and write down the ones you assume.
2. **Data.** What is stored, who owns it, what must never be lost or be inconsistent. Structure follows data.
3. **Boundaries.** Split where things change for different reasons or fail separately. A module has one entry point; others do not reach into its tables or internals.
4. **Direction.** Business rules do not import the framework, UI or database driver. Dependencies point inward and have no cycles.
5. **Technology.** Prefer what the project already uses and the team knows. A new component must solve a problem that exists today.

Start with one deployable unit with clear modules. Split a service out only for independent scaling, isolation or team ownership, and name which one.

## Compare options
Give two or three real options, each with: what gets easier, what gets harder, what it costs to undo. Recommend one. Spend care on decisions that are expensive to reverse (data model, public API, identity, tenancy) and decide the rest quickly.

## Reduce complexity in existing code
1. Measure where it hurts: files that change most often (`git log --format= --name-only | sort | uniq -c | sort -rn | head`) and are hard to understand.
2. Protect current behaviour with tests at the boundary.
3. Delete first: dead code, unused options, layers that only pass calls on, abstractions with one implementation.
4. Move in small steps that each ship. Old and new path may live side by side for a while; plan the day the old one is removed.
5. No rewrite while the old behaviour is not written down.

## Record it
Short decision record in the repository: context, decision, alternatives, consequences, date. Update the document that the change makes wrong.
