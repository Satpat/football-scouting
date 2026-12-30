const test = require('node:test');
const assert = require('node:assert/strict');
const {readFileSync} = require('node:fs');

function load(window, run, fetch, host = run.split('_')[0].toLowerCase() + '.dribl.com') {
  for (const file of ['extract_browser.js', 'extract_profiles.js']) {
    const source = readFileSync(file, 'utf8');
    new Function('window', 'location', 'fetch', source)(window, {hostname:host}, fetch);
  }
}

test('each run resumes only its own state and derives player IDs from lineups', () => {
  const w = {};
  const seasons = new Set();
  for (const run of ['FSA_2023','FSA_2024','FSA_2025','FSA_2026','SAASL_WINTER_2023','SAASL_2024','SAASL_2025','SAASL_2026']) {
    w.DRIBL_RUN = run;
    load(w, run);
    for (const api of [w.__v2, w.__p]) assert.equal(api.run, run);
    const {tenant, season} = JSON.parse(w.__v2.dump());
    const profile = JSON.parse(w.__p.dump());
    assert.deepEqual([profile.run, profile.tenant, profile.season], [run,tenant,season]);
    seasons.add(season);
    assert.equal(w.__p.ids.length, 0);
    assert.equal(Object.keys(w.__v2.state.members).length, 0);
    const player = {role_slug:'player', user_hash_id:'p'};
    w.__v2.state.members.a = [player, player, {role_slug:'coach', user_hash_id:'c'}];
    w.__p.state.profiles.p = {};
    load(w, run);
    assert.deepEqual(w.__p.ids, ['p']);
    assert.ok(w.__p.state.profiles.p);
  }
  assert.equal(seasons.size, 8);
});

test('wrong association fails before extraction', () => {
  assert.throws(() => load({}, 'FSA_2026', null, 'saasl.dribl.com'), /fsa.dribl.com/);
});

const response = (data, next_cursor) => ({ok:true, json:()=>({data,meta:{next_cursor}})});
test('missing cursor metadata cannot certify the last page', async () => {
  const w = {};
  load(w, 'FSA_2026', ()=>({ok:true,json:()=>({data:[]})}));
  w.__v2.state.leagues = [{}];
  await assert.rejects(w.__v2.results(), /cursor/);
});

test('profile failures are reported once and removed on successful retry', async () => {
  const w = {};
  let ok = false;
  load(w, 'FSA_2026', ()=>({ok,status:400,json:()=>({data:{age:20}})}));
  w.__p.ids = ['p'];
  await w.__p.profiles();
  const errors = () => ['profiles','careers','matches'].flatMap(k=>JSON.parse(w.__p.dump(k)).errors);
  assert.equal(errors().length, 1);
  ok = true;
  await w.__p.profiles();
  assert.equal(errors().length, 0);
});
test('missing SL2 fails even with other leagues present', async () => {
  const w = {};
  load(w, 'FSA_2026', ()=>response([{name:'HPG Homes State League 1',leagues:[{}]}]));
  await assert.rejects(w.__v2.leagues(), /competition/i);
});

test('only Home and Away is included and incomplete pagination cannot be dumped', async () => {
  const w = {DRIBL_RUN:'SAASL_2026'};
  let loop = false;
  load(w, w.DRIBL_RUN, url=>url.includes('competitions?')
    ? response(['Cup','Home and Away'].map(name=>({name,leagues:[{id:name}]})))
    : response([{status:'complete'}], loop || !url.includes('cursor=a%2Bb') ? 'a+b' : null));
  assert.equal(await w.__v2.leagues(), 1);
  assert.equal(await w.__v2.results(), 2);
  loop = true;
  await assert.rejects(w.__v2.results(), /cursor/);
  assert.equal(w.__v2.state.fixtures.length, 0);
});
