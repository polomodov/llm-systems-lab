export function frame(chunks) {
  return chunks.flatMap(chunk => chunk.split('\n'));
}
