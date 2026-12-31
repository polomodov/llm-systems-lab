export function toCsv(groups) {
  return ['account,total', ...groups.map(group => [group.account, group.total].join(','))].join('\n');
}
