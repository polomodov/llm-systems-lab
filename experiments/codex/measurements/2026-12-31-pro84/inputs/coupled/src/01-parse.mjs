export function parse(row) {
  return { id: String(row.ticket), rev: 0, station: row.machine,
    kind: row.action, start: row.from, end: row.until };
}
