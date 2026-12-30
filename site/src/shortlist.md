---
title: Player shortlist
toc: false
---

# Player shortlist

```js
import {fmt, shortHeaders, formats, shortLeagueOnly, GRADES, withTooltip} from "./components/labels.js";
import {controls} from "./components/filters.js";
const input = controls(Inputs);
import {dataTable} from "./components/data-table.js";
import {loadShortlist, year, leagues, seasonNav} from "./components/season-data.js";
import {playerLink} from "./components/seasons.js";
const shortlist = await loadShortlist();
```

${seasonNav()}


<div class="section">
  <div>

```js
const role = view(input("role","radio","Role",["Outfield","GK"],"Outfield"));
const gemsOnly = view(withTooltip(input("gems","toggle","Hidden gems",[],true),"Reserve or U18 players with no senior minutes."));
const emergingOnly = year===2026 && view(withTooltip(input("emerging","toggle","Emerging seniors",[],false),"Young senior NPL players with a rating of 7 or at least 0.4 expected goals and assists per 90 minutes."));
const undervaluedOnly = year===2026 && view(withTooltip(input("undervalued","toggle","Undervalued players",[],false),"Bottom-half NPL teams, at least 450 minutes and 60% duels won or 80% pass completion."));
```
  </div>
  <div>

```js
const allowSofaRank = year === 2026 && (!gemsOnly || emergingOnly || undervaluedOnly);
const sortOptions = allowSofaRank ? ["Gem score", "Sofascore rating", "xG / 90"] : ["Gem score"];
const sortBy = allowSofaRank ? view(input("rank","select","Rank by",sortOptions,"Gem score")) : "Gem score";
```
  </div>
</div>

<details>
<summary>More filters</summary>
<div class="section">
  <div>

```js
const divisions = ["SL1","SL2","NPL","SAASL"];
const division = view(input("division","checkbox","Division",divisions,divisions));
const gradeSel = view(input("grade","checkbox","Grade",GRADES,[...GRADES.values()]));
```
  </div>
  <div>

```js
const leagueChoices = new Map(leagues.filter((l) => !l.is_finals && division.includes(l.division) && gradeSel.includes(l.grade)).map((l) => [l.short, l.league]));
const leagueSel = view(input("league","select","Leagues",leagueChoices,[...leagueChoices.values()],{multiple:true,size:Math.min(leagueChoices.size,8)||1}));
```
  </div>
  <div>

```js
const clubs = ["(all)", ...new Set(shortlist.map((d) => d.club).sort())];
const club = view(input("club","select","Club",clubs,"(all)"));
```
  </div>
</div>
</details>

```js
const matchesArchetype = (d) => {
  const anyActive = gemsOnly || emergingOnly || undervaluedOnly;
  if (!anyActive) return true;
  return (gemsOnly && d.hidden_gem) ||
         (emergingOnly && d.emerging_senior) ||
         (undervaluedOnly && d.undervalued_performer);
};

const sortKey = sortBy === "Sofascore rating" ? "sofascore_rating" : sortBy === "xG / 90" ? "xg_p90" : "gem_score";
const rows = shortlist.filter((d) => d.role === role && division.includes(d.division) && gradeSel.includes(d.grade) && leagueSel.includes(d.league) &&
  matchesArchetype(d) && (club === "(all)" || d.club === club) &&
  (sortKey === "gem_score" || (d[sortKey] != null && d[sortKey] > 0)))
  .sort((a, b) => d3.descending(a[sortKey] ?? -999, b[sortKey] ?? -999)).map((d, i) => ({...d, shown_rank: i + 1}));
```

```js
const showSofa = (!gemsOnly || emergingOnly || undervaluedOnly) && rows.some((d) => d.sofascore_rating != null || d.xg_p90 != null);
const hasMarketValue = showSofa && rows.some((d) => d.market_value_eur != null);
// Logical order, matching the player-detail card's own hierarchy: identity → score →
// playing time → core output → advanced (Sofascore) → on-pitch impact → recognition → context.
const outfieldCols = [
  "shown_rank", "player_name", "club", "league", "grade", "age", "gem_score",
  "apps", "minutes",
  "npg_per90", "team_goal_share_pct", "goals_go_ahead", "goals_winner",
  ...(showSofa ? ["sofascore_rating", "xg_p90", "xa_p90", "duel_win_pct"] : []),
  ...(hasMarketValue ? ["market_value_eur"] : []),
  "gd_on_pitch_vs_team", "votes_per_app",
  "borrowed_apps", "team_ladder_pos"
];
const gkCols = [
  "shown_rank", "player_name", "club", "league", "grade", "age", "gem_score",
  "apps", "minutes",
  "ga_on_pitch_per90", "clean_sheets", "clean_sheet_pct",
  ...(showSofa ? ["sofascore_rating"] : []),
  ...(hasMarketValue ? ["market_value_eur"] : []),
  "votes_per_app",
  "borrowed_apps", "team_ladder_pos"
];
const cols = (role === "GK" ? gkCols : outfieldCols).filter(c=>rows.some(d=>d[c]!=null));
const hdr = {...shortHeaders(cols), shown_rank: "Rank"};
const gemScoreCell = (v, row) => {
  const wrap = document.createElement("span");
  wrap.className = "gem-tip";
  wrap.tabIndex = 0;
  wrap.append(fmt("gem_score",v));
  const clauses = String(row.why_flagged ?? "").split("; ").filter(Boolean);
  if (clauses.length) {
    const pop = document.createElement("div");
    pop.className = "gem-tip-pop";
    const title = document.createElement("div");
    title.className = "gem-tip-title";
    title.textContent = "Why flagged";
    const ul = document.createElement("ul");
    ul.append(...clauses.map((c) => { const li = document.createElement("li"); li.textContent = c; return li; }));
    pop.append(title, ul);
    wrap.append(pop);
  }
  return wrap;
};
const fmts = {...formats(cols), shown_rank: (v) => v, league: shortLeagueOnly, gem_score: gemScoreCell,
  minutes:(v,row)=>fmt("minutes",v)+(row.minutes_est_apps>0?" (est.)":""),
  player_name:(v,row)=>html`<a href=${playerLink(row)}>${v}</a>`,
  sofascore_rating:(v,row)=>row.sofascore_url && v ? html`<a href=${row.sofascore_url} target="_blank" rel="noopener">${v.toFixed(1)}</a>` : fmt("sofascore_rating",v)
};
const links = {
  player_name: playerLink,
  sofascore_rating: (row) => row.sofascore_url || null,
};
```

<div class="results-area">
  ${rows.length ? dataTable(rows, {columns: cols, header: hdr, format: fmts, links, showMore:20, pin: ["shown_rank", "player_name"], columnVisibility: true, exportFilename: `${role === "GK" ? "goalkeeper" : "outfield"}-shortlist-${year}`}) : html`<a href="?season=${year}">Reset filters</a>`}
  <a href="./about#method-notes">How players are ranked</a>
</div>
