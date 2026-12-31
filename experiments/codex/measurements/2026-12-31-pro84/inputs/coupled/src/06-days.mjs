export function days(pieces) {
  return pieces.map(piece => ({ ...piece, day: 0 }));
}
