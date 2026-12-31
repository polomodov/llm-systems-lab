export function replay(capacity, operations) {
  const cache = new Map();
  const reads = [];
  for (const [time, action, key, value, ttl] of operations) {
    for (const [id, row] of cache) {
      if (row.expires <= time) cache.delete(id);
    }
    const previous = cache.get(key);
    cache.delete(key);
    if (action === 'get') {
      reads.push(previous?.value ?? null);
      if (previous) cache.set(key, previous);
    } else if (action === 'put' && ttl > 0) {
      cache.set(key, { value, expires: time + ttl });
      if (cache.size > capacity) cache.delete(cache.keys().next().value);
    }
  }
  return { reads, keys: [...cache.keys()] };
}
