import { reverseIndex } from './index.mjs';
import { waves } from './waves.mjs';

function dependencies(nodes, edges, affected) {
  const waiting = new Map();
  for (const name of nodes) {
    if (affected.has(name)) waiting.set(name, new Set());
  }
  for (const [name, provider] of edges) {
    if (waiting.has(name) && waiting.has(provider)) {
      waiting.get(name).add(provider);
    }
  }
  return waiting;
}

function release(waiting, name) {
  waiting.delete(name);
  for (const providers of waiting.values()) providers.delete(name);
}

export function rebuild(nodes, edges, changed, barriers) {
  const index = reverseIndex(nodes, edges);
  const affected = new Set(waves(index, changed, barriers).flat());
  const waiting = dependencies(nodes, edges, affected);
  const groups = [];

  while (waiting.size) {
    const ready = Array.from(waiting).find(([, providers]) => !providers.size);
    if (!ready) {
      groups.push(Array.from(waiting.keys()));
      break;
    }
    const [name] = ready;
    groups.push([name]);
    release(waiting, name);
  }
  return groups;
}
