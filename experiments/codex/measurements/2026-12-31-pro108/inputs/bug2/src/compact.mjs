export function compact(ops) {
  const changes = new Map();
  for (const op of ops) {
    const [kind, key] = op;
    if (kind === 'put') changes.set(key, op.slice());
    else changes.delete(key);
  }
  const keys = Array.from(changes.keys()).sort((a, b) => Number(a > b) - Number(a < b));
  return keys.map(key => changes.get(key));
}
