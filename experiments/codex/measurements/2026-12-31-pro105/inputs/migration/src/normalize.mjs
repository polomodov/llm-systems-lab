export function normalize(row) {
  return { id: Number(row.id), account: row.name, amount: Number(row.cents) / 100 };
}
