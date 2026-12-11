# Tutorial: build a bank from screenshots

This tutorial builds a bank for a made-up company, Acme, from a folder of screenshots. It assumes Claude Code with the Workflow tool, which runs a multi-agent script such as `workflows/build_bank.js`. The last section says how to work without it.

## 1. Check your material

Put the screenshots in one folder, such as `~/Desktop/acme-screens/`. The build prompts are written for screenshots. Text notes have not been tested as input, so take screenshots of them for now. Look at a few yourself and identify where they came from. Read that source's terms, and keep only material you are allowed to keep for personal study. [Sources and ethics](SOURCES_AND_ETHICS.md) lists the rules.

Write one or two sentences that describe the material and why you may keep it. The scaffold puts this source note in the bank's README and Cursor rules, and the build passes it to every agent.

## 2. Scaffold the bank

Run this from the root of your interview-bank-builder clone.

```bash
python3 scaffold.py --company "Acme" --slug acme --prefix a \
    --dest ~/code/acme-interview-bank --candidate "Sam" \
    --source "These screenshots are my own interview notes from 2027."
```

Then replace `~/code/acme-interview-bank/profile/resume.md` with the facts that behavioral answers may use.

## 3. Split the screenshots into batches

```bash
mkdir -p /tmp/acme-build/extract
ls ~/Desktop/acme-screens | sort > /tmp/acme-build/all.txt
split -l 27 -d /tmp/acme-build/all.txt /tmp/acme-build/batch_
ls /tmp/acme-build/batch_*   # list every one of these in "batches"
```

About 27 screenshots per batch keeps each extraction agent inside its context.

## 4. Run the build workflow

In Claude Code, run the Workflow tool with `scriptPath` set to the absolute path of `workflows/build_bank.js`. To check that your Claude Code has this tool, ask it whether it has a tool named Workflow. If it does not, skip to "Without the Workflow tool" below. Pass `args` as a JSON object:

```json
{
  "company": "Acme",
  "prefix": "a",
  "candidate": "Sam",
  "bank": "/Users/sam/code/acme-interview-bank",
  "shots": "/Users/sam/Desktop/acme-screens",
  "scratch": "/tmp/acme-build",
  "batches": ["/tmp/acme-build/batch_00", "/tmp/acme-build/batch_01"],
  "topics": "/Users/sam/code/acme-interview-bank/topics.md",
  "decision": "These screenshots are my own interview notes, kept for personal study.",
  "next_id": 1,
  "resume": "/Users/sam/code/acme-interview-bank/profile/resume.md"
}
```

List every batch file that `split` created, not just the two shown.

The workflow runs five phases:

1. **Extract:** One agent per batch reads each screenshot and restates every question in its own words. It ends with a coverage list that names every file.
2. **Merge:** One agent merges duplicates, assigns ids such as `a001`, and writes one record per question plus `process.md`.
3. **Solve:** One agent per question writes the bank folder. For coding, the tests must pass before it returns.
4. **Review:** Batched reviewers try to break each entry, add adversarial tests and fix what they find.
5. **Coverage:** A critic checks that every screenshot and every question is covered, and adds anything that was dropped.

## 5. Write the catalog, the exercises and the index

```bash
cd ~/code/acme-interview-bank
cp /tmp/acme-build/catalog/process.md process.md
python3 /path/to/interview-bank-builder/tools/catalog_from_result.py <workflow output file> .
make reset-all
make gates
```

The task notification at the end of the run names the workflow output file. If that file has no items, pass the run's `journal.jsonl` instead. It is in `~/.claude/projects/<project>/<session>/subagents/workflows/<runId>/`.

When `make reset-all` prints a `WARNING`, a test calls a solution helper inside a test method. If that helper only builds test input, add it to `TEST_BUILDERS` in `tools/make_exercises.py`. If it is part of the answer, add it to `REVIEWED_ANSWERS`. Then rerun the command.

## 6. Add AI review cards

Run `workflows/ai_review_cards.js` with `{"bank": "<bank path>", "ids": ["a001", "a002"]}`. Pick the most-mentioned coding questions. Each card plants three realistic bugs, and a separate verifier proves each one.

## 7. Review, commit and practice

Read two solutions and two answers yourself, then commit the bank to a PRIVATE repository. Open the folder in Cursor, switch off Tab autocomplete, and type `/drill`.

## Without the Workflow tool

Each prompt in `workflows/build_bank.js` is a JavaScript template string. Before you paste one into a subagent or a chat, replace every `${...}` with your own values, and put the RAILS block at its top. Run one batch or one question at a time.

Save the result as a JSON object of this shape, then pass that file to `catalog_from_result.py`:

```json
{
  "items": [{"id": "a001", "slug": "meeting_rooms", "kind": "coding", "title": "Meeting rooms", "topic": "C05", "mentions": 2}],
  "solved": [{"id": "a001", "status": "done", "one_line": "Sort by start, then keep a heap of end times: O(n log n)."}]
}
```

Each item needs `id`, `slug`, `kind` and `title`, and `topic` and `mentions` are optional. The `kind` is one of `coding`, `system-design`, `ml-system-design`, `ml-fundamentals` or `behavioral`. Each solved entry needs `id`, `status` and `one_line`.
