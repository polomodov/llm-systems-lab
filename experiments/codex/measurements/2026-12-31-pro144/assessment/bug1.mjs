import { loadModule, returns, grade } from '../../2026-12-31-pro108/assessment/bug-common.mjs';

const remaining = await loadModule('remaining.mjs', 'remaining');
const profile = await loadModule('profile.mjs', 'profile');
const openings = await loadModule('openings.mjs', 'openings');

const split = [['book', 'A', 0, 12, 4], ['cancel', 'A', 3, 5]];
const three = [...split, ['cancel', 'A', 7, 8]];
const release = [...three, ['cancel', 'A', 1, 10]];
const together = [['b', 2, 4, 3], ['a', 2, 6, 5]];
const steps = [['book', 'X', 2, 4, 1], ['book', 'Y', 3, 5, 2]];

grade({
  crossGap: returns(remaining, [[...split, ['cancel', 'A', 2, 6]]],
    [['A', 0, 2, 4], ['A', 6, 12, 4]]),
  removeWhole: returns(remaining, [[...three, ['cancel', 'A', -1, 13]]], []),
  throughThree: returns(remaining, [release], [['A', 0, 1, 4], ['A', 10, 12, 4]]),
  simultaneousStart: returns(profile, [together, 0, 7],
    [[0, 2, 0], [2, 4, 8], [4, 6, 5], [6, 7, 0]]),
  simultaneousEnd: returns(profile, [[['A', 1, 4, 1], ['B', 3, 4, 1]], 1, 8],
    [[1, 3, 1], [3, 4, 2], [4, 8, 0]]),
  clippedTails: returns(profile, [[['k', -10, 1, 5], ['q', -9, 4, 2]], 0, 3],
    [[0, 1, 7], [1, 3, 2]]),
  touchingLoads: returns(profile, [[['a', 0, 1, 2], ['b', 1, 4, 2]], 0, 5],
    [[0, 4, 2], [4, 5, 0]]),
  abuttingChange: returns(profile, [[['z', 1, 6, 1], ['a', -2, 1, 7]], -2, 6],
    [[-2, 1, 7], [1, 6, 1]]),
  minimum: returns(openings, [steps, 0, 6, 5, 2, 1], [[0, 6, 2]]),
  contiguous: returns(openings, [steps, 0, 6, 5, 2, 6], [[0, 6, 2]]),
  splitByCapacity: returns(openings, [steps, 0, 6, 4, 2, 3], [[0, 3, 3]]),
  afterRelease: returns(openings, [release, 0, 12, 4, 1, 6], [[1, 10, 4]]),
  clippedCapacity: returns(openings, [[['book', 'a', -5, 7, 2], ['book', 'b', -4, 8, 2]],
    1, 6, 4, 1, 1], []),
}, {
  threePieces: returns(remaining, [three], [['A', 0, 3, 4], ['A', 5, 7, 4], ['A', 8, 12, 4]]),
  opaqueNames: returns(remaining, [[['book', '2', 1, 2, 1], ['book', '10', 3, 4, 5]]],
    [['10', 3, 4, 5], ['2', 1, 2, 1]]),
  replaceAll: returns(remaining, [[...split, ['book', 'A', -1, 1, 7]]], [['A', -1, 1, 7]]),
  noOverlap: returns(remaining, [[['cancel', 'b', 0, 30], ...split, ['cancel', 'A', 3, 5]]],
    [['A', 0, 3, 4], ['A', 5, 12, 4]]),
  sparseWindow: returns(profile, [[], -1e12, -1e12 + 4096], [[-1e12, -1e12 + 4096, 0]]),
  isolated: returns(profile, [[['a', -4, 0, 1], ['z', 1, 3, 2], ['b', 5, 8, 9]], 0, 5],
    [[0, 1, 0], [1, 3, 2], [3, 5, 0]]),
  nested: returns(profile, [[['b', 1, 2, 3], ['c', -5, 8, 4]], 0, 3],
    [[0, 1, 4], [1, 2, 7], [2, 3, 4]]),
  fullWindow: returns(openings, [[], -9, 9, 5, 5, 18], [[-9, 9, 5]]),
  overloaded: returns(openings, [split, 0, 12, 3, 1, 2], [[3, 5, 3]]),
  shortIdle: returns(openings, [[], 0, 3, 8, 1, 4], []),
});
