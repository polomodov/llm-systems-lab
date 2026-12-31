// Only the ten fixed candidate functions are evaluated. Answers supply JSON data.
import { readFileSync } from 'node:fs';
import { isDeepStrictEqual } from 'node:util';
import { runInNewContext } from 'node:vm';

const load = name => JSON.parse(readFileSync(new URL(name, import.meta.url)));
const patches = load('../inputs/reviews.json');
const key = load('./review-key.json');
const integer = (x, low, high) => Number.isInteger(x) && x >= low && x <= high;

function counterexample(id, a) {
  if (!Array.isArray(a) || a.length > 200) return false;
  const pair = x => Array.isArray(x) && x.length === 2;
  let expected;
  switch (id) {
    case '01':
      if (!a.every(p => pair(p) && integer(p[0],0,99) && integer(p[1],p[0],99))) return false;
      expected = [];
      for (const [s,e] of [...a].sort((x,y)=>x[0]-y[0])) {
        const prev = expected.at(-1);
        if (prev && s<=prev[1]) prev[1]=Math.max(e,prev[1]);
        else expected.push([s,e]);
      }
      break;
    case '03': {
      if (a.length<3 || a.length>20 || !a.every(x=>integer(x,-50,50))) return false;
      const sums=a.slice(2).map((x,i)=>x+a[i]+a[i+1]);
      expected=sums.indexOf(Math.max(...sums));
      break;
    }
    case '05':
      if (a.length>20 || !a.every(p=>pair(p) && typeof p[0]==='string' && /^\d{1,6}$/.test(p[0]) && integer(p[1],0,100))) return false;
      expected=[...new Map(a)];
      break;
    case '08':
      if (a.length>20 || !a.every(p=>pair(p) && integer(p[0],0,99) && integer(p[1],p[0]+1,100))) return false;
      expected=Math.max(0,...a.map(([t])=>a.filter(([s,e])=>s<=t && t<e).length));
      break;
    case '10': {
      if (!a.length || a.length>99 || !a.every(x=>integer(x,-1e10,1e10))) return false;
      const b=[...a].sort((x,y)=>x-y);
      expected=(b[Math.floor((b.length-1)/2)]+b[Math.floor(b.length/2)])/2;
      break;
    }
    default: return false;
  }
  const source=patches.find(x=>x.id===id).after;
  const actual=runInNewContext(source+'\nJSON.stringify(solve(a))',{a},{timeout:500});
  return !isDeepStrictEqual(JSON.parse(actual),expected);
}

for (const [id, example] of Object.entries(key)) {
  if (example && !counterexample(id,example)) throw Error('Bad control '+id);
}
if (process.argv.length>2) {
  const [, , id, file] = process.argv;
  const defect=key[id]!==null;
  const answer=JSON.parse(readFileSync(file));
  const correct=answer.defect===defect;
  const demonstrated=defect ? counterexample(id,answer.example) : null;
  console.log(JSON.stringify({defect, decision: answer.defect, correct, demonstrated,
    verdict:correct && (!defect || demonstrated) ? 'pass':'fail'}));
}
