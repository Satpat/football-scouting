import {FileAttachment} from "observablehq:stdlib";
import {html} from "npm:htl";
import {selectedYear, years} from "./seasons.js";

export const year = selectedYear(location.search);
const {seasons} = await FileAttachment("../data/meta.json").json();
export const meta = seasons.find(d => d.season === year);
export const leagues = (await FileAttachment("../data/leagues.json").json()).filter(d => d.season === year);

export function seasonNav() {
  const gaps = [
    meta.missing_profiles && `${meta.missing_profiles} missing profiles`,
    meta.missing_lineups && `${meta.missing_lineups} missing lineups`,
    meta.empty_lineups && `${meta.empty_lineups} empty lineup${meta.empty_lineups === 1 ? "" : "s"}`,
    meta.conflicts && `${meta.conflicts} conflicting appearances excluded`
  ].filter(Boolean);
  return html`<div class="season-picker">
    <nav aria-label="Season"><strong>Season</strong>${years.map(y =>
      html`<a href=${`?season=${y}`} aria-current=${y === year ? "page" : "false"}>${y}</a>`)}</nav>
    <span class="muted">${year === 2026 ? "Includes Sofascore where available" : "DRIBL only"}${gaps.length ? ` · ${gaps.join(" · ")}` : ""} · <a href="./about">Coverage</a></span>
  </div>`;
}

export function loadPlayers() {
  return ({
    2026: FileAttachment("../data/players.csv"),
    2025: FileAttachment("../data/2025/players.csv"),
    2024: FileAttachment("../data/2024/players.csv"),
    2023: FileAttachment("../data/2023/players.csv")
  })[year].csv({typed:true});
}

export function loadShortlist() {
  return ({
    2026: FileAttachment("../data/shortlist.csv"),
    2025: FileAttachment("../data/2025/shortlist.csv"),
    2024: FileAttachment("../data/2024/shortlist.csv"),
    2023: FileAttachment("../data/2023/shortlist.csv")
  })[year].csv({typed:true});
}
