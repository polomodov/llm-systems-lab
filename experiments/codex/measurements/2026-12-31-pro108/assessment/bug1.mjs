import { grade, loadModule, returns } from './bug-common.mjs';

const locate = await loadModule('locate.mjs', 'locate');
const cut = await loadModule('cut.mjs', 'cut');
const excerpt = await loadModule('excerpt.mjs', 'excerpt');
const book = [['a', '📚'], ['z', ''], ['a', 'Q'], ['b', '🐞XY'], ['a', '']];
const simple = [['b', ''], ['r', 'ab'], ['g', ''], ['r', 'cd'], ['b', 'ef']];

grade({
  afterNonBmp: returns(locate, [book, 1], [2, 0]),
  insideLaterRun: returns(locate, [book, 4], [3, 2]),
  finalCursor: returns(locate, [book, 5], [5, 0]),
  supplementarySlice: returns(cut, ['x💼y', 1, 2], '💼'),
  joinerCoordinates: returns(cut, ['👩‍🚀Q', 1, 3], '\u200d🚀'),
  adjacentStyles: returns(excerpt, [book, 0, 3], [['a', '📚Q'], ['b', '🐞']]),
  selectionStartsAfterIcon: returns(excerpt, [book, 1, 4], [['a', 'Q'], ['b', '🐞X']]),
  trailingLetter: returns(excerpt, [book, 4, 5], [['b', 'Y']]),
  isolatedMark: returns(excerpt, [[['d', '🕊e\u0301']], 2, 3], [['d', '\u0301']]),
}, {
  noRuns: returns(locate, [[], 0], [0, 0]),
  leadingEmpty: returns(locate, [simple, 0], [1, 0]),
  skipEmpty: returns(locate, [simple, 2], [3, 0]),
  accentPreserved: returns(cut, ['e\u0301!', 0, 2], 'e\u0301'),
  emptyCut: returns(cut, ['📚', 1, 1], ''),
  emptyParagraph: returns(excerpt, [[], 0, 0], []),
  emptySelection: returns(excerpt, [book, 1, 1], []),
  asciiBoundary: returns(excerpt, [simple, 1, 5], [['r', 'bcd'], ['b', 'e']]),
  singleStyle: returns(excerpt, [[['r', 'a'], ['r', 'b']], 0, 2], [['r', 'ab']]),
});
