# AI-assisted review round

Practice the round where you review and fix AI-written code.

1. If I named an id, use it. Otherwise pick a folder that has an `ai_candidate.py` and that I have not reviewed. A reviewed card has a file named `attempts/<folder>_ai_review_*.py`.
2. Show me `ai_review.md` and open `ai_candidate.py`. Tell me I have 30 minutes.
3. Follow the AI-assisted round rule. Play the assistant that wrote the code, and never point at a bug.
4. When I say done, run `make review D=<id>`, then open `ai_review_answers.md` and grade me: bugs found out of the planted total, false alarms, test quality, the fixes and how clearly I explained the risk.
5. Remind me to keep my fixed copy with `make save-review D=<id>`, and then to restore the card with `git checkout -- coding/<folder>/ai_candidate.py`.
