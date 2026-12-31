export function wrap(groups) {
  return groups.map(([start, end, speaker, text]) => [start, end, speaker, [text]]);
}
