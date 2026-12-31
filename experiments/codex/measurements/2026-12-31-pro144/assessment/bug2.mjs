import { loadModule, returns, grade } from '../../2026-12-31-pro108/assessment/bug-common.mjs';

const reverseIndex = await loadModule('index.mjs', 'reverseIndex');
const waves = await loadModule('waves.mjs', 'waves');
const rebuild = await loadModule('rebuild.mjs', 'rebuild');

const paths = [['s', ['t', 'x']], ['t', ['u']], ['x', ['y']], ['y', ['t']], ['u', []]];
const chain = [['a', ['b']], ['b', ['c']], ['c', []]];
const cycle = [['a', 'b'], ['b', 'a']];
const twoCycles = [...cycle, ['p', 'q'], ['q', 'p']];
const names = ['x', 'a', 'y', 'b', 's'];
const diamond = [['x', 'a'], ['x', 'b'], ['a', 's'], ['b', 's']];

grade({
  queueOrder: returns(reverseIndex, [['z', 'a', 's'], [['a', 's'], ['z', 's']]],
    [['z', []], ['a', []], ['s', ['z', 'a']]]),
  repeatedPair: returns(reverseIndex, [['p', 'q'], [['p', 'q'], ['p', 'q']]],
    [['p', []], ['q', ['p']]]),
  selfCopies: returns(reverseIndex, [['__proto__'], [['__proto__', '__proto__'], ['__proto__', '__proto__']]],
    [['__proto__', ['__proto__']]]),
  fewerEdges: returns(waves, [paths, ['s'], []], [['s'], ['t', 'x'], ['y', 'u']]),
  rootsTogether: returns(waves, [chain, ['b', 'a', 'a'], []], [['a', 'b'], ['c']]),
  explicitOverride: returns(waves, [chain, ['a', 'b'], ['b', 'b']], [['a', 'b'], ['c']]),
  directAfterBarrier: returns(waves, [paths, ['s'], ['u']], [['s'], ['t', 'x'], ['y']]),
  downstreamOfCycle: returns(rebuild, [['c', 'a', 'b'], [...cycle, ['c', 'b']], ['a'], []],
    [['a', 'b'], ['c']]),
  cyclePriority: returns(rebuild, [['a', 'solo', 'b'], cycle, ['solo', 'b'], []],
    [['a', 'b'], ['solo']]),
  separateCycles: returns(rebuild, [['q', 'a', 'p', 'b'], twoCycles, ['a', 'p'], []],
    [['q', 'p'], ['a', 'b']]),
  componentOrder: returns(rebuild, [['p', 'q', 'a', 'b'], [...twoCycles, ['p', 'b']], ['b'], []],
    [['a', 'b'], ['p', 'q']]),
  loopWithChild: returns(rebuild, [['a', 'b'], [['a', 'a'], ['b', 'a']], ['a'], []],
    [['a'], ['b']]),
  overriddenRoot: returns(rebuild, [names, diamond, ['a', 's'], ['a', 'b']], [['s'], ['a'], ['x']]),
}, {
  emptyIndex: returns(reverseIndex, [[], []], []),
  leafRows: returns(reverseIndex, [['c', 'a', 'b'], [['c', 'a']]],
    [['c', []], ['a', ['c']], ['b', []]]),
  emptyChanges: returns(waves, [paths, [], []], []),
  barrierCut: returns(waves, [chain, ['a'], ['b']], [['a']]),
  alternatePath: returns(waves, [paths, ['s'], ['x']], [['s'], ['t'], ['u']]),
  noDuplicateRoots: returns(waves, [chain, ['c', 'c'], []], [['c']]),
  unaffectedProvider: returns(rebuild, [names, diamond, ['a'], []], [['a'], ['x']]),
  chooseAgain: returns(rebuild, [names, diamond, ['s', 'y'], []],
    [['y'], ['s'], ['a'], ['b'], ['x']]),
  oneComponent: returns(rebuild, [['b', 'c', 'a'], cycle, ['a'], []], [['b', 'a']]),
  barrierBreaksCycle: returns(rebuild, [['b', 'a'], cycle, ['b'], ['a']], [['b']]),
  noRebuild: returns(rebuild, [[], [], [], []], []),
});
