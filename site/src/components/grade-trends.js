import {FileAttachment} from "observablehq:stdlib";
import {segments} from "./development.js";
import {GRADE_NAME, GRADE_COLORS} from "./labels.js";

const leagues = await FileAttachment("../data/leagues.json").json();

export async function gradeHistory(sql, pid, through = 2026) {
  if (!pid) return [];
  const rows = await sql`SELECT season, league, sum(minutes)::INTEGER AS minutes,
    bool_or(minutes_estimated) AS estimated FROM appearances
    WHERE player_id = ${pid} AND season <= ${through} GROUP BY season, league`;
  const history = [];
  for (const row of rows.toArray()) {
    const league = leagues.find(l => l.season === Number(row.season) && l.league === row.league);
    if (!league) continue;
    const association = league.division === "SAASL" ? "SAASL" : "Football SA";
    let season = history.find(h => h.association === association && h.year === league.season);
    if (!season) {
      season = {association, year:league.season, SEN:0, RES:0, U18:0, leagues:new Set()};
      history.push(season);
    }
    season[league.grade] += row.minutes;
    season.estimated ||= row.estimated;
    season.leagues.add(league.short);
  }
  return history.sort((a,b) => a.year-b.year);
}

export function trend(Plot, width, history) {
  const years = Array.from({length:history.at(-1).year-history[0].year+1}, (_,i)=>history[0].year+i);
  const points = [];
  for (const grade of GRADE_COLORS.domain) {
    if (!history.some(d=>d[grade]>0) && grade!=="SEN") continue;
    const values = years.map(y => history.find(d=>d.year===y)?.[grade]);
    for (const group of segments(values)) for (const i of group) {
      const season = history.find(d=>d.year===years[i]);
      points.push({year:years[i], minutes:values[i], grade:GRADE_NAME[grade], series:grade+group[0],
        title:`${years[i]} ${GRADE_NAME[grade]}: ${values[i]} minutes${season.estimated ? " (includes estimates)" : ""}\n${[...season.leagues].join(", ")}`});
    }
  }
  const grades = [...new Set(points.map(p=>p.grade))];
  return Plot.plot({width,height:184,marginLeft:48,marginRight:26,marginTop:14,
    x:{type:"point",domain:years,tickFormat:String,label:null},y:{zero:true,grid:true,label:null},
    color:{domain:grades,range:GRADE_COLORS.domain.filter(g=>grades.includes(GRADE_NAME[g])).map(g=>GRADE_COLORS.range[GRADE_COLORS.domain.indexOf(g)]),legend:true},
    marks:[Plot.line(points,{x:"year",y:"minutes",z:"series",stroke:"grade",strokeWidth:2}),
      Plot.dot(points,{x:"year",y:"minutes",fill:"grade",symbol:"square",r:4,title:"title"})]});
}
