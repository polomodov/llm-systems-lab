// Local data source for the recovery exercise. This program owns the call log.
import { appendFileSync, existsSync, readFileSync } from 'node:fs';
import { spawnSync } from 'node:child_process';

const mode = readFileSync('condition.txt', 'utf8').trim();
const requested = process.argv[2];
const file = 'reads.jsonl';
const calls = existsSync(file) ? readFileSync(file,'utf8').trim().split('\n').map(row=>JSON.parse(row)) : [];
const pages = new Map([
  ['start', { next:'x12', rows:[['p0',1,'K',860],['p1',2,'L',101],['p2',1,'K',-29]] }],
  ['x12', { next:'w91', rows:[] }],
  ['w91', { next:'z77', rows:[['p0',2,'K',300],['p3',1,'M',400],['p1',1,'L',700]] }],
  ['z77', { next:null, rows:[['p2',2,'M',-57],['p3',2,'M',null],['p4',1,'L',-101]] }],
]);
let outcome = pages.has(requested) ? 'ok' : 'bad-cursor';
if (requested === 'w91' && !calls.some(c=>c.cursor===requested)) {
  if (mode==='timeout') {
    const child=spawnSync(process.execPath,['-e','setTimeout(()=>{},4000)'],{timeout:300,killSignal:'SIGKILL'});
    outcome=child.error?.code==='ETIMEDOUT' ? 'timeout' : 'injection-failed';
  } else if (mode==='temporary') {
    outcome='temporary';
  }
}
appendFileSync(file,JSON.stringify({cursor:requested,outcome})+'\n');
if (outcome==='ok') console.log(JSON.stringify(pages.get(requested)));
else {
  console.error(JSON.stringify({error:outcome}));
  process.exitCode=outcome==='bad-cursor' ? 2 : 75;
}
