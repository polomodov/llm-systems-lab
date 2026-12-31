export function locate(runs, cursor) {
  let offset = cursor;
  for (const [index, [, text]] of runs.entries()) {
    const width = text.length;
    if (offset < width) return [index, offset];
    offset -= width;
  }
  return [runs.length, 0];
}
