import test from "node:test";
import assert from "node:assert/strict";
import {selectedYear, playerLink} from "../site/src/components/seasons.js";

test("existing links default to 2026 and unavailable seasons cannot select a file", () => {
  assert.equal(selectedYear(""), 2026);
  assert.equal(selectedYear("?season=2024"), 2024);
  assert.equal(selectedYear("?season=2027"), 2026);
});

test("player and export links retain the team and season", () => {
  assert.equal(playerLink({player_id:"p", season:"Winter 2023"}), "./player?id=p&season=2023");
  assert.equal(playerLink({player_id:"p", team_id:"t", season:2023}), "./player?id=p&team=t&season=2023");
  assert.equal(playerLink({player_id:"p"}), "./player?id=p&season=2026");
});
