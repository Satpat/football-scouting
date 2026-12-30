---
title: Explorer
toc: false
---

# Player explorer

```js
import {labels, label, short, describe, fmt, metricOptions, groupMetricSelect, crest, shortLeague, GRADES, GRADE_NAME, GRADE_COLORS, withTooltip} from "./components/labels.js";
import {controls,saveFilter} from "./components/filters.js";
const input = controls(Inputs);
import {gemMark} from "./components/icons.js";
import {loadPlayers, year, leagues, seasonNav} from "./components/season-data.js";
import {playerLink} from "./components/seasons.js";
const players = await loadPlayers();
const playerCols = Object.keys(players[0]).filter(c => players.some(d => d[c] != null));
```

${seasonNav()}


<div class="section">
  <div>

```js
const role = view(input("role","radio","Role",["All","Outfield","GK"],"All"));
const gemsOnly = view(withTooltip(input("gems","toggle","Hidden gems",[],false),"Reserve or U18 players with no senior minutes."));
const emergingOnly = year===2026 && view(withTooltip(input("emerging","toggle","Emerging seniors",[],false),"Young senior NPL players with a rating of 7 or at least 0.4 expected goals and assists per 90 minutes."));
const undervaluedOnly = year===2026 && view(withTooltip(input("undervalued","toggle","Undervalued players",[],false),"Bottom-half NPL teams, at least 450 minutes and 60% duels won or 80% pass completion."));
```
  </div>
  <div>

```js
const PRESETS = {
  custom: {label: "Custom axes", x: null, y: null},
  finishing: {label: "Finishing (xG vs Goals/90)", x: "xg_p90", y: "goals_per90"},
  creation: {label: "Creation (Key passes vs xA/90)", x: "key_passes_p90", y: "xa_p90"},
  defending: {label: "Ball Winning (Int vs Tackles/90)", x: "interceptions_p90", y: "tackles_p90"},
  duels: {label: "Duels (Duels/90 vs Win %)", x: "duels_p90", y: "duel_win_pct"},
  retention: {label: "Retention (Passes/90 vs Pass %)", x: "passes_p90", y: "pass_acc_pct"},
};
const presets = new Map(Object.entries(PRESETS).filter(([k,v])=>k==="custom" || playerCols.includes(v.x) && playerCols.includes(v.y)).map(([k,v])=>[v.label,k]));
const preset = presets.size>1 ? view(input("preset","select","Compare",presets,"custom")) : "custom";
```
  </div>
  <div>

```js
const xMetric = preset==="custom" && !defenseView && view(groupMetricSelect(input("x","select","Horizontal axis",metricOptions(playerCols),"minutes")));
const yMetric = preset==="custom" && !defenseView && view(groupMetricSelect(input("y","select","Vertical axis",metricOptions(playerCols),"goals")));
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
const leagueChoices = new Map(leagues.filter((l) => division.includes(l.division) && gradeSel.includes(l.grade)).map((l) => [l.short, l.league]));
const leagueSel = view(input("league","select","Leagues",leagueChoices,[...leagueChoices.values()],{multiple:true,size:Math.min(leagueChoices.size,8)||1}));
```
  </div>
  <div>

```js
const minMinutes = view(input("minutes","range","Minimum minutes",[0,2000,10],450,{step:10}));
const minApps = view(input("apps","range","Minimum appearances",[0,25,1],3,{step:1}));
```
  </div>
  <div>

```js
const defenseView = preset==="custom" && view(input("defence","toggle","Defensive impact",[],role==="GK"));
const defenseMetric = defenseView && view(input("measure","radio","Measure",new Map([["Clean sheets","clean_sheets"],["Goals conceded on pitch","ga_on_pitch"]]),"clean_sheets"));
```
  </div>
  <div>

```js
const clubs = ["(none)", ...new Set(players.map((d) => d.club).sort())];
const club = view(input("club","select","Highlight club",clubs,"(none)"));
const labelTop = view(input("labels","range","Player labels",[0,30,1],3,{step:1}));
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

const filtered = players.filter((d) =>
  division.includes(d.division) && gradeSel.includes(d.grade) && leagueSel.includes(d.league) &&
  (role === "All" || d.role === role) && d.minutes >= minMinutes && d.apps >= minApps &&
  matchesArchetype(d)
);
const xs = preset !== "custom" ? PRESETS[preset].x : (defenseView ? "minutes" : xMetric);
const ys = preset !== "custom" ? PRESETS[preset].y : (defenseView ? defenseMetric : yMetric);
const withXY = filtered.filter((d) => d[xs] != null && d[ys] != null);
const yReversed = labels[ys]?.higher_is_better === false;
const rankY = yReversed ? d3.ascending : d3.descending;
const topN = [...withXY].sort((a, b) => rankY(a[ys], b[ys]) || d3.descending(a[xs], b[xs])).slice(0, labelTop);
```

```js
const selected = Mutable(null);
const setSelected = d => {
  selected.value = d;
  saveFilter("player",d.player_id);
  saveFilter("team",d.team_id);
};
```

```js
const tipChannels = {Player: "player_name", Club: "club", Team: "team", League: "league", Age: "age", Apps: "apps", Minutes: "minutes",
  Goals: "goals", "NP goals/90": "npg_per90", Votes: "votes", "Senior mins": "sen_minutes",
  Rating: "sofascore_rating", xG: "xg", xA: "xa"};
const tipFormat = {x: (v) => fmt(xs, v), y: (v) => fmt(ys, v), fill: (g) => GRADE_NAME[g], stroke: false, strokeWidth: false,
  League: shortLeague, Minutes: (v) => fmt("minutes", v), Apps: (v) => fmt("apps", v), Goals: (v) => fmt("goals", v),
  "NP goals/90": (v) => fmt("npg_per90", v), Votes: (v) => fmt("votes", v), "Senior mins": (v) => fmt("sen_minutes", v),
  Rating: (v) => fmt("sofascore_rating", v), xG: (v) => fmt("xg", v), xA: (v) => fmt("xa", v)};
function chart(width) {
  const p = Plot.plot({
    width, height: width<600?350:430, grid: true, inset: 12, marginLeft: 60, marginBottom: 50,
    style: {fontSize: "12px"},
    x: {label: `${label(xs)} →`, nice: true, labelAnchor: "center", labelOffset: 32},
    y: {label: `${label(ys)} ${yReversed ? "←" : "→"}`, nice: true, reverse: yReversed, labelAnchor: "center", labelOffset: 42},
    color: {...GRADE_COLORS, legend: true, tickFormat: (g) => GRADE_NAME[g]},
    marks: [
      Plot.ruleX([d3.median(withXY, (d) => d[xs])], {stroke: "#bbb", strokeDasharray: "3,3"}),
      Plot.ruleY([d3.median(withXY, (d) => d[ys])], {stroke: "#bbb", strokeDasharray: "3,3"}),
      Plot.dot(withXY, {
        x: xs, y: ys, symbol: "square", fill: "grade", r: 4.5, fillOpacity: 0.65,
        stroke: (d) => (d.hidden_gem ? "#b8860b" : "white"), strokeWidth: (d) => (d.hidden_gem ? 1.5 : 0.5),
        channels: tipChannels,
        tip: {format: tipFormat},
      }),
      club === "(none)" ? null : Plot.dot(withXY.filter((d) => d.club === club), {x: xs, y: ys, symbol:"square", r: 8, stroke: "red", strokeWidth: 2, fill: "none"}),
      Plot.text(topN.slice(0,width<520?1:labelTop), {x: xs, y: ys, text: "player_name", dy: -10, fontSize: 12, fill: "currentColor", stroke: "var(--theme-background)", strokeWidth: 3}),
      selected ? Plot.dot([selected], {x: xs, y: ys, symbol:"square", r: 10, stroke: "currentColor", strokeWidth: 2, fill: "none"}) : null,
    ],
  });
  p.addEventListener("click", () => { if (p.value) setSelected(p.value); });
  requestAnimationFrame(()=>{
    const placed = [];
    for (const text of p.querySelectorAll('g[aria-label="text"] text')) {
      const box = text.getBoundingClientRect();
      if (placed.some(b=>b.left<box.right && b.right>box.left && b.top<box.bottom && b.bottom>box.top)) text.remove();
      else placed.push(box);
    }
  });
  return p;
}
```

<div class="grid explorer-main" style="grid-auto-rows: auto;">
  <div class="card">
    <div class="chart-area">${withXY.length ? resize(chart) : html`<a href="?season=${year}">Reset filters</a>`}</div>
    ${withXY.length ? withTooltip(html`<div><label>Chart key</label></div>`,`${describe(ys)}. ${describe(xs)}. Each square represents a player for one team. Dashed lines show medians. Gold outlines mark hidden gems.`) : ""}
  </div>
  <div>
    ${selected ? detail(selected) : ""}
  </div>
</div>

```js
function detail(d) {
  const k = (col) => html`
    <div class="stat">
      <div class="v">${fmt(col, d[col])}</div>
      <div class="l">${short(col)}</div>
    </div>
  `;

  const gk = d.role === "GK";
  const hasSofa = d.sofascore_rating != null || d.market_value_eur != null || d.xg > 0 || d.xa > 0 || d.key_passes_p90 > 0 || d.pass_acc_pct > 0 || d.duel_win_pct > 0;

  return html`
    <div class="player-header">
      ${crest(d.club, 28)}
      <div>
        <h2>
          <a href=${playerLink(d)}>
            ${d.player_name}
          </a>
        </h2>
      </div>
    </div>

    <div class="badges">
      <span>${d.division} ${GRADE_NAME[d.grade]}</span>
      ${d.hidden_gem ? gemMark() : ""}
      ${d.emerging_senior ? html`
        <span
          title="${describe('emerging_senior')}">
          Emerging senior
        </span>
      ` : ""}
      ${d.undervalued_performer ? html`
        <span
          title="${describe('undervalued_performer')}">
          Undervalued
        </span>
      ` : ""}
      ${d.minutes_est_apps > 0 ? html`
        <span class="badge est"
          title="${describe("minutes_est_apps")}">
          Estimated minutes in ${d.minutes_est_apps} matches
        </span>
      ` : ""}
    </div>

    <div class="player-links">
      <a href="${d.dribl_url}" target="_blank" rel="noopener">
        DRIBL
      </a>
      ${d.sofascore_url ? html`
        <a href="${d.sofascore_url}"
           target="_blank"
           rel="noopener">
          Sofascore
        </a>
      ` : ""}
    </div>

    <div class="stat-section">
        ${d.age ? k("age") : ""}
        ${k("apps")}
        ${k("starts")}
        ${k("minutes")}
        ${gk ? k("clean_sheets") : k("goals")}
        ${gk ? k("ga_on_pitch_per90") : k("npg_per90")}
    </div>
    <details><summary>Show more</summary>
        ${k("votes")}
        ${k("team_goal_share_pct")}
        ${k("gd_on_pitch_vs_team")}
        ${k("yellow_cards")}
        ${k("captain_apps")}
        ${k("borrowed_apps")}
        ${k("sen_minutes")}
    ${hasSofa ? html`
        <h3>Sofascore statistics</h3>
          ${d.sofascore_rating ? k("sofascore_rating") : ""}
          ${d.market_value_eur ? k("market_value_eur") : ""}
          ${d.xg > 0 ? k("xg_p90") : ""}
          ${d.xa > 0 ? k("xa_p90") : ""}
          ${d.key_passes_p90 > 0 ? k("key_passes_p90") : ""}
          ${d.pass_acc_pct > 0 ? k("pass_acc_pct") : ""}
          ${d.duel_win_pct > 0 ? k("duel_win_pct") : ""}
    ` : ""}

    ${["grades_played","goals_go_ahead","goals_winner","goals_equaliser","goals_late","goals_penalty","ppg_start_diff"].filter(c=>d[c]!=null).map(k)}
    </details>
  `;
}
```

```js
// deep link: ?player=<player_id>[&team=<team_id>]
{
  const q = new URLSearchParams(location.search);
  const pid = q.get("player"), tid = q.get("team");
  if (pid) {
    const hit = players.find((d) => d.player_id === pid && (!tid || d.team_id === tid)) ?? players.find((d) => d.player_id === pid);
    if (hit) setSelected(hit);
  }
}
```
