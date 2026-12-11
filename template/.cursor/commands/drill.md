# Drill one bank question

Start a timed {{COMPANY}}-style coding drill.

1. If I named a question id (for example `/drill {{P}}004`), use it. Otherwise run `make due` and take the top coding question it lists. `make due` puts never-attempted questions first, with the most-mentioned first, and then the oldest due review.
2. If `exercise.py` differs from a blank, offer `make save D=<id>` first. Then run `make reset D=<id>` so `exercise.py` is blank.
3. Show me only the problem from `question.md`: the statement, the examples and the constraints. Hold back the variants and follow-ups for later.
4. Note the start time and tell me how long I have, using the round length in `process.md` (45 minutes when it gives none). Remind me to ask clarifying questions first, to state the complexity before I code, and to write in the editor that the round uses (see `process.md`).
5. Then wait. Follow the interviewer rule. Do not write code.
