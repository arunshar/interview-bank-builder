# Starter prompts

Paste one prompt per message. Replace the words in angle brackets. Each prompt names the skill and the stage, so the assistant follows `SKILL.md` and nothing else. Attach screenshots only to the prompts that say so.

## 0. Setup (once per company, no attachments)

```
Use the interview-bank skill, stage 0. Company: <Meta>. Slug: <meta>. Id letter: <m>. Next free id: 1. Candidate: <first name>.

Source question: I will upload screenshots of reported interview questions. <One sentence on where they came from, for example "my own notes" or "a trends report built on forum posts".> I want a private bank for my own study, restated in your own words.

My resume facts are below. Use only these for answers about me.
<paste resume facts here>

Tell me the source rule in one line, ask anything you still need, then print profile/resume.md and topics.md.
```

## 1. Extract (attach 10 to 27 screenshots, one batch per message)

```
Use the interview-bank skill, stage 1. Batch <1> of <N>. The attached screenshots are the batch. Write the records, then the Duplicates, Not interview content and Coverage sections. Do not merge yet.
```

Send batch 2, 3 and so on the same way. If the tool refuses that many images, send 10 at a time and say so in the prompt.

## 2. Merge (no attachments)

```
Use the interview-bank skill, stage 2. Merge every record from this conversation. Print catalog.json and process.md as file blocks, then list each merged question with its id, kind, topic and mention count. Ask me to confirm the list before stage 3.
```

## 3. Solve (no attachments, repeat until done)

```
Use the interview-bank skill, stage 3. Solve the next 5 unsolved questions from the confirmed catalog, coding first. Print every file as file blocks. End with NEXT.
```

## 4. Review

```
Use the interview-bank skill, stage 4. Review the last <5> questions you solved as a skeptical senior interviewer. Find counterexamples, check the complexity claims, and check every claim about me against profile/resume.md. Print only the corrected files and list what you fixed.
```

## 5. AI-review cards

```
Use the interview-bank skill, stage 5. Pick the 14 coding questions with the most mentions, and build the three-file card for the first 4 of them. Verify each planted bug on a concrete input in your reply.
```

## 6. Prep guide

```
Use the interview-bank skill, stage 6. Print PREP_GUIDE.md for <company>: the loop and its rules, the most reported question families with counts, a 2-week plan that points to question ids, the round-day checklist, and what to say about my record.
```

## 7. Add screenshots later (attach the new screenshots)

```
Use the interview-bank skill, stage 7. The bank already has ids up to <m076>, so the next free id is <77>. Extract the attached screenshots, match repeats to existing ids, and print only the new and updated records. Then wait for my go before you merge.
```

## 8. Fix a failed gate (no attachments)

```
Use the interview-bank skill. My local gate failed for <m012>. Here is the output:
<paste the failure>
Print a corrected <solution.py or test_solution.py> as a file block, and explain the bug in two sentences.
```

## One-shot kickoff for a Perplexity Labs or agent run

Use this only when you have the screenshots and the resume ready, and you want the assistant to run stages 1 to 3 in one long task.

```
Use the interview-bank skill. Run stages 1, 2 and 3 for <company> with the attached screenshots and the resume facts below. Work in batches of 5 questions, print every file as file blocks, and stop after each batch with NEXT. Do not claim any test passes. Do not search the web.
<paste resume facts here>
```
