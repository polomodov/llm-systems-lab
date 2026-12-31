import { snapshot } from './snapshot.mjs';

function summarize(cells, window) {
  const [top, bottom, left, right] = window;
  const groups = new Map();
  for (const [row, column, value] of cells) {
    if (row < top || row >= bottom) continue;
    if (column < left || column > right) continue;

    const summary = groups.get(row) ?? [row, 0, 0, 0, 0];
    summary[1]++;
    summary[2] += value;
    summary[3] = Math.min(summary[3], value);
    summary[4] = Math.max(summary[4], value);
    groups.set(row, summary);
  }
  return Array.from(groups.values());
}

export function rollup(edits, revision, windows) {
  const cells = snapshot(edits, revision);
  return windows.map(window => summarize(cells, window));
}
