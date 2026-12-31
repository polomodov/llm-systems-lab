export function compact(ops) {
  const changes = new Map();
  for (const op of ops) {
    const [kind, key] = op;
    if (kind === 'put') changes.set(key, op.slice());
    else changes.delete(key);
  }
  return Array.from(changes.keys()).sort().map(key => changes.get(key));
}
