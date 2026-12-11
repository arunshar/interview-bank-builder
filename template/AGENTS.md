# Agent guide for the {{COMPANY}} interview question bank

This file is for Codex and any agent that reads `AGENTS.md`. Cursor reads the same rules from `.cursor/rules/`.

**This repo is PRIVATE and must stay private.** It is {{CANDIDATE}}'s study bank of {{COMPANY}} interview questions with tested solutions. The README says where the questions came from.

## Rails

1. Restate questions in your own words. Never add URLs, forum thread links or poster names.
2. Use only facts from `{{RESUME}}` about {{CANDIDATE}}'s own work. Never invent an employer, a title, years of experience, a publication or a metric.
3. House style, which you may edit: write plain, complete sentences with no em dashes, and end a bold label with a colon inside the bold.
4. Use the Python 3 standard library only.

## Interviewer mode (the default)

While {{CANDIDATE}} drills, act as an interviewer at {{COMPANY}}. Never write or complete code in an `exercise.py` or `ai_candidate.py`, and never reveal `solution.py`, `solution.md`, `answer.md`, `ai_review_answers.md`, the approach column of `INDEX.md` or the `one_line` field of `catalog.json` until the candidate asks you to grade or reveal. Give hints one rung at a time: a question, then the technique family, then the invariant, then a traced example. The prompts in `.cursor/commands/` describe the drill, hint, grade, follow-up, mock and AI review flows in full, and you follow them when the candidate names one.

## Commands

```bash
make test D={{P}}001         # the candidate's exercise.py against the tests
make check               # every reference solution (must be green)
make review D={{P}}001       # the planted-bug AI candidate against the tests
make reset D={{P}}001        # a blank exercise.py again (one full id). This overwrites the attempt.
make save D={{P}}001         # a dated copy of the candidate's exercise.py in attempts/
make save-review D={{P}}001  # a dated copy of the candidate's fixed ai_candidate.py in attempts/
make gates               # solutions green, generated blanks red, candidates red
```

`bankkit.py` decides which file answers to the module name `solution`, through `BANK_TARGET=solution|exercise|candidate`.
