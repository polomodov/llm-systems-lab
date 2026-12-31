function keyOf(row) {
  const [id, , price] = row;
  return [price, id];
}

function afterKey(row, key) {
  if (key === null) return true;
  const [, , price] = row;
  return price > key[0];
}

export function page(rows, after, limit) {
  const items = [];
  for (const row of rows) {
    if (!afterKey(row, after)) continue;
    items.push(row);
    if (items.length === limit) break;
  }
  const next = items.length === limit ? keyOf(items.at(-1)) : null;
  return { items, next };
}
