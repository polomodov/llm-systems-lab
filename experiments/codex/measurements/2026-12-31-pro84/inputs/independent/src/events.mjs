export function events(rows) {
  return [...new Map(rows.map(row => [row[0], row])).values()];
}
