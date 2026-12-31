export function bill(fragments, tariff) {
  return fragments.map(({ station, day, start, end }) => {
    const minutes = end - start;
    const blocks = Math.ceil(minutes / 15);
    return { station, day, minutes, blocks, charge: String(Number(tariff) * blocks) };
  });
}
