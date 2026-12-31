function shifted(index, at, delta) {
  if (index < at) return index;
  if (delta > 0) {
    return index === at ? index : index + delta;
  }
  if (index <= at - delta) return null;
  return index + delta;
}

export function reshape(cells, axis, at, delta) {
  const result = [];
  const dimension = axis === 'row' ? 0 : 1;
  for (const cell of cells) {
    const index = shifted(cell[dimension], at, delta);
    if (index === null) continue;
    const next = cell.slice();
    next[dimension] = index;
    result.push(next);
  }
  return result;
}
