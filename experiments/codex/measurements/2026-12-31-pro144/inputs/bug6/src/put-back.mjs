function indexRows(rows) {
  const lookup = new Map();
  for (const row of rows) lookup.set(row[0], row);
  return lookup;
}

export function putBack(stock, pulled, quantity) {
  const updated = stock.map(row => row.slice());
  const byId = indexRows(updated);
  const retained = [];
  let rejected = quantity;

  for (const [lot, units] of pulled) {
    const restored = Math.min(rejected, units);
    byId.get(lot)[3] += restored;
    rejected -= restored;
    const rest = units - restored;
    if (rest) retained.push([lot, rest]);
  }

  return { stock: updated, pulled: retained, rejected };
}
