---
title: Player development
toc: false
---

```js
import {viewState, link, groupAtPoint} from "./components/development.js";
import {trend} from "./components/grade-trends.js";
import {playerLink} from "./components/seasons.js";
import {dataTable} from "./components/data-table.js";
import {GRADE_NAME, crest} from "./components/labels.js";
const state = viewState(location.search);
const {association,season,view:section,mode} = state;
const results = section === "results";
const watch = section === "watchlist";
const reports = await FileAttachment("./data/development.json").json();
const report = reports[association][season];
const {selected,missed=[],found,unknown} = report;
const confirmed = [...selected.filter(d=>d.outcome?.confirmed),...missed].sort((a,b)=>b.outcome.minutes-a.outcome.minutes);
const groups = {selected,missed,unknown:selected.filter(p=>!p.outcome)};
const group = results && groups[state.group].length ? state.group : "selected";
const rows = watch ? selected : results ? groups[group] : confirmed;
const focus = rows.find(d=>d.player_id===state.player);
const profile = p => playerLink({player_id:p.player_id,team_id:!watch && p.outcome ? p.outcome.team_id : p.team_id,season:!watch && p.outcome ? season : season-1});
const pick = d => link(state,{player:d.player_id});
const history = watch ? focus?.history ?? [] : [];
const years = watch ? [2027,2026,2025,2024] : [2026,2025,2024];
const selectFilter = (label,key,options) => html`<label>${label}<select onchange=${e=>location.assign(link(state,{[key]:e.target.value}))}>${options.map(v=>html`<option selected=${state[key]===v}>${v}</option>`)}</select></label>`;
const rule = {appearances:"Senior appearances, then U18 and reserve starts",minutes:"Senior minutes, then U18 and reserve minutes",development:"U18 and reserve minutes"}[report.rule];
const reserve = association==="SAASL" ? "Reserve minutes" : "U18 and reserve minutes";
```

<div class="development">
  <div class="dev-controls">
    <h1>Player development</h1>
    ${selectFilter("Association","association",Object.keys(reports))}
    ${selectFilter("Season","season",years)}
  </div>
  <nav class="dev-nav" aria-label="Player development">${Object.entries({watchlist:"Watchlist",breakouts:"Breakouts",results:"Past results"}).map(([key,name])=>html`<a href=${link(state,{view:key})} aria-current=${section===key?"page":"false"}>${name}</a>`)}</nav>
</div>

```js
const accent = "var(--accent)";
const label = d => `${d.player_name}\n${d.club}\n${d.senior} senior minutes\n${d.development} ${reserve.toLowerCase()}\n${d.seniorApps} senior appearances\n${d.starts} ${association==="SAASL"?"reserve":"U18 and reserve"} starts`;
function watchChart(width) {
  const marks = rows.filter(p=>groupAtPoint(rows,p)[0]===p);
  const chosen = focus ? [focus] : marks.slice(0,width<620?1:3);
  const xy = {x:"development",y:"senior"};
  const name = p => p.player_name + (groupAtPoint(rows,p).length>1 ? ` +${groupAtPoint(rows,p).length-1}` : "");
  const mid = (Math.max(...rows.map(d=>d.development))+450)/2;
  return Plot.plot({width,height:width<620?310:370,marginLeft:43,marginBottom:48,marginRight:27,marginTop:28,
    x:{domain:[450,Math.max(500,...rows.map(d=>d.development))],ticks:width<620?3:7,label:reserve,labelAnchor:"center",labelArrow:false},
    y:{grid:true,domain:[0,180],ticks:5,label:null},
    marks:[Plot.dot(marks,{...xy,symbol:"square",r:6,fill:"var(--theme-foreground-muted)",href:pick,title:label}),
      Plot.dot(chosen,{...xy,symbol:"square",r:8,fill:accent,stroke:"var(--theme-background)",href:pick,title:label}),
      ...[true,false].map(left=>Plot.text(chosen.filter(p=>(p.development<mid)===left),{...xy,text:name,
        textAnchor:left?"start":"end",dx:left?11:-11,dy:-13,fontSize:12,fill:accent,
        stroke:"var(--theme-background)",strokeWidth:4,href:pick}))]});
}
function breakoutChart(width, visible) {
  const points = visible.flatMap(p=>[p.senior,p.outcome.minutes].map((minutes,i)=>({
    ...p, minutes,year:String(season-1+i),title:`${p.player_name}\n${season-1+i}: ${minutes} minutes`
  })));
  const xy = {x:"minutes",y:"player_id"};
  return Plot.plot({width,height:visible.length*36+56,marginLeft:width<600?117:185,marginRight:25,marginTop:34,
    x:{grid:true,axis:"top",label:null,ticks:width<600?3:6,domain:[0,Math.max(...confirmed.map(d=>d.outcome.minutes))]},
    y:{domain:visible.map(p=>p.player_id),label:null,tickSize:0,tickFormat:id=>visible.find(p=>p.player_id===id).player_name.slice(0,width<600?17:27)},
    color:{domain:[String(season-1),String(season)],range:["var(--theme-foreground-muted)",accent],legend:true},
    marks:[Plot.line(points,{...xy,z:"player_id",stroke:"var(--theme-foreground-faint)",strokeWidth:2}),
      Plot.dot(points,{...xy,symbol:"square",fill:"year",r:5,href:pick,title:"title"})]});
}
function resultChart(width) {
  const bars = [{name:"Watchlist",count:found},{name:"Senior minutes",count:report.seniorOnly},{name:reserve,count:report.developmentOnly}];
  return Plot.plot({width,height:216,marginLeft:6,marginRight:40,marginTop:23,marginBottom:3,
    x:{domain:[0,selected.length],axis:null},y:{domain:bars.map(d=>d.name),axis:null,padding:0.65},
    marks:[Plot.barX(bars,{x:selected.length,y:"name",fill:"var(--theme-foreground-faintest)"}),
      Plot.barX(bars,{x:"count",y:"name",fill:d=>d.name==="Watchlist"?accent:"var(--theme-foreground-muted)"}),
      Plot.text(bars,{x:0,y:"name",text:"name",textAnchor:"start",dy:-22,fontSize:14}),
      Plot.text(bars,{x:selected.length,y:"name",text:"count",dx:18,fontSize:16,fontWeight:600})]});
}
const shown = Mutable(Math.max(10,rows.indexOf(focus)+1));
const more = () => shown.value += 10;
```

```js
const visible = rows.slice(0,shown);
const table = () => {
  const values = rows.map(p=>({...p,grade:GRADE_NAME[p.grade],next:p.outcome?.minutes??"Unknown",
    result:!p.outcome?"Unknown":p.outcome.confirmed?"Breakout":"Below threshold",
    apps:p.outcome?.apps??"Unknown",nextClub:p.outcome?.club??"Unknown"}));
  const columns = ["player_name",...(watch?["club","grade","senior","development","seniorApps","starts"]:
    [...(results && group==="selected"?["result"]:[]),"senior","next","apps","club","nextClub"])];
  const minutes = (v,n) => n ? html`<span title=${`Estimated minutes in ${n} matches`}>${v} (est.)</span>` : v;
  return dataTable(values,{columns,showMore:10,exportable:false,className:"development-table",
    header:{player_name:"Player",result:"Result",club:`Main club in ${season-1}`,grade:"Grade",senior:`${season-1} senior min`,
      development:reserve,seniorApps:"Senior appearances",starts:association==="SAASL"?"Reserve starts":"U18 and reserve starts",
      nextClub:`Main club in ${season}`,next:`${season} senior min`,apps:`${season} senior apps`},
    numeric:k=>!["player_name","club","grade","nextClub","result"].includes(k),
    format:{player_name:(v,p)=>html`<a href=${profile(p)}>${v}</a>`,
      senior:(v,p)=>minutes(v,p.seniorEstimates),next:(v,p)=>minutes(v,p.outcome?.estimates),
      development:(v,p)=>minutes(v,p.estimates-p.seniorEstimates)}});
};
const showList = mode==="list" || results;
const heading = watch ? `Senior minutes in ${season-1}` : results ? `Breakouts found in lists of ${selected.length}` : "Senior minutes";
const options = focus && watch ? [...groupAtPoint(rows,focus),...rows.filter(p=>!groupAtPoint(rows,focus).includes(p))] : rows;
```

<div class="development dev-body">${rows.length ? html`<section>
  <div class="dev-controls">
    <h2>${heading}</h2>
    ${!results ? html`<a class="dev-action" href=${link(state,{mode:showList?"chart":"list"})}>${showList?"Show chart":"Show list"}</a>` : ""}
  </div>
  ${!showList || results ? resize(width=>results?resultChart(width):watch?watchChart(width):breakoutChart(width,visible)) : ""}
  ${results ? html`<p>${season===2026?"Retrospective test":"Rule selection"}. The watchlist found ${found} of ${confirmed.length} breakouts.</p>
    <div class="dev-split">${[["withSenior","Prior senior appearances"],["withoutSenior","No prior senior appearances"]].map(([key,name])=>{
      const [n,total]=report[key];
      return total ? html`<div><span>${name}</span><b>${n} of ${total}</b></div>`:"";
    })}</div>
    <p>Some lineups are incomplete. <a href="./about">Check coverage</a></p>
    <nav class="dev-nav" aria-label="Results">${Object.entries({selected:"Watchlist",missed:"Missed",unknown:"Unknown"}).map(([k,v])=>groups[k].length?html`<a aria-current=${k===group?"page":"false"} href=${link(state,{group:k,player:""})}>${v} (${groups[k].length})</a>`:"")}</nav>` : ""}
  ${showList ? table() : html`<div class="dev-controls">
    <label>Player<select onchange=${e=>location.assign(link(state,{player:e.target.value}))}>
      <option value="">Select player</option>${options.map(p=>html`<option value=${p.player_id} selected=${p===focus}>${p.player_name} (${watch?p.club:p.outcome.club})</option>`)}
    </select></label>
    ${focus ? html`<a href=${profile(focus)}>Open profile</a>` : ""}
  </div>`}
  ${focus && !showList ? html`<section class="dev-focus">
    <h3>${crest(watch?focus.club:focus.outcome.club,24)} ${watch?focus.division:focus.outcome.division} ${watch?GRADE_NAME[focus.grade]:"Seniors"}</h3>
    <p>${watch ? `${focus.seniorApps} senior appearances and ${focus.starts} ${association==="SAASL"?"reserve":"U18 and reserve"} starts in ${season-1}.` : `${association} senior minutes rose from ${focus.senior} in ${season-1} to ${focus.outcome.minutes} across ${focus.outcome.apps} appearances in ${season}.`}</p>
    ${history.length ? resize(w=>trend(Plot,w,history)) : ""}
    ${(watch?history.some(d=>d.estimated):focus.seniorEstimates||focus.outcome.estimates)?html`<small>Includes estimated minutes</small>`:""}
  </section>` : ""}
  ${!showList&&!watch&&visible.length<rows.length ? html`<button class="dev-more" onclick=${more}>Show more</button>` : ""}
  <details><summary>Selection criteria</summary>
    <p>In ${season-1}, players needed at least 450 ${reserve.toLowerCase()} and fewer than 180 senior minutes. A breakout requires 450 senior minutes over at least five appearances in ${season}.</p>
    <p>Ranking: ${association==="SAASL"?rule.replaceAll("U18 and reserve","reserve"):rule}. We chose the rule using 2024 and 2025 results.</p>
    ${report.excluded?html`<p>${report.excluded} incomplete records excluded.</p>`:""}
    <p>Totals include all clubs in ${association}. Missing records count as unknown. ${results?"":html`<a href="./about">Check coverage</a>`}</p>
  </details>
</section>` : html`<p>No qualifying records for ${association} in ${season}.</p>`}</div>
