export function settle(items) {
  const byAccount = new Map();
  for (const { account, amount } of items) {
    byAccount.set(account, (byAccount.get(account) || 0) + amount);
  }
  return Array.from(byAccount, ([account, total]) => ({ account, total }));
}
