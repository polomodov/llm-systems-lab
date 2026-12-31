export function render(captions) {
  return captions.map(([start, , speaker, lines]) => start + ' ' + speaker + ' ' + lines.join(' ')).join('\n');
}
