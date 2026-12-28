# design-panel

A Claude Code skill that reviews a whole app with a panel of agents and builds one page you can decide from:

- **every screen**, marked up with numbered, fact-checked points
- **three working redesigns of every component**, tappable, on your app's own code and data
- **a suggested pick** for each, from blind votes that also compare it with today's version
- **buttons to choose**, with notes, which the agents then build from

The first run took one prompt and 36 minutes: 50 screens, 167 points, 45 components, 135 working redesigns. When the blind vote had a clear winner, the app's owner chose the same one 25 times out of 32 ([caveats](references/calibration.md), [full numbers](references/first-run.md)).

## Install

```bash
git clone https://github.com/ez-gz/design-panel ~/.claude/skills/design-panel
cd ~/.claude/skills/design-panel
npm install && pip install pillow
npx playwright-core install chromium-headless-shell
bash example/test.sh    # about a minute, no agents, ends with PASS
```

Needs Claude Code, Node 18+, Python 3.9+. To update: `git pull`.

## Use

In your app's folder, ask Claude Code:

> run a design panel on this app

or type `/design-panel`. It says how big the run will be before it starts.

**It uses a lot of tokens.** The full run was 61 agents and about 1.5M output tokens. Ask for one or two parts of the app first.

**It needs your taste.** Judges predict what *you* would choose from your own rules and past decisions, not from best practice. Without any, the skill asks you a few A/B questions first. [ui-critic](https://github.com/gtarpenning/ui-critic) can hold those decisions, but is optional and comes with its author's taste.

**It works on apps drawn with web code.** Native apps should work from screenshots and a small HTML kit, but nobody has tried it yet.

**Your data:** screens go to Claude, through your own Claude Code. The page is a local folder, or a private Claude artifact if you ask for one. The optional script for other vendors' models is off unless you run it, and is meant for code with no data in it.

## What's inside

| | |
|---|---|
| `SKILL.md` | the steps, the checks between them, and the traps |
| `briefs/` | prompt templates for judges, designers, fact-checkers and voters |
| `scripts/` | screenshots, option checker, vote sheets and counting, page builder |
| `references/` | file formats, numbers from the first run, how well votes predict picks |
| `example/` | a toy app and an end-to-end test |

MIT
