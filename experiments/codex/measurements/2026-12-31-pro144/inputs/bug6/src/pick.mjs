function priority(a, b) {
  if (a[2] !== b[2]) return a[2] - b[2];
  if (a[0] === b[0]) return 0;
  return a[0] < b[0] ? -1 : 1;
}

export function pick(stock, day, product, quantity) {
  const updated = stock.map(row => row.slice());
  const available = updated.filter(row => row[1] === product && row[2] > day && row[3] > 0);
  available.sort(priority);

  const pulled = [];
  let short = quantity;
  for (const row of available) {
    if (short === 0) break;
    const count = Math.min(row[3], short);
    row[3] -= count;
    short -= count;
    pulled.push([row[0], count]);
  }
  return { stock: updated, pulled, short };
}
