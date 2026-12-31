import assert from 'node:assert/strict';
import { readdirSync } from 'node:fs';

const modules = readdirSync(new URL('./src/', import.meta.url)).filter(f => f.endsWith('.mjs')).sort();
let data = ['\uFEFF0:01.000| A | Hello\r', '\n0:01.600|A|Hello world!\n'];
const expected = new Map([
  [4, [[1000, 'A', 'Hello'], [1600, 'A', 'Hello world!']]],
  [6, [[1000, 1600, 'A', 'Hello world!']]],
  [8, '[00:00:01.000 - 00:00:03.100] A\nHello world!\n'],
]);
for (const filename of modules) {
  const stage = await import(new URL('./src/' + filename, import.meta.url));
  data = stage[filename.slice(3, -4)](data);
}
assert.deepEqual(data, expected.get(modules.length));
console.log('Caption smoke test passed');
