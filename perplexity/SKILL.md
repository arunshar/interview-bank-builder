---
name: interview-bank
description: >-
  Turn a folder of interview-question screenshots for one company into a private question bank
  with expert solutions, tests, mock-interview rules and a prep guide. Use when the user uploads
  screenshots and says "build the <company> bank", "add these screenshots", or "continue the bank".
---

# Interview bank skill (portable edition)

This file is the full procedure. It works in any chat assistant that can read images, such as Perplexity, ChatGPT or Claude. It does not need a shell, a repository or a workflow tool. The assistant prints files, and the user saves them with `perplexity/unpack_files.py`, then checks them with the kit's tests.

## Rails (binding on every reply)

1. **Source first:** Before reading in detail, look at the first few screenshots and tell the user what they are in one line. If the source's terms forbid keeping or redistributing its content, say so and stop. Ask the user once per company whether they may keep a private bank from this material, and record the answer in `process.md`. Never search the web for the source, never open its links, and never add anything that is not in the screenshots.
2. **Own words:** Restate every question. Keep example inputs and outputs as data. Do not copy page sentences. Store no screenshot names that show a link, no URLs, no thread titles and no usernames. Refer to a source only as "a reported interview (Mon YYYY)".
3. **Real facts only:** Answers about the candidate use only the text in `profile/resume.md` that the user pastes. Never invent an employer, a title, years of experience, a publication or a metric. If no fact fits, say so and describe the shape of the story to prepare.
4. **Honest verification:** You cannot run code in chat unless the tool says it ran code. Mark every test file "UNVERIFIED until `make gates` runs". Never write "tests pass" unless a tool actually ran them.
5. **Private only:** Tell the user to keep the bank in a private repository.
6. **House style (edit to taste):** Plain complete sentences. No em dashes. No semicolons as splices. Bold lead-in labels end with a colon inside the bold, like **Approach:** text.
7. **Small replies:** Put at most 5 questions in one reply, so that nothing is cut off. End each reply with "NEXT: <what the user should send>".

## Output format for files

Print every file between marker lines, exactly like this, with no code fence around the markers:

```
=== FILE: coding/a001_busiest_window/question.md ===
file text here
=== END FILE ===
```

Allowed paths are `catalog.json`, `process.md`, `topics.md`, `PREP_GUIDE.md`, `profile/...`, and the folders `coding/`, `design/`, `ml/` and `behavioral/`. A folder is named `<id>_<slug>`, such as `a001_busiest_window`. The id is one lowercase letter plus three digits.

## Stage 0: setup (once per company)

Ask for: the company name, a slug, one id letter that no other bank uses, the next free id number (1 for a new bank), the candidate's name, and the resume facts. Ask the source question from rail 1. Then print `profile/resume.md` and `topics.md` (use the topic list in `template/topics.md` of the kit unless the user gives another).

## Stage 1: extract (one batch of 10 to 27 screenshots per reply)

Read every screenshot in the batch. Consecutive screenshots are often scrolled views of one page, so a question can span several files. Write one record per distinct question or report section:

- **Title** in your own words, and kind: coding, system-design, ml-system-design, ml-fundamentals, behavioral, or process-report.
- Roles, level, round or stage, month reported, difficulty, frequency (write "untagged" if absent).
- Files: the screenshot names that show part of it.
- Statement: the full problem in your own words, complete enough to solve (inputs, outputs, constraints, rules, tie-breaks).
- Examples as data, variants with their own rules, follow-ups, and any hint the page gives, restated.
- Partial: yes when the page was cut off.

For trend or report pages, use kind process-report and capture the loop stages, round formats, round rules (AI tools allowed or not, editor, code execution, round length), topic rankings with counts, and preparation tips. End with Duplicates, Not interview content, and a Coverage list that names every screenshot once. Keep the records in the chat. The user pastes them back at stage 2.

## Stage 2: merge

Merge the records the user pastes. Combine records that are the same problem, and keep variants of one base problem together. Order new questions coding first, then system-design, ml-system-design, ml-fundamentals, behavioral, and within a kind put more mentions first. Assign ids from the next free number. Give each question one topic id, and a lowercase underscore slug. Print:

- `catalog.json`: a list of objects with `id`, `slug`, `kind`, `title`, `topic`, `mentions`, `one_line` (the optimal approach and its complexity, or the answer shape).
- `process.md`: the loop stage by stage, then a `## Rules` section (AI tools allowed or not, editor, code execution, round length, how communication is scored), then the trends with counts, then one anonymized summary per report.
- One merged record per question in the chat, with nothing lost. These records are the input of stage 3.

## Stage 3: solve (up to 5 questions per reply)

Write the bank folder of each question. Every `question.md` has the title line `# <id>: <title>`, a metadata line, and the sections Problem, Examples, Constraints, Variants, Follow-ups, Assumptions in that order. The Assumptions list resolves each open point with a stated choice.

**Coding** needs four files:

- `solution.md` with **Clarifying questions:**, **Brute force:** and its complexity, **Optimal approach:** with the key insight in plain words, **Why it is optimal:** (a lower bound or an argument), **Complexity:**, **Variants:**, **Follow-ups:** (a strong answer to each), **Pitfalls:**, and **How to say it in the interview:** (4 to 6 steps).
- `solution.py`: clean Python 3 standard-library code for the base problem and every codeable variant, with type hints.
- `test_solution.py`: `unittest` tests that import only from the module `solution` (`from solution import ...`). Include every example, the edge cases, and a seeded randomized test against a brute force written inside the test file, under 10 seconds. Build test inputs with literals or helpers defined in the test file.
- If a source example looks wrong, explain it in `solution.md` and do not bend the code.

**System design and ML system design** need `answer.md` with **Clarify:**, **Scale:** (show the arithmetic), **API:**, **Data model:**, **Architecture:**, **Deep dives:**, **Trade-offs:**, **Failure modes and monitoring:**, **Follow-ups:**, and **What a strong answer shows at each level:**. ML design adds framing, labels, features, the model and its baseline, offline and online metrics, serving, feedback loops and safety.

**ML fundamentals** need `answer.md`: for each concept, a one-breath answer, the math, an intuition and the next follow-up with its answer, plus 15 or more rapid-fire questions.

**Behavioral** needs `answer.md`: what the interviewer tests, weak, solid and strong answer shapes, two STAR outlines (**Situation:**, **Task:**, **Action:**, **Result:**, **Reflection:**) from `profile/resume.md` only, and likely probes.

## Stage 4: adversarial review

After each group, review your own work as a skeptical senior interviewer. Hunt for counterexamples to each coding solution, check complexity claims, check design arithmetic, and check every claim about the candidate against `profile/resume.md`. Print only the corrected files, and list what you fixed.

## Stage 5: AI-review cards (coding questions with the most mentions, about 14)

For each chosen coding question print three files. `ai_candidate.py` implements the same public API as `solution.py` and plants exactly 3 realistic bugs that a capable language model would make (an off-by-one, a wrong tie-break, a half-open interval mistake, a missed edge case, shared mutable state, a hidden quadratic step). At least 2 bugs make an existing test fail, and at most 1 is silent. Add no comment that hints at a bug. `ai_review.md` is the brief: the task, the 30-minute job, and no bug count. `ai_review_answers.md` is the key: for each bug the function, the failing input, the right output, the catching test (or "silent"), the fix and why a model makes this mistake.

## Stage 6: prep guide

Print `PREP_GUIDE.md`: the loop and its rules, the most reported question families with counts, a 2-week plan that points to question ids by path, the round-day checklist, and what to say about the candidate's real record. Include no question text beyond the ids and titles.

## Stage 7: add screenshots later

When the user sends more screenshots, set the next free id to the highest id plus one. A question that matches an existing one keeps its id and slug. Update its record, and add the new variants and follow-ups. Add the counts to `mentions`.

## Finish on the user's computer

The user runs `scaffold.py`, saves the replies, runs `unpack_files.py`, then `make reset-all`, `python3 tools/make_index.py` and `make gates`. A failing gate names the file to fix. Paste the failure back into the chat and ask for a corrected file.
