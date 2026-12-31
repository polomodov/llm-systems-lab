export function combine(left, right) {
  if (!left.size) return right;
  if (!right.size) return left;

  const maxima = new Map(left.peaks);
  for (const [status, count] of right.peaks) {
    maxima.set(status, Math.max(maxima.get(status) ?? 0, count));
  }
  const keys = Array.from(maxima.keys()).sort((a, b) => Number(a > b) - Number(a < b));
  const peaks = keys.map(status => [status, maxima.get(status)]);
  return { size: left.size + right.size, head: left.head, tail: right.tail, peaks };
}
