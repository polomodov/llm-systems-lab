export function subtract(windows) {
  return windows.filter(w => w.kind === 'use').map(({ station, start, end }) => ({ station, start, end }));
}
