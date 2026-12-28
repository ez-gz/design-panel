---
name: design-panel
description: >-
  Runs a full design review of an app with a panel of agents and builds one
  storyboard page: every screen marked up with fact-checked points, and three
  working, tappable redesigns of every component on the app's real data, with a
  blind-vote pick and buttons for the owner to choose. Use when asked for a
  judge panel, a huge storyboard of all pages, "mark up every page", "3 options
  for every component", or a redesign swarm. Not for one screen or a single A/B
  choice.
platforms:
  - claude-code
---

# design-panel

"The owner" is the person whose taste decides: usually the user. The first run turned one prompt into 50 marked-up pages, 167 points and 135 working redesigns of 45 components in 36 minutes (`references/first-run.md`).

**Why it works. Do not trade these away:**
1. Judges predict *this owner's* taste from past decisions, not best practice.
2. Every option is real code on the app's own drawing functions and real data, so it can be tapped, and later ported.
3. Three different ideas per component, never three polishes.
4. A sceptic checks every point before the owner reads it. In the first run a third were dropped or merged.
5. Blind votes, both ways round. When clear, they matched the owner's own pick 25 times out of 32.
6. The lead writes the briefs, the components, the top list and the "why" lines. Those are not delegated.

## Before starting
- **Say the size and get a yes.** Components × 3 options is what costs. The full run was 61 agents and about 1.5M output tokens, 61% of it by designers. Smaller is fine: 1 or 2 page groups, 6 to 12 components, 3 or 4 designers, 12 voters. Cut components, not steps.
- **Set up once:** `npm install` in this folder and `pip install pillow`. If no Chromium is found: `npx playwright-core install chromium-headless-shell`. `bash example/test.sh` runs the whole pipeline on a toy app.
- **Models:**

| Work | Who |
|---|---|
| Taste judges, two auditors, designers, fact-checkers, copywriter | strongest model, high effort (Opus) |
| Three-second judges, blind voters, web research | mid model, medium effort (Sonnet) |
| Optional: code audit and extra ideas, on code with no data in it | other CLIs you have (`references/outside.sh`) |

- **Private data:** screens and data stay with the agents on this machine and in a private page. Never to outside models, web searches or git. Say so in every brief.
- **The machine:** the danger is browsers, not agents. At most 4 headless browsers at once across all agents.
- **The app must be drawable in a web page:** a web app, or a native app with a small HTML kit (last section).

## The owner's taste
Judges are only as good as this evidence. Collect it before the capture:
- The owner's written rules for this app: from CLAUDE.md, memory, past feedback, commit messages. Newest wins.
- About six past decisions as pictures in `<run>/cases/`, chosen version left, rejected right.
- With the [ui-critic](https://github.com/gtarpenning/ui-critic) skill installed, its `scripts/cases.py` and `taste/taste.md` supply both. It ships with *its author's* taste: put the owner's own decisions in first, or leave it out.
- No past decisions? Show the owner five or six quick A/B pairs from the app and record the answers. Ten minutes here is worth more than ten more judges.

## Steps
`S` = this skill's folder. Work in a durable, git-ignored folder such as `<repo>/data/panel`, not a temp folder. All files and formats: `references/run-folder.md`. Do the work of a waiting step while agents run.

1. **Set up.** `python3 S/scripts/panel.py init` in the run folder. Fill in taste as above.
2. **Capture every page.** Fill `pages` in panel.json, start `serve.py` in the background, then `capture.js` and `panel.py pages`. Include states: sheets, future and past days, empty, each tab. For a big app, write a small crawler that taps everything two levels deep and lists the distinct pages. Group pages by what they are about, 3 to 9 a group. **Gate:** look at every sheet. It must be the real app with all data files, no hover or focus marks, nothing missing. A wrong capture poisons everything after it.
3. **Freeze `briefs/judge.md`.** Fill every slot. `grep -n '{{' briefs/judge.md` must be empty before anyone gets it; the same goes for each later brief. No edits after launch.
4. **Judges, all in one message** (`briefs/launch.md`): a taste judge per group, a three-second judge per two groups, the consistency auditor, the routes auditor, two researchers. Start outside models too, if used; they are the slowest.
5. **Findings to components.** Read all of `out/` yourself. Check any claim that surprises you. Write `components` in panel.json: one per *kind of thing*, `match` = [page, slug] pairs; mark the navigation `structure: true`. `panel.py findings` until it reports no orphans.
6. **Bench.** `panel.py bench`, then `check.js` on one option you write yourself. **Gate:** it draws with the app's own code and data and ends ALL OK. Then fill `options.md`, including the shared marks that every option must use.
7. **Designers, all in one message**, 2 to 4 sibling components each, with two or three sentences each that only you can write: what is loved, the real question, the trap.
8. **Fact-check while they draw.** `panel.py split`, one checker per file, `panel.py verified`. Then the copywriter. Write `top.json` by hand: the 10 to 12 things you would fix first.
9. **Vote.** `panel.py vote` on what is finished, 12 voters; late ones with `--tag B`. `panel.py tally`. Then `panel.py today`, 8 voters, `panel.py tally-today`. An option that does not beat today both ways round must say so in its why line: the owner picked none of the five that failed this. Read the reasons and write `why.json`: one line on why it won, one on its weak spot; for a tie, what decides between them. Tally again.
10. **Build and test.** `panel.py site` (fix every he/she it prints at the source), then `page-check.js` must end ALL OK. Look at the page yourself at phone and desktop width.
11. **Show it.** `site/` is a static page. Either:
    - **Claude artifact** (private link, picks sync across devices): follow your artifact tool's own guide. Send index.html, live.html, js, css and page images first, then the option images; mind the per-call file limit. Declare a database whose `picks` collection only the owner can read and write. Write, read and delete one test pick.
    - **Local:** `python3 -m http.server --bind 127.0.0.1 -d site`. Picks stay in that browser; "Copy my picks" gives them as text.
12. **Hand over:** the link, the top five problems, real bugs with file:line, where the panel disagreed with itself, how to pick. Stop the server.

## After the owner picks
- Save the picks at once to `briefs/picks.md` with the owner's words. In an artifact they are in the db, collection `picks`: id = component, `pick` a, b, c, today or empty, `note`.
- Compare with `votes.json` and add a row to `references/calibration.md`. That is how you learn how far to trust the panel.
- Keep the clearest picks as past decisions for the next run.
- Port: one builder per file, not per component. Real bugs first. "None" means the idea was too complex: ask what the simple version is, don't pick for the owner.

## Traps that cost time
- A test harness showed titles the real app hides; everything was recaptured and every box moved. Capture the app itself.
- "Today" cropped tighter than the options loses unfairly. `today` evens this out; do not crop by hand.
- "He" leaked from the briefs into the page. Write "the owner" in briefs and "you" on the page.
- Picks tapped before the database connects must wait and then save. `page.html` does this; keep it.
- zsh does not split a command held in a variable; put outside runs in a bash script.
- The owner can see the purple panel pick. For a clean test of the panel, hide it until the pick is made.

## Native apps (not tried yet)
Only the capture and the drawing base differ. Put simulator or device screenshots in `shots/` and leave out `steps`. Options are still drawn in HTML: export real data to a js file and write a small kit with the app's colours, type and marks. Porting is then a rewrite, so budget for it.
