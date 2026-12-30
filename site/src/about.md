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
DRIBL covers Football SA’s NPL and State Leagues 1 and 2, including reserves, U18s and finals. SAASL records cover Saturday and Sunday regular season matches.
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

## DRIBL match records

Team sheets record starters, substitutes, captaincy and players borrowed from other grades. Match reports include goals, cards and official votes. We estimate playing time when substitution times are missing.

## Sofascore archives

<div>
    <p>Historical NPL ratings include <a href="https://www.sofascore.com/football/match/north-eastern-metrostars-croydon-fc/DrLsJrL#id:14640979">match lineups</a>. We haven’t verified player matches across those seasons.</p>
    <div class="table-scroll">${html`<table class="stats"><thead><tr><th>Competition</th>${[2023,2024,2025].map(y=>html`<th>${y}</th>`)}</tr></thead>
    <tbody>${coverage.map(c=>{
      const url = "https://www.sofascore.com/football/tournament/" + c.path;
      return html`<tr><th scope="row"><a href=${url}>${c.name}</a></th>${[2023,2024,2025].map(y=>html`<td>${c.years[y] ? html`<a href=${url+"#id:"+c.years[y]}>${c.ratings ? "Ratings" : "Season"}</a>` : "Unlisted"}</td>`)}</tr>`;
    })}</tbody></table>`}</div>
</div>

## Scouting filters

- **Hidden gems** played reserves or U18 football with no senior minutes that season.
- **Emerging seniors** played senior NPL and were 21 or younger or played U18 football. They averaged at least 7.0 on Sofascore or 0.40 combined expected goals and assists per 90 minutes.
- **Undervalued players** played at least 450 minutes for a bottom-half NPL team and won at least 60% of duels or completed at least 80% of passes.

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

