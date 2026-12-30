# SA State League Scouting 2026

Player and team statistics for Football SA's **State League 1, State League 2 and NPL**, and the **SAASL** (Seniors, Reserves, Under 18s and finals), extracted from the DRIBL match centre and turned into a scouting workbook and an interactive site.

**Live site:** https://satpat.github.io/football-scouting/

New here? [ARCHITECTURE.md](ARCHITECTURE.md) explains how the pieces fit, what is generated, and how to ship a change.

## What is here

| Path | Purpose |
|---|---|
| `extract_browser.js` | Extraction script. DRIBL sits behind Cloudflare, so this runs inside a real browser tab on `fsa.dribl.com` (paste into the console; phases documented at the top of the file). Follows the cursor-paginated `results` endpoint and dumps match centres + lineups in chunks. |
| `extract_profiles.js` | Second browser script: member profiles (age, nationality, headshot, club colours), per-season careers and every match incl. cups for each player. |
| `merge_dumps.py` | Merges the chunked dumps into `output/dribl_raw_2026_v2.json` (and `-o output/dribl_profiles_2026.json` for the profile parts). |
| `download_crests.py` | Downloads the 32 club crests into `site/src/assets/crests/` and generates `site/src/components/crests.js`. |
| `build_scouting.py` | Builds every derived table (minutes, per-90 rates, game-state goals, on-pitch goal difference, clean sheets, votes, pathway, league-adjusted shortlist) → `output/dribl_scouting_2026.xlsx` and split JSON. `--check` runs reconciliation. |
| `build_site_data.py` | Exports compact CSV/JSON for the site into `site/src/data/`, including `labels.json` (friendly column names) — the only place column labels are defined. |
| `dribl_extract.py` | Local-Python equivalent of the browser extraction (currently blocked by Cloudflare). |
| `site/` | [Observable Framework](https://observablehq.com/framework/) project: Explorer (any-metric scatter with league/grade toggles and a SQL-backed match-by-match view), Shortlist, Player profile (FotMob-style, `player?id=…`), Teams & ladders, Ask the data (natural-language chat), About. |
| `chat-worker/` | Stateless Cloudflare Worker behind the **Ask the data** page: holds the OpenAI key, turns questions into DuckDB SQL. Deploys to Cloudflare, not Pages — see [chat-worker/README.md](chat-worker/README.md). |
| `SESSION_LOG.md` | Full working notes: API discovery, the `hash_id`/`match_hash_id` trap, pagination, what DRIBL does and doesn't record. |
| `CV_PIPELINE_ARCHITECTURE.md` | Complete architecture, mathematics, hardware acceleration (Apple Silicon MPS), and dependency documentation for the broadcast computer vision tracking & analytics engine. |
| `PIPELINE_HANDOFF.md` | Comprehensive operational handoff guide for running the video slicing, tracking, Hungarian roster attribution, and 90-minute match reporting. |

`output/` (raw dumps, workbook) is git-ignored; only the small site data files are committed.

## Refresh the data

```bash
# In the console at fsa.dribl.com or saasl.dribl.com, set window.DRIBL_RUN = 'FSA_2026'
# for the relevant association and year. Use SAASL_WINTER_2023 for SAASL in 2023.
# Paste extract_browser.js, run its phases and save the dumps before switching runs.
# Paste extract_profiles.js in the same tab. It takes player IDs from the lineups.
source .venv/bin/activate
python merge_dumps.py <match dump files...>
python merge_dumps.py <profile dump files...>
```

The merger checks the match files first, then checks the profiles against the saved lineups. It writes `output/<run>/raw.json` and `output/<run>/profiles.json`. Check the error and empty response counts before using a run.

Run `python build_site_data.py` after collecting all eight runs. The site loads one year of players and shortlist rows at a time. Chat uses separate Parquet files covering 2023–2026. Only 2026 has Sofascore data.

The December extract includes reviewed `profiles.partial.json` files for Football SA 2023–2025 and both `raw.partial.json` and `profiles.partial.json` for SAASL 2024. Complete files take precedence. Check the gaps on the About page before publishing.

The workbook still reads the combined 2026 files. Only use the following commands with the original untagged dumps:

```bash
python merge_dumps.py <match dump files...>
python merge_dumps.py <profile dump files...> -o output/dribl_profiles_2026.json
python build_scouting.py --check
python download_crests.py
```

Python deps: `pip install pandas openpyxl requests pyarrow duckdb`.

## Run the site locally

```bash
cd site && npm install && npm run dev
```

The **Ask the data** page also needs the chat Worker, in a second terminal:

```bash
cd chat-worker && npm install && npm run dev
```

Copy `chat-worker/.dev.vars.example` to `.dev.vars` first. Leaving `CHAT_MOCK="1"` in it
exercises the whole chat loop with **no OpenAI spend**; swap in a real `OPENAI_API_KEY` for
live answers. The page picks its endpoint by hostname, so no configuration is needed.

## Data caveats (short version)

DRIBL records who played, minutes (via subs), goals with penalty/own-goal flags, cards, captain/GK flags, a "borrowed from another team" flag and 3-2-1 votes. Member profiles add age, nationality and a season-by-season career. It records **no** assists, shots or positions. Under 18 leagues rarely record sub minutes, so U18 minutes are estimated and flagged. Everything is entered by club volunteers. See the site's *About* page.
