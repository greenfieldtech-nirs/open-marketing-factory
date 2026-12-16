# Contributing

## Add a role
1. Create `skills/mf-<role>/SKILL.md` with `name` (the same as the folder, lowercase kebab-case), a `description` that starts with "Open Marketing Factory role." and ends with "Not an entry point; requests start with marketing-manager.", and `license: MIT`.
2. Follow the shape of the existing roles: Before you start, Steps, Output, Never.
3. Add the role to the table in `skills/marketing-manager/SKILL.md`, to `references/routing.md`, and to the README.
4. Run `python3 -m unittest discover tests`.

## Add a check
Checks live in `skills/mf-brand-reviewer/scripts/check_copy.py`. A check must be deterministic, standard library only, state what it does not cover, and come with a test in `tests/`. A check never gets weaker without a written reason in the pull request.

## Rules
- Never name one agent, vendor or tool as the only option in a skill. Name the slot, and give examples.
- Never put company-specific data in this repo. Team data lives in their own `marketing/` workspace.
- Keep each `SKILL.md` under 500 lines, and move detail into `references/`.
