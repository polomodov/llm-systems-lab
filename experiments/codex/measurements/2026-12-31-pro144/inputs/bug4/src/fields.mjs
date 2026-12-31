function decode(raw) {
  if (!raw.startsWith('"')) return raw.trim();
  const text = raw.slice(1, -1);
  const escape = text.indexOf('""');
  if (escape === -1) return text;
  return text.slice(0, escape) + text.slice(escape + 1);
}

export function fields(record) {
  const result = [];
  let raw = '';
  let quoted = false;
  for (const ch of record) {
    if (ch === '"') quoted = !quoted;
    if (!quoted && ch === ',') {
      result.push(decode(raw));
      raw = '';
    } else {
      raw += ch;
    }
  }
  if (raw.length) result.push(decode(raw));
  return result;
}
