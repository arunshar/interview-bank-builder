# x001 AI review card

An AI assistant answered the busiest time window question in `question.md` and produced `ai_candidate.py`. Review it the way you would review a colleague's pull request in an AI-assisted interview round.

In 30 minutes:

1. Read the code and decide whether it meets the contract in `question.md`, including the tie rule and the complexity a 200,000-element input needs.
2. For each problem you find, give an input that breaks it, the wrong output and the right output.
3. Fix the code, and say which tests were missing.

Run the candidate against the tests with `make review D=x001`. Restore the card afterwards with `git checkout -- coding/x001_busiest_window/ai_candidate.py`, after you have committed the bank once.
