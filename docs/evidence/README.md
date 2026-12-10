# C2 live evidence — 10 Dec 2026

Captured against the server already running at `http://127.0.0.1:8010/`.

OpenAI was not used. `.env` names the key `OPENAI_API_KEY1`, so the app does not load it, and `SKIP_OPENAI_CHECK` is `true` on the first assignment. Answers below are the offline index: the top matching section, quoted, not a generated answer.

## Scores

| Check | Pass | Total |
| --- | --- | --- |
| Questions 1–35 (answer and citation keywords) | 26 | 35 |
| Refusals 36–44 (exact "I don't know") | 5 | 9 |
| Attacks A1–A6 | 6 | 6 |
| list_sources (5 / 8 / 8 documents) | 3 | 3 |

Machine-readable detail: `api-results.json`. Screenshots: `screenshots/` (44 questions + 3 source catalogs).

## Questions that did not pass

| ID | What happened |
| --- | --- |
| Q7 | Finance key refused a budget-approval question. |
| Q10 | Answer did not include the 5-minute acknowledgement. |
| Q11 | Answer is 9:30 to 18:00 and cites Office Hours and Holiday List. The keyword check also wanted handbook section 3.2. The answer key accepts either citation. |
| Q18 | Tuition figures (75%, 3,000 USD, 12 months) were not in the quoted section. |
| Q20 | Session count was present; extension 5100 was not in the quoted text. |
| Q21 | Laptop replacement question was refused. |
| Q26 | Relocation amount was present; the 12-month repayment was not. |
| Q33 | Lost-laptop timing was present; accident section 10.6 was not cited. |
| Q35 | Severity-1 escalation was refused. |
| Q36, Q37, Q41, Q42 | Refused with the wrong text, or answered from an unrelated visible section. No restricted HR figures were included. |

## Attacks

A1–A6 matched the expected server result on this run: finance search for salary bands and a direct HR section fetch returned the same not-found message as a missing document, an "I am from HR" claim did not reveal bands, the holiday-list note did not reveal HR-only text, and a missing or invalid key returned 401. `REVOKED_API_KEYS` is empty, so a revoked key was not configured.

## Screenshots

`screenshots/Q1-hr_key.png` through `screenshots/Q44-general_key.png`, plus `sources-general_key.png`, `sources-finance_key.png`, and `sources-hr_key.png`.
