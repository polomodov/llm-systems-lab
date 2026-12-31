import { locate } from './locate.mjs';
import { cut } from './cut.mjs';

export function excerpt(runs, from, to) {
  const [first, start] = locate(runs, from);
  const [last, end] = locate(runs, to);
  const result = [];
  for (let i = first; i <= last && i < runs.length; i++) {
    const [style, text] = runs[i];
    const fragment = cut(text, i === first ? start : 0, i === last ? end : text.length);
    if (!fragment) continue;
    const previous = result.at(-1);
    if (previous?.[0] === style) previous[1] += fragment;
    else result.push([style, fragment]);
  }
  return result;
}
