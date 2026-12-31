import { reshape } from './reshape.mjs';

function key(row, column) {
  return row + ',' + column;
}

function sortedCells(sheet) {
  return Array.from(sheet.values()).sort(([a, b], [c, d]) => a - c || b - d);
}

function write(sheet, row, column, value) {
  const id = key(row, column);
  if (value) sheet.set(id, [row, column, value]);
  else sheet.delete(id);
}

function copy(sheet, row, column, height, width, destRow, destColumn) {
  const before = sortedCells(sheet);
  for (const [r, c, value] of before) {
    if (r < row || r >= row + height) continue;
    if (c < column || c >= column + width) continue;
    write(sheet, destRow + r - row, destColumn + c - column, value);
  }
}

export function snapshot(edits, revision) {
  const sheet = new Map();
  for (const [action, time, ...args] of edits) {
    if (time > revision) break;
    if (action === 'set') {
      write(sheet, ...args);
    } else if (action === 'copy') {
      copy(sheet, ...args);
    } else {
      const cells = reshape(sortedCells(sheet), ...args);
      sheet.clear();
      for (const cell of cells) write(sheet, ...cell);
    }
  }
  return sortedCells(sheet);
}
