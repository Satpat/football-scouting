export function viewState(search) {
  const q = new URLSearchParams(search);
  const view = ["breakouts", "results"].includes(q.get("view")) ? q.get("view") : "watchlist";
  const last = view === "watchlist" ? 2027 : 2026;
  const season = Number(q.get("season"));
  return {view, season: Number.isInteger(season) && season >= 2024 && season <= last ? season : last,
    association: q.get("association") === "SAASL" ? "SAASL" : "Football SA",
    mode: q.get("mode") === "list" ? "list" : "chart", player: q.get("player") || "",
    group: ["missed","unknown"].includes(q.get("group")) ? q.get("group") : "selected"};
}

export function link(state, changes = {}) {
  const next = {...state, ...changes};
  if (changes.view || changes.season || changes.association) {
    next.player = "";
    next.group = "selected";
    if (changes.view && state.season === 2027) next.season = 2026;
  }
  if (!next.player) delete next.player;
  return `?${new URLSearchParams(next)}`;
}

export function groupAtPoint(rows, point) {
  return rows.filter(p => p.development === point.development && p.senior === point.senior);
}

export function segments(values) {
  const groups = [];
  values.forEach((v, i) => {
    if (v == null) return;
    if (values[i-1] == null) groups.push([]);
    groups.at(-1).push(i);
  });
  return groups;
}
