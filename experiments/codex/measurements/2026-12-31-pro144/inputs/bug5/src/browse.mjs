import { merge } from './merge.mjs';
import { page } from './page.mjs';

function visibleAt(feeds, revision) {
  const rows = merge(feeds);
  return rows.filter(row => row[1] <= revision);
}

export function browse(feeds, at, limit, cursor) {
  const after = cursor ? cursor.slice(1) : null;
  const rows = visibleAt(feeds, at);
  const { items, next } = page(rows, after, limit);
  return {
    items,
    cursor: next ? [at, ...next] : null,
  };
}
