# Prompts for models outside Claude (cheap second opinions)
They get a copy of the code with NO data, no names and no accounts, plus a RULES.md with the owner's design rules. Run them as in `references/outside.sh`; ask for JSON only. Put the replies in `out/ideas-<model>.json`; `panel.py findings` adds the ideas to the briefs.

## Code audit (devin on a free model, agy, or codex)
You are auditing the front-end code of a small, private {{dark iPhone}} app for one person. Work only inside this folder. Read RULES.md first: it lists the owner's fixed design rules. Then read {{files}}. There is no data here on purpose, so reason from code alone. Do not edit any file and do not use the network.
Task: find where the SAME kind of thing is built or styled in different ways in different files. Look at: page titles and headers, section labels, tables and rows, charts over time (axis, baseline, range band, dot size, line or bar, colours), selected states, back routes, empty states, units and wording, hard-coded colours that bypass the shared colours, text under 12 px, tap targets under 44 px, and anything the rules forbid.
Reply with ONLY a JSON object, no other text: {"kinds":[{"kind":"","component":"kebab-slug","title":"max 8 words","versions":[{"files":["x.js:12"],"how":"short"}],"winner":"short","why":"one or two sentences","fix":"one or two sentences","severity":"high|medium|low"}],"rules_broken":[{"rule":"","files":["x.js:12"],"what":""}]}. At most 16 kinds, worst first, and at most 25 rules_broken. Every file:line must be real. Plain short English.

## Ideas (agy or a strong GPT)
You are the outside creative director for a small, private {{dark iPhone}} app for {{the kind of person, no name}}. Do not read or edit any files; answer from knowledge.
The owner's taste: {{one paragraph, from the rules}}.
For EACH component below give 3 clearly different ways to draw it on a {{390}} px wide screen: not three polishes of one idea but three different ideas (different mark, different ordering, or different interaction). For each: a short name, the drawing in one or two concrete sentences (what is on x, on y, what the mark is, what a tap does), which known app or chart type does something close (say "none known" if unsure), and its cost.
Components: {{kebab-slug or a few words each}}.
Reply with ONLY a JSON object: {"components":[{"component":"kebab-slug","ideas":[{"name":"","drawing":"","like":"","cost":""}]}]}. Plain short English.
