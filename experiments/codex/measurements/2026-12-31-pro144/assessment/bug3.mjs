import { loadModule, returns, grade } from '../../2026-12-31-pro108/assessment/bug-common.mjs';

const reshape = await loadModule('reshape.mjs', 'reshape');
const snapshot = await loadModule('snapshot.mjs', 'snapshot');
const rollup = await loadModule('rollup.mjs', 'rollup');

const block = [[1, 2, 6], [1, 4, 9], [2, 2, -2]];
const mixed = [['set', 1, 2, 4, 5], ['set', 1, 2, 5, -2], ['set', 4, 2, 6, 8]];
const repaint = [...mixed, ['copy', 5, 2, 3, 1, 3, 2, 4]];
const moved = [...mixed, ['reshape', 6, 'row', 0, -2], ['reshape', 6, 'column', 5, 2]];
const sparse = [['set', 2, 10, 3, -3], ['set', 2, 2, 5, 0], ['set', 2, 10, 2, -8]];

grade({
  rowAtInsertion: returns(reshape, [block, 'row', 1, 2], [[3, 2, 6], [3, 4, 9], [4, 2, -2]]),
  columnAtInsertion: returns(reshape, [block, 'column', 4, 1], [[1, 2, 6], [1, 5, 9], [2, 2, -2]]),
  rowAtGapEnd: returns(reshape, [block, 'row', 1, -1], [[1, 2, -2]]),
  columnAtGapEnd: returns(reshape, [block, 'column', 2, -2], [[1, 2, 9]]),
  replaceWithZero: returns(snapshot, [[...mixed, ['set', 6, 2, 5, 0]], 6],
    [[2, 4, 5], [2, 5, 0], [2, 6, 8]]),
  blankOverlay: returns(snapshot, [[...mixed, ['copy', 7, 8, 10, 1, 4096, 2, 5]], 7],
    [[2, 4, 5]]),
  overlapWithHoles: returns(snapshot, [repaint, 5], [[2, 5, 5], [2, 6, -2]]),
  sameRevisionMoves: returns(snapshot, [moved, 6], [[0, 4, 5], [0, 7, -2], [0, 8, 8]]),
  zeroAfterCopy: returns(snapshot, [[...sparse, ['copy', 2, 2, 5, 1, 1, 10, 3]], 2],
    [[2, 5, 0], [10, 2, -8], [10, 3, 0]]),
  rightBoundary: returns(rollup, [mixed, 4, [[2, 3, 4, 6]]], [[[2, 2, 3, -2, 5]]]),
  sameSign: returns(rollup, [mixed, 1, [[2, 3, 5, 9]]], [[[2, 1, -2, -2, -2]]]),
  emptyColumns: returns(rollup, [mixed, 1, [[0, 3, 4, 4]]], [[]]),
  sparseRows: returns(rollup, [sparse, 2, [[0, 512, 0, 512]]], [[[2, 1, 0, 0, 0], [10, 2, -11, -8, -3]]]),
  copiedSelection: returns(rollup, [repaint, 5, [[0, 4, 0, 10], [0, 4, 4, 5]]],
    [[[2, 2, 3, -2, 5]], []]),
  reshapedTotals: returns(rollup, [moved, 6, [[0, 1, 0, 9]]], [[[0, 3, 11, -2, 8]]]),
}, {
  emptyCells: returns(reshape, [[], 'row', 0, 4], []),
  gapOnly: returns(reshape, [block, 'column', 3, 2], [[1, 2, 6], [1, 6, 9], [2, 2, -2]]),
  truncate: returns(reshape, [block, 'row', 2, -5], [[1, 2, 6], [1, 4, 9]]),
  beforeHistory: returns(snapshot, [mixed, 0], []),
  inclusiveCutoff: returns(snapshot, [mixed, 1], [[2, 4, 5], [2, 5, -2]]),
  clearAndWrite: returns(snapshot, [[...mixed, ['set', 4, 2, 4, null], ['set', 4, 2, 6, 3]], 4],
    [[2, 5, -2], [2, 6, 3]]),
  fullOverlap: returns(snapshot, [[...mixed, ['copy', 8, 2, 4, 1, 2, 2, 5]], 8],
    [[2, 4, 5], [2, 5, 5], [2, 6, -2]]),
  emptyReport: returns(rollup, [mixed, 4, []], []),
  outsideRows: returns(rollup, [mixed, 4, [[0, 2, 4, 7], [3, 4, 4, 7]]], [[], []]),
  mixedSigns: returns(rollup, [mixed, 3, [[1, 4, 1, 7]]], [[[2, 2, 3, -2, 5]]]),
});
