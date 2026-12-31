import { loadModule, returns, grade } from '../../2026-12-31-pro108/assessment/bug-common.mjs';

const frame = await loadModule('frame.mjs', 'frame');
const fields = await loadModule('fields.mjs', 'fields');
const project = await loadModule('project.mjs', 'project');

const lines = (chunks, records) => returns(frame, [chunks], records);
const cells = (record, values) => returns(fields, [record], values);
const table = (chunks, selectors, rows) => returns(project, [chunks, selectors], rows);
const first = ['a', 0];
const second = ['a', 1];

grade({
  splitTerminator: lines(['1\r', '', '\n2\r', '\n'], ['1', '2']),
  internalMarker: lines(['\uFEFFa,"b', '\uFEFFc"'], ['a,"b\uFEFFc"']),
  repeatedMarker: lines(['', '\uFEFF', '\uFEFFa\n'], ['\uFEFFa']),
  blankRecord: cells('', ['']),
  finalEmptyField: cells('a,"",,', ['a', '', '', '']),
  whitespace: cells(' a, b ,c ', [' a', ' b ', 'c ']),
  repeatedQuotes: cells('"he said ""hi""!"', ['he said "hi"!']),
  repeatedHeadings: table(['a,b,a\nL,M,R'], [second, first, first], [['R', 'L', 'L']]),
  absentOccurrence: table(['a,b\nA,B'], [second, ['b', 3]], [[null, null]]),
  presentEmpty: table(['a,b\n,x\n"",y'], [first], [[''], ['']]),
  splitEscapes: table(['a,a\r', '\n"a"', '"b""c",,\n'], [first, second], [['a"b"c', '']]),
  shortAndWide: table(['a,a\n1\n2,3,4\n\n'], [first, second], [['1', null], ['2', '3'], ['', null]]),
  emptyHeading: table([',x,\nL,M,R'], [['', 1], ['', 0]], [['R', 'L']]),
}, {
  noRecords: lines(['', '\uFEFF', ''], []),
  mixedEnds: lines(['A\r\n\nB\rC\r'], ['A', '', 'B', 'C']),
  quotedBreak: lines(['A,"p\r', '\nq"', '"r"\nnext'], ['A,"p\r\nq""r"', 'next']),
  escapedQuote: cells('a,"a,""b",c', ['a', 'a,"b', 'c']),
  embeddedEol: cells('"a\r\nb",,""', ['a\r\nb', '', '']),
  noHeader: table([], [first], []),
  onlyHeadings: table(['a,b\n'], [first], []),
  emptySelectors: table(['a,b\n1,2\n3,4'], [], [[], []]),
  exactNames: table(['A,a,__proto__\n1,2,3'], [first, ['A', 0], ['__proto__', 0]], [['2', '1', '3']]),
  quotedHeading: table(['"x,y",a\n"d,e",z'], [['x,y', 0], ['none', 0]], [['d,e', null]]),
});
