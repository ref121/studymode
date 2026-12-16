'use strict';
/* Self-practice PWA. No server, no accounts: progress lives only in this device's localStorage. */

const KEY = 'csp.v1';
const DAY = 86400000;
const SESSION_SIZE = 10;
const WRITE_TYPES = new Set([]);             // free code writing: never reveal a full solution
const TYPE_LABEL = {
  mcq: 'רב־ברירה', tf: 'נכון / לא נכון', output: 'חיזוי פלט', trace: 'טבלת מעקב', bug: 'ציד באגים',
  parsons: 'סידור שורות קוד', fill: 'השלמת קוד', value: 'מה הערך?',
  pseudo: 'פסאודו־קוד לקוד', state: 'מעקב אחרי מצב הצב', draw: 'מה הקוד יצייר?', opm: 'אובייקט, פעולה ופרמטר',
  cond: 'השלמת תנאי', loop: 'השלמת לולאה', memory: 'מעקב אחרי זיכרון', reverse: 'הנדסה לאחור'
};
const PRAISE = ['מעולה!', 'בדיוק!', 'יפה מאוד!', 'כל הכבוד!', 'אלופים!'];

const app = document.getElementById('app');
const preview = new URLSearchParams(location.search).has('preview'); // quick look: all units open on this visit
let S = load();
let CLASS = null;
let ANALYTICS = null;  // {form, entry} from content/index.json; empty = off

/* Anonymous counting: one short line per event to the teacher's Google Form, e.g.
   "answer|grade8-python|phone|app|SP03-001:second:10" (question, outcome, first wrong choice).
   No name, no device id, no free text a student typed. Not sent in teacher mode, in ?preview, or offline. */
function track(event, detail) {
  try {
    if (!ANALYTICS || !ANALYTICS.form || !ANALYTICS.entry || S.teacher || S.noCount || preview || navigator.onLine === false) return;
    const coarse = window.matchMedia && matchMedia('(pointer: coarse)').matches;
    const device = coarse || /Mobi|Android|iPhone|iPad/i.test(navigator.userAgent) ? 'phone' : 'computer';
    const mode = window.matchMedia && matchMedia('(display-mode: standalone)').matches ? 'app' : 'browser';
    const line = [event, (S.cls && S.cls.id) || '-', device, mode, String(detail || '').slice(0, 200)].join('|');
    const body = new URLSearchParams({ [ANALYTICS.entry]: line });
    fetch(ANALYTICS.form, { method: 'POST', mode: 'no-cors', body }).catch(() => {});
  } catch (e) { /* counting must never break practice */ }
}

/* ---------- storage ---------- */
function load() {
  try { return Object.assign({ cls: null, progress: {}, streak: { last: null, days: 0 }, timer: null }, JSON.parse(localStorage.getItem(KEY) || '{}')); }
  catch (e) { return { cls: null, progress: {}, streak: { last: null, days: 0 }, timer: null }; }
}
function save() { try { localStorage.setItem(KEY, JSON.stringify(S)); } catch (e) { /* private mode: keep in memory */ } }

/* ---------- text helpers: Hebrew RTL, code always LTR ---------- */
function esc(s) { return String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c])); }
function rich(s) {
  return String(s).split('`').map((part, i) => i % 2
    ? `<code dir="ltr">${esc(part)}</code>`
    : esc(part).replace(/(^|[\s(:])([-−]\d+(?:\.\d+)?)/g, '$1<span class="num" dir="ltr">$2</span>')).join('');
}
function codeBlock(src) {
  const lines = String(src).split('\n').map((l, i) =>
    `<span class="ln">${i + 1}</span>${esc(l).replace(/_{4}/g, '<span class="blank">____</span>')
      .replace(/\[\[(\d+)\]\]/g, (m, b) => `<span class="blank" data-b="${b}">?${+b + 1}</span>`)}`);
  return `<pre class="code" dir="ltr">${lines.join('\n')}</pre>`;
}
const normOut = s => String(s).replace(/\r/g, '').split('\n').map(l => l.replace(/\s+$/, '')).join('\n').replace(/\n+$/, '');
const shuffle = a => { a = a.slice(); for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };
const pct = x => Math.round((x || 0) * 100);
const today = () => { const d = new Date(); d.setHours(0, 0, 0, 0); return d.getTime(); };

/* ---------- progress, mastery, spaced repetition ---------- */
function rec(id) { return S.progress[id] || (S.progress[id] = { box: 0, seen: 0, wrong: 0, due: 0 }); }
/* Mastery of a question:
   - never wrong: one correct first-try answer = mastered (1);
   - had a mistake: it is in "my mistakes" until two correct first-try answers in a row, on different days (spaced review):
     one = 0.5, two = 1. */
function streakOf(r) {
  if (r.streak === undefined) r.streak = r.wrong ? Math.min(r.box || 0, 2) : ((r.box || 0) >= 1 ? 1 : 0);  // older saved progress
  return r.streak;
}
function qScore(id) {
  const r = S.progress[id]; if (!r) return 0;
  const k = streakOf(r);
  return !r.wrong ? (k >= 1 ? 1 : 0) : k >= 2 ? 1 : k === 1 ? 0.5 : 0;
}
function mastery(qs) { return qs.length ? qs.reduce((a, q) => a + qScore(q.id), 0) / qs.length : null; }
function coreOf(pred) { return CLASS.questions.filter(q => !q.enrichment && pred(q)); }
function unitQs(u) { return coreOf(q => q.unit === u.id); }
function topicQs(t) { return coreOf(q => q.topic === t.id); }
function allTopicQs(t) { return CLASS.questions.filter(q => q.topic === t.id); }
function unitOpen(i) {
  // Open: teacher mode, the first unit, and every unit up to settings.open_through (where the class is now).
  // After that, a unit opens when the previous unit that has questions reaches the threshold (85%).
  if (S.teacher || preview || i === 0) return true;
  const through = CLASS.units.findIndex(u => u.id === CLASS.settings.open_through);
  if (i <= through) return true;
  let j = i - 1;
  while (j > 0 && mastery(unitQs(CLASS.units[j])) === null) j--;
  const m = mastery(unitQs(CLASS.units[j]));
  return unitOpen(j) && (m === null || m >= CLASS.settings.unlock_threshold);
}
function openUnitIds() { return new Set(CLASS.units.filter((u, i) => !u.review && unitOpen(i)).map(u => u.id)); }
/* A review unit (before an exam) is not part of the course: it has its own card on the home page, open to everyone,
   until the morning of review.until (local time). It is kept last in the class file so course indexes do not move. */
function activeReview() {
  return CLASS.units.find(u => u.review && Date.now() < new Date(u.review.until + 'T00:00:00').getTime()) || null;
}
function reviewCard() {
  const r = activeReview(); if (!r) return '';
  const m = mastery(unitQs(r));
  const topics = r.topics.filter(t => topicQs(t).length).map(t => { const tm = mastery(topicQs(t));
    return `<button data-topic="${t.id}"><div class="row"><span>${esc(t.title)}</span><span class="stars" aria-label="${pct(tm)} אחוז">${stars(tm)}</span></div>
      <div class="bar"><span style="width:${pct(tm)}%"></span></div></button>`; }).join('');
  return `<section class="card review"><div class="row"><h2>${esc(r.title)}</h2><span class="pill">${pct(m)}%</span></div>
    <p class="muted">${esc(r.review.label)}. תרגול ממוקד ומבחן חזרה באותו מבנה.</p>
    <div class="stack" style="margin-top:8px">${topics}
      <button class="primary" id="revExam">📝 מבחן חזרה (${r.review.exam.reduce((a, [, n]) => a + n, 0)} שאלות)</button></div></section>`;
}
function reviewExam() {
  const r = activeReview(); if (!r) return home();
  const qs = r.review.exam.flatMap(([tid, n]) => pick(CLASS.questions.filter(q => q.topic === tid)).slice(0, n));
  exam(qs, 0, 'rev_exam_done');
}
function stars(m) { const n = (CLASS.settings.stars || []).filter(t => (m || 0) >= t).length; return '★'.repeat(n) + `<span class="off">${'★'.repeat(3 - n)}</span>`; }
function mistakes() { return CLASS.questions.filter(q => { const r = S.progress[q.id]; return r && r.wrong > 0 && streakOf(r) < 2; }); }
function dueMistakes() { const now = Date.now(); return mistakes().filter(q => S.progress[q.id].due <= now); }

function choiceOf(q, value) {  // a wrong pick that is one of the offered options (never free text)
  const offered = new Set([...(q.options || []), ...(q.blanks || []).flatMap(b => b.options)]);
  if (typeof value === 'string' && offered.has(value)) return value;
  if (Array.isArray(value) && q.blanks && value.every(v => v === null || offered.has(v))) return value.map(v => v ?? '?').join(' / ');
  if (typeof value === 'number' && q.lines && q.type === 'bug') return 'line ' + (value + 1);
  return '';
}
function record(q, outcome, wrongPick) {           // outcome: 'first' | 'second' | 'fail'
  track('answer', [q.id, outcome, wrongPick || ''].join(':').replace(/:+$/, ''));
  const r = rec(q.id), now = Date.now();
  r.seen++;
  streakOf(r);
  if (outcome === 'first') {
    if (!r.wrong || now >= r.due) { r.streak++; r.due = today() + DAY; }  // a mistake is reviewed again on another day
  } else { r.wrong++; r.streak = 0; r.due = today(); }
  const t = today();
  if (S.streak.last !== t) { S.streak.days = S.streak.last === t - DAY ? S.streak.days + 1 : 1; S.streak.last = t; }
  save();
}
function streakDays() { return S.streak.last >= today() - DAY ? S.streak.days : 0; }

/* ---------- screens ---------- */
async function boot() {
  if ('serviceWorker' in navigator) navigator.serviceWorker.register('sw.js').catch(() => {});
  if (S.teacher && !S.cls) return pickClass();
  if (S.cls) {
    // Is the class code still the same? (one tiny static file; offline the check is skipped)
    let idx = null;
    try { idx = await fetchJSON('content/index.json'); } catch (e) { /* offline */ }
    if (idx) ANALYTICS = idx.analytics || null;
    if (idx && !S.teacher) {
      const c = idx.classes.find(x => x.id === S.cls.id);
      if (!c || normCode(c.code) !== normCode(S.cls.code)) {
        S.cls = null; save();  // progress stays on the device
        return join('קוד הכיתה התחלף. הקלידו את הקוד החדש, וההתקדמות שלכם תחכה לכם.', 'hint');
      }
      S.cls.file = c.file;
    }
    try { CLASS = await fetchJSON('content/' + S.cls.file); track('open'); return home(); }
    catch (e) { /* offline with no cache, or the class was removed */ }
  }
  join();
}
const normCode = s => String(s).toUpperCase().replace(/[\s\-_]/g, '');
async function fetchJSON(url) { const r = await fetch(url, { cache: 'no-cache' }); if (!r.ok) throw new Error(r.status); return r.json(); }

function join(msg, kind) {
  app.innerHTML = `
    <h1>מתרגלים קוד</h1>
    <p class="muted">מקלידים את קוד הכיתה שקיבלתם מהמורה, ומתחילים לתרגל.</p>
    <div class="card stack">
      <label for="code">קוד כיתה</label>
      <input id="code" class="ltr" autocomplete="off" autocapitalize="characters" dir="ltr" spellcheck="false" placeholder="הקוד מהמורה">
      <button class="primary" id="go">כניסה</button>
      ${msg ? `<div class="feedback ${kind || 'bad'}">${esc(msg)}</div>` : ''}
    </div>
    <p class="muted footer">אין הרשמה ואין איסוף מידע. ההתקדמות נשמרת רק במכשיר הזה.</p>`;
  const go = async () => {
    const code = normCode(document.getElementById('code').value);
    if (!code) return;
    try {
      const idx = await fetchJSON('content/index.json');
      if (idx.teacher && await sha256(idx.teacher.salt + code) === idx.teacher.sha256) {
        S.teacher = true; S.noCount = true; save(); return pickClass(idx);  // the teacher's devices are never counted, even as a student
      }
      ANALYTICS = idx.analytics || null;
      const c = idx.classes.find(x => normCode(x.code) === code);
      if (!c) return join('לא מצאנו כיתה עם הקוד הזה. בדקו שוב את הקוד.');
      S.cls = { code: c.code, file: c.file, id: c.id }; save();
      CLASS = await fetchJSON('content/' + c.file); track('join'); home();
    } catch (e) {
      // offline, or the site was published without its content (a server answer such as 404)
      join(e.message && /^\d+$/.test(e.message) && navigator.onLine !== false
        ? `התוכן של האתר עוד לא פורסם (שגיאה ${e.message}). נסו שוב מאוחר יותר.`
        : 'אין חיבור לאינטרנט. בכניסה הראשונה צריך חיבור.');
    }
  };
  document.getElementById('go').onclick = go;
  document.getElementById('code').onkeydown = e => { if (e.key === 'Enter') go(); };
}

async function sha256(text) {
  const bytes = new TextEncoder().encode(text);
  if (window.crypto && crypto.subtle) {
    try {
      const buf = await crypto.subtle.digest('SHA-256', bytes);
      return [...new Uint8Array(buf)].map(b => b.toString(16).padStart(2, '0')).join('');
    } catch (e) { /* fall through */ }
  }
  return sha256js(bytes);  // e.g. a page opened over plain http, where crypto.subtle is missing
}
function sha256js(bytes) {
  const K = [], H = [];
  const isPrime = n => { for (let f = 2; f * f <= n; f++) if (n % f === 0) return false; return true; };
  for (let n = 2, i = 0; i < 64; n++) if (isPrime(n)) {
    if (i < 8) H[i] = (Math.pow(n, 1 / 2) * 2 ** 32) | 0;
    K[i++] = (Math.pow(n, 1 / 3) * 2 ** 32) | 0;
  }
  const l = bytes.length, words = [];
  const padded = new Uint8Array(((l + 9 + 63) >> 6) << 6);
  padded.set(bytes); padded[l] = 0x80;
  const bits = l * 8;
  padded[padded.length - 4] = bits >>> 24; padded[padded.length - 3] = bits >>> 16;
  padded[padded.length - 2] = bits >>> 8; padded[padded.length - 1] = bits;
  for (let i = 0; i < padded.length; i += 4) words.push((padded[i] << 24) | (padded[i + 1] << 16) | (padded[i + 2] << 8) | padded[i + 3]);
  const rot = (x, n) => (x >>> n) | (x << (32 - n));
  for (let j = 0; j < words.length; j += 16) {
    const w = words.slice(j, j + 16);
    let [a, b, c, d, e, f, g, h] = H;
    for (let i = 0; i < 64; i++) {
      if (i >= 16) {
        const s0 = rot(w[i - 15], 7) ^ rot(w[i - 15], 18) ^ (w[i - 15] >>> 3);
        const s1 = rot(w[i - 2], 17) ^ rot(w[i - 2], 19) ^ (w[i - 2] >>> 10);
        w[i] = (w[i - 16] + s0 + w[i - 7] + s1) | 0;
      }
      const t1 = (h + (rot(e, 6) ^ rot(e, 11) ^ rot(e, 25)) + ((e & f) ^ (~e & g)) + K[i] + w[i]) | 0;
      const t2 = ((rot(a, 2) ^ rot(a, 13) ^ rot(a, 22)) + ((a & b) ^ (a & c) ^ (b & c))) | 0;
      h = g; g = f; f = e; e = (d + t1) | 0; d = c; c = b; b = a; a = (t1 + t2) | 0;
    }
    H[0] = (H[0] + a) | 0; H[1] = (H[1] + b) | 0; H[2] = (H[2] + c) | 0; H[3] = (H[3] + d) | 0;
    H[4] = (H[4] + e) | 0; H[5] = (H[5] + f) | 0; H[6] = (H[6] + g) | 0; H[7] = (H[7] + h) | 0;
  }
  return H.map(x => (x >>> 0).toString(16).padStart(8, '0')).join('');
}

/* teacher mode: any class without its code, every unit open; stored only on this device */
async function pickClass(idx) {
  try { idx = idx || await fetchJSON('content/index.json'); } catch (e) { return join('אין חיבור לאינטרנט.'); }
  app.innerHTML = `<div class="topbar"><h1>מצב מורה</h1><span class="pill">👩‍🏫 מורה</span></div>
    <p class="muted">בחרו כיתה. במצב מורה כל היחידות פתוחות. זה נשמר רק במכשיר הזה, והמכשיר הזה לא נספר בסטטיסטיקה (גם כשתיכנסו כתלמידים).</p>
    <div class="stack">${idx.classes.map(c => `<button data-cls="${esc(c.id)}"><strong>${esc(c.name)}</strong><br>
      <span class="muted">קוד הכיתה: <code dir="ltr">${esc(c.code)}</code></span></button>`).join('')}</div>
    <div class="footer"><button class="ghost" id="leave">יציאה ממצב מורה</button></div>`;
  app.querySelectorAll('[data-cls]').forEach(b => b.onclick = async () => {
    const c = idx.classes.find(x => x.id === b.dataset.cls);
    S.cls = { code: c.code, file: c.file, id: c.id }; save();
    try { CLASS = await fetchJSON('content/' + c.file); home(); } catch (e) { join('אין חיבור לאינטרנט.'); }
  });
  document.getElementById('leave').onclick = () => { S.teacher = false; S.cls = null; save(); join(); };  // noCount stays on
}

function home() {
  const due = dueMistakes().length, all = mistakes().length;
  const units = CLASS.units.filter(u => !u.review).map((u, i) => {
    const qs = unitQs(u), m = mastery(qs), open = unitOpen(i);
    let pj = i - 1;
    while (pj > 0 && mastery(unitQs(CLASS.units[pj])) === null) pj--;
    const prev = CLASS.units[pj];
    const topics = u.topics.filter(t => allTopicQs(t).length).map(t => {
      const core = topicQs(t), tm = mastery(core);
      return `<button data-topic="${t.id}" ${open ? '' : 'disabled'}><div class="row"><span>${esc(t.title)}</span>
        ${core.length ? `<span class="stars" aria-label="${pct(tm)} אחוז">${stars(tm)}</span>` : '<span class="pill">העשרה</span>'}</div>
        ${core.length ? `<div class="bar"><span style="width:${pct(tm)}%"></span></div>` : ''}</button>`;
    }).join('');
    return `<section class="card ${open ? '' : 'locked'}">
      <div class="row"><h2>${esc(u.title)}</h2><span class="pill">${m === null ? 'בקרוב' : open ? pct(m) + '%' : '🔒'}</span></div>
      ${m !== null ? `<div class="bar"><span style="width:${pct(m)}%"></span></div>` : ''}
      ${!open ? `<p class="muted">ייפתח אחרי ${pct(CLASS.settings.unlock_threshold)}% שליטה ב־${esc(prev.id)}.</p>` : ''}
      <div class="stack" style="margin-top:8px">${topics}</div></section>`;
  }).join('');
  app.innerHTML = `
    <div class="topbar"><div><h1>${esc(CLASS.name)}</h1><span class="muted">בהצלחה בתרגול!</span></div>
      <span>${S.teacher ? '<span class="pill">👩‍🏫 מורה</span> ' : ''}<span class="pill" title="ימים ברצף">🔥 ${streakDays()}</span></span></div>
    ${reviewCard()}
    <div class="grid2" style="margin-top:12px">
      <button id="mist"><strong>הטעויות שלי</strong><br><span class="muted">${due ? due + ' לחזרה היום' : all ? 'אין חזרות להיום' : 'עוד אין טעויות'}</span></button>
      <button id="exam"><strong>מבחן מדומה</strong><br><span class="muted">כמו במבחן, בלי רמזים</span></button>
    </div>
    <section class="card"><h2>תרגול לפי סוג שאלה</h2><div class="chips typechips">${typeChips()}</div></section>
    ${units}
    <div class="footer"><p class="muted">ההתקדמות נשמרת רק במכשיר הזה.</p>
      <button class="ghost" id="switch">${S.teacher ? 'בחירת כיתה (מצב מורה)' : 'החלפת כיתה'}</button></div>`;
  app.querySelectorAll('[data-topic]').forEach(b => b.onclick = () => startTopic(b.dataset.topic));
  document.getElementById('mist').onclick = () => {
    const qs = dueMistakes();
    if (qs.length) practice(qs.slice(0, SESSION_SIZE), 'הטעויות שלי', true);
  };
  document.getElementById('exam').onclick = examStart;
  const rx = document.getElementById('revExam'); if (rx) rx.onclick = reviewExam;
  app.querySelectorAll('[data-type]').forEach(b => b.onclick = () => {
    const open = openUnitIds();
    practice(pick(coreOf(q => q.type === b.dataset.type && open.has(q.unit))), TYPE_LABEL[b.dataset.type], false, 'type:' + b.dataset.type);
  });
  document.getElementById('switch').onclick = () => {
    if (S.teacher) return pickClass();
    if (confirm('לעבור לכיתה אחרת? ההתקדמות של הכיתה הזו תישאר במכשיר.')) { S.cls = null; save(); join(); }
  };
}

function typeChips() {
  const open = openUnitIds(), counts = {};
  coreOf(q => open.has(q.unit)).forEach(q => { counts[q.type] = (counts[q.type] || 0) + 1; });
  return Object.keys(TYPE_LABEL).filter(t => counts[t]).map(t => `<button data-type="${t}">${TYPE_LABEL[t]}</button>`).join('');
}

/* ---------- topics: when a whole topic is mastered, suggest the next one ---------- */
function topicById(id) { return CLASS.units.flatMap(u => u.topics).find(x => x.id === id); }
function topicDone(t) { const core = topicQs(t); return core.length > 0 && mastery(core) === 1; }
function nextTopic(id) {       // the next open topic (in course order) that is not mastered yet; wraps around
  const open = openUnitIds(), rev = CLASS.units.find(u => u.review && u.topics.some(t => t.id === id));
  const list = (rev ? [rev] : CLASS.units.filter(u => open.has(u.id))).flatMap(u => u.topics).filter(t => topicQs(t).length);
  const at = list.findIndex(t => t.id === id);
  const order = [...list.slice(at + 1), ...list.slice(0, Math.max(at, 0))];
  return order.find(t => !topicDone(t)) || null;
}
function nextTopicButton(id) {
  const n = nextTopic(id);
  return n ? `<button class="primary" id="nextTopic">לנושא הבא: ${esc(n.title)} (${esc(n.id.split('.')[0])})</button>` : '';
}
function wireNextTopic(id) {
  const b = document.getElementById('nextTopic');
  if (b) b.onclick = () => startTopic(nextTopic(id).id);
}
function startTopic(id, again) {
  const t = topicById(id);
  if (again || !topicDone(t)) return practice(pick(allTopicQs(t)), t.title, false, t.id);
  track('topic_mastered', t.id);
  const n = nextTopic(id);
  app.innerHTML = `<div class="card stack"><h1>⭐ ${esc(t.title)}: הנושא בשליטה</h1>
    <p>ענית נכון על כל השאלות בנושא הזה. ${n ? 'כדאי להתקדם לנושא הבא.' : 'כל הנושאים הפתוחים בשליטה! אפשר לנסות מבחן מדומה.'}</p>
    ${nextTopicButton(id)}
    ${n ? '' : `<button class="primary" id="examGo">${CLASS.units.some(u => u.review && u.topics.some(x => x.id === id)) ? 'למבחן החזרה' : 'למבחן מדומה'}</button>`}
    <button id="again">בכל זאת לתרגל את הנושא הזה</button>
    <button class="ghost" id="home">חזרה לדף הבית</button></div>`;
  wireNextTopic(id);
  const ex = document.getElementById('examGo');
  if (ex) ex.onclick = CLASS.units.some(u => u.review && u.topics.some(x => x.id === id)) ? reviewExam : examStart;
  document.getElementById('again').onclick = () => startTopic(id, true);
  document.getElementById('home').onclick = home;
}

function pick(qs) {            // not yet mastered first (unseen, then weakest); mastered ones last
  const now = Date.now();
  const key = q => {
    const r = S.progress[q.id]; if (!r) return 0;
    if (qScore(q.id) === 1) return 10;
    return r.wrong && r.due > now ? 5 : 1 + streakOf(r);
  };
  return shuffle(qs).sort((a, b) => key(a) - key(b)).slice(0, SESSION_SIZE);
}

/* ---------- practice ---------- */
function practice(queue, title, review, what) {
  track(review ? 'review_start' : 'practice_start', what || '');
  let i = 0, right = 0;
  const next = () => {
    if (i >= queue.length) return summary();
    const q = queue[i++];
    showQuestion(q, { title, pos: `${i}/${queue.length}`, exam: false, onDone: ok => { if (ok) right++; next(); } });
  };
  const summary = () => {
    track(review ? 'review_done' : 'round_done', `${what || ''}:${right}/${queue.length}`);
    const topicMastered = !review && what && topicById(what) && topicDone(topicById(what));
    app.innerHTML = `<div class="card stack"><h1>${right === queue.length ? 'סיבוב מושלם! 🎉' : 'סיימתם סיבוב! 👏'}</h1>
      <p>ענית נכון על <span class="num">${right}</span> מתוך <span class="num">${queue.length}</span> שאלות.</p>
      ${review ? '<p class="muted">שאלה יוצאת מ"הטעויות שלי" אחרי שתי תשובות נכונות ברצף, בימים שונים.</p>'
        : topicMastered ? `<p>⭐ כל הנושא בשליטה. ${nextTopic(what) ? 'כדאי להתקדם לנושא הבא!' : 'כל הנושאים הפתוחים בשליטה!'}</p>`
        : mastery(queue.filter(q => !q.enrichment)) === 1 ? '<p>⭐ כל השאלות בסיבוב הזה בשליטה.</p>' : ''}
      ${topicMastered ? nextTopicButton(what) : ''}
      <button class="${topicMastered && nextTopic(what) ? '' : 'primary'}" id="home">חזרה לדף הבית</button></div>`;
    if (topicMastered) wireNextTopic(what);
    document.getElementById('home').onclick = home;
  };
  next();
}

function showQuestion(q, ctx) {
  const unit = CLASS.units.find(u => u.id === q.unit), topic = unit.topics.find(t => t.id === q.topic);
  const svgBefore = q.svg && (q.drawing === 'before' || q.drawing === 'target');
  app.innerHTML = `
    <div class="topbar"><button class="ghost" id="back">→ יציאה</button><span class="pill">${esc(ctx.pos)}</span></div>
    <article class="card" data-qid="${esc(q.id)}">
      <div class="muted">${esc(unit.id)} · ${esc(topic.title)} · ${TYPE_LABEL[q.type]}</div>
      <p>${rich(q.prompt)}</p>
      ${q.pseudo ? `<div class="pseudo"><strong>פסאודו־קוד</strong><ol>${q.pseudo.map(l => `<li>${rich(l)}</li>`).join('')}</ol></div>` : ''}
      ${q.code && q.type !== 'trace' ? codeBlock(q.code) : ''}
      ${svgBefore ? `<div class="drawing">${q.svg}</div>` : ''}
      <div id="ia"></div>
      <div id="fb"></div>
      <div class="stack" style="margin-top:12px"><button class="primary" id="check" disabled>בדיקה</button></div>
    </article>`;
  document.getElementById('back').onclick = () => { if (ctx.exam ? confirm('לצאת מהמבחן? התשובות לא יישמרו.') : true) home(); };
  const ia = document.getElementById('ia'), fb = document.getElementById('fb'), btn = document.getElementById('check');
  const widget = WIDGETS[q.type](q, ia, ready => { btn.disabled = !ready; });
  let tries = 0, finished = false, firstWrong = '';

  btn.onclick = () => {
    if (finished) return ctx.onDone(lastOk);
    const ok = widget.check();
    tries++;
    if (!ok && tries === 1) firstWrong = choiceOf(q, widget.value());
    if (ctx.exam) { finished = true; lastOk = ok; return ctx.onDone(ok, widget.value()); }
    if (ok) {
      record(q, tries === 1 ? 'first' : 'second', firstWrong);
      widget.lock(true);
      fb.innerHTML = `<div class="feedback ok"><strong>${tries === 1 ? PRAISE[Math.floor(Math.random() * PRAISE.length)] : 'יפה, הצלחת בניסיון השני!'}</strong>${rich(q.explanation)}</div>${after()}`;
      done(true);
    } else if (tries === 1) {
      const specific = widget.specificHint();
      fb.innerHTML = `<div class="feedback hint"><strong>כמעט! רמז:</strong>${rich(specific || q.hint)}</div>`;
      btn.textContent = 'בדיקה שוב';
      widget.retry();
      btn.disabled = true;
    } else {
      record(q, 'fail', firstWrong);
      widget.lock(!WRITE_TYPES.has(q.type));
      fb.innerHTML = `<div class="feedback bad"><strong>לא נורא, בשביל זה מתרגלים.</strong>${rich(q.explanation)}
        <p class="muted">השאלה נוספה ל"הטעויות שלי", ונחזור אליה בקרוב.</p></div>${after()}`;
      done(false);
    }
  };
  let lastOk = false;
  function done(ok) { finished = true; lastOk = ok; btn.disabled = false; btn.textContent = 'לשאלה הבאה'; }
  function after() { return q.svg && q.drawing === 'after' ? `<div class="drawing">${q.svg}</div>` : ''; }
}

/* ---------- question widgets: render(q, el, setReady) -> {check, value, retry, lock, specificHint} ---------- */
const WIDGETS = {};
function choiceWidget(q, el, setReady) {
  const opts = q.type === 'tf' ? q.options : shuffle(q.options);
  const codeish = q.type === 'reverse' || q.code_options;
  el.innerHTML = `<div class="${codeish ? 'chips' : 'stack'}" role="radiogroup">${opts.map((o, i) =>
    `<button class="option" role="radio" aria-checked="false" data-i="${i}">${codeish ? `<code dir="ltr">${esc(o)}</code>` : rich(o)}</button>`).join('')}</div>`;
  let sel = null;
  const btns = [...el.querySelectorAll('.option')];
  btns.forEach(b => b.onclick = () => {
    btns.forEach(x => { x.classList.remove('selected'); x.setAttribute('aria-checked', 'false'); });
    b.classList.add('selected'); b.setAttribute('aria-checked', 'true'); sel = opts[b.dataset.i]; setReady(true);
  });
  return {
    check: () => sel === q.answer, value: () => sel,
    specificHint: () => (q.option_hints || {})[sel],
    retry: () => { btns.forEach(b => { if (opts[b.dataset.i] === sel) { b.classList.add('wrong'); b.disabled = true; } b.classList.remove('selected'); }); sel = null; },
    lock: reveal => btns.forEach(b => { b.disabled = true; if (reveal && opts[b.dataset.i] === q.answer) b.classList.add('right'); })
  };
}
['mcq', 'tf', 'state', 'reverse'].forEach(t => WIDGETS[t] = choiceWidget);
WIDGETS.bug = (q, el, setReady) => q.lines ? lineWidget(q, el, setReady) : choiceWidget(q, el, setReady);
WIDGETS.pseudo = (q, el, setReady) => q.lines ? WIDGETS.parsons(q, el, setReady) : choiceWidget(q, el, setReady);

/* tap the line with the bug */
function lineWidget(q, el, setReady) {
  el.innerHTML = `<p class="muted">הקישו על השורה עם הבאג.</p><div class="stack lines">${q.lines.map((l, i) =>
    `<button class="option line" dir="ltr" data-i="${i}"><span class="ln">${i + 1}</span>${esc(l) || '&nbsp;'}</button>`).join('')}</div>`;
  let sel = null;
  const btns = [...el.querySelectorAll('.option')];
  btns.forEach(b => b.onclick = () => { btns.forEach(x => x.classList.remove('selected')); b.classList.add('selected'); sel = +b.dataset.i; setReady(true); });
  return {
    check: () => sel === q.answer, value: () => sel, specificHint: () => null,
    retry: () => { const b = btns[sel]; if (b) { b.classList.add('wrong'); b.disabled = true; b.classList.remove('selected'); } sel = null; },
    lock: reveal => btns.forEach((b, i) => { b.disabled = true; if (reveal && i === q.answer) b.classList.add('right'); })
  };
}

/* fill / cond / loop: one chip row per blank; the blank in the code shows the choice */
function blanksWidget(q, el, setReady) {
  const chosen = q.blanks.map(() => null);
  el.innerHTML = q.blanks.map((b, i) => `<div class="slotrow"><div class="muted">${q.blanks.length > 1 ? `חסר ${i + 1}:` : 'מה חסר?'}</div>
    <div class="chips" data-blank="${i}">${shuffle(b.options).map(o => `<button class="option" data-v="${esc(o)}"><code dir="ltr">${esc(o)}</code></button>`).join('')}</div></div>`).join('');
  const marks = () => document.querySelectorAll('pre.code .blank[data-b]');
  el.querySelectorAll('[data-blank]').forEach(row => row.querySelectorAll('button').forEach(b => b.onclick = () => {
    const i = +row.dataset.blank;
    row.querySelectorAll('button').forEach(x => x.classList.remove('selected'));
    b.classList.add('selected'); chosen[i] = b.dataset.v;
    marks().forEach(m => { if (+m.dataset.b === i) m.textContent = chosen[i]; });
    setReady(chosen.every(c => c !== null));
  }));
  return {
    check: () => q.blanks.every((b, i) => chosen[i] === b.answer), value: () => chosen,
    specificHint: () => { const hs = q.option_hints || {}; const w = chosen.find((c, i) => c !== q.blanks[i].answer && hs[c]); return w ? hs[w] : null; },
    retry: () => el.querySelectorAll('[data-blank]').forEach(row => row.querySelectorAll('button.selected').forEach(b => {
      if (b.dataset.v !== q.blanks[+row.dataset.blank].answer) { b.classList.add('wrong'); b.disabled = true; b.classList.remove('selected'); chosen[+row.dataset.blank] = null; } })),
    lock: reveal => el.querySelectorAll('[data-blank]').forEach(row => row.querySelectorAll('button').forEach(b => {
      b.disabled = true; if (reveal && b.dataset.v === q.blanks[+row.dataset.blank].answer) b.classList.add('right'); }))
  };
}
['fill', 'cond', 'loop'].forEach(t => WIDGETS[t] = blanksWidget);

/* which drawing? options are pictures */
WIDGETS.draw = (q, el, setReady) => {
  const opts = shuffle(q.options);
  el.innerHTML = `<div class="grid2" role="radiogroup">${opts.map((o, i) =>
    `<button class="option pic" role="radio" data-i="${i}" data-o="${esc(o)}" aria-label="ציור ${i + 1}">${q.option_svgs[o]}</button>`).join('')}</div>`;
  let sel = null;
  const btns = [...el.querySelectorAll('.option')];
  btns.forEach(b => b.onclick = () => { btns.forEach(x => x.classList.remove('selected')); b.classList.add('selected'); sel = opts[b.dataset.i]; setReady(true); });
  return {
    check: () => sel === q.answer, value: () => sel, specificHint: () => (q.option_hints || {})[sel],
    retry: () => { btns.forEach(b => { if (opts[b.dataset.i] === sel) { b.classList.add('wrong'); b.disabled = true; } b.classList.remove('selected'); }); sel = null; },
    lock: reveal => btns.forEach(b => { b.disabled = true; if (reveal && opts[b.dataset.i] === q.answer) b.classList.add('right'); })
  };
};

/* what is the value? one short answer, compared exactly */
WIDGETS.value = (q, el, setReady) => {
  el.innerHTML = `<label class="muted" for="val">${q.ask_label ? rich(q.ask_label) : 'התשובה:'}</label>
    <input id="val" class="ltr" dir="ltr" autocomplete="off" autocapitalize="off" spellcheck="false" inputmode="text">`;
  const inp = el.querySelector('input');
  const clean = v => v.trim().replace(/^[−–]/, '-');
  inp.oninput = () => setReady(inp.value.trim() !== '');
  inp.onkeydown = e => { if (e.key === 'Enter' && inp.value.trim()) document.getElementById('check').click(); };
  const accepted = q.accepted || [q.answer];
  return {
    check: () => accepted.includes(clean(inp.value)), value: () => inp.value,
    specificHint: () => (q.answer_hints || {})[clean(inp.value)],
    retry: () => inp.select(),
    lock: reveal => { inp.disabled = true; if (reveal) inp.insertAdjacentHTML('afterend', `<p class="muted">התשובה: <code dir="ltr">${esc(q.answer)}</code></p>`); }
  };
};

/* memory picture: variables on the left, objects and arrays they refer to */
WIDGETS.memory = (q, el, setReady) => {
  const m = q.memory, ask = new Set(q.ask), ids = (m.objects || []).map(o => o.id);
  const key = {};
  const refOpts = k => `<select data-k="${k}" class="ltr"><option value="">?</option>${ids.map(i => `<option>${i}</option>`).join('')}<option>null</option></select>`;
  const cell = (k, val) => {
    const isRef = val && typeof val === 'object';
    key[k] = isRef ? (val.ref || 'null') : String(val);
    if (!ask.has(k)) return isRef ? `<span class="ref">${val.ref ? '→ ' + esc(val.ref) : 'null'}</span>` : esc(val);
    return isRef ? refOpts(k) : `<input class="ltr" dir="ltr" data-k="${k}" autocomplete="off" inputmode="text">`;
  };
  const vars = (m.vars || []).map(v => `<tr><th>${esc(v.name)}</th><td>${cell('var:' + v.name, 'ref' in v ? { ref: v.ref } : v.value)}</td></tr>`).join('');
  const objs = (m.objects || []).map(o => `<div class="obj"><div class="objhead"><span class="badge">${esc(o.id)}</span> <code dir="ltr">${esc(o.type)}</code></div>${
    o.kind === 'array'
      ? `<div class="cells">${o.cells.map((c, i) => `<div class="cellbox"><div>${cell(`${o.id}[${i}]`, c)}</div><small>${i}</small></div>`).join('')}</div>`
      : `<table class="fields">${o.fields.map(([n, v]) => `<tr><th>${esc(n)}</th><td>${cell(`${o.id}.${n}`, v)}</td></tr>`).join('')}</table>`}</div>`).join('');
  el.innerHTML = `<p class="muted">מלאו את מצב הזיכרון בסוף התוכנית. ← A פירושו: המשתנה מפנה לעצם A.</p>
    <div class="memory" dir="ltr"><div class="stackcol"><div class="muted">משתנים</div><table class="vars">${vars}</table></div>
    <div class="heapcol"><div class="muted">עצמים ומערכים</div>${objs}</div></div>`;
  const inputs = [...el.querySelectorAll('[data-k]')];
  const clean = v => v.trim().replace(/^[−–]/, '-');
  inputs.forEach(x => x.oninput = x.onchange = () => setReady(inputs.every(i => i.value.trim() !== '')));
  return {
    check: () => inputs.every(x => clean(x.value) === key[x.dataset.k]), value: () => inputs.map(x => x.value),
    specificHint: () => null,
    retry: () => inputs.forEach(x => { if (clean(x.value) !== key[x.dataset.k]) x.style.borderColor = 'var(--bad)'; }),
    lock: reveal => inputs.forEach(x => { x.disabled = true; if (reveal) x.value = key[x.dataset.k]; })
  };
};

WIDGETS.output = (q, el, setReady) => {
  el.innerHTML = `<label class="muted" for="out">כתבו את הפלט בדיוק כמו שיופיע במסך:</label>
    <textarea id="out" class="ltr" dir="ltr" rows="${Math.max(2, String(q.answer).split('\n').length + 1)}" autocomplete="off" autocapitalize="off" spellcheck="false"></textarea>`;
  const ta = el.querySelector('textarea');
  ta.oninput = () => setReady(ta.value.trim() !== '');
  return {
    check: () => normOut(ta.value) === normOut(q.answer), value: () => ta.value,
    specificHint: () => (q.answer_hints || {})[normOut(ta.value)],
    retry: () => { ta.focus(); },
    lock: reveal => { ta.disabled = true; if (reveal) ta.insertAdjacentHTML('afterend', `<p class="muted">הפלט הנכון:</p>${codeBlock(q.answer)}`); }
  };
};

WIDGETS.trace = (q, el, setReady) => {
  const lines = q.code.split('\n'), ask = new Set(q.ask.map(([l, v]) => `${l}:${v}`));
  const rows = lines.map((src, i) => `<tr><td>${i + 1}</td><td class="src">${esc(src)}</td>${q.vars.map(v => {
    const key = `${i + 1}:${v}`;
    if (ask.has(key)) return `<td><input class="ltr" dir="ltr" data-k="${key}" inputmode="text" autocomplete="off" aria-label="שורה ${i + 1}, ${v}"></td>`;
    if (!q.table) return '<td></td>';
    const prevVal = i > 0 ? q.table[i - 1][v] : '';
    const val = q.table[i][v];
    return `<td>${val === prevVal && i > 0 ? '<span class="muted">·</span>' : esc(val)}</td>`;
  }).join('')}</tr>`).join('');
  el.innerHTML = `<p class="muted">הערך של כל משתנה אחרי שהשורה רצה. נקודה (·) = הערך לא השתנה.</p>
    <div style="overflow-x:auto"><table class="trace"><thead><tr><th>#</th><th>קוד</th>${q.vars.map(v => `<th>${esc(v)}</th>`).join('')}</tr></thead><tbody>${rows}</tbody></table></div>`;
  const inputs = [...el.querySelectorAll('input')];
  const clean = s => s.trim().replace(/^[−–]/, '-');
  inputs.forEach(inp => inp.oninput = () => setReady(inputs.every(x => x.value.trim() !== '')));
  return {
    check: () => inputs.every(x => clean(x.value) === q.answer[x.dataset.k]), value: () => inputs.map(x => x.value),
    specificHint: () => null,
    retry: () => inputs.forEach(x => { if (clean(x.value) !== q.answer[x.dataset.k]) { x.style.borderColor = 'var(--bad)'; } }),
    lock: reveal => inputs.forEach(x => { x.disabled = true; if (reveal) x.value = q.answer[x.dataset.k]; })
  };
};

WIDGETS.parsons = (q, el, setReady) => {
  el.innerHTML = `<p class="muted">הקישו על השורות לפי הסדר הנכון. הקשה על שורה שכבר נבחרה מחזירה אותה.</p>
    <div class="parsons stack"><div class="slot stack" id="slot"></div><div class="stack" id="pool"></div></div>`;
  const slot = el.querySelector('#slot'), pool = el.querySelector('#pool');
  const reusable = new Set(q.answer).size !== q.answer.length;  // a line that appears twice stays in the pool
  let order = [];
  // indentation decides what is inside a def/if, so it must be visible also before the lines are ordered
  const show = l => { const n = Math.floor((l.length - l.trimStart().length) / 4);
    return `${'<span class="ind"></span>'.repeat(n)}${esc(l.trimStart())}`; };
  const draw = () => {
    slot.innerHTML = order.map(i => `<button class="line" data-i="${i}">${show(q.lines[i])}</button>`).join('');
    pool.innerHTML = q.lines.map((l, i) => order.includes(i) && !reusable ? '' : `<button class="line" data-i="${i}">${show(l)}</button>`).join('');
    slot.querySelectorAll('button').forEach((b, k) => b.onclick = () => { order.splice(k, 1); draw(); });
    pool.querySelectorAll('button').forEach(b => b.onclick = () => { order.push(+b.dataset.i); draw(); });
    setReady(order.length === q.answer.length);
  };
  draw();
  return {
    check: () => order.length === q.answer.length && order.every((x, i) => q.lines[x] === q.lines[q.answer[i]]), value: () => order,
    specificHint: () => { const k = order.findIndex((x, i) => q.lines[x] !== q.lines[q.answer[i]]); return k >= 0 ? `השורות עד שורה ${k} נכונות. בדקו את שורה ${k + 1}.` : null; },
    retry: () => {},
    lock: () => el.querySelectorAll('button').forEach(b => b.disabled = true)  // the order itself is not revealed
  };
};

WIDGETS.opm = (q, el, setReady) => {
  const chosen = {};
  el.innerHTML = `<div class="opm">${q.slots.map(s => `<div class="slotrow"><div>${esc(s.label)}:</div>
    <div class="chips" data-slot="${s.key}">${q.options.map(o => `<button class="option" data-v="${esc(o)}"><code dir="ltr">${esc(o)}</code></button>`).join('')}</div></div>`).join('')}</div>`;
  el.querySelectorAll('[data-slot]').forEach(row => row.querySelectorAll('button').forEach(b => b.onclick = () => {
    row.querySelectorAll('button').forEach(x => x.classList.remove('selected'));
    b.classList.add('selected'); chosen[row.dataset.slot] = b.dataset.v;
    setReady(q.slots.every(s => chosen[s.key]));
  }));
  return {
    check: () => q.slots.every(s => chosen[s.key] === q.answer[s.key]), value: () => chosen,
    specificHint: () => null,
    retry: () => el.querySelectorAll('[data-slot]').forEach(row => row.querySelectorAll('button.selected').forEach(b => {
      if (b.dataset.v !== q.answer[row.dataset.slot]) b.classList.add('wrong'); })),
    lock: reveal => el.querySelectorAll('[data-slot]').forEach(row => row.querySelectorAll('button').forEach(b => {
      b.disabled = true; if (reveal && b.dataset.v === q.answer[row.dataset.slot]) b.classList.add('right'); }))
  };
};

/* ---------- mock exam ---------- */
function examStart() {
  const cfg = CLASS.settings.mock_exam;
  const open = openUnitIds();
  const pool = coreOf(q => open.has(q.unit));
  const timerOn = S.timer === null ? cfg.timer_default_on : S.timer;
  app.innerHTML = `<div class="topbar"><button class="ghost" id="back">→ חזרה</button></div>
    <div class="card stack"><h1>מבחן מדומה</h1>
      <p><span class="num">${Math.min(cfg.questions, pool.length)}</span> שאלות מכל היחידות הפתוחות. אין רמזים, ורואים תוצאות בסוף.</p>
      <label class="row"><span>טיימר של <span class="num">${cfg.timer_minutes}</span> דקות</span><input type="checkbox" id="timer" style="width:auto" ${timerOn ? 'checked' : ''}></label>
      <button class="primary" id="start" ${pool.length ? '' : 'disabled'}>התחלה</button></div>`;
  document.getElementById('back').onclick = home;
  document.getElementById('timer').onchange = e => { S.timer = e.target.checked; save(); };
  document.getElementById('start').onclick = () => exam(shuffle(pool).slice(0, cfg.questions), S.timer === null ? cfg.timer_default_on : S.timer ? cfg.timer_minutes : 0);
}

function exam(qs, minutes, event) {
  const results = [];
  const end = minutes ? Date.now() + minutes * 60000 : 0;
  let i = 0;
  const next = () => {
    if (i >= qs.length || (end && Date.now() > end)) return finish();
    const q = qs[i++];
    const left = end ? Math.max(0, Math.round((end - Date.now()) / 60000)) : null;
    showQuestion(q, { pos: `${i}/${qs.length}` + (left !== null ? ` · ⏱ ${left}′` : ''), exam: true,
      onDone: (ok, value) => { results.push({ q, ok }); if (!ok) record(q, 'fail', choiceOf(q, value)); else record(q, 'first'); next(); } });
  };
  const finish = () => {
    track(event || 'exam_done', `${results.filter(r => r.ok).length}/${qs.length}:timer-${minutes ? 'on' : 'off'}`);
    const right = results.filter(r => r.ok).length;
    const byTopic = {};
    results.forEach(r => { const t = byTopic[r.q.topic] || (byTopic[r.q.topic] = [0, 0]); t[1]++; if (r.ok) t[0]++; });
    const names = Object.fromEntries(CLASS.units.flatMap(u => u.topics).map(t => [t.id, t.title]));
    app.innerHTML = `<div class="card stack"><h1>ציון: <span class="num">${pct(results.length ? right / results.length : 0)}</span></h1>
      <p>ענית נכון על <span class="num">${right}</span> מתוך <span class="num">${qs.length}</span>.</p>
      ${Object.entries(byTopic).map(([t, [a, b]]) => `<div class="row"><span>${esc(names[t])}</span><span class="num">${a}/${b}</span></div>`).join('')}
      <p class="muted">שאלות שטעית בהן נוספו ל"הטעויות שלי".</p>
      <button class="primary" id="home">חזרה לדף הבית</button></div>`;
    document.getElementById('home').onclick = home;
  };
  next();
}

boot();
