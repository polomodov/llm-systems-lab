import { loadModule, returns, grade } from '../../2026-12-31-pro108/assessment/bug-common.mjs';

const pick = await loadModule('pick.mjs', 'pick');
const putBack = await loadModule('put-back.mjs', 'putBack');
const simulate = await loadModule('simulate.mjs', 'simulate');

const x = n => ['x', 'lime', 3, n];
const y = n => ['y', 'lime', 7, n];
const z = n => ['z', 'lime', 7, n];
const pear = n => ['p', 'pear', 2, n];
const ship = (day, id, n) => [day, 'ship', id, 'lime', n];
const back = (day, id, n) => [day, 'return', id, n];

function issue(rows, day, n, stock, pulled, short = 0) {
  return returns(pick, [rows, day, 'lime', n], { stock, pulled, short });
}

function restore(rows, order, n, stock, pulled, rejected = 0) {
  return returns(putBack, [rows, order, n], { stock, pulled, rejected });
}

function scenario(rows, events, stock, log, outstanding = []) {
  return returns(simulate, [rows, events], { stock, log, outstanding });
}

grade({
  finalDay: issue([x(2)], 3, 3, [x(0)], [['x', 2]], 1),
  dayZero: issue([['a', 'lime', 0, 1]], 0, 1, [['a', 'lime', 0, 0]], [['a', 1]]),
  arrivalOrder: issue([z(3), y(2)], 4, 4, [z(0), y(1)], [['z', 3], ['y', 1]]),
  expiryBeforeArrival: issue([z(1), x(1), y(2)], 1, 2, [z(0), x(0), y(2)], [['x', 1], ['z', 1]]),
  lastOutFirst: restore([x(0), y(1)], [['x', 2], ['y', 2]], 1, [x(0), y(2)], [['x', 2], ['y', 1]]),
  reverseAcrossLots: restore([y(1), z(0), x(0)], [['x', 2], ['z', 2], ['y', 1]], 4,
    [y(2), z(2), x(1)], [['x', 1]]),
  wholeLastLot: restore([x(0), y(0)], [['x', 1], ['y', 3]], 3, [x(0), y(3)], [['x', 1]]),
  partialReturn: scenario([x(4)], [ship(1, 'a', 5), back(2, 'a', 1)],
    [x(1)], [['a', 1], ['a', 0]], [['a', [['x', 3]]]]),
  noSecondRefund: scenario([x(1)], [ship(1, 'b', 1), back(1, 'b', 1), back(2, 'b', 2)],
    [x(1)], [['b', 0], ['b', 0], ['b', 2]]),
  independentOrders: scenario([y(6)], [ship(1, 'u', 4), ship(1, 'v', 2), back(2, 'v', 3)],
    [y(2)], [['u', 0], ['v', 0], ['v', 1]], [['u', [['y', 4]]]]),
  sameDayRestock: scenario([x(2)], [ship(2, 'a', 2), back(3, 'a', 2), ship(3, 'b', 3)],
    [x(0)], [['a', 0], ['a', 0], ['b', 1]], [['b', [['x', 2]]]]),
  expiredReturn: scenario([x(3), y(1)], [ship(1, 'a', 3), back(4, 'a', 1), ship(4, 'b', 2)],
    [x(1), y(0)], [['a', 0], ['a', 0], ['b', 1]], [['a', [['x', 2]]], ['b', [['y', 1]]]]),
  repeatedAcrossLots: scenario([x(2), y(3)], [ship(1, 'c', 4), back(2, 'c', 1), back(4, 'c', 2)],
    [x(1), y(3)], [['c', 0], ['c', 0], ['c', 0]], [['c', [['x', 1]]]]),
}, {
  zeroRequested: issue([x(2)], 0, 0, [x(2)], []),
  onlyExpired: issue([x(2), y(0)], 4, 2, [x(2), y(0)], [], 2),
  productFilter: issue([pear(4), y(1)], 1, 4, [pear(4), y(0)], [['y', 1]], 3),
  priorityAndOrder: issue([y(3), x(2)], 0, 3, [y(2), x(0)], [['x', 2], ['y', 1]]),
  noUnits: restore([x(1)], [], 3, [x(1)], [], 3),
  excessReturn: restore([x(0), y(2)], [['x', 2], ['y', 1]], 5, [x(2), y(3)], [], 2),
  noReturn: restore([x(1), y(0)], [['x', 1], ['y', 3]], 0, [x(1), y(0)], [['x', 1], ['y', 3]]),
  noEvents: scenario([pear(1)], [], [pear(1)], []),
  unknownOrder: scenario([], [back(1, 'absent', 2), ship(1, 'c', 3)], [], [['absent', 2], ['c', 3]]),
  opaqueOrders: scenario([x(3)], [ship(0, 'z', 1), ship(1, '__proto__', 3)],
    [x(0)], [['z', 0], ['__proto__', 1]], [['z', [['x', 1]]], ['__proto__', [['x', 2]]]]),
});
