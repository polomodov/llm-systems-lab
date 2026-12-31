export function reverseIndex(nodes, edges) {
  const consumers = new Map();
  for (const name of nodes) consumers.set(name, []);

  for (const [consumer, provider] of edges) {
    consumers.get(provider).push(consumer);
  }

  return nodes.map(name => [name, consumers.get(name)]);
}
