export function costs(rates, orders) {
  const price = new Map(rates.map(([zone, time, cents]) => [zone, Number(cents)]));
  return orders.map(([zone, time, units]) => units * price.get(zone));
}
