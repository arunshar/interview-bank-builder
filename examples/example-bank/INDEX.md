# Index

This file lists every question in the bank. `Mentions` counts the distinct reports or pages that showed the question. `Topic` is the matching topic id in `topics.md`. The last column gives the optimal approach, so read it only after an attempt.

## Coding (1)

| Id | Question | Topic | Mentions | Optimal approach |
|---|---|---|---|---|
| [x001](coding/x001_busiest_window/) | Busiest time window | C02 | 1 | Sort, then slide two pointers that never move back: O(n log n) time, O(n) space, and O(n) on sorted input. |

## System design (1)

| Id | Question | Topic | Mentions | Optimal approach |
|---|---|---|---|---|
| [x002](design/x002_url_shortener/) | Design a URL shortener | M09 | 1 | Counter blocks encoded in base 62 for writes, and a regional cache over a replicated key-value store for reads. |
