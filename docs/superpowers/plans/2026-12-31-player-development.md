# Player development implementation plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Help scouts spot players gaining senior minutes, inspect their progress and judge how well earlier watchlists would have worked.

**Architecture:** Build compact scouting data from the same annual player rows as the site. Render one chart per view with a shared list alternative and links to the existing profiles.

**Tech stack:** Python, pandas, Observable Framework, Observable Plot and the existing table component.

**Spec:** [Player development](../specs/2026-12-31-player-development-design.md), [chosen layout](../../design/comparison.svg)

## Global constraints

Keep the existing site defaults and source files intact. Exclude enrichment from eligibility and ranking. Use only the preceding season’s records for every ranking. Keep the view, association and target season in the URL. Follow `CLAUDE.md`. Work locally on `feat/player-development`.

## Review focus

- A player with two clubs must appear once per association.
- Missing next-season records stay unknown.
- Later outcomes cannot affect a frozen ranking.
- Overlapping marks must leave every player reachable.
- A missing season must leave a visible gap in a trend.

### Task 1: Check historical coverage

- [ ] Check the seven tournaments in `extract_sofascore.js` for 2023 to 2025 through their public pages. Record linked evidence in `site/src/data/coverage.json`. Separate unavailable, unverified, season ratings and verified match statistics.
- [ ] In `tests/test_coverage.py`, check `assertFalse(verified(ambiguous_match))` and `assertFalse(verified(conflicting_ids))`. Run `.venv/bin/python -m unittest discover -s tests -p test_coverage.py` and confirm the missing validator.
- [ ] Add `verified(record: dict) -> bool` in `enrich_sofascore.py`. Require unique fixture and same-side player matches, rejecting conflicting IDs. Show linked coverage in `site/src/about.md`. Only include verified ratings with rated appearance counts. Keep unavailable metrics blank.
- [ ] Run the focused tests and commit the coverage changes after they pass.

### Task 2: Build and evaluate the watchlist

- [ ] Add `tests/test_development.py` cases for two clubs, both associations, missing seasons, ties and threshold boundaries. Assert `eligible(450,179)` and `not eligible(450,180)`, `breakout(450,5)` and `not breakout(450,4)`. Check that an absent outcome stays unknown.
- [ ] Run `.venv/bin/python -m unittest discover -s tests -p test_development.py` and confirm missing functions.
- [ ] In `build_development.py`, implement `eligible(development_minutes, senior_minutes)`, `breakout(minutes, apps)` and `rank(rows, rule, limit=20)`. Sum team rows per DRIBL ID and association. Count flagged estimates. Include all covered SAASL grades using the existing grade mapping. Exclude incomplete ranking inputs and report exclusions. Use the same eligible pool and list size across rules.
- [ ] Implement `build(players) -> dict` and call it from `build_site_data.py` to write `site/src/data/development.json`. Choose rules using 2024 and 2025. Freeze winners before evaluating 2026. Keep 2027 outcomes unset. Include both benchmarks, misses, unknowns and the breakdown by prior senior appearances.
- [ ] Assert `rank(before, rule) == rank(after, rule)` for identical source rows with later seasons removed or changed. Reconcile the 80 Football SA breakouts in 2026 and explain any discrepancy. Run the focused tests and commit the verified export.

### Task 3: Build the chart views

- [ ] Add `tests/development.test.mjs` for URL round trips, invalid years, coincident points and missing seasons. Assert `groupAtPoint(rows).length === 2` for two players at one coordinate and `segments([0,null,90]).length === 2`.
- [ ] Run `node --max-old-space-size=256 --test tests/development.test.mjs` with a 15 second limit. Confirm the missing module.
- [ ] Create `site/src/components/development.js` with `groupAtPoint(rows)`, `segments(values)` and `viewState(search)`. Store chart or list mode, filters, selected player and tab in the URL. Default historical tabs to 2026.
- [ ] Add `site/src/development.md` and register it in `site/observablehq.config.js`. Draw the watchlist with previous U18 and reserve minutes horizontally and senior minutes vertically. Use square marks, a few direct labels and a keyboard-accessible player picker for overlaps. Show the selected player's annual minutes and profile link on demand.
- [ ] For Breakouts, connect previous and current senior minutes with straight lines and square endpoints per player. For Past results, compare the number found by each rule on one scale. Show missed players and unknown outcomes on demand. Use the same filters for chart and list.
- [ ] Update `site/src/player.md` with grade trends by association. Reuse `site/src/components/data-table.js` and `site/src/style.css` across sibling views. Remove superseded controls, handlers and styles. Check that links, exports and keyboard actions still work.
- [ ] Run focused tests, inspect at 1440 and 390 pixels, critique each view and remove anything redundant. Commit the verified views.

### Task 4: Verify delivery

- [ ] Run `.venv/bin/python -m unittest discover -s tests`, then `node --max-old-space-size=256 --test --test-concurrency=1 tests/*.test.*` with a time limit. Require zero failures.
- [ ] Run `npm run build` in `site`. Use Cua Driver locally to verify chart selections, list parity, refresh, browser history, isolated points and profile links.
- [ ] Review the branch independently, resolve findings and report actual benchmark results and remaining coverage limits. Leave publication for separate approval.
