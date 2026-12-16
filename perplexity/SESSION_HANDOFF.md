# Session handoff: how the first company bank was built

This handoff records what happened when the first bank was built, so that you can repeat it for another company. It names no private repository, person or account. It is safe to upload to a chat assistant.

## What was built

A candidate gave 159 screenshots of one company's reported interview questions. The result was one private bank of 102 questions:

| Kind | Count |
|---|---|
| Coding | 76 |
| System design | 12 |
| ML system design | 3 |
| ML fundamentals | 1 |
| Behavioral or research | 10 |

The bank had tested reference solutions (1,752 tests across 76 coding folders after a later hardening pass), a prep guide, a Cursor and Codex practice setup, and a Notion page. The kit in this folder is the reusable part. The bank itself is private and is not included.

## Timeline of the build

1. **Source check:** The first look at the screenshots showed a trends report built on posts from an interview forum, plus its question pages. The forum's terms discourage question banks. The candidate was told this and chose to keep a full private bank, restated in new words, and the decision was written into the bank README and a source-policy file. Lesson: ask once per company, record the answer, and never fetch the forum.
2. **Inventory:** No two screenshots were byte-identical, but many were scrolled views of one page. Lesson: duplicates are logical, not byte-level, so the extract step must list them.
3. **Extract:** Six agents each read about 27 screenshots and restated every question, with a coverage list that named every file. Lesson: one batch per agent keeps each inside its context, and the coverage list makes a missed file visible.
4. **Merge:** One agent merged records into one catalog, assigned ids and wrote `process.md`. Lesson: keep variants of one base problem together, and write the round rules (AI tools, editor, code execution, length) into `process.md`, because the interviewer rule reads them.
5. **Solve:** One agent per question wrote the folder. Coding agents had to run their tests until they passed. Lesson: a reference solution that passes its own tests can still be wrong.
6. **Review:** Batched adversarial reviewers with edit rights fixed fidelity and correctness issues. Keep this step, because review has caught defects in past builds.
7. **Coverage critic:** One agent checked every screenshot against the catalog. Lesson: this step exists to find questions that the merge dropped, so run it even when the catalog looks complete.
8. **Cursor layer:** The kit added a generated blank `exercise.py` for each coding question, an always-on interviewer rule, eight slash commands, and planted-bug AI review cards for 14 coding questions. Three gates keep it honest: solutions pass, blanks fail, AI candidates fail.
9. **Hardening by a second agent:** A second agent wrote a seeded brute-force oracle (a differential test) for every one of the 76 coding questions. It found real bugs in 5 reference solutions: tuple ids that were not stripped, float weights that tie at 2**53, a real-valued variant that returned the wrong value for a huge input, an out-of-grid check that depended on list order, and an ancestor-query solution that failed on large steps, on a missing target and on deep chains. Lesson: a passing hand-written test suite is not proof, so run a brute-force oracle on every coding question.
10. **Packet:** The prep guide was rewritten around the reported loop and the most reported question families, and it points to question ids by path. It holds no question text.

## Rules that held the whole way

- Private repositories only, checked before every push.
- Every question restated in new words, with no URLs, thread links, forum names or usernames in the bank.
- Answers about the candidate come only from one resume-facts file. Nothing was invented.
- Creating a repository, pushing and merging each needed an explicit yes in the chat.
- No em dashes, plain complete sentences, bold labels that end in a colon inside the bold.

## Lessons from the Cursor setup

- A blank exercise stubs every function body. A test that calls a solution helper inside a test method then fails even after a correct solve. The tool prints a warning for these. Decide for each warning whether the helper builds test input (add it to `TEST_BUILDERS`) or is part of the answer (add it to `REVIEWED_ANSWERS`). On the first bank, 13 of the 20 flagged folders were answers.
- The AI card's restore command, `git checkout -- <folder>/ai_candidate.py`, works only after the bank has a commit.
- Two things were never verified: whether the candidate's Cursor version supports `.cursor/commands`, and whether the Test Explorer works before the `.venv` exists. Check both on your machine.
- When two tools share one checkout, run `git branch --show-current` before any commit, and never overwrite `run_tests.py` wholesale, because a custom loader lives there.

## What changes for Perplexity

The first bank used a multi-agent workflow tool that reads screenshots, writes files and runs tests. A chat assistant cannot write to your disk or run your tests. The portable skill therefore works in stages inside the chat. It prints each file between marker lines, and `unpack_files.py` saves them. The local gates then do the verification that the workflow did. You may need to correct some files after the first `make gates`. Paste each failure back into the chat.

## Open items to verify yourself

- UNVERIFIED: how many images a Perplexity message accepts, and whether a Space can run code. Send fewer images per message if the tool refuses.
- UNVERIFIED: whether a Perplexity reply can hold 5 questions with code and tests without being cut off. The skill ends each reply with NEXT so that you can ask it to continue.
- Paste an accurate resume-facts file before you trust any behavioral answer.

## Reuse checklist for a new company

1. Put the screenshots in one folder and look at a few.
2. Decide the source question and record it.
3. Run the starter prompts in order, in one Space per company.
4. Run `scaffold.py`, save the replies, run `unpack_files.py`, then `make reset-all`, `python3 tools/make_index.py` and `make gates`.
5. Fix each failing gate by pasting the output back into the chat.
6. Push to a private repository only after you confirm it is private.
