// finds Playwright and a Chromium that are already on this machine (PLAYWRIGHT and CHROMIUM override)
const fs=require('fs'),os=require('os'),path=require('path');
const tryAll=l=>{for(const m of l)try{return require(m)}catch{}throw Error('no Playwright found: run npm install in the skill folder, or set PLAYWRIGHT=/path/to/playwright-core')};
exports.pw=tryAll([process.env.PLAYWRIGHT,'playwright-core','playwright'].filter(Boolean));
const root=path.join(os.homedir(),'Library/Caches/ms-playwright'),num=d=>+d.split('-').pop();
const shells=fs.existsSync(root)?fs.readdirSync(root).filter(d=>/^chromium_headless_shell-\d+$/.test(d)).sort((a,b)=>num(b)-num(a)).flatMap(d=>fs.readdirSync(path.join(root,d)).map(x=>path.join(root,d,x,'chrome-headless-shell'))).filter(f=>fs.existsSync(f)):[];
exports.launch=()=>exports.pw.chromium.launch(process.env.CHROMIUM||shells[0]?{executablePath:process.env.CHROMIUM||shells[0]}:{});
exports.base='http://127.0.0.1:'+(process.env.PORT||8791);
