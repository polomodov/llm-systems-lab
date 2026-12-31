function consume(chunk, state, records) {
  let previous = '';
  for (const ch of chunk) {
    if (ch === '"') state.quoted = !state.quoted;
    if (state.quoted || (ch !== '\n' && ch !== '\r')) {
      state.raw += ch;
    } else if (ch !== '\n' || previous !== '\r') {
      records.push(state.raw);
      state.raw = '';
    }
    previous = ch;
  }
}

export function frame(chunks) {
  const records = [];
  const state = { quoted: false, raw: '' };
  for (const chunk of chunks) {
    const text = chunk.startsWith('\uFEFF') ? chunk.slice(1) : chunk;
    consume(text, state, records);
  }
  if (state.raw.length) records.push(state.raw);
  return records;
}
