export function overlap(cues) {
  return cues.filter((cue, i) => i === 0 || cues[i - 1][2] !== cue[2]);
}
