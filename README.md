# spark-atlas

An Agent Skill that builds a word library for one project from the project's own trade and a few distant fields, then uses that vocabulary to audit the design, brainstorm, or make a finished piece.

An agent thinks with whatever words it holds. Spark Atlas sends blind subagents, one per viewpoint, to collect the concepts, methods, classic works, and known failures that practitioners actually use. At least half the viewpoints come from the trade itself. Each card has four fixed fields (source, what it says, how it goes wrong, collisions) plus two or three fields the trade decides, stored per library in `fields.txt`. Each library also keeps an entry vocabulary, including named masters where the trade has them, that every use reads first so the agent works in the trade's terms.

The skill itself is written in Chinese.

## Install

```sh
npx skills add catoncat/spark-atlas -g
```

## Layout

- `SKILL.md`: the library layout, card fields, entry vocabulary, and which branch to take.
- `references/`: one file per branch: `build.md`, `audit.md`, `brainstorm.md`, `craft.md`.
- `assets/collector-prompt.md`: the prompt template for blind collector subagents.
- `scripts/atlas.py`: ingest, merge, index, draw, show, and search cards. Python standard library only; run `python3 scripts/atlas.py --help`.

Libraries live in `~/.local/share/spark-atlas/<project>/` and are not part of this repository.
