import test from "node:test";
import assert from "node:assert/strict";
import {filterValue, setFilter} from "../site/src/components/filters.js";

test("filter links retain other selections, explicit empty lists and false", () => {
  const q = new URLSearchParams("season=2025");
  setFilter(q, "grade", [], ["RES"]);
  setFilter(q, "gems", false, true);
  setFilter(q, "league", ["A & B"], ["A & B", "C"]);
  const saved = new URLSearchParams(q.toString());
  assert.deepEqual(filterValue(saved, "grade", ["RES"]), []);
  assert.deepEqual(filterValue(saved, "league", ["A & B","C"]), ["A & B"]);
  assert.equal(filterValue(saved, "gems", true), false);
  setFilter(q, "gems", true, true);
  assert.equal(q.has("gems"), false);
  assert.equal(q.get("season"), "2025");
});

test("reject invalid values and respect new league options", () => {
  const q = new URLSearchParams("role=bad&minutes=-1&grade=SEN&grade=RES");
  assert.equal(filterValue(q, "role", "All", ["All","GK"]), "All");
  assert.equal(filterValue(q,"minutes",450,[0,2000,10]),450);
  assert.deepEqual(filterValue(q,"grade",["RES"]),["RES"]);
});
