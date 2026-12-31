import { compact } from './compact.mjs';
import { apply } from './apply.mjs';

export function publish(base, layers) {
  let result = apply(base, []);
  for (const layer of layers) result = apply(result, compact(layer));
  return result;
}
