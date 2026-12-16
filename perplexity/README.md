# Perplexity edition

This folder lets you build a company question bank in a chat assistant such as Perplexity. You upload screenshots, the assistant writes the bank as files, and your own computer checks the files.

## What is here

| File | Use |
|---|---|
| `SKILL.md` | The full procedure. Upload it to your Space. |
| `SPACE_INSTRUCTIONS.md` | A short block to paste into the Space's custom instructions. |
| `MASTER_STARTER.md` | One prompt that runs the whole session in a single thread. Start here. |
| `STARTER_PROMPTS.md` | One prompt per stage. Paste them in order. |
| `SESSION_HANDOFF.md` | What happened when the first bank was built, and the lessons. Upload it to the Space too. |
| `unpack_files.py` | Saves the files that the assistant prints into your bank folder. |
| `test_unpack_files.py` | Tests for the unpack tool. |

## Setup (5 minutes)

1. Create a Space for the company, for example "Meta interview bank".
2. Paste the block from `SPACE_INSTRUCTIONS.md` into the Space's instructions.
3. Upload `SKILL.md` and `SESSION_HANDOFF.md` to the Space. Also upload the kit zip if you want the assistant to read the template files, such as `template/topics.md`.
4. Run the starter prompts in `STARTER_PROMPTS.md`, stage 0 first.

## Finish on your computer

```bash
git clone https://github.com/arunshar/interview-bank-builder.git ~/code/interview-bank-builder
python3 ~/code/interview-bank-builder/scaffold.py --company "Meta" --slug meta --prefix m \
    --dest ~/code/meta-interview-bank --candidate "Sam" \
    --source "<one or two sentences on where the screenshots came from>"
```

Save each Perplexity reply that holds file blocks as its own text file, for example `~/Downloads/meta/reply01.md`. Then run the unpack tool and the gates:

```bash
cd ~/code/meta-interview-bank
python3 ~/code/interview-bank-builder/perplexity/unpack_files.py --bank . --force ~/Downloads/meta/reply*.md
make reset-all
python3 tools/make_index.py
make gates
python3 run_tests.py --summary
```

The `--force` flag is needed on the first run, because the scaffold already created placeholder `catalog.json`, `process.md`, `topics.md` and `profile/resume.md`. The assistant never prints `exercise.py`, so `--force` cannot overwrite your solved attempts.

`make gates` is the real check. It runs every reference solution, every blank exercise and every AI card. Paste any failure back into the Space with the "fix a failed gate" prompt.

Then keep the bank private. Create a private repository, check that it is private, and push only then.

```bash
gh repo create <you>/meta-interview-bank --private --source .
gh repo view <you>/meta-interview-bank --json visibility -q .visibility   # must print PRIVATE
git add -A && git commit -m "Add the interview bank" && git push -u origin main
```

Always run the visibility check before you push, whichever way you create the repository.

## Limits

- **Not tested on Perplexity:** The author tested `unpack_files.py` and the kit, and did not test any Perplexity feature. The image limit per message, code execution in a Space, and reply length are unknown. The prompts are written to degrade gracefully: smaller batches, five questions per reply, and a NEXT line.
- **Chat solutions are unverified:** The assistant cannot prove that its tests pass. Treat every solution as a draft until `make gates` is green.
- **Terms of the source:** Read the terms of whatever the screenshots came from. The kit's `docs/SOURCES_AND_ETHICS.md` explains why.
