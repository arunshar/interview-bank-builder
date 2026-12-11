# Sources and ethics

The kit is a tool for organizing your own practice. It does not collect content, and it should never be used to copy or redistribute someone else's.

## Before you add material

- **Terms:** Read the terms of every source. Many interview forums and problem sites forbid scraping, automated access, redistribution, linking to individual problems, or building a question bank from their content. When a site's terms forbid it, do not put its content in a bank.
- **No scraping:** The build workflow takes only the files you list, and its prompts tell every agent not to fetch web pages. Do not point it at a crawler's output.
- **Confidentiality:** Some companies ask candidates to sign an agreement before an interview. Check that agreement before you write down any question you were asked.
- **Your own material first:** Your own notes from your own interviews, original practice problems, and public lists that allow linking are the safest inputs.

## How the kit handles what you give it

- **Own words:** Every question is restated in the build's own words. Example inputs and outputs are kept as data for private study, and page sentences are not.
- **Restating is not permission:** Restating a question in your own words does not make it acceptable to use content whose source forbids it. The terms check in the first section still decides what may go in a bank.
- **No identifying details:** Banks store no screenshots, no links to threads, and no names or usernames of posters. The build reads screenshots from a folder outside the bank, and the bank's `.gitignore` ignores common image files. These rules protect the privacy of other people. They do not make a forbidden source usable.
- **Honest answers about you:** Behavioral and research answers use only the facts in `profile/resume.md`. The prompts forbid inventing employers, titles, years of experience, publications or metrics.
- **Private by default:** The bank template marks every bank as private, and its Cursor rules tell the assistant never to suggest publishing or sharing it. These rules guide the assistant, and they cannot stop you from pushing a bank to a public repository.

## Keep banks private

Keep every bank in a private repository. The kit itself is public because it holds only tooling, and its example bank holds only original questions written for this repository.
