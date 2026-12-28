#!/usr/bin/env python3
"""Design panel: everything between the agents. Run inside the run folder (the one with panel.json).

  init        make the folders, copy the briefs and the page
  pages       shots/ -> p/ (1x png for judges, 2x webp for the page), sheets/<group>.png, pages.json
  findings    out/*.json -> findings.json, audits.json, brief/<component>.md
  split       findings.json -> verify/in<N>.json, one per pair of groups
  verified    check verify/out<N>.json: every id used exactly once
  bench       write bench.html (one component's options on the app's own code and data)
  vote [ids]  blind sheets for option against option; --tag B for a second batch
  tally       votes -> votes.json (picks and ties)
  today       blind sheets for the winner (or tied options) against today's version
  tally-today how often each winner beat today's version
  site        build site/: the page, the live viewer, the pictures
See references/run-folder.md for every file."""
import collections, glob, html, json, os, re, shutil, sys
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEV = ['high', 'medium', 'low']
J = lambda f, d=None: json.load(open(f)) if os.path.exists(f) or d is None else d
def dump(o, f, **k): json.dump(o, open(f, 'w'), ensure_ascii=False, **k)
def cfg():
    if not os.path.exists('panel.json'): sys.exit('no panel.json here: cd into the run folder')
    c = J('panel.json'); c.setdefault('width', 390); c.setdefault('max_height', 1560); c.setdefault('bg', '#0B0B11'); return c
def font(n=26):
    for f in ('/System/Library/Fonts/Helvetica.ttc', '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'):
        if os.path.exists(f): return ImageFont.truetype(f, n)
    return ImageFont.load_default()

def init():
    for d in 'shots p sheets out brief verify options o vote site/img briefs'.split(): os.makedirs(d, exist_ok=True)
    for f in glob.glob(HERE + '/briefs/*.md'):
        t = 'briefs/' + os.path.basename(f)
        if not os.path.exists(t): shutil.copy(f, t)
    if not os.path.exists('panel.json'): shutil.copy(HERE + '/references/panel.example.json', 'panel.json')
    print('ready: fill in panel.json, then every {{slot}} in briefs/')

def pages():
    c = cfg(); W, MAX = c['width'], c['max_height']; out = {}
    for g in c['groups']:
        ims = []
        for p in [p for p in c['pages'] if p['group'] == g['id']]:
            shot = f"shots/{p.get('shot', p['id'])}.png"; im = Image.open(shot).convert('RGB'); H = round(im.height * W / im.width); h = min(MAX, H)
            im.resize((2 * W, 2 * H), Image.LANCZOS).crop((0, 0, 2 * W, 2 * h)).save(f"p/{p['id']}@2x.webp", quality=82)
            q = im.resize((W, H), Image.LANCZOS).crop((0, 0, W, h)); q.save(f"p/{p['id']}.png"); ims.append((p['id'], q))
            b = shot[:-4] + '.boxes.json'
            if os.path.exists(b): dump([x for x in J(b) if x[1] < MAX], f"p/{p['id']}.boxes.json", separators=(',', ':'))
            out[p['id']] = dict(group=g['id'], name=p['name'], how=p.get('how', ''), h=h, full=H)
        if not ims: continue
        S = Image.new('RGB', (len(ims) * (W // 2 + 5), min(860, max(i.height for _, i in ims) // 2 + 20)), '#333'); d = ImageDraw.Draw(S)
        for k, (n, i) in enumerate(ims): S.paste(i.resize((W // 2, i.height // 2)), (k * (W // 2 + 5), 20)); d.text((k * (W // 2 + 5) + 4, 4), n, fill='white')
        S.save(f"sheets/{g['id']}.png")
    dump(out, 'pages.json', indent=1); print(len(out), 'pages,', len(c['groups']), 'sheets')

def owner(c, x):
    """the component a finding belongs to: page and slug both named beats one of them beats '*'"""
    for want in (2, 1, 0):
        for k in c['components']:
            for p, s in k['match']:
                if p in (x['page'], '*') and s in (x['component'], '*') and (p == x['page']) + (s == x['component']) == want: return k['id']
def findings():
    c = cfg(); pg = J('pages.json'); F = []; keep = {}
    for f in sorted(glob.glob('out/*.json')):
        by = os.path.basename(f).split('-')[0].split('.')[0]; j = J(f)
        for p, v in j.get('pages', {}).items():
            if p not in pg: print('unknown page', p, 'in', f); continue
            if v.get('keep'): keep.setdefault(p, []).append(v['keep'])
            F += [{**x, 'page': p, 'by': by} for x in v['findings']]
        F += [{**x, 'by': by} for x in j.get('findings', []) if x.get('page') in pg]
    drop = set(c.get('drop_titles', [])); F = [x for x in F if x['title'] not in drop]
    whole = next((k for k in c['components'] if k.get('structure')), None) # findings about names and routes go to the navigation
    for i, x in enumerate(F): x['id'] = i; x['owner'] = whole['id'] if whole and x['by'] == 'routes' and any(s == x['component'] for _, s in whole['match']) else owner(c, x)
    same, routes = J('out/same.json', {}), J('out/routes.json', {}); ideas = {}
    for f in glob.glob('out/ideas*.txt') + glob.glob('out/ideas*.json'):
        t = open(f).read()
        try:
            for k in json.loads(t[t.index('{'):t.rindex('}') + 1])['components']: ideas.setdefault(k['component'], []).extend(k['ideas'])
        except (ValueError, KeyError) as e: print('cannot read ideas in', f, repr(e))
    dump(F, 'findings.json'); dump({'same': same, 'routes': routes}, 'audits.json'); dump(keep, 'keep.json'); order = list(pg)
    for k in c['components']:
        mine = sorted((x for x in F if x['owner'] == k['id']), key=lambda x: SEV.index(x['severity']))
        ps = sorted({p for p, _ in k['match'] if p in pg} | {x['page'] for x in mine}, key=order.index)
        s = f"# {k['name']} (`{k['id']}`)\nPages: " + ', '.join(f"{p} ({pg[p]['name']})" for p in ps) + '\n\n## Wrong now\n'
        s += ''.join(f"- **{x['severity']}** {x['page']} {x['box']}: {x['title']}. {x['why']} Suggested: {x['fix']}\n" for x in mine)
        sm = [q for q in same.get('kinds', []) if any(b['page'] in ps for b in q.get('boxes', []))]
        if sm: s += '\n## Drawn differently elsewhere (one look should win)\n' + ''.join(f"- {q['title']}: {q['why']} Winner: {q['winner']}\n" for q in sm)
        if k.get('structure') and routes: s += '\n## Journeys and structures\n' + json.dumps(routes, indent=1, ensure_ascii=False) + '\n'
        s += '\n## Keep\n' + ''.join(f'- {p}: {t}\n' for p in ps for t in keep.get(p, [])); o = []
        for a in k.get('ideas', []):
            for n, v in ideas.items():
                if n.startswith(a) or a.startswith(n): o += [i for i in v if i not in o]
        if o: s += '\n## Outside ideas (from models that never saw the app; take or leave)\n' + ''.join(f"- {i['name']}: {i['drawing']} Like: {i.get('like', '')}\n" for i in o)
        open(f"brief/{k['id']}.md", 'w').write(s)
    print(len(F), 'findings,', len(c['components']), 'briefs'); lost = [(x['page'], x['component'], x['title']) for x in F if not x['owner']]
    if lost: print('NO COMPONENT for', lost)
    bare = [k['id'] for k in c['components'] if not any(x['owner'] == k['id'] for x in F)]
    if bare: print('no findings for', bare)

def split():
    c = cfg(); F = J('findings.json'); pg = J('pages.json'); gs = [g['id'] for g in c['groups']]
    for n, i in enumerate(range(0, len(gs), 2), 1):
        r = [x for x in F if pg[x['page']]['group'] in gs[i:i + 2]]; dump(r, f'verify/in{n}.json', indent=0); print(f'verify/in{n}.json', gs[i:i + 2], len(r))
def verified():
    bad = 0
    for f in sorted(glob.glob('verify/in*.json')):
        o = f.replace('/in', '/out'); want = [x['id'] for x in J(f)]
        if not os.path.exists(o): print('missing', o); bad += 1; continue
        r = J(o); n = collections.Counter(i for x in r['points'] + r['dropped'] for i in x['ids']); wrong = [i for i in {*want, *n} if n[i] != 1 or i not in want]
        print(o, len(want), 'in,', len(r['points']), 'kept,', len(r['dropped']), 'dropped', f'WRONG IDS {wrong}' if wrong else 'ok'); bad += bool(wrong)
    sys.exit(bool(bad))

STAGE = '''<style>html,body{margin:0;background:%(bg)s}#opt{width:%(w)dpx;position:relative;background:%(bg)s;overflow:hidden}.root{padding:14px 16px 24px;box-sizing:border-box}.root.bleed{padding:0}.sub{position:absolute;inset:0;z-index:9;background:%(bg)s;overflow-y:auto;min-height:100%%}.stage-nav{display:flex;align-items:center;gap:8px;padding:8px 8px 0}.stage-nav button{all:unset;min-width:44px;height:44px;font-size:28px;line-height:40px;text-align:center;cursor:pointer}</style>'''
def tags(fs, pre=''): return ''.join(f'<script src="{pre}{f}"></script>' for f in fs)
def bench():
    c = cfg(); css = ''.join(f'<link rel="stylesheet" href="/kit/{f}">' for f in c.get('css', []))
    open('bench.html', 'w').write(f'<!doctype html><meta charset="utf-8"><title>bench</title>{css}{STAGE % dict(bg=c["bg"], w=c["width"])}<style>#opt .sub{{min-height:844px}}</style><div id="opt"></div>\n{tags(c.get("data", []) + c.get("kit", []), "/kit/")}\n<script>' + open(HERE + '/scripts/stage.js').read() + '</script>\n<script>document.write(`<script src="/options/${new URLSearchParams(location.search).get("c")}.js"><\\/script>`)</script>\n')
    print('bench.html written; serve with scripts/serve.py')

half = lambda im, W: (lambda i: i.resize((W, round(i.height * W / i.width)), Image.LANCZOS))(im.convert('RGB'))
def sheet(ims, out, W):
    H = min(900, max(i.height for i in ims)); S = Image.new('RGB', (2 * W + 90, H + 50), '#5a5a6a'); d = ImageDraw.Draw(S)
    for k, i in enumerate(ims): S.paste(i.crop((0, 0, W, min(H, i.height))), (30 + k * (W + 30), 44)); d.text((30 + k * (W + 30), 8), ('LEFT', 'RIGHT')[k], fill='white', font=font())
    S.save(out)
def vote(only, tag='A'):
    """12 judges a batch: 3 pairings x 2 orders x 2 halves of the list. Nobody sees a component twice."""
    c = cfg(); W = c['width']; pairs = [('a', 'b'), ('c', 'a'), ('b', 'c')]; idx = {}
    ids = [k for k in c['components'] if (not only or k['id'] in only) and all(os.path.exists(f"o/{k['id']}-{x}.png") for x in 'abc')]
    for n, k in enumerate(ids):
        for t in range(3):
            for o in (0, 1):
                l, r = pairs[(n + t) % 3]; l, r = (r, l) if o else (l, r); f = f"vote/{k['id']}-{t}{o}.png"
                sheet([half(Image.open(f"o/{k['id']}-{x}.png"), W) for x in (l, r)], f, W)
                idx.setdefault(f'{t}{o}{n * 2 // len(ids)}', []).append(dict(id=f"{k['id']}-{t}{o}", sheet=os.path.abspath(f), part=k['name'], left=l, right=r))
    dump(idx, f'vote/key-{tag}.json')
    for j, v in idx.items(): dump([{q: x[q] for q in ('id', 'sheet', 'part')} for x in v], f'vote/in-{tag}{j}.json', indent=0)
    print('judges:', ' '.join(f'{tag}{j}({len(v)})' for j, v in idx.items())); miss = [k['id'] for k in c['components'] if k not in ids and (not only or k['id'] in only)]
    if miss: print('not finished, vote on them later with --tag B:', miss)
def ballots(tag, idx):
    for j, v in idx.items():
        f = f'vote/out-{tag}{j}.json'
        if not os.path.exists(f): print('missing', f); continue
        out = {x['id']: x for x in J(f)}
        for s in v:
            if s['id'] in out: yield s, out[s['id']]
            else: print('no answer for', s['id'], 'in', f)
def tally():
    """A pick needs 3 of its 4 votes and must beat the runner-up in both orders. Anything else is a tie."""
    c = cfg(); R = collections.defaultdict(list); why = J('why.json', {})
    for f in sorted(glob.glob('vote/key-[A-S].json')):
        for s, o in ballots(f[-6], J(f)):
            w = o['win']; R[s['id'].rsplit('-', 1)[0]].append(dict(w=s[w], l=s['right' if w == 'left' else 'left'], side=w, sure=o['sure'], why=o['why'], flaw=o.get('flaw', '')))
    V = {}
    for k in [k['id'] for k in c['components'] if k['id'] in R]:
        v = R[k]; n = collections.Counter(x['w'] for x in v); r = [a for a, _ in n.most_common()] + [x for x in 'abc' if x not in n]; top, sec = r[:2]
        duel = [x['w'] for x in v if {x['w'], x['l']} == {top, sec}]; ok = n[top] >= 3 and len(duel) == 2 and duel.count(top) == 2
        V[k] = dict(pick=top if ok else None, tie=None if ok else [x for x in 'abc' if n[x] == n[top] or x in (top, sec) and n[sec] >= 2], wins=dict(n), votes=v)
    dump(V, 'vote/tally.json', indent=0); dump({k: dict(pick=v['pick'], tie=v['tie'], why=why.get(k, '')) for k, v in V.items()}, 'votes.json', indent=1); a = [x for v in V.values() for x in v['votes']]
    for k, v in V.items(): print(k, v['pick'] or 'TIE ' + '/'.join(v['tie']), v['wins'])
    print(sum(bool(v['pick']) for v in V.values()), 'clear,', sum(not v['pick'] for v in V.values()), 'ties; left side won', sum(x['side'] == 'left' for x in a), 'of', len(a))
    if any(not why.get(k) for k in V): print('write why.json ({component: "why it won. Weak spot: ..."}) and tally again; reasons are in vote/tally.json')

def nowbox(cid, opts, pg):
    """today's version, with as much screen around it as the options show: a bare fragment loses unfairly"""
    m = re.search(r"OPT\.now\s*=\s*\{\s*page:\s*['\"]([\w-]+)['\"],\s*box:\s*\[([^\]]+)\]", open(f'options/{cid}.js').read())
    if not m: sys.exit(f'{cid}: no OPT.now={{page,box}} in its options file')
    W = cfg()['width']; H = pg[m[1]]['h']; x, y, X, Y = [round(float(v)) for v in m[2].split(',')]; Y = min(Y, H)
    if not (Y > y and X > x): sys.exit(f'{cid}: today\'s box is inside out: {[x, y, X, Y]}')
    want = min(H, max(o['h'] for o in opts)); g = max(0, want - (Y - y)); y0 = max(0, min(y - g / 2, H - (Y - y) - g)); return m[1], [0, round(y0), W, round(max(Y, y0 + want))]
def options(cid):
    r = []
    for m in J(f'o/{cid}.json', []):
        f = f"o/{cid}-{m['id']}.png"
        if os.path.exists(f): i = Image.open(f); r.append(dict(id=m['id'], name=m['name'], idea=m['idea'], cost=m['cost'], h=round(i.height * cfg()['width'] / i.width), src=f))
    return r
def today(judges=8):
    c = cfg(); W = c['width']; pg = J('pages.json'); V = J('votes.json'); idx = {f'{j}': [] for j in range(judges)}; seen = collections.Counter(); n = 0
    for i, k in enumerate([k for k in c['components'] if k['id'] in V]):
        p, b = nowbox(k['id'], options(k['id']), pg); src = half(Image.open(f'p/{p}@2x.webp'), W).crop(b)
        for x in ([V[k['id']]['pick']] if V[k['id']]['pick'] else V[k['id']]['tie']):
            base = i + seen[k['id']]; seen[k['id']] += 1
            for o in (0, 1):
                a = [('now', src), (x, half(Image.open(f"o/{k['id']}-{x}.png"), W))]; a = a[::-1] if o else a; f = f'vote/today-{n}.png'; sheet([q[1] for q in a], f, W)
                idx[f'{(base + o * (judges // 2)) % judges}'].append(dict(id=f't{n}', sheet=os.path.abspath(f), part=k['name'], comp=k['id'], opt=x, left=a[0][0], right=a[1][0])); n += 1
    dump(idx, 'vote/key-T.json')
    for j, v in idx.items(): dump([{q: x[q] for q in ('id', 'sheet', 'part')} for x in v], f'vote/in-T{j}.json', indent=0)
    print('judges:', ' '.join(f'T{j}({len(v)})' for j, v in idx.items()))
def tally_today():
    R = collections.defaultdict(list)
    for s, o in ballots('T', J('vote/key-T.json')): R[s['comp'], s['opt']].append((s[o['win']] != 'now', o['why']))
    for (k, x), v in R.items():
        n = sum(a for a, _ in v); print(k, x, f'{n}/{len(v)} over today', '' if n == len(v) else ' || '.join(('NEW ' if a else 'TODAY ') + w for a, w in v))

def site():
    c = cfg(); W = c['width']; pg = J('pages.json'); S = 'site/'; pts = []; os.makedirs(S + 'img', exist_ok=True)
    for f in sorted(glob.glob('verify/out*.json')): pts += J(f)['points']
    if not pts: print('NOT FACT-CHECKED: using raw findings'); pts = [{**x, 'component': x['owner']} for x in J('findings.json')]
    copy, votes, aud, keep = J('copy.json', {}), J('votes.json', {}), J('audits.json', {}), J('keep.json', {}); sev = lambda x: SEV.index(x['severity'])
    for p, v in pg.items():
        v['points'] = [{k: x[k] for k in ('title', 'box', 'why', 'fix', 'severity')} for x in sorted((x for x in pts if x['page'] == p), key=lambda x: (sev(x), x['box'][1]))]
        v['keep'] = copy.get('keep', {}).get(p) or (keep.get(p) or [''])[0]
    comps = {}
    for k in c['components']:
        o = options(k['id'])
        if not o: print('no options yet for', k['id']); continue
        for x in o: Image.open(x.pop('src')).convert('RGB').save(f"{S}img/o-{k['id']}-{x['id']}.webp", quality=84, method=4)
        p, b = nowbox(k['id'], o, pg); mine = sorted((x for x in pts if x['component'] == k['id']), key=sev)
        comps[k['id']] = dict(id=k['id'], name=k['name'], now=dict(page=p, box=b), problem=copy.get('problem', {}).get(k['id']) or ' '.join(x['title'] + '.' for x in mine[:3]), options=o, vote=votes.get(k['id']))
    groups = [dict(id=g['id'], name=g['name'], line=copy.get('line', {}).get(g['id'], ''), pages=[p for p in pg if pg[p]['group'] == g['id']], components=[k['id'] for k in c['components'] if k['group'] == g['id'] and k['id'] in comps]) for g in c['groups']]
    npt, nop = sum(len(v['points']) for v in pg.values()), sum(len(k['options']) for k in comps.values()); rows = -(-len(pg) // 10)
    same = [{k: x[k] for k in ('title', 'why', 'fix', 'boxes')} for x in aud.get('same', {}).get('kinds', []) if len(x['boxes']) > 1]
    D = dict(width=W, rows=rows, lead=c.get('lead') or f'{len(pg)} pages, {npt} points, {len(comps)} components, and {nop} working redesigns. Tap one to try it, then pick. Purple marks what blind judges chose for you, which is a guess at your taste.', pages=pg, top=J('top.json', []), groups=groups, components=comps, same=copy.get('same', same), journeys=copy.get('journeys', aud.get('routes', {}).get('journeys', [])))
    third = sorted({m[0] for t in strings(D) for m in re.finditer(r"[^.]{0,40}\b(he|she|his|her|him|the owner|the owner's)\b[^.]{0,30}", t, re.I)})
    if third: print('THE PAGE SPEAKS TO ITS READER ("you"). Fix at the source:', *third[:12], sep='\n  ')
    open(S + 'panel.js', 'w').write('window.PANEL=' + json.dumps(D, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c') + ';\n')
    wall = Image.new('RGB', (1600, 304 * rows), c['bg'])
    for i, p in enumerate(pg):
        im = Image.open(f'p/{p}@2x.webp').convert('RGB'); im.save(f'{S}img/p-{p}.webp', quality=80, method=4); wall.paste(im.resize((160, round(im.height * 160 / im.width)), Image.LANCZOS).crop((0, 0, 160, 304)), (i % 10 * 160, i // 10 * 304))
    wall.save(S + 'img/wall.webp', quality=80); K = os.path.expanduser(c.get('kit_dir', '.')) + '/'
    cat = lambda fs, sep: sep.join(open(K + f).read() for f in fs)
    open(S + 'core.css', 'w').write(cat(c.get('css', []), '\n')); open(S + 'data.js', 'w').write(cat(c.get('data', []), '\n;')); open(S + 'kit.js', 'w').write(cat(c.get('kit', []), '\n;')); open(S + 'options.js', 'w').write('\n;'.join(open(f'options/{k}.js').read() for k in comps))
    open(S + 'live.html', 'w').write(f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width={W}"><title>Working option</title><link rel="stylesheet" href="core.css">{STAGE % dict(bg=c["bg"], w=W)}<style>html,body,#opt{{height:100%;overflow:hidden}}#opt>.root{{height:100%;overflow-y:auto}}</style></head><body><div id="opt"></div>\n{tags(["data.js", "kit.js"])}<script>' + open(HERE + '/scripts/stage.js').read() + '</script>' + tags(['options.js']) + "<script>const go=()=>{const[c,o]=location.hash.slice(1).split('/');show(o,c)};addEventListener('hashchange',go);go()</script></body></html>\n")
    t = open(HERE + '/scripts/page.html').read()
    for k, v in dict(title=c['title'], search=c.get('search', 'Design review storyboard: every screen with numbered points, and working redesigns of each component to try, pick and note.')).items(): t = t.replace('{{' + k + '}}', html.escape(v))
    open(S + 'index.html', 'w').write(t); fs = [f for f in glob.glob(S + '**/*', recursive=True) if os.path.isfile(f)]
    print(npt, 'points,', len(comps), 'components,', nop, 'options,', len(fs), 'files,', round(sum(map(os.path.getsize, fs)) / 1e6, 1), 'MB')
def strings(o):
    if isinstance(o, str): yield o
    for x in (o.values() if isinstance(o, dict) else o if isinstance(o, list) else ()): yield from strings(x)

if __name__ == '__main__':
    a = sys.argv[1:]; tag = 'A'
    if '--tag' in a: i = a.index('--tag'); tag = a[i + 1]; del a[i:i + 2]
    cmds = dict(init=init, pages=pages, findings=findings, split=split, verified=verified, bench=bench, vote=lambda: vote(a[1:], tag), tally=tally, today=today, site=site); cmds['tally-today'] = tally_today
    if not a or a[0] not in cmds: sys.exit(__doc__)
    cmds[a[0]]()
