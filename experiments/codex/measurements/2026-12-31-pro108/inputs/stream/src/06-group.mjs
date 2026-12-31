export function group(cues) {
  return cues.map(([time, speaker, text]) => [time, time, speaker, text]);
}
