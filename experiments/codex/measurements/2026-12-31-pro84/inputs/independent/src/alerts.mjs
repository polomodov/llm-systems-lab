export function alerts(readings, low, high) {
  return readings.filter(row => row[2] >= high).map(([t, id]) => [id, t, null]);
}
