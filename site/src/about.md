---
title: About the data
toc: true
---

# About the data

```js
const notes = await FileAttachment("./data/notes.json").json();
const coverage = await FileAttachment("./data/coverage.json").json();
const {seasons} = await FileAttachment("./data/meta.json").json();
```

<p class="muted">
Source: DRIBL match centres for two SA governing bodies — Football SA (fsa.dribl.com: State League 1, State League 2, and the RAA National Premier League, across Seniors, Reserves, U18s and finals) and SAASL (saasl.dribl.com: Home and Away regular season across all Saturday and Sunday grades) — enriched with optical and event-level match tracking from Sofascore.
</p>
<p class="muted">
DRIBL match data as at ${new Date(seasons[0].extracted_at).toLocaleDateString("en-AU",{timeZone:"Australia/Adelaide"})}. Age and Sofascore metrics are available for 2026 only.
</p>

<div class="table-scroll">${html`<table class="stats"><thead><tr><th>Season</th><th>Matches</th><th>Players</th><th>Appearances</th><th>Without player ID</th><th>Missing profiles</th><th>Missing lineups</th><th>Empty lineups</th></tr></thead>
<tbody>${seasons.map(s => html`<tr><th><a href="./?season=${s.season}">${s.season}</a></th>${["matches","players","appearances","unidentified_appearances","missing_profiles","missing_lineups","empty_lineups"].map(k => html`<td>${s[k].toLocaleString()}</td>`)}</tr>`)}</tbody></table>`}</div>

SAASL recorded 21 matches in 2024 without a team ID for one side. These matches count in results, but neither side has player statistics. Some completed SAASL fixtures also fall outside the published ladders. Player comparisons use recorded league appearances and finals across all teams. DRIBL career totals and match histories can include other competitions.

An appearance without a player ID counts towards the season total but cannot be linked to a player. Where DRIBL marked the same player as playing more than once in a match, the site excludes that player’s records for that match. The two sources have different coverage:

<div class="table-scroll">${html`<table class="stats"><thead><tr><th>Season</th><th>Excluded from scouting totals</th><th>Excluded from match histories</th></tr></thead>
<tbody>${seasons.map(s => html`<tr><th>${s.season}</th><td>${s.conflicts}</td><td>${s.history_conflicts}</td></tr>`)}</tbody></table>`}</div>

## The data layers

The platform combines two distinct data streams to provide both broad competition coverage and elite-tier analytical depth:

<div class="grid grid-cols-2" style="gap: 1.25rem; margin: 1.25rem 0;">
  <div class="card">
    <h3>1. DRIBL administrative match data</h3>
    <p class="muted"><b>Universal baseline across all 39 leagues</b></p>
    <p>DRIBL is the official competition management platform used by Football SA and SAASL. Across all four divisions, DRIBL records:</p>
    <ul>
      <li><b>Match participation:</b> Official team sheets, starters, substitutes, and exact substitution minutes.</li>
      <li><b>Scoring &amp; Discipline:</b> Goals (with penalty and own-goal flags), yellow and red cards, and captaincy.</li>
      <li><b>Match events &amp; timeline:</b> Minute-by-minute goal sequences (used to compute equaliser, go-ahead, winner, and late goals).</li>
      <li><b>Official 3-2-1 votes:</b> Best-on-ground referee/official votes per match.</li>
      <li><b>Squad movement:</b> "Borrowed" player flags indicating players playing up or down between grades within their club.</li>
    </ul>
  </div>

  <div class="card">
    <h3>Sofascore archives</h3>
    <p>Historical NPL ratings include <a href="https://www.sofascore.com/football/match/north-eastern-metrostars-croydon-fc/DrLsJrL#id:14640979">match lineups</a>. We haven’t verified player matches across those seasons.</p>
    <div class="table-scroll">${html`<table class="stats"><thead><tr><th>Competition</th>${[2023,2024,2025].map(y=>html`<th>${y}</th>`)}</tr></thead>
    <tbody>${coverage.map(c=>{
      const url = "https://www.sofascore.com/football/tournament/" + c.path;
      return html`<tr><th scope="row"><a href=${url}>${c.name}</a></th>${[2023,2024,2025].map(y=>html`<td>${c.years[y] ? html`<a href=${url+"#id:"+c.years[y]}>${c.ratings ? "Ratings" : "Season"}</a>` : "Unlisted"}</td>`)}</tr>`;
    })}</tbody></table>`}</div>
  </div>
</div>

---

## Scouting archetypes & tags

To assist recruiters and analysts in identifying different player profiles, the platform highlights three distinct scouting archetypes:

<div class="grid grid-cols-3" style="grid-auto-rows: auto; gap: 1rem; margin: 1.5rem 0;">
  <div class="card" style="border-left: 4px solid var(--gem);">
    <h3>💎 Hidden Gem</h3>
    <p class="muted"><b>Unpromoted talent in lower grades</b></p>
    <p>A player active in <b>Reserves</b> or <b>Under 18s</b> who has logged <b>zero senior minutes</b> all season.</p>
    <p class="muted">Flags young or unpromoted players who are dominating youth/reserves competition and deserve consideration for senior promotion.</p>
  </div>
  <div class="card" style="border-left: 4px solid #0284c7;">
    <h3>⚡ Emerging Senior</h3>
    <p class="muted"><b>U21 standout at the top level</b></p>
    <p>A U21 player (<code>age &le; 21</code> or recorded in U18) competing in <b>Senior NPL</b> who achieves a <b>Sofascore rating &ge; 7.0</b> OR <b>$(xG/90 + xA/90) &ge; 0.40$</b>.</p>
    <p class="muted">Highlights young talents who have broken into the highest state division and are already delivering top-tier senior production.</p>
  </div>
  <div class="card" style="border-left: 4px solid #7c3aed;">
    <h3>🎯 Undervalued Performer</h3>
    <p class="muted"><b>Efficiency in tough team contexts</b></p>
    <p>A player on a <b>bottom-half NPL team</b> (ladder position &gt; half of teams, min. 450 minutes) recording a <b>duel win rate &ge; 60%</b> OR <b>passing accuracy &ge; 80%</b>.</p>
    <p class="muted">Surfaces high-quality contributors whose individual efficiency is masked by poor team results or lower possession sides.</p>
  </div>
</div>

---

## Method notes

<div class="notes-cols">${notes.map((n) => html`<p><b>${n.topic}.</b> ${n.note}</p>`)}</div>

---

## Reading the numbers responsibly

- **Sample size matters**: A regular season consists of at most 22 rounds. Per-90 rates built on small samples are naturally volatile; the shortlist shrinks them toward the league average, but treat anything under ~900 minutes as a scouting lead rather than a final verdict.
- **League context is paramount**: Competition difficulty varies significantly between grades. A goal in State League 2 Reserves is not equivalent to an NPL Senior goal. Scores and percentiles are adjusted strictly within each individual league, never pooled across grades.
- **Process vs outcome ($xG$ & $xA$)**: Finishing streaks fluctuate with variance. Expected goals ($xG$) and expected assists ($xA$) reflect the underlying quality of chances created and conceded, offering a more stable indicator of future performance.
- **Data origins**: Administrative match records are entered by club volunteers; optical event metrics are tracked algorithmically. Expect occasional volunteer attribution errors in sub minutes or card assignments.
- **Data informs, the eye decides**: Statistical indicators are designed to help scouts and clubs identify *who* to go watch in person and where to focus attention. They complement scouting workflows rather than replacing match evaluation.

