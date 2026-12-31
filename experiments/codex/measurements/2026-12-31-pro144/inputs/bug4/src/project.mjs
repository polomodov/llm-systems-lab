import { frame } from './frame.mjs';
import { fields } from './fields.mjs';

function locate(headings, selectors) {
  const index = new Map();
  for (const [position, name] of headings.entries()) {
    index.set(name, position);
  }
  return selectors.map(([name]) => index.get(name));
}

export function project(chunks, selectors) {
  const records = frame(chunks);
  if (!records.length) return [];
  const positions = locate(fields(records[0]), selectors);
  const output = [];
  for (const record of records.slice(1)) {
    const row = fields(record);
    output.push(positions.map(i => row[i] || null));
  }
  return output;
}
