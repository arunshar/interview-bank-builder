export const meta = {
  name: 'interview-bank-ai-review-cards',
  description: 'Build planted-bug AI review cards for chosen bank questions, then verify each bug independently',
  whenToUse: 'Adding AI-assisted code-review practice cards to a company interview bank (interview-bank-builder skill)',
  phases: [
    { title: 'Write', detail: 'one agent per question writes ai_candidate.py, ai_review.md, ai_review_answers.md' },
    { title: 'Verify', detail: 'one skeptic per card proves every bug and fixes defects' },
  ],
}

// args (pass as a JSON object, not a string):
//   bank   absolute path of the bank repo
//   ids    array of coding ids, such as ['a001', 'a004'] (coding questions with 2+ mentions first)
const A = typeof args === 'string' ? JSON.parse(args) : args
if (!A || !A.bank || !Array.isArray(A.ids) || !A.ids.length) throw new Error('args must be {bank, ids} with a non-empty ids array')
const BAD = A.ids.filter(id => !/^[a-z][0-9]{3}$/.test(id))
if (BAD.length) throw new Error('ids must look like a001: ' + BAD.join(', '))
const BANK = A.bank
const IDS = A.ids
const RAILS = `Rails:
- This repo is PRIVATE. Never add URLs, forum names, or poster names.
- Python 3 standard library only.
- House style for .md files (edit to taste): plain complete sentences, no em dashes, and bold labels end with a colon inside the bold (**Bug 1:** text).
- Do not commit or push.
- Probe paths with: test -e "$P" && echo EXISTS || echo ABSENT.
- Write only inside your one question folder.`

const CARD_SCHEMA = { type: 'object', properties: {
  id: { type: 'string' }, folder: { type: 'string' }, bugs: { type: 'integer' },
  caught_by_existing_tests: { type: 'integer' }, candidate_fails_tests: { type: 'boolean' }, notes: { type: 'string' },
}, required: ['id', 'folder', 'bugs', 'candidate_fails_tests'] }

const VERDICT_SCHEMA = { type: 'object', properties: {
  id: { type: 'string' }, verdict: { type: 'string', enum: ['pass', 'fixed', 'still_wrong'] },
  bugs_confirmed: { type: 'integer' }, issues: { type: 'string' },
}, required: ['id', 'verdict', 'issues'] }

const writePrompt = id => `${RAILS}

You build one practice card for the AI-assisted code-review round that some companies now pilot. In that round the candidate gets code that an AI assistant wrote, and must find, prove and fix its bugs.

Folder: run \`ls -d ${BANK}/coding/${id}_*\` to find it. Read question.md, solution.md, solution.py and test_solution.py there.

Write three files in that folder:

1. ai_candidate.py: a complete implementation of the SAME public API as solution.py (every name that test_solution.py imports from solution, with the same signatures and return types). Keep any input data types and fixture helpers (such as parsers) that the tests build or call identical to solution.py. Write it the way a capable LLM would answer the prompt: clean and confident, with a short module docstring and type hints, and with no comments that hint at any bug. Plant exactly 3 realistic bugs of the kinds LLMs really make, chosen to fit this problem. Good kinds are an off-by-one at a boundary, a wrong tie-break or ordering, a half-open versus closed interval mistake, a missed edge case (empty input, duplicates, disconnected parts), a mutable default or shared state, a hidden quadratic step that breaks the stated complexity, and a follow-up variant that silently ignores one rule. Vary the kinds. At least 2 of the 3 bugs must make an existing test in test_solution.py fail. At most 1 bug may be silent, meaning that no existing test catches it.

2. ai_review.md: the brief that the candidate reads. It starts with "# ${id} AI review card". It gives the task in your own words (point to question.md for the full statement), says that an AI assistant produced ai_candidate.py, and says the job in 30 minutes: read it, find the problems, prove each one with a failing input and the expected output, fix it, and say what tests were missing. Do NOT say how many bugs there are, and do not hint at where they are. Give the commands: \`make review D=${id}\` runs the candidate against the tests, and \`git checkout -- <path>/ai_candidate.py\` restores it once the card is committed.

3. ai_review_answers.md: the answer key. For each bug, write a **Bug N:** label with the function and line, what is wrong, a minimal input with the wrong output and the right output, which existing test catches it (or "silent: no existing test catches it"), the fix as a short diff-style snippet, and why an LLM tends to make this mistake. For the silent bug, also include a unittest test method that catches it. End with a **Scoring:** section for 3 bugs.

Then run, from ${BANK}: \`python3 run_tests.py --target candidate --summary ${id}\`. It must FAIL. Also run \`python3 run_tests.py --target solution --summary ${id}\`, which must still PASS. Then check each bug on its own. Make a temporary copy of the candidate with only that one bug fixed in your scratch area outside the repo, and confirm the failures change as you claimed. Delete the temporary copies afterwards.
Return the result.`

const verifyPrompt = (id, card) => `${RAILS}

You are a skeptical verifier with edit rights for one AI review card. Assume the card is wrong until you prove it right.
Folder: run \`ls -d ${BANK}/coding/${id}_*\`. Read question.md, solution.py, test_solution.py, ai_candidate.py, ai_review.md and ai_review_answers.md.
The writer reported: ${JSON.stringify(card)}

Check each of these:
1. The API is complete: every name that test_solution.py imports exists in ai_candidate.py with a compatible signature. Data types and fixture helpers match solution.py.
2. The answer key is true: for EACH listed bug, run its minimal input against ai_candidate.py and against solution.py in a scratch script outside the repo, and confirm the outputs differ as the key says. Confirm that the stated catching test really fails because of that bug. Confirm that each "silent" bug passes the existing tests and that the key's added test catches it.
3. Nothing extra is wrong: diff ai_candidate.py against the intended behavior and look for unplanted bugs the key does not list. Either list them in the key or remove them.
4. Nothing leaks: no comment, name or docstring in ai_candidate.py hints at a bug, and ai_review.md gives no bug count or location.
5. The bugs are realistic: they are mistakes a capable LLM would plausibly make. Replace any contrived bug, such as a bare typo or a syntax error.
6. Gates: \`python3 run_tests.py --target candidate --summary ${id}\` FAILS, \`python3 run_tests.py --target solution --summary ${id}\` PASSES, and \`python3 run_tests.py --target exercise --summary ${id}\` still fails without an import error. Run them from ${BANK}.
7. Prose: no em dashes, and bold labels end with a colon inside the bold.
Fix every problem in the files. Return a verdict, the number of bugs you confirmed, and the issues you found.`

phase('Write')
const results = await pipeline(
  IDS,
  id => agent(writePrompt(id), { schema: CARD_SCHEMA, label: `write:${id}`, phase: 'Write' }),
  (card, id) => agent(verifyPrompt(id, card || {}), { schema: VERDICT_SCHEMA, label: `verify:${id}`, phase: 'Verify' })
    .then(v => ({ id, card, verdict: v })),
)
return results.filter(Boolean)