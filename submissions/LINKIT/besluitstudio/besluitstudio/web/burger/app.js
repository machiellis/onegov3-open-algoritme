/* Mijn besluit: interactive decision view. All case content comes from the /v1 API, all UI text from locales.
   Based on design/sample-interactive-view.html (OneGov #3 board proposal). */
'use strict';

const app = document.getElementById('app');
const [, , SCENARIO, BURGER] = location.pathname.split('/').map(decodeURIComponent);
const Q = new URLSearchParams(location.search);
const TABS = [['understand', 'blue'], ['trust', 'yellow'], ['act', 'green'], ['support', 'pink'], ['whatif', 'purple']];
const TAB_FOR_ACTION = {corrigeren: 'understand', aanvullen: 'act', bezwaar: 'act', beroep: 'act', contact: 'support', status: 'support'};
/* Resident functions the studio can switch off (?verberg=a,b). Value: the tab that holds it. */
const FUNCTIES = {controleren: 'trust', inzage: 'trust', klopt_niet: 'understand', reageren: '', aanvullen: 'act', bezwaar: 'act', contact: 'support', machtigen: 'support', papier: 'support', voorlezen: '', wat_als: 'whatif'};
const FUNCTIE_VOOR_ACTIE = {corrigeren: 'klopt_niet', aanvullen: 'aanvullen', bezwaar: 'bezwaar', beroep: 'bezwaar', contact: 'contact'};
const ALTIJD = ['understand', 'support'];
// Switched off unless the studio turns them on (?verberg= lists what is off; an empty value shows everything).
const STANDAARD_UIT = ['controleren', 'papier', 'machtigen', 'voorlezen', 'wat_als'];

const S = {
  taal: Q.get('taal') || 'nl', fase: Q.get('fase') || '', tab: 'understand', size: 1, studio: Q.get('studio') !== '0', meldingen: Q.get('meldingen') === '1', versie: Q.get('versie') || '', studioData: null, themes: [], verberg: new Set((Q.has('verberg') ? Q.get('verberg') : STANDAARD_UIT.join(',')).split(',').filter(f => f in FUNCTIES)),
  rec: null, t: {}, proof: null, leaf: '', inLog: false, tamper: false, verifyInput: '', verifyResult: null,
  disputes: {}, receipts: {}, info: {soort: '', note: '', err: ''}, bez: {reden: '', err: '', open: false},
  call: {telefoon: '', dagdeel: 'ochtend', err: ''}, helper: null, paper: false, open: {},
  weergave: Q.get('weergave') || '', brief: '',
  events: [], unknown: {}, sim: Q.get('sim') === '1' || Q.get('officier') === '1', simData: null, vooraf: {vragen: null, antwoorden: {}, result: null, err: ''}, speaking: false, speakMsg: '', error: ''
};

/* ---------- helpers ---------- */
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'}[c]));
const t = (key, vars = {}) => (S.t[key] ?? key).replace(/\{(\w+)\}/g, (_, k) => vars[k] ?? `{${k}}`);
const lang = () => (S.rec && !S.rec.fallback ? S.taal : 'nl');
const fmtDag = iso => iso ? new Date(String(iso).slice(0, 10) + 'T12:00:00').toLocaleDateString(lang() === 'nl' ? 'nl-NL' : 'en-GB', {weekday: 'long', day: 'numeric', month: 'long', year: 'numeric'}).replace(',', '') : '';
const fmt = iso => iso ? new Date(String(iso).slice(0, 10) + 'T12:00:00').toLocaleDateString(lang() === 'nl' ? 'nl-NL' : 'en-GB', {day: 'numeric', month: 'long', year: 'numeric'}) : '';
const safeUrl = u => /^https?:\/\//i.test(String(u || '')) ? u : '';
const lt = v => v == null ? '' : typeof v === 'string' ? v : (v[lang()] ?? v.nl ?? Object.values(v)[0]);
const fmtCode = c => c ? c.match(/.{4}/g).join('-') : '';
const sectie = (id, html, extra = '') => `<section data-sectie='${id}' ${extra}>${html}</section>`;
const card = (color, id, html) => `<div class='card' style='--c:var(--${color})' data-sectie='${id}'>${html}</div>`;
function faseNaam(id) {
  const name = id.replace(/^fase_\d+_/, '').replace(/_SIM$/, '');
  const key = 'fase.' + name;
  if (S.t[key]) return S.t[key];
  const h = name.replace(/_/g, ' ');
  return h.charAt(0).toUpperCase() + h.slice(1);
}

/* ---------- Merkle verification (same scheme as besluitstudio/ledger/merkle.py) ---------- */
async function sha256(text) {
  const buf = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(text));
  return [...new Uint8Array(buf)].map(b => b.toString(16).padStart(2, '0')).join('');
}
function canon(v) {
  if (Array.isArray(v)) return '[' + v.map(canon).join(',') + ']';
  if (v && typeof v === 'object') return '{' + Object.keys(v).sort().map(k => JSON.stringify(k) + ':' + canon(v[k])).join(',') + '}';
  return JSON.stringify(v);
}
const depth = n => { let d = 0; while (n > 1) { n = Math.ceil(n / 2); d++; } return d; };
async function leafOf(facts) { return sha256('\u0000' + canon(facts)); }
async function inLog(leaf) {
  if (!S.proof || S.proof.proof.length !== depth(S.proof.omvang)) return false;
  let h = leaf;
  for (const p of S.proof.proof) h = await sha256('\u0001' + (p.left ? p.hash + h : h + p.hash));
  return h === S.proof.root;
}
function tampered(facts) {
  const copy = JSON.parse(JSON.stringify(facts));
  const key = Object.keys(copy.feiten || {})[0];
  if (key) copy.feiten[key] = 'gewijzigd';
  return copy;
}
async function refreshProof() {
  S.leaf = await leafOf(S.tamper ? tampered(S.rec.feiten_canoniek) : S.rec.feiten_canoniek);
  S.inLog = await inLog(S.leaf);
}

/* ---------- data ---------- */
async function getJSON(url, opts = {}) {
  const r = await fetch(url, opts);
  const body = await r.json();
  if (!r.ok) throw new Error(body.detail || r.statusText);
  return body;
}
async function load() {
  const [nl, own, themes] = await Promise.all([
    getJSON('/static/locales/nl.json'),
    S.taal === 'nl' ? {} : fetch(`/static/locales/${S.taal}.json`).then(r => (r.ok ? r.json() : {})),
    fetch('/static/themes/themes.json').then(r => (r.ok ? r.json() : []))
  ]);
  S.t = {...nl, ...own};
  S.themes = themes;
  if (S.studio) {
    const [zaken, profielen] = await Promise.all([getJSON('/v1/scenarios'), getJSON('/v1/besluitprofielen')]);
    S.studioData = {zaken, profielen};
  }
  const qp = new URLSearchParams();
  if (S.fase) qp.set('fase', S.fase);
  if (S.versie) qp.set('profielVersie', S.versie);
  const params = qp.toString() ? '?' + qp : '';
  S.rec = await getJSON(`/v1/scenarios/${SCENARIO}/burgers/${BURGER}/uitleg${params}`, {headers: {'Accept-Language': S.taal}});
  S.fase = S.rec.fase_id;
  if (S.rec.fallback) S.t = nl;
  if (eersteStap()) await loadBrief(params);
  S.proof = await getJSON(`/v1/controlecodes/${S.rec.controlecode}`);
  await refreshProof();
  if (S.sim) await loadSim();
}
// The paper letter (same source as /brief), lifted out of its page. Only a person's first step has one.
async function loadBrief(params) {
  const q = new URLSearchParams(params.slice(1));
  q.set('fase', S.fase);
  q.set('huisstijl', huisstijl());
  const j = await getJSON(`/v1/scenarios/${SCENARIO}/burgers/${BURGER}/brief?${q}`, {headers: {'Accept-Language': S.taal}});
  const art = new DOMParser().parseFromString(j.html, 'text/html').querySelector('article.papier');
  S.brief = art ? art.outerHTML : '';
}
const eersteStap = () => !!S.rec && !S.rec.tijdlijn.some(x => x.status === 'klaar');
const briefZicht = () => eersteStap() && !!S.brief && S.weergave !== 'besluit';
function zetWeergave(v) {
  S.weergave = v;
  const q = new URLSearchParams(location.search);
  q.set('weergave', v);
  history.replaceState(null, '', `${location.pathname}?${q}`);
  render();
  window.scrollTo(0, 0);
}
async function post(path, body) {
  const r = await fetch('/v1/' + path, {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(body)});
  const json = await r.json();
  if (!r.ok) throw new Error(json.detail || r.statusText);
  return json;
}
const toon = f => !S.verberg.has(f);
// Reageren only when the phase offers something to react to (aanvullen, bezwaar, beroep) and the studio allows it.
const REAGEER = ['bezwaar', 'beroep', 'aanvullen'];
const reageerActies = () => toon('reageren') ? REAGEER.map(id => actie(id)).filter(a => a && toon(FUNCTIE_VOOR_ACTIE[a.id])) : [];
const kanReageren = () => reageerActies().length > 0;
// Does the profile offer this function in the current phase at all (regardless of the studio switch)?
function aangeboden(f) {
  if (!S.rec) return true;
  if (f === 'klopt_niet') return [...S.rec.doorslaggevend, ...S.rec.overige_gegevens].some(x => x.acties.includes('corrigeren'));
  if (f === 'aanvullen') return !!actie('aanvullen');
  if (f === 'bezwaar') return !!(actie('bezwaar') || actie('beroep'));
  if (f === 'reageren') return REAGEER.some(id => actie(id));
  if (f === 'inzage') return S.rec.inzage.length > 0;
  return true;
}
const zichtbareTabs = () => TABS.filter(([id]) => ALTIJD.includes(id) || (id === 'act' ? kanReageren() : Object.entries(FUNCTIES).some(([f, tab]) => tab === id && toon(f) && aangeboden(f))));
const base = () => ({scenarioId: SCENARIO, burgerId: BURGER, faseId: S.fase});
const actie = id => S.rec.acties.find(a => a.id === id);
const receiptHtml = r => `<div class='ok' role='status'>${r.mock && S.meldingen ? t('ontvangen.mock') : t('ontvangen.ok')} ${t('ontvangen.kenmerk')}: ${esc(r.id)}${r.route ? ` · ${t('ontvangen.naar')}: ${esc(r.route)}` : ''}${r.termijn_stopt === false ? `<br>${t('ontvangen.termijn_loopt')}` : ''}${r.waarschuwing ? `<br><b>${esc(r.waarschuwing)}</b>` : ''}</div>`;

/* ---------- parts ---------- */
function merk() {
  const th = S.themes.find(x => x.id === huisstijl());
  const naam = th && th.id !== 'neutraal' ? th.naam : (S.rec ? S.rec.bestuursorgaan : '');
  return `<header class='merk'><div class='merk-binnen'><img src='/static/themes/${esc(huisstijl())}.svg' alt=''><span class='merk-lint' aria-hidden='true'></span><span class='merk-naam'>${esc(naam)}</span>${S.rec ? tools() : ''}</div></header>`;
}
function tools() {
  const talen = [...new Set([...(S.rec.talen || ['nl']), S.taal])];
  return `<div class='tools' role='toolbar' aria-label='${t('app.weergave')}'>
<label for='taal'>${t('app.taal')}:</label><select id='taal' aria-label='${t('app.taal')}' data-a='taal'>${talen.map(l => `<option value='${esc(l)}' ${l === S.taal ? 'selected' : ''}>${esc(l.toUpperCase())}</option>`).join('')}</select>
<span class='segment' role='group' aria-label='${t('app.tekstgrootte')}'><button class='btn small' data-a='size' data-v='-1' aria-label='${t('app.kleiner')}'>A−</button><button class='btn small' data-a='size' data-v='1' aria-label='${t('app.groter')}'>A+</button></span>
${toon('voorlezen') ? `<button class='btn small' data-a='speak'>${S.speaking ? t('app.stop_voorlezen') : t('app.voorlezen')}</button>` : ''}</div>`;
}
function header() {
  return `<div class='top'><div class='brand'><div><strong>${esc(S.rec.bestuursorgaan)}</strong><small>${t('app.titel')}${S.meldingen ? ' · ' + t('app.demo') : ''}</small></div></div></div>
${S.speakMsg ? `<p class='warn' role='status'>${esc(S.speakMsg)}</p>` : ''}
${S.meldingen ? `<p class='banner'>${esc(Object.values(S.rec.labels || {})[0] || t('brief.voorbeeld'))}</p>` : ''}
${S.rec.fallback ? `<p class='warn' data-sectie='taal.fallback' role='status'>${t('taal.fallback')}</p>` : ''}`;
}
function eerdere() {
  const oud = S.rec.tijdlijn.filter(x => x.status === 'klaar');
  if (!oud.length) return '';
  return card('blue', 'tijdlijn', `<details class='more' id='eerdere' ${S.open.eerdere ? 'open' : ''}><summary>${t('eerdere.titel')} (${oud.length})</summary><ul class='eerdere'>${oud.slice().reverse().map(x => `<li><b>${x.datum ? fmt(x.datum) : ''}</b> · ${esc(faseNaam(x.fase_id))}${(x.documenten || []).length ? `<br><span class='muted'>${x.documenten.map(esc).join(', ')}</span>` : ''}</li>`).join('')}</ul></details>`);
}
// Split the core message into sentences: the first is the headline, the rest is body text.
const zinnen = txt => String(txt || '').split(/(?<=[.!?])\s+(?=[A-ZÀ-Þ0-9"'‘“(])/u).filter(Boolean);
function head() {
  const r = S.rec, nu = r.tijdlijn.find(x => x.status === 'nu'), [kop = '', ...rest] = zinnen(r.kernzin);
  return `<section class='head' aria-labelledby='hl'><p class='meta'><span class='meta-datum'>${nu?.datum ? `${t('kop.datum')}: ${fmt(nu.datum)}` : ''}</span><span class='meta-zaak'>${t('kop.zaak')}: ${esc(r.scenario_id)}</span></p>
<div data-sectie='understand.kernzin'><p class='headline' id='hl'>${esc(kop)}</p>${rest.length ? `<div class='kern-rest'>${rest.map(z => `<p>${esc(z)}</p>`).join('')}</div>` : ''}</div>
${REAGEER.some(id => actie(id)) ? '' : `<p class='niets'>${t('head.niets')}</p>`}
<div class='head-acties'><p class='knoppen'>${reageerActies().map((a, i) => `<button class='btn${i ? '' : ' primary'}' data-a='actie' data-v='${a.id}'>${esc(a.label)}</button> `).join('')}${toon('contact') ? `<button class='btn' data-a='tab' data-v='support'>${t('knop.spreken')}</button>` : ''}</p>${deadline()}</div></section>`;
}
function deadline() {
  const d = S.rec.termijn;
  if (!d) return '';
  const n = d.dagen_over, lvl = d.verlopen ? 'over' : n <= 7 ? 'urgent' : n <= 14 ? 'soon' : 'ok';
  return `<p class='deadline d-${lvl}' data-sectie='understand.termijn'>${d.verlopen ? t('termijn.verlopen') : t('termijn.uiterlijk')} <b>${fmtDag(d.einddatum)}</b>${d.verlopen ? '' : ` <span class='dl-pill'>${t(n === 1 ? 'termijn.dag' : 'termijn.dagen', {n})}</span>`}</p>`;
}
function tabs() {
  return `<div class='tabs' role='tablist' aria-label='${t('app.titel')}'>${zichtbareTabs().map(([id, c]) => `<button class='tab' role='tab' id='tab-${id}' aria-controls='panel' aria-selected='${S.tab === id}' tabindex='${S.tab === id ? 0 : -1}' data-a='tab' data-v='${id}' style='--c:var(--${c})'><span class='dot' aria-hidden='true'></span>${t(id === 'trust' && !toon('controleren') ? 'tab.trust_inzage' : 'tab.' + id)}</button>`).join('')}</div>`;
}
// The rule behind a fact, as logged by the rule engine. Rule texts are Dutch source data.
function regelRegel(r) {
  if (r.soort === 'procedure') return `<div class='regel regel-procedure'>${esc(r.uitleg || '')} <span class='muted' lang='nl'>${t('regel.regel')}: ${esc(r.eis)} — ${esc(r.tekst)} (${esc(r.bron)})</span></div>`;
  const cls = r.voldoet === true ? 'regel-ok' : r.voldoet === false ? 'regel-niet' : 'regel-open';
  const mark = r.voldoet === true ? '✓ ' : r.voldoet === false ? '✗ ' : '';
  const kop = t(r.voldoet === true ? 'regel.voldoet' : r.voldoet === false ? 'regel.voldoet_niet' : 'regel.regel');
  return `<div class='regel ${cls}'>${mark}${kop}: <b lang='nl'>${esc(r.eis)}</b> <span class='muted' lang='nl'>— ${esc(r.tekst)} (${esc(r.bron)})</span></div>`;
}
function factRow(f, beslissend) {
  const d = S.disputes[f.id] || {};
  const kan = f.acties.includes('corrigeren') && toon('klopt_niet');
  return `<div class='fact${beslissend ? ' met-key' : ''}'>${beslissend ? `<span class='key'>${t('feit.beslissend')}</span>` : ''}<div><div class='feit'>${esc(f.tekst)}: <b>${esc(f.weergave)}</b></div>
${(f.regels || []).map(regelRegel).join('')}
<div class='src'>${t('feit.bron')}: ${esc(f.bron.register || f.bron.omschrijving || '')}${f.bron.houder ? `, ${t('feit.houder')}: ${esc(f.bron.houder)}` : ''}</div>
${d.receipt ? receiptHtml(d.receipt) : ''}
${d.open && !d.receipt ? `<div class='form'><label for='d-${f.id}'>${t('feit.wat_klopt_niet')}</label><textarea id='d-${f.id}' data-bind='dispute' data-id='${f.id}'>${esc(d.text || '')}</textarea>${d.err ? `<div class='err' role='alert'>${esc(d.err)}</div>` : ''}<div><button class='btn primary small' data-a='sendDispute' data-v='${f.id}'>${t('feit.verstuur')}</button> <button class='btn small' data-a='toggleDispute' data-v='${f.id}'>${t('feit.annuleer')}</button></div></div>` : ''}</div>
${kan && !d.open && !d.receipt ? `<button class='btn small' data-a='toggleDispute' data-v='${f.id}'>${t('feit.klopt_niet')}</button>` : ''}</div>`;
}
function docs() {
  const list = S.rec.documenten;
  const body = list.length ? list.map((d, i) => `<details class='more doc' id='doc-${i}' ${S.open['doc-' + i] ? 'open' : ''}><summary>${esc(d.document)} — ${t('doc.origineel')}</summary>${d.tekst ? `<pre lang='nl'>${esc(d.tekst)}</pre>` : `<p>${t('doc.bijlage')}: ${esc(typeof d.inhoud === 'string' ? d.inhoud : JSON.stringify(d.inhoud))}</p>`}</details>`).join('') : `<p class='muted'>${t('doc.geen')}</p>`;
  return card('blue', 'understand.documenten', `<h2>${t('doc.titel')}</h2>${body}`);
}
function pUnderstand() {
  const r = S.rec, alg = r.algoritme;
  const watAls = r.doorslaggevend.filter(f => f.wat_als);
  const overig = r.overige_gegevens.length ? `<div data-sectie='understand.gegevens'><details class='more' id='meer' ${S.open.meer ? 'open' : ''}><summary>${t('gegevens.overig')} (${r.overige_gegevens.length})</summary>${r.overige_gegevens.map(f => factRow(f, false)).join('')}</details></div>` : '';
  return `${card('blue', 'understand.waarom', `<h2>${t('waarom.titel')}</h2>${r.doorslaggevend.length ? `<p class='muted'>${t(r.doorslaggevend.length === 1 ? 'waarom.een' : 'waarom.aantal', {n: r.doorslaggevend.length})}${toon('klopt_niet') && aangeboden('klopt_niet') ? ' ' + t('waarom.klopt') : ''}</p>${r.doorslaggevend.map(f => factRow(f, true)).join('')}` : `<p class='muted'>${t('waarom.geen')}</p>`}${overig}`)}
<div class='grid2'>
${card('blue', 'understand.wat_als', `<h2>${t('wat_als.titel')}</h2>${watAls.length ? `<ul class='steps'>${watAls.map(f => `<li>${esc(f.wat_als)}</li>`).join('')}</ul>` : `<p>${t('wat_als.geen')}</p>`}`)}
${card('blue', 'understand.wat_nu', `<h2>${t('wat_nu.titel')}</h2><ul class='steps'>${r.acties.filter(a => toon(FUNCTIE_VOOR_ACTIE[a.id] || '') && ((TAB_FOR_ACTION[a.id] || 'act') !== 'act' || kanReageren())).map(a => `<li><button class='btn small' ${REAGEER.includes(a.id) ? `data-a='actie' data-v='${a.id}'` : `data-a='tab' data-v='${TAB_FOR_ACTION[a.id] || 'act'}'`}>${esc(a.label)}</button></li>`).join('')}</ul>`)}
</div>
${docs()}
${eerdere()}
${card('blue', 'understand.computer', `<details class='more' id='computer' ${S.open.computer ? 'open' : ''}><summary>${t('computer.titel')}${alg.kort ? ` ${esc(alg.kort)}` : ''}</summary>
${alg.echt_of_sim === 'sim' && S.meldingen ? `<p><span class='label-sim'>${t('app.sim')}</span> ${t('computer.sim')}</p>` : ''}
<p>${esc(alg.rol || '')}</p><p class='muted'>${alg.naam ? esc(alg.naam) : ''}${alg.eigenaar ? ` · ${t('computer.eigenaar')}: ${esc(alg.eigenaar)}` : ''}${alg.type ? ` · ${t('computer.type')}: ${esc(alg.type)}` : ''}</p>
<p>${safeUrl(alg.register_url) ? `<a href='${esc(alg.register_url)}'>${t('computer.register')}</a>` : ''}${safeUrl(alg.regels_url) ? ` · <a href='${esc(alg.regels_url)}'>${t('computer.regels')}</a>` : ''}</p></details>`)}`;
}
function pTrust() {
  const code = S.rec.controlecode, vr = S.verifyResult;
  const msg = vr === 'ok' ? `<div class='ok' role='status'>✓ ${t('trust.ok')}</div>` : vr === 'bad' ? `<div class='err' role='status'>✗ ${t('trust.fout')}</div>` : vr === 'other' ? `<div class='warn' role='status'>${t('trust.andere_fase', {fase: esc(faseNaam(S.verifyOther))})}</div>` : vr === 'fmt' ? `<div class='err' role='status'>${t('trust.formaat')} ${fmtCode(code)}.</div>` : '';
  return `${toon('controleren') ? card('yellow', 'trust.controlecode', `<h2>${t('trust.titel')}</h2><p>${t('trust.uitleg')}</p>
<p class='muted'>${t('trust.uw_code')}: <span class='code'>${fmtCode(code)}</span> <button class='btn small' data-a='useCode'>${t('trust.neem_over')}</button></p>
<div class='form'><label for='vcode'>${t('trust.code')}</label><input id='vcode' type='text' data-bind='verify' value='${esc(S.verifyInput)}' placeholder='XXXX-XXXX-XXXX' autocomplete='off'><div><button class='btn primary' data-a='verify'>${t('trust.controleer')}</button></div>${msg}</div>
<details id='tech' class='more' ${S.open.tech ? 'open' : ''}><summary>${t('trust.techniek')}</summary><p>${t('trust.vingerafdruk')}</p><div class='hash'>${esc(S.leaf)}</div><p>${t('trust.log')}</p>
<p>${t('trust.wortel')}:</p><div class='hash'>${esc(S.proof.root)}</div>
<p>${S.inLog ? `<span class='ok'>✓ ${t('trust.in_log')}</span>` : `<span class='err'>✗ ${t('trust.niet_in_log')}</span>`}</p>
<label class='check'><input type='checkbox' data-a='tamper' ${S.tamper ? 'checked' : ''}> ${t('trust.tamper')}</label></details>`) : ''}
${toon('inzage') && aangeboden('inzage') ? card('yellow', 'trust.inzage', `<h2>${t('inzage.titel')}</h2><p class='muted'>${t('inzage.uitleg')}</p><table><thead><tr><th>${t('inzage.wanneer')}</th><th>${t('inzage.wat')}</th><th>${t('inzage.resultaat')}</th><th><span class='sr-only'>${t('inzage.herken_niet')}</span></th></tr></thead><tbody>${S.rec.inzage.map((i, n) => `<tr><td>${fmt(i.datum)}</td><td>${esc(i.actie)}</td><td>${esc(i.resultaat_kort)}</td><td>${S.unknown[n] ? `<span class='muted'>${t('inzage.vraag_verstuurd')}</span>` : toon('klopt_niet') ? `<button class='btn small' data-a='unknown' data-v='${n}'>${t('inzage.herken_niet')}</button>` : ''}</td></tr>`).join('')}</tbody></table>`) : ''}`;
}
function pAct() {
  const aan = actie('aanvullen'), bez = actie('bezwaar'), ber = actie('beroep'), i = S.info, b = S.bez;
  const soort = i.soort || (aan && aan.accepteert[0]) || '';
  const sent = Object.entries(S.disputes).filter(([, d]) => d.receipt);
  const aanHtml = !aan ? `<p class='muted'>${t('act.niet_mogelijk')}</p>` : S.receipts.aanvullen ? receiptHtml(S.receipts.aanvullen) : `<div class='form'><label for='isoort'>${t('act.soort')}</label><select id='isoort' data-bind='info.soort'>${aan.accepteert.map(s => `<option value='${esc(s)}' ${s === soort ? 'selected' : ''}>${t('soort.' + s)}</option>`).join('')}</select>
<label for='inote'>${t('act.toelichting')}</label><textarea id='inote' data-bind='info.note'>${esc(i.note)}</textarea>${i.err ? `<div class='err' role='alert'>${esc(i.err)}</div>` : ''}<div><button class='btn primary' data-a='sendInfo'>${t('act.verstuur')}</button></div>${S.meldingen ? `<p class='muted'>${t('ontvangen.mock')}</p>` : ''}</div>`;
  const bezHtml = S.receipts.bezwaar ? `${receiptHtml(S.receipts.bezwaar)}<p class='muted'>${t('act.vooringevuld')}: ${esc(S.receipts.bezwaar.vooringevuld.naam)} · ${esc(S.receipts.bezwaar.vooringevuld.besluit || '')} · ${fmt(S.receipts.bezwaar.vooringevuld.datum)}</p>` : !b.open ? `<p>${t('act.bezwaar_uitleg')}</p><p><button class='btn primary' data-a='bezOpen'>${t('act.bezwaar_maken')}</button></p>` : `<div class='form'><label for='breden'>${t('act.bezwaar_waarom')}</label><textarea id='breden' data-bind='bez.reden'>${esc(b.reden)}</textarea>${b.err ? `<div class='err' role='alert'>${esc(b.err)}</div>` : ''}<div><button class='btn primary' data-a='sendBez'>${t('act.verstuur')}</button></div></div>`;
  const d = S.rec.termijn;
  const termijn = d ? card('green', 'act.termijn', `<h2>${t('act.termijn')} (${t('termijn.' + d.soort)})</h2><p>${d.verlopen ? t('termijn.verlopen') : t('termijn.uiterlijk')} <b>${fmtDag(d.einddatum)}</b>.</p><ul class='dl-notes'><li>${t('termijn.uitleg1')}</li><li>${t('termijn.uitleg2')}</li><li>${t('termijn.uitleg3')}</li></ul>`) : '';
  return `${termijn}${aan && toon('aanvullen') ? card('green', 'act.aanvullen', `<h2>${t('act.aanvullen')}</h2>${aanHtml}`) : ''}
${bez && toon('bezwaar') ? card('green', 'act.bezwaar', `<h2>${esc(bez.label)}</h2>${bezHtml}`) : ''}
${ber && toon('bezwaar') ? card('green', 'act.beroep', `<h2>${esc(ber.label)}</h2><p>${t('act.beroep_uitleg')}</p>`) : ''}
${sent.length ? card('green', 'act.correcties', `<h2>${t('act.correcties')}</h2><ul>${sent.map(([id, d]) => `<li>${esc(id)} → ${esc(d.receipt.route || '')} (${esc(d.receipt.id)})</li>`).join('')}</ul>`) : ''}`;
}
function pSupport() {
  const c = S.call, r = S.rec;
  return `${card('pink', 'support.status', `<h2>${t('support.status')}</h2><p class='muted'>${t('support.status_uitleg')}</p><ul class='tl'>${r.tijdlijn.filter(s => s.status !== 'later').map(s => `<li class='${s.status === 'klaar' ? 'done' : 'now'}'><b>${s.datum ? fmt(s.datum) : '…'}</b> · ${esc(faseNaam(s.fase_id))}</li>`).join('')}${S.events.map(e => `<li class='now'>${esc(e)}</li>`).join('')}</ul>`)}
<div class='grid2'>
${toon('contact') ? card('pink', 'support.contact', `<h2>${t('support.spreken')}</h2><ol class='steps'>${r.contact.map(k => `<li>${esc(k.wie)}${k.wanneer ? ` <span class='muted'>(${esc(k.wanneer)})</span>` : ''}</li>`).join('')}</ol>
${S.receipts.terugbellen ? receiptHtml(S.receipts.terugbellen) : `<div class='form'><label for='ctel'>${t('support.telefoon')}</label><input id='ctel' type='tel' data-bind='call.telefoon' value='${esc(c.telefoon)}' autocomplete='tel'><label for='cdag'>${t('support.dagdeel')}</label><select id='cdag' data-bind='call.dagdeel'>${['ochtend', 'middag'].map(s => `<option value='${s}' ${c.dagdeel === s ? 'selected' : ''}>${t('support.' + s)}</option>`).join('')}</select>${c.err ? `<div class='err' role='alert'>${esc(c.err)}</div>` : ''}<div><button class='btn primary' data-a='sendCall'>${t('support.bel_mij')}</button></div></div>`}
<p class='warn'>${t('support.termijn_loopt')}</p>`) : ''}
${card('pink', 'support.hulp', `<h2>${t('support.hulp')}</h2><ul class='steps'>${r.hulp.map(h => `<li><b>${esc(h)}</b></li>`).join('')}<li>${t('support.vertrouwd')}</li></ul>
${r.machtigen && toon('machtigen') ? (S.helper ? `<div class='ok' role='status'>${t('support.geef_code')}: <span class='code'>${esc(S.helper)}</span></div><button class='btn small' data-a='revoke'>${t('support.intrekken')}</button>` : `<p>${t('support.machtigen')}</p><button class='btn primary' data-a='share'>${t('support.maak_code')}</button>`) : ''}`)}
</div>
${toon('papier') ? card('pink', 'support.vorm', `<h2>${t('support.vorm')}</h2><button class='btn' data-a='paper' ${S.paper ? 'disabled' : ''}>${S.paper ? t('support.papier_ok') : t('support.papier')}</button><p class='muted'>${t('support.vorm_uitleg')}</p>`) : ''}`;
}
function pWhatif() {
  const v = S.vooraf;
  if (v.vragen === null) return card('purple', 'whatif.vooraf', `<h2>${t('whatif.titel')}</h2><p class='muted'>${t('whatif.laden')}</p>`);
  if (!v.vragen.length) return card('purple', 'whatif.vooraf', `<h2>${t('whatif.titel')}</h2><p class='muted'>${t('whatif.binnenkort')}</p>`);
  const r = v.result;
  const res = r ? `<div class='${r.match ? 'ok' : 'warn'}' role='status'><p><b>${esc(r.uitleg)}</b></p>${r.kernzin ? `<p>${esc(r.kernzin)}</p>` : ''}${r.wat_regelen.length ? `<p>${t('whatif.regelen')}</p><ul>${r.wat_regelen.map(x => `<li>${esc(x)}</li>`).join('')}</ul>` : ''}</div>` : '';
  return card('purple', 'whatif.vooraf', `<h2>${t('whatif.titel')}</h2><p class='muted'>${t('whatif.uitleg')}</p>
${v.vragen.map(q => `<fieldset class='form'><legend>${esc(lt(q.vraag))}</legend>${q.opties.map(o => `<label class='check'><input type='radio' name='vq-${esc(q.id)}' value='${esc(o)}' data-a='vooraf' data-v='${esc(q.id)}' ${v.antwoorden[q.id] === o ? 'checked' : ''}> ${esc(S.t['whatif.optie.' + o] || o)}</label>`).join(' ')}</fieldset>`).join('')}
${v.err ? `<div class='err' role='alert'>${esc(v.err)}</div>` : ''}<p><button class='btn primary' data-a='voorafCheck'>${t('whatif.bekijk')}</button></p>${res}`);
}
async function loadVooraf() {
  if (S.vooraf.vragen !== null) return;
  const p = await getJSON(`/v1/besluitprofielen/${encodeURIComponent(S.rec.profiel_id)}/versies/${S.rec.profiel_versie}`);
  S.vooraf.vragen = (p.vooraf && p.vooraf.vragen) || [];
}
const PANELS = {understand: pUnderstand, trust: pTrust, act: pAct, support: pSupport, whatif: pWhatif};

/* ---------- studio frame: system settings, never part of the resident view ---------- */
const nice = id => id.replace(/_/g, ' ').replace(/\b\w/g, c => c.toUpperCase());
function studio() {
  const d = S.studioData;
  if (!d) return '';
  const zaak = d.zaken.find(z => z.id === SCENARIO);
  const burgers = zaak ? zaak.burgers : [];
  const mij = burgers.find(b => b.id === BURGER);
  const prof = d.profielen.find(p => p.scenarios.includes(SCENARIO));
  const versie = S.rec ? String(S.rec.profiel_versie) : S.versie;
  const huidig = S.fase || S.rec?.fase_id;
  const volgende = mij ? mij.fases[mij.fases.indexOf(huidig) + 1] : undefined;
  const talen = [...new Set([...(S.rec?.talen || ['nl']), 'nl', 'en', S.taal])];
  const sel = (id, label, opts, cur) => `<label for='st-${id}'>${label}</label><select id='st-${id}' data-studio='${id}'>${opts.map(([v, l]) => `<option value='${esc(v)}' ${String(v) === String(cur) ? 'selected' : ''}>${esc(l)}</option>`).join('')}</select>`;
  const chk = (id, label, on) => `<label class='check'><input type='checkbox' id='st-${id}' data-studio='${id}' ${on ? 'checked' : ''}> ${label}</label>`;
  return `<aside class='studio' aria-label='Besluitstudio-instellingen'><h2>Besluitstudio</h2><p class='studio-sub'>${t('studio.uitleg')}</p>
<fieldset><legend>${t('studio.situatie')}</legend>
${sel('zaak', t('studio.zaak'), d.zaken.map(z => [z.id, `${z.id} · ${z.titel}`]), SCENARIO)}
${sel('inwoner', t('studio.inwoner'), burgers.map(b => [b.id, nice(b.id)]).concat(mij ? [] : [[BURGER, nice(BURGER)]]), BURGER)}
${mij ? sel('fase', t('studio.fase'), mij.fases.map(f => [f, faseNaam(f)]), S.fase) : ''}
${volgende ? `<button type='button' class='studio-volgende' data-a='volgende' data-v='${esc(volgende)}'>${t('studio.volgende')} <span aria-hidden='true'>→</span></button>`
  : mij && mij.fases.length > 1 ? `<button type='button' class='studio-volgende' data-a='volgende' data-v='${esc(mij.fases[0])}'><span aria-hidden='true'>↻</span> ${t('studio.opnieuw')}</button>` : ''}
${S.brief && eersteStap() ? `<span class='segment studio-weergave' role='group' aria-label='${t('studio.weergave_inwoner')}'>${[['brief', briefZicht()], ['besluit', !briefZicht()]].map(([v, aan]) => `<button type='button' class='btn small' data-a='weergave' data-v='${v}' aria-pressed='${aan}'>${t('studio.' + v)}</button>`).join('')}</span>` : ''}
</fieldset>
<details id='st-functies' class='studio-blok' ${S.open['st-functies'] ? 'open' : ''}><summary>${t('studio.functies')}</summary>
${Object.keys(FUNCTIES).map(f => `<div class='functie'><label class='check'><input type='checkbox' id='st-f-${f}' data-functie='${f}' aria-describedby='st-w-${f}' ${toon(f) ? 'checked' : ''}> <span>${t('functie.' + f)}${aangeboden(f) ? '' : ` <small class='studio-niet'>(${t('studio.niet_in_fase')})</small>`}</span></label><small class='studio-waar' id='st-w-${f}'>${t('functie_waar.' + f)}</small></div>`).join('')}
</details>
<details id='st-weergave' class='studio-blok' ${S.open['st-weergave'] ? 'open' : ''}><summary>${t('studio.weergave')}</summary>
${sel('taal', t('studio.taal'), talen.map(l => [l, l.toUpperCase()]), S.taal)}
${sel('huisstijl', t('studio.huisstijl'), [['', `${t('studio.auto')} (${S.rec?.huisstijl || 'neutraal'})`]].concat(S.themes.map(x => [x.id, x.naam])), Q.get('huisstijl') || '')}
${prof ? sel('versie', t('studio.versie'), prof.versies.map(v => [v, `v${v}${v === Math.max(...prof.versies) ? ' · ' + t('studio.nieuwste') : ''}`]), versie) : ''}
${chk('sim', t('sim.toon'), S.sim)}
${chk('meldingen', t('studio.meldingen'), S.meldingen)}
</details>
${S.rec ? `<dl class='studio-info'><dt>${t('studio.profiel')}</dt><dd>${esc(S.rec.profiel_id)} v${esc(S.rec.profiel_versie)}</dd><dt>${t('studio.algoritme')}</dt><dd>${esc(S.rec.algoritme.naam || '')} (${esc(S.rec.algoritme.echt_of_sim || '')})</dd><dt>${t('trust.uw_code')}</dt><dd><span class='code'>${fmtCode(S.rec.controlecode)}</span></dd></dl>` : ''}
<p><a class='studio-link' href='${esc(location.pathname)}?${esc(new URLSearchParams({...Object.fromEntries(new URLSearchParams(location.search)), studio: '0'}).toString())}'>${t('studio.los')}</a></p></aside>`;
}
function studioGo(id, value) {
  const q = new URLSearchParams(location.search);
  if (id === 'zaak' || id === 'inwoner') {
    const zaak = id === 'zaak' ? value : SCENARIO;
    const z = S.studioData.zaken.find(x => x.id === zaak);
    const burger = id === 'inwoner' ? value : (z && z.burgers[0] ? z.burgers[0].id : BURGER);
    const wie = z && z.burgers.find(b => b.id === burger);
    // Start at the first step of this person's flow, not at the end.
    if (wie && wie.fases.length) q.set('fase', wie.fases[0]); else q.delete('fase');
    if (id === 'zaak') q.delete('versie');
    q.delete('weergave');
    location.href = `/burger/${encodeURIComponent(zaak)}/${encodeURIComponent(burger)}?${q}`;
    return;
  }
  if (value === '') q.delete(id); else q.set(id, value);
  if (id === 'fase') q.delete('weergave');
  location.search = q.toString();
}

/* House style: the case (profile) decides; the studio may override it with ?huisstijl= */
function huisstijl() {
  const ids = S.themes.map(x => x.id);
  const want = Q.get('huisstijl') || (S.rec && S.rec.huisstijl) || 'neutraal';
  return ids.includes(want) ? want : 'neutraal';
}
function themeCss() {
  let link = document.getElementById('huisstijl-css');
  if (!link) { link = document.createElement('link'); link.id = 'huisstijl-css'; link.rel = 'stylesheet'; document.head.appendChild(link); }
  const href = `/static/themes/${huisstijl()}.css`;
  if (link.getAttribute('href') !== href) link.setAttribute('href', href);
}
function frame(resident) {
  // Demo markers inside case data, such as "(fictief)", are only shown when demo notices are on.
  if (!S.meldingen) resident = resident.replace(/\s?\((fictief|fictional|SIM)\)/gi, '');
  resident = `<div class='burger' data-huisstijl='${esc(huisstijl())}'>${resident}</div>`;
  return S.studio ? `<div class='studio-layout'>${studio()}<div class='preview'>${resident}</div></div>` : resident;
}
function render() {
  const focus = document.activeElement && document.activeElement.id;
  if (S.error) { app.innerHTML = frame(`<div class='wrap'><p class='err'>${t('app.fout')} ${esc(S.error)}</p></div>`); document.documentElement.dataset.klaar = '1'; return; }
  themeCss();
  if (!zichtbareTabs().some(([id]) => id === S.tab)) S.tab = 'understand';
  document.documentElement.lang = lang();
  document.documentElement.dir = ['ar', 'he', 'fa', 'ur'].includes(lang()) ? 'rtl' : 'ltr';
  document.title = t('app.titel');
  if (briefZicht()) {
    // Demo notices inside the letter follow the studio switch, like everywhere else.
    const brief = S.meldingen ? S.brief : S.brief.replace(/<p class="mock">[\s\S]*?<\/p>/, '');
    app.innerHTML = frame(`<div class='bureau'>${brief}</div>`);
    pagineer(app.querySelector('.papier'));
    if (focus) { const el = document.getElementById(focus); if (el) el.focus(); }
    document.documentElement.dataset.klaar = '1';
    return;
  }
  app.innerHTML = frame(`${merk()}<div class='wrap'>${header()}${head()}${tabs()}<div id='panel' class='panel' role='tabpanel' aria-labelledby='tab-${S.tab}'>${PANELS[S.tab]()}</div>${S.meldingen ? `<p class='foot'>${t('app.voet')}</p>` : ''}</div>`);
  if (focus) { const el = document.getElementById(focus); if (el) el.focus(); }
  document.documentElement.dataset.klaar = '1';
  if (S.sim) overlay();
}


/* ---------- simulation overlay (studio only) ---------- */
async function loadSim() {
  if (S.simData) return;
  const runs = (await getJSON(`/v1/simulatieresultaten?scenarioId=${encodeURIComponent(SCENARIO)}`))
    .filter(r => r.run.profielId === S.rec.profiel_id && r.run.profielVersie <= S.rec.profiel_versie);
  // Findings of this profile version, or else of the latest earlier version (they explain why this version exists).
  S.simVersie = Math.max(0, ...runs.map(r => r.run.profielVersie));
  S.simData = runs.filter(r => r.run.profielVersie === S.simVersie)
    .flatMap(r => r.bevindingen.map(b => ({...b, variant: r.run.variant, engine: r.run.engine})))
    .filter(b => b.burgerId === BURGER && b.fase === S.fase);
}
function overlay() {
  const panel = document.createElement('p');
  panel.className = 'sim-label';
  panel.setAttribute('role', 'note');
  const versie = S.simVersie && S.simVersie !== S.rec.profiel_versie ? ' ' + t('sim.versie', {v: S.simVersie}) : '';
  panel.textContent = t('sim.label') + versie + (S.simData.length ? '' : ' — ' + t('sim.geen'));
  const kop = app.querySelector('.wrap .top');
  if (kop) kop.after(panel); else app.querySelector('.wrap').prepend(panel);
  const bySection = {};
  for (const b of S.simData) (bySection[b.sectie] ||= []).push(b);
  for (const el of app.querySelectorAll('[data-sectie]')) {
    const list = bySection[el.dataset.sectie];
    if (!list) continue;
    const bumps = list.filter(b => b.bump).length;
    const m = document.createElement('details');
    m.className = 'sim-marker' + (bumps ? ' has-bumps' : '');
    m.innerHTML = `<summary>⚑ ${bumps} ${t('sim.knelpunten')}</summary>` + list.map(b => `<div class='sim-item'><b>${esc(b.persona)}</b>${b.bump ? ` <span class='label-sim'>${esc(b.bump)}</span>` : ''}<blockquote>“${esc(b.antwoord || b.zin)}”</blockquote>${b.suggestie ? `<p>${t('sim.suggestie')} (<code>${esc(b.suggestie.pad)}</code>): ${esc(b.suggestie.nieuw)}</p>` : ''}</div>`).join('');
    el.prepend(m);
  }
}

/* ---------- actions ---------- */
function goTab(v) {
  S.tab = v;
  if (v === 'whatif' && S.vooraf.vragen === null) loadVooraf().then(render).catch(e => { S.vooraf.vragen = []; S.vooraf.err = e.message; render(); });
  render(); const el = document.getElementById('tab-' + v); if (el) el.focus(); }
function navigate(params) {
  const q = new URLSearchParams(location.search);
  for (const [k, v] of Object.entries(params)) q.set(k, v);
  location.search = q.toString();
}
async function doVerify() {
  const n = S.verifyInput.toUpperCase().replace(/[^0-9A-F]/g, '');
  if (n.length !== 12) { S.verifyResult = 'fmt'; return; }
  if (n === S.leaf.slice(0, 12).toUpperCase() && S.inLog) { S.verifyResult = 'ok'; return; }
  S.verifyResult = 'bad';
  if (S.tamper) return;
  // A genuine code of another phase or letter of this case is not tampering: say where it belongs.
  try {
    const r = await fetch(`/v1/controlecodes/${n}`);
    const c = r.ok ? await r.json() : null;
    if (c && c.geldig && c.scenarioId === SCENARIO && c.burgerId === BURGER && c.faseId !== S.fase) {
      S.verifyResult = 'other'; S.verifyOther = c.faseId;
    }
  } catch (e) { /* offline: keep 'bad' */ }
}
function speak() {
  if (!('speechSynthesis' in window)) { S.speakMsg = t('app.voorlezen_kan_niet'); render(); return; }
  if (S.speaking) { speechSynthesis.cancel(); S.speaking = false; render(); return; }
  const u = new SpeechSynthesisUtterance(document.querySelector('.head').innerText + '. ' + document.getElementById('panel').innerText);
  u.lang = lang();
  u.onend = () => { S.speaking = false; render(); };
  S.speaking = true; speechSynthesis.speak(u); render();
}
async function attempt(fn, onError) {
  try { await fn(); } catch (e) { onError(e.message); }
  render();
}

app.addEventListener('click', async e => {
  if (e.target.closest('.papier a.qr')) { e.preventDefault(); return zetWeergave('besluit'); }
  const el = e.target.closest('[data-a]');
  if (!el || el.tagName === 'SELECT') return;
  const a = el.dataset.a, v = el.dataset.v;
  if (a === 'tab') return goTab(v);
  if (a === 'volgende') return studioGo('fase', v);
  if (a === 'weergave') return zetWeergave(v);
  if (a === 'actie') {
    if (v === 'bezwaar' && !S.receipts.bezwaar) S.bez.open = true;
    goTab('act');
    const kaart = document.querySelector(`#panel [data-sectie='act.${v}']`);
    if (kaart) {
      // Go straight to the form when there is one; otherwise to the card's heading.
      const doel = kaart.querySelector('textarea') || kaart.querySelector('h2');
      if (doel.tagName === 'H2') doel.tabIndex = -1;
      doel.focus(); kaart.scrollIntoView({block: 'nearest'});
    }
    return;
  }
  if (a === 'size') { S.size = Math.min(1.5, Math.max(0.85, S.size + 0.1 * Number(v))); document.documentElement.style.setProperty('--fs', (16 * S.size).toFixed(1) + 'px'); return; }
  if (a === 'speak') return speak();
  if (a === 'toggleDispute') { const d = S.disputes[v] || (S.disputes[v] = {text: ''}); d.open = !d.open; d.err = ''; render(); const ta = document.getElementById('d-' + v); if (ta) ta.focus(); return; }
  if (a === 'sendDispute') {
    const d = S.disputes[v];
    if (!d.text || !d.text.trim()) { d.err = t('feit.leeg'); return render(); }
    return attempt(async () => { d.receipt = await post('correctieverzoeken', {...base(), feitId: v, toelichting: d.text}); d.open = false; S.events.push(t('feit.klopt_niet') + ': ' + v); }, m => { d.err = m; });
  }
  if (a === 'useCode') { S.verifyInput = fmtCode(S.rec.controlecode); S.verifyResult = null; return render(); }
  if (a === 'verify') { await doVerify(); return render(); }
  if (a === 'vooraf') { S.vooraf.antwoorden[v] = el.value; S.vooraf.result = null; return; }
  if (a === 'voorafCheck') {
    const vo = S.vooraf;
    if (vo.vragen.some(q => !vo.antwoorden[q.id])) { vo.err = t('whatif.alles'); return render(); }
    vo.err = '';
    return attempt(async () => {
      const r = await fetch('/v1/vooraf-checks', {method: 'POST', headers: {'Content-Type': 'application/json', 'Accept-Language': lang()}, body: JSON.stringify({profielId: S.rec.profiel_id, profielVersie: S.rec.profiel_versie, antwoorden: vo.antwoorden})});
      const json = await r.json();
      if (!r.ok) throw new Error(json.detail || r.statusText);
      vo.result = json;
    }, m => { vo.err = m; });
  }
  if (a === 'tamper') { S.tamper = el.checked; await refreshProof(); if (S.verifyResult) await doVerify(); return render(); }
  if (a === 'unknown') { S.unknown[v] = true; return render(); }
  if (a === 'sendInfo') {
    const soort = S.info.soort || actie('aanvullen').accepteert[0];
    return attempt(async () => { S.receipts.aanvullen = await post('aanvullingen', {...base(), soort, toelichting: S.info.note}); S.events.push(t('act.aanvullen')); }, m => { S.info.err = m; });
  }
  if (a === 'bezOpen') { S.bez.open = true; render(); const ta = document.getElementById('breden'); if (ta) ta.focus(); return; }
  if (a === 'sendBez') {
    if (S.bez.reden.trim().length < 5) { S.bez.err = t('act.bezwaar_kort'); return render(); }
    return attempt(async () => { S.receipts.bezwaar = await post('bezwaren', {...base(), gronden: S.bez.reden}); S.events.push(t('act.bezwaar_maken')); }, m => { S.bez.err = m; });
  }
  if (a === 'sendCall') {
    if (S.call.telefoon.replace(/[^0-9]/g, '').length < 10) { S.call.err = t('support.telefoon_fout'); return render(); }
    return attempt(async () => { S.receipts.terugbellen = await post('terugbelverzoeken', {scenarioId: SCENARIO, burgerId: BURGER, dagdeel: S.call.dagdeel, telefoon: S.call.telefoon}); S.events.push(t('support.bel_mij')); }, m => { S.call.err = m; });
  }
  if (a === 'share') { const ch = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789'; let c = ''; for (let i = 0; i < 8; i++) { c += ch[Math.floor(Math.random() * ch.length)]; if (i === 3) c += '-'; } S.helper = c; return render(); }
  if (a === 'revoke') { S.helper = null; return render(); }
  if (a === 'paper') { S.paper = true; S.events.push(t('support.papier_ok')); return render(); }
});
function bind(el) {
  const b = el.dataset.bind;
  if (!b) return;
  if (b === 'dispute') { S.disputes[el.dataset.id].text = el.value; return; }
  if (b === 'verify') { S.verifyInput = el.value; return; }
  const [o, k] = b.split('.');
  S[o][k] = el.value;
}
app.addEventListener('input', e => bind(e.target));
app.addEventListener('change', e => {
  const fn = e.target.dataset.functie;
  if (fn) {
    if (e.target.checked) S.verberg.delete(fn); else S.verberg.add(fn);
    const q = new URLSearchParams(location.search);
    q.set('verberg', [...S.verberg].join(','));
    history.replaceState(null, '', `${location.pathname}?${q}`);
    return render();
  }
  const st = e.target.dataset.studio;
  if (st === 'sim' || st === 'meldingen') {
    S[st] = e.target.checked;
    const q = new URLSearchParams(location.search);
    if (S[st]) q.set(st, '1'); else q.delete(st);
    history.replaceState(null, '', `${location.pathname}?${q}`);
    if (st === 'sim' && S.sim) return attempt(loadSim, m => { S.sim = false; S.speakMsg = m; });
    return render();
  }
  if (st) return studioGo(st, e.target.value);
  if (e.target.dataset.a === 'taal') return navigate({taal: e.target.value});
  bind(e.target);
});
app.addEventListener('toggle', e => { if (e.target.tagName === 'DETAILS' && e.target.id) S.open[e.target.id] = e.target.open; }, true);
app.addEventListener('keydown', async e => {
  if (e.target.getAttribute && e.target.getAttribute('role') === 'tab') {
    const ids = zichtbareTabs().map(x => x[0]); let i = ids.indexOf(S.tab);
    if (e.key === 'ArrowRight') i = (i + 1) % ids.length; else if (e.key === 'ArrowLeft') i = (i + ids.length - 1) % ids.length;
    else if (e.key === 'Home') i = 0; else if (e.key === 'End') i = ids.length - 1; else return;
    e.preventDefault(); goTab(ids[i]); return;
  }
  if (e.key === 'Enter' && e.target.id === 'vcode') { e.preventDefault(); await doVerify(); render(); }
});

// A4 pages depend on the width: spread the letter again after a resize.
addEventListener('resize', () => { if (briefZicht()) pagineer(app.querySelector('.papier')); });
load().then(render).catch(err => { S.error = err.message; render(); });
