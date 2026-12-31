export function apply(parent, compiled) {
  const effective = new Map(parent);
  for (const [kind, key, value] of compiled) {
    if (kind === 'put' && value) effective.set(key, value);
  }
  const keys = Array.from(effective.keys()).sort((a, b) => Number(a > b) - Number(a < b));
  return keys.map(key => [key, effective.get(key)]);
}
