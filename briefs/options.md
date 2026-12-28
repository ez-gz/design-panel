# Three options for a component: contract for designers ({{date}})
Read first: `{{RUN}}/briefs/judge.md` (the owner's rules, taste file and past-decision pictures) and {{the app's own notes on its drawing code, data and wording, if any}}. Your components' briefs are in `{{RUN}}/brief/<component>.md`: what is wrong now, what to keep, ideas from outside. Then look at today's pages in `{{RUN}}/p/<page>.png` and at the code that draws them (`{{kit_dir}}`, read-only; reuse its functions and data: {{the globals that hold helpers, colours, formats and data}}).

You own only `{{RUN}}/options/<component>.js`, one file per component:
```js
(function(){
{{one line that pulls the app's helpers into short names}}
OPT.now={page:'<page>',box:[0,60,390,420]};          // where this is today, in {{RUN}}/p/<page>.png pixels
OPT.add({component:'<component>',id:'a',name:'Two or three words',idea:'One sentence: what is different.',fixes:['title of the finding it answers'],cost:'One sentence: what you give up.',render(root,ctx){ … }});
// ids a, b, c: exactly three. bleed:true removes the side padding.
})();
```
## The three options
- Three different IDEAS, not three polishes: another mark, another order, or another interaction. a = closest to today with every serious finding fixed. b = a clear step. c = the boldest one you would still defend to the owner. Each must be good enough to win; no straw men.
- Every option fixes the high findings of its brief, or says in `cost` why not. Do not lose what the brief says to keep. No data is deleted: what leaves the surface is one tap deeper, and that tap works.
- Simple first: the owner turned down whole sets of options for being too complex. If the answer is one tap or one number, draw that.
- Draw it in enough context to judge: the component plus its neighbours, {{390}} px wide, at most 844 px tall, and usually much less. A component that is a whole page is drawn as the top of that page.
- Real data, any example that shows it well, the same one in all three. Never invent a value; missing stays a gap.
- {{units, languages or themes every option must work in}}. Interactive where the idea is an interaction (drag, tap, switch). Details open with `ctx.open(title,(root,ctx)=>{…})`.
- The owner's rules hold. Name and idea are shown OUTSIDE the phone, so nothing in the drawing explains itself.
- name, idea, cost: plain short English that the owner reads on the page. "you", never "he" or "she". No jargon, no code names, no file names.

## Check
A server is already running; do not start or stop one. In `{{RUN}}`: `PORT={{8791}} node {{SKILL}}/scripts/check.js <component>` draws all three in every variant, taps everything and prints problems; it must end with ALL OK (an overlap or an outside-the-phone line is real until you have looked). It writes `o/<component>-a.png` (2x). LOOK at each picture, at full size, at least once after your last change, and be hard on it: would the owner pick this over today's? Fix cramped, clipped, weak or confusing drawings. Compare the three: if two look alike, replace one.
{{If private: private data, nothing leaves this Mac, no web.}} No commits, no sub-agents. Never edit the app, bench.html, the scripts or another component's file.

## How to work
`{{RUN}}/out/research-*.md` hold patterns from other apps. The brief's outside ideas come from models that never saw the app: take or leave. Settle one shared idea of {{the things that repeat: a row, a change, a selected state, ...}} from the app's newest pages ({{which}}) and use it in every option, so options from different designers can live together: {{the 3 to 6 shared marks, spelled out}}.
Write one component at a time and check it before the next. Run check.js for one component at a time (the Mac is shared). Stay under 70 turns. Return at most 12 lines: per component the three option names, which one you would ship and why in one short sentence, and anything still not OK.
