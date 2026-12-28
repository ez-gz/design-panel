#!/bin/bash
# Runs the whole pipeline on the toy app, with made-up answers in place of the agents. About a minute. Leaves nothing behind.
set -euo pipefail
S=$(cd "$(dirname "$0")/.." && pwd -P); T=$(mktemp -d); SRV=; trap '{ [ -n "$SRV" ] && kill $SRV && wait $SRV; } 2>/dev/null || true; rm -rf "$T"' EXIT
export PORT=${PORT:-$(python3 -c "import socket;s=socket.socket();s.bind(('127.0.0.1',0));print(s.getsockname()[1])")}
P() { python3 "$S/scripts/panel.py" "$@"; }
cp -R "$S/example/app" "$T/app"; mkdir "$T/run"; cd "$T/run"
P init; python3 - "$PORT" <<'PY'
import sys;s=open('panel.json').read();open('panel.json','w').write(s.replace('8791',sys.argv[1]))
PY
python3 "$S/scripts/serve.py" "$PORT" & SRV=$!
for _ in $(seq 40); do curl -sf -o /dev/null "http://127.0.0.1:$PORT/panel.json" && break; sleep .25; done
node "$S/scripts/capture.js"; P pages
python3 - <<'PY'
import json
f=lambda t,c,b,s='high',**k:dict(title=t,component=c,box=b,severity=s,why='Because it is.',fix='Change it.',**k)
w=lambda o,p:json.dump(o,open(p,'w'))
w({'pages':{'home':{'job':'j','glance':'g','keep':'The number','findings':[f('Total has no period','hero-number',[0,40,200,120])]},'history':{'job':'j','glance':'g','keep':'Rows','findings':[f('Rows look alike','day-row',[0,0,390,200],'low')]}}},'out/taste-all.json')
w({'journeys':[],'findings':[f('No way back','tab-bar',[0,0,390,60],page='history')],'structure':[]},'out/routes.json'); w({'kinds':[],'keep':[]},'out/same.json')
w({'total':'Bigger. Weak spot: none.','day-row':'Clearer. Weak spot: none.','tabs':'Simpler. Weak spot: none.'},'why.json')
for c,p in (('total','home'),('day-row','history'),('tabs','history')):
    o=''.join("OPT.add({component:'%s',id:'%s',name:'Idea %s',idea:'It is %s.',fixes:[],cost:'Nothing.',render(root,ctx){const b=document.createElement('button');b.textContent='%s '+DAYS[0]+' '+UNIT;b.style.fontSize='%dpx';b.onclick=()=>ctx.open('More',r=>DAYS.slice(0,3).forEach((d,i)=>row(r,d,i)));root.append(b)}});\n"%(c,i,i,i,i,20+10*n) for n,i in enumerate('abc'))
    open(f'options/{c}.js','w').write("(function(){\nOPT.now={page:'%s',box:[0,0,390,150]};\n%s})();\n"%(p,o))
PY
P findings; P split
python3 - <<'PY'
import glob,json
for f in glob.glob('verify/in*.json'):
    k=[dict(ids=[x['id']],component=x['owner'],bug=False,checked='seen',**{q:x[q] for q in ('page','severity','title','box','why','fix')}) for x in json.load(open(f))]
    json.dump({'points':k,'dropped':[]},open(f.replace('/in','/out'),'w'))
PY
P verified; P bench; node "$S/scripts/check.js" total day-row tabs
voters() { python3 - "$1" <<'PY'
import json,sys
rank={'now':0,'a':1,'c':2,'b':3}
for j,v in json.load(open(f'vote/key-{sys.argv[1]}.json')).items():
    json.dump([dict(id=s['id'],win=max(('left','right'),key=lambda x:rank[s[x]]),sure=True,why='clearer',flaw='') for s in v],open(f'vote/out-{sys.argv[1]}{j}.json','w'))
PY
}
P vote; voters A; P tally; P today; voters T; P tally-today; P site; node "$S/scripts/page-check.js"
python3 - <<'PY'
import json
v=json.load(open('votes.json')); assert [v[k]['pick'] for k in ('total','day-row','tabs')]==['b']*3, v
PY
echo "PASS: the whole pipeline works here"
