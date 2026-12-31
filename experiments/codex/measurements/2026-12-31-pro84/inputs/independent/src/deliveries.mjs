export function deliveries(windows, blocks, duration) {
  return windows.map(([start, end]) => [start, end - duration]);
}
