export function holds(capacity, actions) {
  return capacity - actions.reduce((used, row) => used + row[2], 0);
}
