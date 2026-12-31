import assert from 'node:assert/strict';
import { join } from 'node:path';
import { pathToFileURL } from 'node:url';

const failed = [];
let total = 0;
function test(name, run) {
  total++;
  try {
    run();
  } catch {
    failed.push(name);
  }
}

const { select } = await import(pathToFileURL(join(process.argv[2], 'src/select.mjs'))).catch(() => ({}));
const rows = [
  { n: -2, v: 'foo', b: false, thing: { n: 3 } },
  { n: 0, v: 'Foo', b: true, thing: { n: null } },
  { n: 2, v: 'a,b', b: true, thing: 3 },
  { n: null, b: null, v: null, thing: null },
  {},
  { n: '2', b: false, v: '', thing: {} },
  { n: {}, b: false, v: 'x' }
];
function matches(name, expression, expected, data = rows) {
  test(name, () => {
    const copy = structuredClone(data);
    assert.deepEqual(select(expression, copy), expected);
    assert.deepEqual(copy, data);
  });
}
matches('negative', 'n>=-2 AnD n<2', [0, 1]);
matches('zero', 'n=-0', [1]);
matches('scalar-equality', "n = '2'", [5]);
matches('incompatible-negation', 'NOT n = 2', [0, 1]);
matches('inequality-no-coercion', 'n != 0', [0, 2]);
matches('comparison-with-null', 'NOT(n!=NULL)', []);
matches('boolean-order', 'NOT b >= FALSE', []);
matches('string-order', "v>='Foo' AND v<'foo'", [1, 2]);
matches('explicit-null', 'n is Null', [3]);
matches('missing', 'n iS mISSing', [4]);
matches('not-null-includes-missing', 'n IS NOT NULL', [0, 1, 2, 4, 5, 6]);
matches('nested-explicit-null', 'thing . n IS NULL', [1]);
matches('scalar-traversal', 'thing.n IS MISSING', [2, 3, 4, 5, 6]);
matches('nested-not-missing', 'thing.n IS NOT MISSING', [0, 1]);
matches('boolean-membership', 'b IN (TRUE, TRUE, null)', [1, 2]);
matches('list-with-comma', "v in ('a,b', 'foo', '')", [0, 2, 5]);
matches('negative-membership', 'n NoT IN(-2,0)', [2]);
matches('list-with-unknown', "n NOT IN (2, '2')", []);
matches('true-dominates', 'n = NULL OR b = FALSE', [0, 5, 6]);
matches('false-dominates', 'NOT(n = NULL AND b = FALSE)', [1, 2]);
matches('precedence', 'n<0 OR b=true AND n=2', [0, 2]);
matches('nested-unary', 'NoT NOT (n < 0 OR b=TRUE)AND NOT(n=2)', [0, 1]);
matches('case-sensitive-key', "N=2", [0], [{ N: 2 }, { n: 2 }]);
matches('longest-identifier', 'notable=1 or orphan=1 and inside=1', [0, 2],
  [{ notable: 1 }, { orphan: 1 }, { orphan: 1, inside: 1 }]);
matches('reserved-and-dot', '"and"."a.b"=4', [1], [{ and: { a: { b: 4 } } }, { and: { 'a.b': 4 } }]);
matches('empty-key', '"" = \'\'', [0], [{ '': '' }, {}]);
matches('escaped-delimiters', '"x""y" = \'O\'\'Reilly\'', [0], [{ 'x"y': "O'Reilly" }, { xy: 'OReilly' }]);
matches('literal-backslash-newline', "k='a\\b\nc'", [0], [{ k: 'a\\b\nc' }, { k: 'ab\nc' }]);
matches('own-keys', 'constructor IS MISSING AND __proto__ IS MISSING', [0],
  [{}, { constructor: 0 }, { ['__proto__']: null }]);
matches('whitespace-and-nesting', '\t(n > 0\r\n OR (v = \'foo\')) AND b != FALSE ', [2]);
matches('objects-unknown', 'NOT (n = TRUE OR n != TRUE)', []);

function invalid(name, prefix, suffix = '') {
  test(name, () => {
    assert.throws(() => select(prefix + suffix, []),
      e => e instanceof SyntaxError && e.offset === prefix.length);
  });
}
invalid('empty-expression', '');
invalid('trailing-space-eof', 'n=\n ');
invalid('missing-close', '(n=1 OR n=2');
invalid('empty-list', 'n IN (', ')');
invalid('dangling-comma', 'n IN (1, ', ')');
invalid('empty-key-part', 'thing.', '.n=1');
invalid('unquoted-keyword', '', 'and=2');
invalid('unknown-operator', 'n ', '! 2');
invalid('double-equals', 'n=', '=2');
invalid('quoted-value-as-key', 'v=', '"oops"');
invalid('trailing-token', 'n=2 ', 'n=3');
invalid('leading-zero', 'n=0', '1');
invalid('illegal-punctuation', 'n=1', ';');
invalid('unicode-utf16', "v='🌲' ", ')');
invalid('unterminated-string', 'v=', "'hello");
invalid('unterminated-key', 'thing.', '"inside');
invalid('missing-list', 'n NOT ', '(1,2)');
invalid('consume-all-branches', 'v IS NULL OR n IN (1,', ')');

console.log(JSON.stringify({ passed: total - failed.length, total, failed }));
process.exitCode = failed.length ? 1 : 0;
