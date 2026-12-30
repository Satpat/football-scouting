import test from "node:test";
import assert from "node:assert/strict";
import {viewState, groupAtPoint, segments, link} from "../site/src/components/development.js";

test("view and player survive a refresh; historical seasons stop at 2026", () => {
  const state = viewState("?view=results&association=SAASL&season=2024&mode=list&player=a%26b");
  assert.deepEqual(viewState(link(state)), state);
  assert.equal(viewState("?view=results&season=2027").season, 2026);
  assert.equal(viewState("?season=2022").season, 2027);
  assert.equal(viewState(link(state,{view:"watchlist"})).player, "");
});
test("retain coincident players and never bridge missing seasons", () => {
  const rows = [{development:450, senior:0}, {development:450, senior:0}, {development:600, senior:0}];
  assert.equal(groupAtPoint(rows, rows[0]).length, 2);
  assert.deepEqual(segments([0,null,90]), [[0],[2]]);
});
