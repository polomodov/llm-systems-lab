import { loadModule, returns, grade } from '../../2026-12-31-pro108/assessment/bug-common.mjs';

const merge = await loadModule('merge.mjs', 'merge');
const page = await loadModule('page.mjs', 'page');
const browse = await loadModule('browse.mjs', 'browse');
const a = ['A', 1, 5];
const b = ['B', 2, 5];
const c = ['C', 3, 8];
const d = ['D', 4, 10];
const zero = ['free', 0, 0];
const retired = ['A', 3, null];
const latest = ['A', 4, 1];
const shelf = [a, b, c, d];

function slice(rows, after, limit, items, next = null) {
  return returns(page, [rows, after, limit], { items, next });
}

function request(feeds, at, limit, incoming, items, cursor = null) {
  return returns(browse, [feeds, at, limit, incoming], { items, cursor });
}

grade({
  deletionThenOlder: returns(merge, [[[retired], [a, b]]], [b]),
  deletionTies: returns(merge, [[[retired, ['A', 3, 4]], [c]]], [c]),
  staleAfterDelete: returns(merge, [[[a, retired], [], [a]]], []),
  samePrice: slice(shelf, [5, 'A'], 2, [b, c], [8, 'C']),
  missingKey: slice(shelf, [5, 'AB'], 9, [b, c, d]),
  lastFullPage: slice(shelf, [7, 'z'], 2, [c, d]),
  exactFit: slice([zero], null, 1, [zero]),
  futurePrice: request([[a, b, latest]], 2, 5, null, [a, b]),
  futureDeletion: request([[a], [retired, c]], 1, 5, null, [a]),
  snapshotRetained: request([[zero, a, c, d]], 4, 4, [1, 0, 'free'], [a]),
  outgoingSnapshot: request([[zero, a, c, d]], 8, 1, [4, 0, 'free'], [a], [4, 5, 'A']),
  zeroSnapshot: request([[zero, a, c]], 7, 5, [0, 0, 'free'], []),
  tieOnLastPage: request([[a, b, c, d]], 4, 3, [4, 5, 'A'], [b, c, d]),
}, {
  emptyFeeds: returns(merge, [[[], []]], []),
  mixedOrder: returns(merge, [[[d, c, b], [a, zero]]], [zero, a, b, c, d]),
  newestLive: returns(merge, [[[latest, retired], [a]]], [latest]),
  laterValue: returns(merge, [[[a, b], [['A', 1, 9]]]], [b, ['A', 1, 9]]),
  orderById: returns(merge, [[[['2', 1, 4], ['10', 1, 4]]]], [['10', 1, 4], ['2', 1, 4]]),
  endOfList: slice(shelf, [10, 'E'], 1, []),
  firstPage: slice(shelf, null, 2, [a, b], [5, 'B']),
  noHistory: request([], 0, 1, null, []),
  boundaryRevision: request([[a, b, c, d]], 3, 5, null, [a, b, c]),
  deleteThenRestore: request([[a, retired, latest], [zero]], 4, 1, null, [zero], [4, 0, 'free']),
});
