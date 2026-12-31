export function gates(tasks, complete) {
  return tasks.filter(([, needs]) => needs.every(id => complete.includes(id))).map(([id]) => id);
}
