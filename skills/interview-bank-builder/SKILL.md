---
name: interview-bank-builder
description: >-
  Build a private, tested interview question bank for one company from the user's own interview
  notes or screenshots, using the interview-bank-builder kit (scaffold, build workflow, AI review
  cards, Cursor interviewer setup). Use when the user says "build a question bank for <company>",
  "turn these screenshots into a prep bank", "add these screenshots to my <company> bank", or asks
  to practice from a bank built with this kit.
---

# Interview bank builder

This skill builds one private question bank per company with the kit at `interview-bank-builder`. Clone the kit, copy this folder into `~/.claude/skills/` or a project's `.claude/skills/`, and set `KIT` to the absolute path of the clone.

## Rails

1. **Check the source first:** Look at a few screenshots yourself, identify the source, and tell the user. If the source's terms forbid keeping or redistributing its content, stop and say so. Never fetch the source site. The files the user gives you are the only input.
2. **Private only:** Create every bank as a private repository, and check that it is private before each push.
3. **Own words:** Restate every question. Keep example data and numbers, but not page sentences. Store no screenshots, links or poster names.
4. **Real facts only:** Answers about the candidate use only `profile/resume.md` in the bank. Never invent an employer, a title, years of experience, a publication or a metric.
5. **Ask before acting outside the machine:** Creating a repository and pushing each need the user's yes.

## Build a bank

1. **Inventory:** List the screenshots, drop byte-identical duplicates, and split the list into batch files of about 27 names.
2. **Scaffold:** Run `python3 $KIT/scaffold.py --company <Name> --slug <slug> --prefix <letter> --dest <bank> --candidate <name> --source "<where the material came from>"`. Then ask the user to fill in `profile/resume.md`.
3. **Build:** Run the Workflow tool with `scriptPath` set to `$KIT/workflows/build_bank.js` and the args described in its header comment. Pass absolute paths, because the workflow cannot expand `~`.
4. **Catalog:** Run `python3 $KIT/tools/catalog_from_result.py <workflow output file or journal.jsonl> <bank>`. Copy the merged `process.md` into the bank, and make sure its Rules section states the round rules.
5. **Exercises and gates:** Run `make reset-all` and then `make gates` in the bank. Resolve each `WARNING` by adding the name to `TEST_BUILDERS` (a test-input builder) or to `REVIEWED_ANSWERS` (part of the answer). When in doubt, treat it as an answer.
6. **AI review cards:** Run `$KIT/workflows/ai_review_cards.js` with `{"bank": <bank>, "ids": [...]}`. Use the coding questions with the most mentions. Then run `make gates` again.
7. **Verify:** Check that `python3 run_tests.py --summary` is green and that a search for `https?://` finds nothing. Read two solutions and two answers yourself.
8. **Adversarial review:** Ask one reviewer to check every claim about the candidate against `profile/resume.md`, and to look for leaks in the blank exercises. Allow one fix round.
9. **Push to a private repository, with the user's yes:** Create a private repository, check that it is private, and push.

## Add screenshots to an existing bank

Follow the same steps with `next_id` set to the highest id in `catalog.json` plus one. The merge folds repeated questions into their existing ids.

## Practice

Open the bank in Cursor, and switch off Tab autocomplete while drilling. The interviewer rule is always on, and the slash commands are `/drill`, `/hint`, `/followup`, `/grade`, `/reveal`, `/explain`, `/mock` and `/ai-review`. In Claude Code or Codex, follow `AGENTS.md`. Use `make due` to choose what to practice and `make log` to record each attempt.
