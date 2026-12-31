import { grade, loadModule, returns } from './bug-common.mjs';

const toUtc = await loadModule('depart.mjs', 'toUtc');
const toLocal = await loadModule('arrive.mjs', 'toLocal');
const itinerary = await loadModule('itinerary.mjs', 'itinerary');

grade({
  priorUtcDay: returns(toUtc, [0, 0, 1], [-1, 1439]),
  utcAdvance: returns(toUtc, [-2, 720, -720], [-1, 0]),
  easternMidnight: returns(toUtc, [9, 0, 840], [8, 600]),
  westAtEpoch: returns(toLocal, [0, 0, -720], [-1, 720]),
  easternLateNight: returns(toLocal, [5, 1320, 345], [6, 225]),
  localAdvance: returns(toLocal, [-1, 600, 840], [0, 0]),
  westbound: returns(itinerary, [[1, 15, 345], [[0, -720]]], [[0, 390]]),
  eastbound: returns(itinerary, [[-1, 1320, -240], [[0, 0], [120, 840]]], [[0, 120], [0, 1080]]),
  twiceWest: returns(itinerary, [[0, 0, 840], [[0, -720], [120, -720]]], [[-2, 1320], [-1, 0]]),
  lateDestination: returns(itinerary, [[0, 90, 0], [[1350, -45], [120, -45]]], [[0, 1395], [1, 75]]),
}, {
  stillToday: returns(toUtc, [8, 345, 345], [8, 0]),
  noOffset: returns(toUtc, [-2, 0, 0], [-2, 0]),
  stillLocal: returns(toLocal, [9, 10, 330], [9, 340]),
  endOfDay: returns(toLocal, [5, 599, 840], [5, 1439]),
  noStations: returns(itinerary, [[5, 22, 60], []], []),
  negativeDate: returns(itinerary, [[-3, 30, 0], [[130, 60], [60, 0]]], [[-3, 220], [-3, 220]]),
  sameZone: returns(itinerary, [[4, 1439, 0], [[1, 0], [1441, 0]]], [[5, 0], [6, 1]]),
  longRide: returns(itinerary, [[5, 600, 60], [[10080, 120]]], [[12, 660]]),
  roundTrip: returns(itinerary, [[4, 40, 300], [[0, 300]]], [[4, 40]]),
});
