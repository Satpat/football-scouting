// DRIBL member-profile extraction — run inside the browser pane on the same origin used
// for the match extraction (fsa.dribl.com or saasl.dribl.com). Gives age, nationality,
// headshot, club colours, per-season career rows and every match this season (including
// cups/trials).
//
// Paste after __v2.members() in the same tab. Re-paste after updating the lineups.
//   await __p.profiles(); await __p.careers(); await __p.matches();
//   __p.dump('profiles'); __p.dump('careers'); __p.dump('matches', 0, 3); ...
// Then: python merge_dumps.py <profile dump files>

(() => {
  const B = 'https://mc-api.dribl.com/api/';
  const {run: RUN, tenant: TENANT, season: SEASON, state} = window.__v2 || {};
  if (!RUN || RUN !== (window.DRIBL_RUN ?? 'FSA_2026')) throw new Error('Run extract_browser.js first');
  const players = Object.values(state.members).flat().filter(p => p.role_slug === 'player');
  const BATCH = 15;
  const st = window.__p?.run === RUN ? window.__p.state : { profiles: {}, careers: {}, member_matches: {}, errors: [] };

  async function get(path) {
    const r = await fetch(B + path);
    if (!r.ok) throw new Error(`${r.status} ${path}`);
    return r.json();
  }
  const attrs = (rec) => (rec && rec.attributes) ? { hash_id: rec.hash_id || rec.id, ...rec.attributes } : rec;
  const list = (body) => Array.isArray(body) ? body : (Array.isArray(body.data) ? body.data : Object.values(body.data || {}));

  async function batched(part, items, fn) {
    st.errors = st.errors.filter(e => e.part !== part);
    for (let i = 0; i < items.length; i += BATCH) {
      await Promise.all(items.slice(i, i + BATCH).map(async (it) => {
        try { await fn(it); } catch (e) { st.errors.push({ part, item: it, error: String(e) }); }
      }));
    }
  }

  const api = {
    state: st,
    run: RUN,
    ids: [...new Set(players.map(p => p.user_hash_id).filter(Boolean))],
    async profiles() {
      await batched('profiles', api.ids.filter((id) => !st.profiles[id]), async (id) => {
        st.profiles[id] = attrs((await get(`memberprofile/${id}?tenant=${TENANT}&season=${SEASON}`)).data);
      });
      return Object.keys(st.profiles).length;
    },
    async careers() {
      await batched('careers', api.ids.filter((id) => !st.careers[id]), async (id) => {
        st.careers[id] = list(await get(`memberprofile-careers/member/${id}/tenant/${TENANT}?member=${id}&season=${SEASON}`)).map(attrs);
      });
      return Object.keys(st.careers).length;
    },
    async matches() {
      await batched('matches', api.ids.filter((id) => !st.member_matches[id]), async (id) => {
        st.member_matches[id] = list(await get(`memberprofile-matches/member/${id}?member=${id}&tenant=${TENANT}&date_range=default&m=${id}&season=${SEASON}`)).map(attrs);
      });
      return Object.keys(st.member_matches).length;
    },
    dump(part = 'profiles', i = 0, n = 1) {
      const head = { extracted_at: new Date().toISOString(), run: RUN, tenant: TENANT, season: SEASON, part };
      const key = part === 'matches' ? 'member_matches' : part;
      const keys = Object.keys(st[key]).sort();
      const size = Math.ceil(keys.length / n);
      const slice = Object.fromEntries(keys.slice(i * size, (i + 1) * size).map((k) => [k, st[key][k]]));
      return JSON.stringify({ ...head, slice: i, of: n, [key]: slice, errors: i === 0 ? st.errors.filter(e => e.part === part) : [] });
    },
  };
  window.__p = api;
  return 'ready';
})();
