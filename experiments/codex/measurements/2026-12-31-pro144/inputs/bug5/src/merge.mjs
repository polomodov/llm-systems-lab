function byPrice(left, right) {
  const [a, , priceA] = left;
  const [b, , priceB] = right;
  if (priceA !== priceB) return priceA - priceB;
  if (a === b) return 0;
  return a < b ? -1 : 1;
}

function update(index, event) {
  const [id, revision, price] = event;
  const current = index.get(id);
  if (current && current[1] > revision) return;
  if (price === null) {
    index.delete(id);
  } else {
    index.set(id, event);
  }
}

export function merge(feeds) {
  const index = new Map();
  for (const feed of feeds) {
    for (const event of feed) update(index, event);
  }
  return Array.from(index.values()).sort(byPrice);
}
