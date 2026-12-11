# Example Co interview question bank

This is the candidate's study bank for Example Co interviews. It holds interview questions with tested reference solutions, a blank practice file for every coding question, and a Cursor and Codex setup that acts as an interviewer. It was created with [interview-bank-builder](https://github.com/arunshar/interview-bank-builder).

**Keep this repo private.** A bank holds questions and solutions that you collected for your own practice. Read [Sources and ethics](https://github.com/arunshar/interview-bank-builder/blob/main/docs/SOURCES_AND_ETHICS.md) before you add anything to it.

## Where the questions came from

These sample questions were written from scratch for this repo to show the bank format. They are not reported interview questions.

## Layout

| Path | What it holds |
|---|---|
| `INDEX.md` | Every question with its id, topic, mention count and the optimal approach in one line. `tools/make_index.py` generates it from `catalog.json`. |
| `topics.md` | The topic ids that the catalog and the practice log use. |
| `process.md` | The Example Co loop, the rules of each round (AI tools, editor, code execution, length) and the trends. The interviewer rule reads its Rules section. |
| `coding/xNNN_slug/` | `question.md`, `solution.md`, `solution.py`, `test_solution.py` and a generated blank `exercise.py`. Some folders also have an AI review card: `ai_candidate.py`, `ai_review.md` and `ai_review_answers.md`. |
| `design/`, `ml/`, `behavioral/` | `question.md` and `answer.md` for each design, ML and behavioral question. |
| `profile/resume.md` | The only facts about the candidate that answers may use. |
| `attempts/` | Your saved attempts and `log.csv`, the practice log. |
| `.cursor/`, `.vscode/`, `AGENTS.md` | The Cursor and Codex practice setup. |

## Practice

The `make` targets need only Python 3. Cursor's Test Explorer and debugger also need pytest:

```bash
python3 -m venv .venv && .venv/bin/pip install "pytest>=8" "ruff>=0.4"
```

Every coding folder's tests import a module named `solution`, and `bankkit.py` decides which file answers to that name:

| Target | File | Command |
|---|---|---|
| exercise | `exercise.py`, your blank practice file (red until you solve it) | `make test D=x001` |
| solution | `solution.py`, the reference (always green) | `make check D=x001` |
| candidate | `ai_candidate.py`, AI-written code with planted bugs | `make review D=x001` |

```bash
make due                             # the questions due today
make save D=x001                     # keep a dated copy of your attempt
make reset D=x001                    # a blank exercise.py again (this overwrites your attempt, so save it first)
make log D=x001 RESULT=pass MIN=22   # record an attempt
make gates                           # solutions green, generated blanks red, AI candidates red
```

In Cursor, the chat acts as an interviewer at Example Co and never writes your solution. The slash commands are `/drill`, `/hint`, `/followup`, `/grade`, `/reveal`, `/explain`, `/mock` and `/ai-review`. Switch off Cursor Tab autocomplete while you drill, and read only the Problem, Examples and Constraints sections of `question.md` before a timed attempt.
