import { pick } from './pick.mjs';
import { putBack } from './put-back.mjs';

export function simulate(stock, events) {
  const orders = new Map();
  const log = [];
  let rows = stock;

  for (const event of events) {
    const [day, action, order] = event;
    if (action === 'ship') {
      const result = pick(rows, day, event[3], event[4]);
      rows = result.stock;
      orders.set(order, result.pulled);
      log.push([order, result.short]);
    } else {
      const pulled = orders.get(order) ?? [];
      const result = putBack(rows, pulled, event[3]);
      rows = result.stock;
      log.push([order, result.rejected]);
    }
  }
  const outstanding = Array.from(orders).filter(([, pulled]) => pulled.length > 0);
  return { stock: rows, log, outstanding };
}
