# The first run, in numbers
A private phone app for one person, about 50 pages, already drawn by plain JavaScript files with a data file beside them. There were months of written owner's rules and a set of past decisions as pictures. Expect the first run on another app to need more set-up.

**Prompt:** "do a delegated ui-critic judge panel across our main views and generate a huge storyboard of all pages, critical points, suggestions for improvement, and 3 options to improve every component that we identify."
**Result:** 36 minutes. 50 pages, 252 raw points → 167 checked, 13 real bugs, 45 components, 135 working options, 8 MB.

| Role | Agents | Model | Turns each | Output tokens | Minute |
|---|---|---|---|---|---|
| Taste judges, one per group | 8 | Opus, high | 9–12 | 98,719 | 7–10 |
| Three-second judges | 4 | Sonnet, medium | 9–11 | 46,635 | 8–9 |
| Auditors: consistency, routes | 2 | Opus, high | 13–14 | 46,448 | 8–12 |
| Researchers | 2 | Sonnet, medium | 8 | 20,971 | 9–11 |
| Designers | 14 | Opus, high | 14–32 | 909,676 | 14–28 |
| Fact-checkers | 4 | Opus, high | 12–15 | 103,018 | 16–20 |
| Copywriter | 1 | Opus, high | 11 | 16,506 | 20–22 |
| Blind voters (12 + 6 + 8) | 26 | Sonnet, medium | 7–9 | 111,789 | 28–32 |
| Lead | 1 | Opus, high | 90 | 141,699 | 0–36 |

About 1.5M output, 8.2M cache-write and 100.5M cache-read tokens. Two other vendors' models also audited the code and offered ideas, from a copy with no data or names in it; their audits agreed with the Claude auditors.

| Minute | What |
|---|---|
| 0–5 | taste, capture every page two taps deep and its states, group the pages |
| 6 | judge brief frozen, judges and auditors out |
| 10 | bench and checker built; all findings read; components chosen |
| 12 | capture found to be a harness, not the real app: redone |
| 14 | designers out; fact-checkers two minutes later |
| 17–25 | page and viewer built; copywriter; top list; all options tapped, 2,030 taps, no errors |
| 28 | votes; late components in a second batch; winners against today |
| 32 | why lines, page tests, search for private strings |
| 34–36 | published, database tested |
