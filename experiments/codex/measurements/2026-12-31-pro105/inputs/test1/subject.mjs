const valid = x => Number.isSafeInteger(x) && x >= 0;

export function allocate(cents, weights) {
  if (!valid(cents) || !Array.isArray(weights) || !weights.length || !weights.every(valid)) {
    throw new RangeError('Invalid payment');
  }
  const total = weights.reduce((sum, weight) => sum + BigInt(weight), 0n);
  if (total === 0n) throw new RangeError('No recipient');
  const numerators = weights.map(weight => BigInt(cents) * BigInt(weight));
  const shares = numerators.map(n => Number(n / total));
  const left = cents - shares.reduce((sum, amount) => sum + amount, 0);
  const rank = numerators.map((n, i) => ({ i, remainder: n % total }));
  rank.sort((a, b) => Number(b.remainder - a.remainder) || a.i - b.i);
  for (let j = 0; j < left; j++) shares[rank[j].i]++;
  return shares;
}
