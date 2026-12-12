# spark-atlas

An Agent Skill that builds a cross-disciplinary card library for one project, then uses it to brainstorm, audit the project's fundamental design, or work unfamiliar ideas into a finished piece.

Agents that work inside a project get anchored by its existing design and by how the user phrases things. Spark Atlas sends blind subagents, each from a different discipline, collect hard concepts, classic experiments, and known failure modes relevant to the project's goal. Each card has seven fields (source, mechanism, experimental target, variables and method, signals and thresholds, common pitfalls, collisions). The library is built once and reused; every use is checked against the project's own code and data.

The skill itself is written in Chinese.

## Install

```sh
npx skills add catoncat/spark-atlas -g
```

## Layout

- `SKILL.md`: the library layout, card format pointer, and which branch to take.
- `references/`: one file per branch: `build.md`, `audit.md`, `brainstorm.md`, `craft.md`.
- `assets/collector-prompt.md`: the prompt template for blind collector subagents.
- `scripts/atlas.py`: ingest, merge, index, draw, show, and search cards. Python standard library only; run `python3 scripts/atlas.py --help`.

Libraries live in `~/.local/share/spark-atlas/<project>/` and are not part of this repository.
