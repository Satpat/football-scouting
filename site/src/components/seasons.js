export const years = [2026, 2025, 2024, 2023];

export function selectedYear(search) {
  const year = Number(new URLSearchParams(search).get("season"));
  return years.includes(year) ? year : years[0];
}

export function playerLink({player_id, team_id, season}) {
  const query = new URLSearchParams({id: player_id});
  if (team_id) query.set("team", team_id);
  query.set("season", String(season ?? years[0]).replace(/^Winter /, ""));
  return `./player?${query}`;
}
