export function apply(parent, compiled) {
  const effective = new Map(parent);
  for (const [kind, key, value] of compiled) {
    if (kind === 'put' && value) effective.set(key, value);
  }
  return Array.from(effective.keys()).sort().map(key => [key, effective.get(key)]);
}
