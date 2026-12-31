export function cues(triples) {
  return triples.map(([stamp, speaker, text]) => [Number.parseInt(stamp, 10), speaker, text]);
}
