export function compact(cues) {
  return cues.filter(([, , text]) => text.length > 0);
}
