# interview-bank-builder

Turn screenshots of your own interview notes, or of other material you may keep, into a private, tested practice bank for one company, with a Cursor and Codex setup that acts as your interviewer.

Each bank you build gets:

- **Tested solutions:** Every coding question gets a restated problem, an optimal solution with a proof sketch, answers to its follow-ups, and tests that pass. Design, ML and behavioral questions get structured answers.
- **Blank exercises:** Every coding question gets a generated `exercise.py` that keeps only the signatures. You practice in it, and the same tests grade you.
- **An interviewer in your editor:** Cursor rules and slash commands (`/drill`, `/hint`, `/grade`, `/mock` and more) make the chat act as an interviewer that keeps time, gives hints one rung at a time and never writes your solution.
- **AI-assisted review practice:** Some companies now pilot a round where you review and fix AI-written code. Selected questions get an `ai_candidate.py` with planted bugs and an answer key.
- **Spaced review:** `make due` lists what to practice today, and `make log` reschedules a question after each attempt.
- **Gates:** `make gates` checks that every reference solution passes, every generated blank exercise fails, and every AI candidate fails. It checks a freshly generated blank, so a solved `exercise.py` does not fail it.

Everything runs on the Python 3 standard library. pytest is optional, for Cursor's Test Explorer.

**No Claude Code?** The [`perplexity/`](perplexity/README.md) folder is a chat-assistant edition: a portable skill, starter prompts and a tool that saves the assistant's files into a bank.

## Requirements

- **Python:** 3.10 or newer. CI tests 3.10 to 3.14.
- **git:** 2.28 or newer, because `scaffold.py` runs `git init -b main`.
- **make:** GNU or BSD make, for the practice targets.
- **A Unix shell:** macOS, Linux, or WSL on Windows. The tutorial uses `split`, `ls` and `/tmp`.
- **For the build:** Claude Code with the Workflow tool, plus a model that can read images. To check for the tool, ask Claude Code whether it has a tool named Workflow. If it does not, follow "Without the Workflow tool" at the end of the [tutorial](docs/TUTORIAL.md).
- **For practice:** Cursor for the slash commands, or any agent that reads `AGENTS.md`.
- **Optional:** pytest 8 or newer, for Cursor's Test Explorer.

## Quick start

```bash
git clone https://github.com/arunshar/interview-bank-builder.git
cd interview-bank-builder
python3 -m unittest discover -s tests            # the kit's own tests
cd examples/example-bank && make check && make gates
```

Then try a drill in the example bank:

```bash
make reset D=x001        # a blank exercise.py
make test D=x001         # red until you solve coding/x001_busiest_window/exercise.py
make review D=x001       # the planted-bug AI candidate (red until you fix it)
```

Create your own bank from the root of the kit:

```bash
cd ../..   # back to the kit root
python3 scaffold.py --company "Acme" --slug acme --prefix a \
    --dest ~/code/acme-interview-bank --candidate "Sam" \
    --source "These questions come from my own interview notes."
```

Optionally, to use the Claude Code skill, copy it into your skills folder, or into a project's `.claude/skills/`. Then set `KIT` to the absolute path of this clone. Run this command from the kit root as well:

```bash
mkdir -p ~/.claude/skills && cp -R skills/interview-bank-builder ~/.claude/skills/
```

The [tutorial](docs/TUTORIAL.md) walks through a full build. The section below summarizes it.

## How a bank gets built

1. **Collect material you may keep:** Use your own interview notes, original practice problems, and screenshots or lists only from sources whose terms allow personal copies. Read [Sources and ethics](docs/SOURCES_AND_ETHICS.md) first.
2. **Scaffold:** Create the bank with `scaffold.py`. It copies `template/`, fills in the company, the id prefix, the candidate and the source note, and runs `git init`.
3. **Build:** Run the build workflow, `workflows/build_bank.js`. It is a multi-agent script for Claude Code's Workflow tool. It reads the screenshots in batches, merges duplicates into a catalog, writes and tests a solution for every question, reviews each entry adversarially, and checks that every screenshot is covered. Without the Workflow tool, you can run the same prompts as subagents or by hand.
4. **Catalog:** Write the catalog and index with `tools/catalog_from_result.py`, then generate the blank exercises with `make reset-all` and check everything with `make gates`.
5. **AI review cards:** Add them with `workflows/ai_review_cards.js`.
6. **Practice:** Open the bank in Cursor and run `/drill`.

The prompts enforce a plain writing style (no em dashes, and bold labels that end with a colon). Edit the RAILS block in each workflow to change it.

[How it works](docs/HOW_IT_WORKS.md) explains the target switching, the blank-exercise generator and the gates.

## Repository layout

| Path | What it is |
|---|---|
| `template/` | A complete bank skeleton with `{{COMPANY}}`, `{{SLUG}}`, `{{P}}`, `{{SOURCE}}`, `{{CANDIDATE}}` and `{{RESUME}}` placeholders. |
| `scaffold.py` | Creates a new bank from the template. |
| `workflows/build_bank.js` | The multi-agent build: extract, merge, solve, review and coverage. |
| `workflows/ai_review_cards.js` | Builds planted-bug AI review cards and verifies each bug on its own. |
| `tools/catalog_from_result.py` | Merges a build result into a bank's `catalog.json` and renders `INDEX.md`. |
| `examples/example-bank/` | A small finished bank with two original questions, written for this repo. |
| `skills/interview-bank-builder/` | A Claude Code skill that drives the whole build. |
| `tests/` | The kit's tests, which CI runs on every push. |
| `docs/` | The tutorial, how it works, and sources and ethics. |

## Inside a bank

| Path | What it holds |
|---|---|
| `coding/a001_slug/` | `question.md`, `solution.md`, `solution.py`, `test_solution.py`, a generated `exercise.py`, and optionally an AI review card. |
| `design/`, `ml/`, `behavioral/` | `question.md` and `answer.md`. |
| `catalog.json`, `INDEX.md` | The machine-readable catalog and the generated index. |
| `process.md` | The company's loop and the rules of each round, which the interviewer rule reads. |
| `topics.md` | The topic ids that the catalog and the practice log use. |
| `profile/resume.md` | The only facts about the candidate that answers may use. |
| `.cursor/`, `.vscode/`, `AGENTS.md` | The Cursor and Codex setup. |

## Make targets

| Target | What it does |
|---|---|
| `make test D=a001` | Runs your `exercise.py` against the tests. |
| `make check` | Runs every reference solution (must be green). |
| `make review D=a001` | Runs the AI candidate against the tests. |
| `make reset D=a001` | Restores a blank `exercise.py`. This overwrites your attempt, so run `make save` first to keep it. |
| `make reset-all` | Regenerates every blank `exercise.py`. |
| `make due` | Lists the questions due today. |
| `make log D=a001 RESULT=pass MIN=22` | Records an attempt and reschedules the question. |
| `make save D=a001` | Keeps a dated copy of your attempt in `attempts/`. |
| `make save-review D=a001` | Keeps a dated copy of your fixed `ai_candidate.py` in `attempts/`. |
| `make list` | Shows the index without the approach column. |
| `make gates` | Checks every gate. |
| `make help` | Lists the targets. |

## Limits

- **Tests can be wrong too:** The tests are written by the same agents that write the solutions, so a passing bank can still hold a wrong answer. Read the solutions before you rely on them.
- **Cost:** The build starts one agent per batch of screenshots, one per question and one per six reviews, so a large folder uses many tokens.
- **Mention counts:** A count reflects the screenshots you supplied. It does not measure how often a company really asks a question.
- **Prompts are not guarantees:** The interviewer rules and the build rails are prompts, and a model may not always follow them.
- **No checks on your sources:** The kit does not check sources, terms or privacy for you. That decision stays with you.

## Keep banks private

The kit is public, but the banks you build with it should stay private. A bank holds questions you collected and solutions you wrote for your own practice, and some sources forbid redistributing their content. Keeping a bank private does not make a forbidden source acceptable. [Sources and ethics](docs/SOURCES_AND_ETHICS.md) explains the rules the kit is built around.

## License

The kit is released under the MIT License (see `LICENSE`). The license covers the kit's code and documents, and not any content you put into a bank.
