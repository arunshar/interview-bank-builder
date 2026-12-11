export const meta = {
  name: 'interview-bank-build',
  description: 'Extract interview questions from screenshots, merge and dedupe them, solve each with tested code or structured answers, review adversarially, and check coverage',
  whenToUse: 'Building or extending a private company interview bank from screenshots (interview-bank-builder skill)',
  phases: [
    { title: 'Extract', detail: 'one agent per batch of screenshots' },
    { title: 'Merge', detail: 'dedupe records into a catalog and write process.md' },
    { title: 'Solve', detail: 'one agent per question writes its bank folder' },
    { title: 'Review', detail: 'batched adversarial review with edit rights' },
    { title: 'Coverage', detail: 'completeness critic against every screenshot' },
  ],
}

// args (pass as a JSON object, not a string):
//   company      display name, such as "Acme"
//   prefix       one lowercase id letter, such as "a"
//   bank         absolute path of the bank repo (made by scaffold.py)
//   shots        absolute path of the screenshot folder
//   scratch      absolute path of this run's scratch folder. The run writes extract/ and catalog/ inside it,
//                so neither may hold files from an earlier run.
//   batches      array of absolute paths, each a text file listing screenshot names, one per line
//   topics       absolute path of a file with one topic id line per topic ("C01: name")
//   decision     one or two sentences: where the screenshots came from and why you may keep them
//   next_id      first free id number (1 for a new bank)
//   resume       absolute path of the candidate's resume facts file (the bank's profile/resume.md)
//   candidate    optional name used in prompts (default "the candidate")
const A = typeof args === 'string' ? JSON.parse(args) : args
const WHO = (A && A.candidate) ? A.candidate : 'the candidate'
const NEED = ['company', 'prefix', 'bank', 'shots', 'scratch', 'batches', 'topics', 'decision', 'next_id', 'resume']
const MISSING = NEED.filter(k => !A || A[k] === undefined || A[k] === null || A[k] === '')
if (MISSING.length) throw new Error('missing args: ' + MISSING.join(', '))
if (!/^[a-z]$/.test(A.prefix)) throw new Error('prefix must be one lowercase letter')
if (!Array.isArray(A.batches) || !A.batches.length) throw new Error('batches must be a non-empty array of absolute paths')
if (!Number.isInteger(A.next_id) || A.next_id < 1) throw new Error('next_id must be a positive integer')
const PAD = n => String(n).padStart(3, '0')
const RAILS = `
Rails (all binding):
- ${A.decision}
- Restate every problem in YOUR OWN WORDS. Never copy page sentences verbatim. Keep example inputs and outputs as data for private study.
- Store no URLs, thread links, forum names or usernames, so the bank holds no personal details about other people. This rule protects privacy. It does not make content usable when its source's terms forbid it, and the source note above decides that. Refer to a source only as "a reported ${A.company} interview (Mon YYYY), from the source in the bank README".
- Never fetch any web page. The screenshots and the extract files are the only input.
- House style (edit to taste): no em dashes anywhere. Plain complete sentences, subject first, about 15 to 25 words. No semicolons as splices. Bold lead-in labels end with a colon inside the bold, like **Approach:** text.
- Probe paths with: test -e "$P" && echo EXISTS || echo ABSENT. Create folders with mkdir -p before writing.
- Facts about the candidate come ONLY from ${A.resume}. Never invent an employer, a title, years of experience, a publication or a metric.
`

const EXTRACT = (batch, i) => `You extract interview questions from screenshots for ${WHO}'s private ${A.company} study bank.
${RAILS}

Input: the screenshot names listed in ${batch}, one per line. Each file is in ${A.shots}/. Read EVERY listed image with the Read tool, in order. Read no other file in that folder and fetch no web page. Zoom (read again) when a grid or table is too small to read.

Consecutive screenshots are often scrolled views of the same page, so one question may span several files. Some screenshots may show forum posts or other people's interview reports. Extract them only when the source note in the rails clearly covers that material. Otherwise list the file in a "## Skipped: not covered by the source note" section and record nothing from it. When you do record a report, record its poster only as "anonymous".

Write ONE file: ${A.scratch}/extract/out_${PAD(i)}.md. For each distinct question or report section, write a record:

## <short title in your own words>
- kind: coding | system-design | ml-system-design | ml-fundamentals | behavioral | process-report
- roles, level, round or stage, month reported, difficulty, frequency: as shown (write "untagged" if absent). Record a frequency or ranking only when it comes from material the source note covers.
- files: every screenshot name that shows part of this question
- statement: the full problem restated in YOUR OWN WORDS, complete enough to solve (inputs, outputs, constraints, rules, tie-breaks)
- examples: each example as data
- variants: each variant with its own rules
- follow-ups: each follow-up question
- hints/discussion: any approach, complexity or pitfall the page mentions, restated
- partial: yes if the page was cut off or a panel was collapsed

For trends or report pages, use kind process-report and capture the facts in your own words: loop stages, round formats, round rules (AI tools allowed or not, editor, code execution, round length), topic rankings with mention counts, difficulty trends and preparation tips.

End with a "## Duplicates" section (screenshots that add nothing new, with the record they repeat), a "## Not interview content" section (for example wallpapers or unrelated windows, recording nothing from them), a "## Skipped: not covered by the source note" section (write "none" when it is empty), and a "## Coverage" section listing each input screenshot once with the record titles it fed. A skipped file appears in the Skipped section and in Coverage with no record titles.
Reply with: files read, records written, output path.`

const CATALOG_SCHEMA = {
  type: 'object',
  properties: {
    items: { type: 'array', items: { type: 'object', properties: {
      id: { type: 'string' }, slug: { type: 'string' },
      kind: { type: 'string', enum: ['coding', 'system-design', 'ml-system-design', 'ml-fundamentals', 'behavioral'] },
      title: { type: 'string' }, topic: { type: 'string' }, difficulty: { type: 'string' },
      mentions: { type: 'integer' }, record_file: { type: 'string' },
      files: { type: 'array', items: { type: 'string' } },
      existing: { type: 'boolean', description: 'true when this updates a question already in the bank' },
    }, required: ['id', 'slug', 'kind', 'title', 'topic', 'record_file', 'files'] } },
    notes: { type: 'string' },
  },
  required: ['items'],
}

phase('Extract')
const extracted = await parallel(A.batches.map((b, i) => () =>
  agent(EXTRACT(b, i), { label: `extract:${i}`, phase: 'Extract' })))
log(`extract agents finished: ${extracted.filter(Boolean).length} of ${A.batches.length}`)

phase('Merge')
const catalog = await agent(`You merge screenshot extracts into a deduplicated ${A.company} interview question catalog.
${RAILS}

Inputs: read every file in ${A.scratch}/extract/ fully. The topic ids are in ${A.topics}.
The bank is ${A.bank}. If ${A.bank}/catalog.json lists questions already, this run EXTENDS the bank. A new record that matches an existing question becomes an update of that id: keep its id and its slug exactly as catalog.json has them (the folder name depends on both), set existing true, merge its new variants and follow-ups into the record, and set mentions to the old count plus the new mentions. Only genuinely new questions get new ids.

Tasks:
1. Find every distinct question. Questions appear as their own records and inside report records. Merge records that are the same problem, and keep variants of one base problem together. Keep different problems apart.
2. Order new questions: coding first, then system-design, ml-system-design, ml-fundamentals and behavioral. Within a kind, put more mentions first. Assign new ids ${A.prefix}${PAD(A.next_id)}, ${A.prefix}${PAD(A.next_id + 1)}, and so on.
3. For each question, write ${A.scratch}/catalog/<id>_<slug>.md with the full merged record: statement, every example, variant, follow-up and hint, constraints, roles, round, level, month, mentions, screenshot names, and an "Open points" list. Lose no detail.
4. Write ${A.scratch}/catalog/process.md. It holds the loop stage by stage, then a "## Rules" section that the Cursor interviewer rule reads (AI tools allowed or not, editor, code execution, round length, how communication is scored), then the trends with mention counts, then one anonymized summary per report (level, role, month, result, rounds and the catalog ids it asked). If ${A.bank}/process.md already has content, merge into it rather than replacing it.
5. Give each question one topic id from the topics file.
6. Slugs are lowercase words joined by underscores, such as meeting_rooms.
Return the catalog of new AND updated questions, with absolute record_file paths.`, { schema: CATALOG_SCHEMA, label: 'merge-catalog', phase: 'Merge' })

if (!catalog || !Array.isArray(catalog.items)) throw new Error('the merge agent returned no catalog. Read the journal and rerun with resumeFromRunId.')
const items = catalog.items
const NEW_COUNT = items.filter(x => !x.existing).length
const NEXT_FREE = A.next_id + NEW_COUNT
log(`catalog: ${items.length} questions (${items.filter(x => x.existing).length} updates)`)

const dirOf = k => k === 'coding' ? 'coding' : k === 'behavioral' ? 'behavioral' : k === 'ml-fundamentals' ? 'ml' : 'design'
const folderOf = it => `${A.bank}/${dirOf(it.kind)}/${it.id}_${it.slug}`

const RESULT_SCHEMA = { type: 'object', properties: {
  id: { type: 'string' }, folder: { type: 'string' },
  status: { type: 'string', enum: ['done', 'partial', 'failed'] },
  tests_passed: { type: 'boolean' }, test_count: { type: 'integer' },
  one_line: { type: 'string', description: 'the optimal approach and its complexity in one line' },
  notes: { type: 'string' },
}, required: ['id', 'folder', 'status', 'one_line'] }

const solvePrompt = it => {
  const f = folderOf(it)
  const update = it.existing ? `This question is ALREADY in the bank. Run \`ls -d ${A.bank}/*/${it.id}_*\` to find its folder, read it, and extend it with the new variants and follow-ups from the record. Keep everything that is correct, and keep the tests passing.` : `Write into the folder ${f} (mkdir -p it), and write only inside that folder.`
  const common = `${RAILS}

You are an expert ${A.company} interviewer and coach writing one bank entry for ${WHO}.
Question ${it.id}: ${it.title} (kind ${it.kind}, topic ${it.topic}).
Read the merged record ${it.record_file}, and skim ${A.scratch}/catalog/process.md for round context.
${update}

question.md must hold a title line "# ${it.id}: <title>", a metadata line (kind, topic, roles, level, round, reported month, mentions), the full problem in your own words, the examples as data, every variant, every follow-up, and an Assumptions list that resolves each open point with a stated choice. Use the sections Problem, Examples, Constraints, Variants, Follow-ups and Assumptions, in that order, so that a drill can show only the first three.`
  if (it.kind === 'coding') return `${common}

Also write:
- solution.md: **Clarifying questions:**, **Brute force:** with its complexity, **Optimal approach:** with the key insight explained plainly, **Why it is optimal:** (a lower bound or an argument), **Complexity:**, **Variants:**, **Follow-ups:** (a strong answer to each one), **Pitfalls:**, and **How to say it in the interview:** (a 4 to 6 step talk track). Use $...$ for math.
- solution.py: clean, commented Python 3 standard-library code for the base problem and every codeable variant, with type hints and clear names.
- test_solution.py: unittest tests that import ONLY from the module solution (\`from solution import ...\`). Include every example, the edge cases, and a seeded randomized test against a brute force written inside the test file, all under 10 seconds. Prefer building test inputs with plain literals or with helpers defined in the test file itself, so a blank exercise can still import.
Then run \`cd "${f}" && python3 -m unittest test_solution -v\` and fix things until every test passes. If a source example looks wrong, explain it in solution.md and do not bend the code.
Return tests_passed and test_count from the real run.`
  if (it.kind === 'behavioral') return `${common}

Also write answer.md:
- what the interviewer is testing at ${A.company}
- weak, solid and strong answer shapes
- two STAR outlines (**Situation:**, **Task:**, **Action:**, **Result:**, **Reflection:**) drawn ONLY from ${A.resume}, which you must read. When no real story fits, say so and give the shape of the story they should prepare.
- likely follow-up probes with notes

Never invent employers, metrics or titles. Set tests_passed false and test_count 0.`
  if (it.kind === 'ml-fundamentals') return `${common}

Also write answer.md as an answer bank for every concept in the record. Each concept gets a one-breath answer, the math ($...$ inline, $$ display on its own lines), an intuition, and the next follow-up with its answer. Add a rapid-fire section of 15 or more questions. Set tests_passed false and test_count 0.`
  return `${common}

Also write answer.md as a full design answer with these sections: **Clarify:**, **Scale:** (show the arithmetic), **API:**, **Data model:**, **Architecture:** (ASCII diagram welcome), **Deep dives:**, **Trade-offs:**, **Failure modes and monitoring:**, **Follow-ups:**, and **What a strong answer shows at each level:**. For ML system design, also cover framing, labels, features, the model and its baseline, offline and online metrics, serving, feedback loops and safety. Add a "connect to your record" note that uses only facts from ${A.resume}. Set tests_passed false and test_count 0.`
}

phase('Solve')
const solved = await parallel(items.map(it => () =>
  agent(solvePrompt(it), { schema: RESULT_SCHEMA, label: `solve:${it.id}`, phase: 'Solve' })
    .then(r => r || { id: it.id, folder: folderOf(it), status: 'failed', one_line: '', notes: 'agent returned null' })))

const REVIEW_SCHEMA = { type: 'object', properties: { verdicts: { type: 'array', items: { type: 'object', properties: {
  id: { type: 'string' }, verdict: { type: 'string', enum: ['pass', 'fixed', 'still_wrong'] },
  issues_found: { type: 'string' }, tests_passed_after: { type: 'boolean' },
}, required: ['id', 'verdict', 'issues_found'] } } }, required: ['verdicts'] }

phase('Review')
const BATCH = 6
const groups = []
for (let i = 0; i < items.length; i += BATCH) groups.push(items.slice(i, i + BATCH))
const reviews = await parallel(groups.map((g, gi) => () => agent(`${RAILS}

You are a skeptical senior ${A.company} interviewer doing an adversarial review, and you have edit rights. Assume each entry has bugs until you prove otherwise.
Entries are listed below with their source records, so you can check fidelity. Find each folder with \`ls -d ${A.bank}/*/<id>_*\`.
${g.map(it => `- ${it.id}: source ${it.record_file}`).join('\n')}

For each entry, check:
1. Fidelity: every rule, variant, example and follow-up of the source is kept, in your own words.
2. Correctness for coding: find counterexamples, add at least two adversarial tests, run \`python3 -m unittest test_solution -v\` in the folder, and confirm that the complexity is true and the approach is optimal.
3. Answers for design, ML and behavioral: check the arithmetic, the technical claims, and that every claim about the candidate is in ${A.resume}.
4. Rails: no URLs, no usernames, no forum name and no em dashes, and labels end with a colon inside the bold.
Fix everything in the files, rerun the tests, and return one verdict per entry.`, { schema: REVIEW_SCHEMA, label: `review:${gi + 1}`, phase: 'Review' })))

const COVERAGE_SCHEMA = { type: 'object', properties: {
  report: { type: 'string', description: 'the text of coverage_report.md' },
  added: { type: 'array', items: { type: 'object', properties: {
    id: { type: 'string' }, slug: { type: 'string' },
    kind: { type: 'string', enum: ['coding', 'system-design', 'ml-system-design', 'ml-fundamentals', 'behavioral'] },
    title: { type: 'string' }, topic: { type: 'string' }, mentions: { type: 'integer' },
    one_line: { type: 'string' },
  }, required: ['id', 'slug', 'kind', 'title', 'topic', 'one_line'] } },
}, required: ['report', 'added'] }

phase('Coverage')
const coverage = await agent(`${RAILS}

You are the completeness critic for a question bank built from the screenshots in ${A.shots}.
The extracts are in ${A.scratch}/extract/, each ending with Duplicates, Not interview content, Skipped and Coverage sections. The merged catalog is in ${A.scratch}/catalog/. The bank is ${A.bank}.
Catalog of this run: ${items.map(it => it.id + ' ' + it.title).join('; ')}

Check these things:
1. Every question-bearing record maps to a catalog id or to process.md. A file in a Skipped section counts as covered, and you must not add questions from it. If a question was dropped, add it yourself, with its catalog file and a complete bank folder whose tests pass. Give added questions the ids ${A.prefix}${PAD(NEXT_FREE)}, ${A.prefix}${PAD(NEXT_FREE + 1)}, and so on, and list each one in "added". Return an empty "added" list when you add nothing.
2. Every catalog id has a complete folder: question.md, solution.md, solution.py and test_solution.py for coding, or answer.md otherwise.
3. Every screenshot in ${A.shots} appears in exactly one Coverage section.
4. The whole suite passes: run \`cd ${A.bank} && python3 run_tests.py --summary | tail -3\`. Fix any cross-folder failure.
Write ${A.scratch}/coverage_report.md with: the number of screenshots read, records extracted and distinct questions, the duplicates, the non-interview screenshots, the skipped screenshots, and anything added or still missing. Return the report text and the added questions.`, { schema: COVERAGE_SCHEMA, label: 'coverage-critic', phase: 'Coverage' })

const added = (coverage && coverage.added) || []
if (added.length) log(`coverage critic added ${added.length} question(s): ${added.map(x => x.id).join(', ')}`)
const allItems = items.concat(added.map(x => Object.assign({ record_file: '', files: [], existing: false }, x)))
const allSolved = solved.concat(added.map(x => ({ id: x.id, folder: '', status: 'done', one_line: x.one_line })))
return {
  count: allItems.length, items: allItems, solved: allSolved,
  reviews: reviews.filter(Boolean).flatMap(r => r.verdicts || []),
  coverage: coverage ? coverage.report : 'the coverage critic returned nothing',
}
