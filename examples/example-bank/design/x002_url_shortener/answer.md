# x002 answer: URL shortener

**Clarify:** Codes are 7 characters, links never expire unless deleted, and redirects must be fast in every region.

**Scale:** 100 million writes a month is about 40 writes a second. 10 billion redirects a month is about 3,900 redirects a second on average, so plan for 20,000 at peak. Seven base-62 characters give $62^7 \approx 3.5 \times 10^{12}$ codes, which lasts thousands of years at this rate.

**API:** `POST /links {url}` returns `{code}`, and `GET /{code}` returns a 301 or 302 redirect.

**Data model:** One table maps `code` to `url`, the owner and the creation time, keyed by `code`.

**Architecture:** Writers get a block of ids from a counter service and encode each id in base 62. Readers hit a regional cache first, then a replicated key-value store.

**Deep dives:** Counter blocks avoid collisions without a check on every write. A 302 keeps every click visible for analytics, while a 301 lets browsers cache the redirect.

**Follow-ups:** Two writers never share a code because each holds its own block of ids. Analytics events go to a queue off the redirect path, and a stream job aggregates them.
