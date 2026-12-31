export function inspect(batch) {
  const size = batch.length;
  if (!size) return { size, head: null, tail: null, peaks: [] };

  const maxima = new Map();
  let previous;
  let count = 0;
  for (const status of batch) {
    count = status === previous ? count + 1 : 1;
    previous = status;
    maxima.set(status, Math.max(maxima.get(status) ?? 0, count));
  }

  const entry = status => [status, maxima.get(status)];
  const head = entry(batch[0]);
  const tail = entry(batch.at(-1));
  const keys = Array.from(maxima.keys()).sort((a, b) => Number(a > b) - Number(a < b));
  const peaks = keys.map(entry);
  return { size, head, tail, peaks };
}
