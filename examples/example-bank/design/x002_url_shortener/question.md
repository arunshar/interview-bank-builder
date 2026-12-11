# x002: Design a URL shortener

**Kind:** system design. **Topic:** M09. **Mentions:** 1 (written for this example).

## Problem

Design a service that turns long URLs into short codes and redirects each code to its URL. It must handle 100 million new links a month and 10 billion redirects a month.

## Follow-ups

1. How do you stop two writers from getting the same code?
2. How do you add per-link click analytics without slowing redirects?
