import { grade, loadModule, returns } from './bug-common.mjs';

const compact = await loadModule('compact.mjs', 'compact');
const apply = await loadModule('apply.mjs', 'apply');
const publish = await loadModule('publish.mjs', 'publish');
const base = [['b', true], ['a', 4]];
const mask = ['mask', 'b'];
const reset = ['inherit', 'b'];
const off = ['put', 'b', false];
const visible = ['put', 'b', 'yes'];
const silence = ['put', 'a', ''];

grade({
  independentMask: returns(compact, [[mask]], [mask]),
  maskReplacesPut: returns(compact, [[off, mask, silence]], [silence, mask]),
  hideParent: returns(apply, [base, [mask]], [['a', 4]]),
  keepFalse: returns(apply, [base, [off]], [['a', 4], ['b', false]]),
  emptyString: returns(apply, [[], [silence]], [['a', '']]),
  storedNull: returns(apply, [[], [['put', 'field', null]]], [['field', null]]),
  zeroOverride: returns(publish, [base, [[['put', 'a', 0]]]], [['a', 0], ['b', true]]),
  maskStaysHidden: returns(publish, [base, [[mask], [visible, reset]]], [['a', 4]]),
  reviseFalsy: returns(publish, [[], [[mask], [off], [visible, reset]]], [['b', false]]),
}, {
  noChanges: returns(compact, [[]], []),
  cancelledOverride: returns(compact, [[visible, mask, reset]], []),
  distinctCase: returns(compact, [[off, ['put', 'B', 7]]], [['put', 'B', 7], off]),
  finalOverride: returns(compact, [[visible, reset, off]], [off]),
  absentMask: returns(apply, [[], [mask]], []),
  existingNull: returns(apply, [[['x', null]], [visible]], [['b', 'yes'], ['x', null]]),
  restoreParent: returns(publish, [base, [[mask, reset]]], [['a', 4], ['b', true]]),
  noLayers: returns(publish, [base, []], [['a', 4], ['b', true]]),
  lexicographicKeys: returns(publish, [[], [[['put', '2', 5], ['put', '10', 6]]]], [['10', 6], ['2', 5]]),
});
