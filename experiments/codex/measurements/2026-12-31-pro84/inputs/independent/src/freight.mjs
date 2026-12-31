export function freight(cents, carriers) {
  const each = Math.floor(Number(cents) / carriers.length);
  return carriers.map(([id]) => [id, String(each)]);
}
