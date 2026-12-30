# Football SA and SAASL extraction plan

> **For agentic workers:** Use `executing-plans` or `subagent-driven-development` to work through the checklist.

**Goal:** Collect and validate eight sets of matches and player records across 2023–2026.

**Architecture:** Keep the two browser scripts and the Python merger. Give each association and season a separate directory under `output/`. Keep the existing combined 2026 files available to the scouting build.

**Tech stack:** Browser JavaScript, Node.js for offline tests and Python 3.

**Spec:** The approved first two steps cover Football SA men's SL1, SL2 and NPL, plus SAASL Home and Away (winter in 2023). Historical scouting, site filters, player comparisons and chat follow validation.

## Global constraints

Keep raw data out of Git. Use the matching DRIBL site for each association. Keep existing exports and the published site unchanged. Record counts and failures without player details.

## Review focus

Check that changing seasons clears cached player IDs, the wrong site stops extraction, missing competitions are visible, pagination cannot silently truncate results and incomplete merges leave previous files intact.

### Task 1: Separate browser runs

- [ ] In `tests/extract.test.js`, simulate both scripts with mock responses. Assert that all eight runs agree on tenant and season, retries retain state, switching runs clears state and IDs, and a wrong site fails before fetching.
- [ ] Test missing SL2, excluded competitions, a second results page and a repeating cursor. Run `node --test tests/extract.test.js` and confirm the unsafe cases fail.
- [ ] Update `extract_browser.js` and `extract_profiles.js` to expose `run` on both browser objects, reuse state only for the same run and check the site. Require each expected competition and stop on unfinished pagination. Use the current run's lineups for profile IDs.
- [ ] Run the same tests, check that all pass and commit the scripts and tests.

### Task 2: Validate files before saving

- [ ] Add `tests/test_merge.py` cases for mixed runs, missing slices, duplicate fixtures, missing match centres or lineups, incomplete profiles and valid legacy inputs. Assert that failed merges preserve the destination.
- [ ] Run `python3 -m unittest discover -s tests` and confirm the unsafe cases fail.
- [ ] Update `merge_dumps.py` to check run, tenant and season across parts, preserve the run label and validate coverage before replacing a file. Write tagged outputs to `output/<run>/raw.json` and `profiles.json`. Keep the legacy command for untagged files. Document both in `README.md`.
- [ ] Run the Python tests, confirm they pass and commit the merger, tests and instructions.

### Task 3: Collect and reconcile the eight datasets

- [ ] Start with `FSA_2026` and `SAASL_2026`. Compare fixture IDs against the existing 1,398 Football SA and 1,741 SAASL fixtures. Explain differences before accepting either run.
- [ ] Run `FSA_2025`, `SAASL_2025`, `FSA_2024`, `SAASL_2024`, `FSA_2023` and `SAASL_WINTER_2023`. Compare completed results with league records and account for finals separately.
- [ ] For each run, check both lineups and the match centre for each fixture. Compare profile, career and match keys with the run's player IDs. Report empty responses and unresolved errors separately.
- [ ] Report per-run counts and gaps. Run the full offline suite and check that the original data files and site remain unchanged.
