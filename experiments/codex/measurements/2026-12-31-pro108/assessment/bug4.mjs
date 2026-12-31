import { grade, loadModule, returns } from './bug-common.mjs';

const inspect = await loadModule('inspect.mjs', 'inspect');
const combine = await loadModule('combine.mjs', 'combine');
const report = await loadModule('report.mjs', 'report');

// Use single-character samples for concise fixtures with explicit run lengths.
const summary = (size, head, tail, peaks) => ({ size, head, tail, peaks });
const empty = summary(0, null, null, []);
const a = ['a', 1];
const aa = ['a', 2];
const aaa = ['a', 3];
const b = ['b', 1];
const c = ['c', 1];
const A = summary(1, a, a, [a]);
const AA = summary(2, aa, aa, [aa]);
const AB = summary(2, a, b, [a, b]);
const BA = summary(2, b, a, [a, b]);
const AAB = summary(3, aa, b, [aa, b]);
const BAA = summary(3, b, aa, [aa, b]);
const checkStream = (batches, peaks) => returns(report, [batches.map(batch => [...batch])], peaks);

grade({
  shortHead: returns(inspect, [[...'abaa']], summary(4, a, aa, [aa, b])),
  shortTail: returns(inspect, [[...'aaba']], summary(4, aa, a, [aa, b])),
  interiorBest: returns(inspect, [[...'abaaaca']], summary(7, a, a, [aaa, b, c])),
  bothUniform: returns(combine, [A, AA], summary(3, aaa, aaa, [aaa])),
  extendHead: returns(combine, [A, AAB], summary(4, aaa, b, [aaa, b])),
  extendTail: returns(combine, [BAA, A], summary(4, b, aaa, [aaa, b])),
  internalBridge: returns(combine, [BA, AAB], summary(5, b, b, [aaa, b])),
  gapless: checkStream(['ba', '', 'aa', '', 'abc'], [['a', 4], b, c]),
  repeatStatus: checkStream(['aaba', 'aa', 'c'], [aaa, b, c]),
  throughMany: checkStream(['a', 'a', 'a', 'a', 'a'], [['a', 5]]),
  twoBridges: checkStream(['aab', 'bbca', 'aa'], [aaa, ['b', 3], c]),
}, {
  emptyBatch: returns(inspect, [[]], empty),
  uniform: returns(inspect, [[...'aa']], AA),
  oneTransition: returns(inspect, [[...'baa']], BAA),
  emptyOnLeft: returns(combine, [empty, BA], BA),
  emptyOnRight: returns(combine, [AB, empty], AB),
  differentEdges: returns(combine, [AB, AAB], summary(5, a, b, [aa, b])),
  emptyStream: checkStream([], []),
  noSamples: checkStream(['', '', ''], []),
  existingLonger: checkStream(['aaaaba', 'ac'], [['a', 4], b, c]),
  mixedCase: checkStream(['z', 'D', 'a'], [['D', 1], a, ['z', 1]]),
});
