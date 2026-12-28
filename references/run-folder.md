# The run folder
Everything is run from here. `S` = the skill's folder. Order: init, capture, pages, (judges), findings, split, bench, (designers), check, (fact-check), verified, vote, tally, today, tally-today, site, page-check.

| File | Made by | What |
|---|---|---|
| panel.json | you | settings, below |
| briefs/*.md | init, then you | judge, options, verify, vote; launch and outside hold the prompts to send |
| cases/ | you, or ui-critic's cases.py | past decisions as pictures |
| shots/<page>.png, .boxes.json | capture.js or you | full height, 2x; boxes in 1x points |
| p/, sheets/, pages.json | pages | 1x png for judges, 2x webp for the site, one sheet per group |
| out/taste-*.json, glance-*.json | judges | `{"pages":{page:{job,glance,keep,findings[]}}}` |
| out/same.json, routes.json | auditors | `kinds`, `journeys`, `findings`, `structure` |
| out/ideas-*.txt | outside models | `{"components":[{component,ideas[]}]}` |
| out/research-*.md | researchers | patterns with links |
| findings.json, audits.json, keep.json, brief/<c>.md | findings | numbered points, one brief per component |
| verify/in<N>, out<N>.json | split, fact-checkers | points kept and dropped, by id |
| options/<c>.js | designers | OPT.now and three OPT.add |
| o/<c>-<a,b,c>.png, <c>.json | check.js | pictures and texts of the options |
| vote/in-*, key-*, out-*.json, *.png | vote, today, voters | blind sheets, who is left and right, answers |
| why.json | you | `{component: "why it won. Weak spot: …"}` |
| votes.json, vote/tally.json | tally | picks and ties; every reason |
| copy.json | copywriter | problem, line, keep, same, journeys. Without it the raw words are used |
| top.json | you | `[{component, page, box, title, text}]`, the first things to fix |
| site/ | site | publish this folder |

## panel.json
Working example: `S/references/panel.example.json`, for the toy app in `S/example/app`.
- `title`, `search` (one line for the artifact's search text), `lead` (first paragraph; made from the counts if absent)
- `app`: address of the real app; `frame`: css of the part that scrolls; `unfold`: css that lets it grow to full height. Through serve.py the kit folder is at `/kit/`.
- `width` 390, `max_height` 1560 (longer pages are cut), `bg` page colour, `min_text` 12, `min_tap` 44
- `kit_dir`: folder with the app's drawing code; `css`, `data`, `kit`: files in it, in load order. They must run without the app's own start-up.
- `variants`: each option is drawn once per variant, e.g. miles and km. The first is the pictured one.
- `groups`: `{id, name}`
- `pages`: `{id, group, name, how, steps, fold, shot, url}`. steps: `["text","Runs"]`, `["css","[aria-label=Adjust]"]`, `["press","ArrowRight",3]`, `["js","…"]`, `["wait",400]`. `fold: true` keeps the screen height, for sheets. `shot` = another file name in shots/.
- `components`: `{id, name, group, match, ideas, structure, designer}`. match: `[page, slug]`, either may be `"*"`; both named beats one named. ideas: slug beginnings used by the outside models. structure: true for the navigation, which also gets all findings about names and routes.
- `drop_titles`: titles of findings you checked and found false.

## Commands
`python3 S/scripts/serve.py 8791 &` (this Mac only; note its pid, stop it at the end) · `node S/scripts/capture.js [page…]` · `python3 S/scripts/panel.py <command>` · `node S/scripts/check.js <component>…` · `node S/scripts/page-check.js`. Set `PORT` if not 8791. `PLAYWRIGHT` and `CHROMIUM` override what browser.js finds.

## Votes
12 lists a batch: 3 pairings × 2 orders × 2 halves of the components; no voter sees a component twice. A pick needs at least 3 of its 4 votes and must beat the runner-up both ways round; otherwise it is a tie. "Left side won" should be near half. If not, the voters were not really looking.
