import assert from 'node:assert/strict';
import { alerts } from './src/alerts.mjs';
import { bins } from './src/bins.mjs';
import { costs } from './src/costs.mjs';
import { deliveries } from './src/deliveries.mjs';
import { events } from './src/events.mjs';
import { freight } from './src/freight.mjs';
import { gates } from './src/gates.mjs';
import { holds } from './src/holds.mjs';

const dashboard = {
  alarms: alerts([[4, 'C', 1], [2, 'C', 9]], 2, 8),
  pack: bins([['R', 4], ['S', 5]], 10),
  bill: costs([['E', 3, '123']], [['E', 2, 1], ['E', 3, 2]]),
  starts: deliveries([[0, 9]], [[3, 5]], 3),
  parcels: events([['A', 2, null], ['A', 1, 'ready']]),
  shares: freight('5', [['B', '1'], ['A', '1']]),
  queue: gates([['out', ['in']], ['in', []]], []),
  stock: holds(4, [[0, 'T', 4, 1], [1, 'S', 3, 4]]),
};
assert.deepEqual(dashboard, {
  alarms: [['C', 2, 4]],
  pack: { loads: [{ ids: ['S', 'R'], free: 1 }], rejected: [] },
  bill: { totals: [['E', 1, '246']], unpriced: [0] },
  starts: [[0, 0], [5, 6]],
  parcels: { active: [], deleted: ['A'], conflicts: [] },
  shares: [['B', '2'], ['A', '3']],
  queue: { waves: [['in'], ['out']], blocked: [] },
  stock: { live: [['S', 3, 5]], rejected: [], free: 1 },
});
console.log('Dashboard passed');
