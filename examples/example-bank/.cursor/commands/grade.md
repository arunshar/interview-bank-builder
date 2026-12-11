# Grade my attempt

I am done with the current question.

1. Ask me to state the time and space complexity, if I have not already.
2. Run `make test D=<id>` and show the pass count.
3. Now read `solution.md` and compare my approach with it.
4. Score each dimension from 1 to 4, with one line of evidence each:
   - correctness (tests and edge cases)
   - optimality (my complexity against the optimal one)
   - follow-ups (how many I reached)
   - communication (clarifying questions, narration, trace by hand)
5. Give the result as `pass`, `slow` or `fail` by these rules. A clean solve inside 45 minutes is `pass`. A correct solve that ran long or needed rung 3 or 4 of `/hint` is `slow`. Anything else is `fail`.
6. Print the exact command to log it: `make log D=<id> RESULT=<result> MIN=<minutes>`. The log decides when the question comes back.
7. Offer `make save D=<id>` to keep my attempt, then explain the optimal solution in full.
