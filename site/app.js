'use strict';
/* Self-practice PWA. No server, no accounts: progress lives only in this device's localStorage. */

const KEY = 'csp.v1';
const DAY = 86400000;
const INTERVALS = [0, 1, 2, 4, 8];          // days until the next review, by box
const SESSION_SIZE = 10;
const CHOICE = new Set(['mcq', 'tf', 'bug', 'fill', 'state', 'pseudo']);
const WRITE_TYPES = new Set([]);             // free code writing: never reveal a full solution
const TYPE_LABEL = {
  mcq: 'שאלה אמריקאית', tf: 'נכון / לא נכון', output: 'חיזוי פלט', trace: 'טבלת מעקב', bug: 'ציד באגים',
  parsons: 'סידור שורות קוד', fill: 'השלמת קוד', pseudo: 'מפסאודו־קוד לקוד', state: 'מעקב אחרי מצב',
  opm: 'אובייקט, פעולה ופרמטר'
};
const PRAISE = ['מעולה!', 'בדיוק!', 'יפה מאוד!', 'כל הכבוד!', 'אלופים!'];

const app = document.getElementById('app');
const preview = new URLSearchParams(location.search).has('preview'); // teacher preview: all units open
let S = load();
let CLASS = null;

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
    `<span class="ln">${i + 1}</span>${esc(l).replace(/_{4}/g, '<span class="blank">____</span>')}`);
  return `<pre class="code" dir="ltr">${lines.join('\n')}</pre>`;
}
const normOut = s => String(s).replace(/\r/g, '').split('\n').map(l => l.replace(/\s+$/, '')).join('\n').replace(/\n+$/, '');
const shuffle = a => { a = a.slice(); for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };
const pct = x => Math.round((x || 0) * 100);
const today = () => { const d = new Date(); d.setHours(0, 0, 0, 0); return d.getTime(); };

/* ---------- progress, mastery, spaced repetition ---------- */
function rec(id) { return S.progress[id] || (S.progress[id] = { box: 0, seen: 0, wrong: 0, due: 0 }); }
function qScore(id) { const r = S.progress[id]; return !r ? 0 : r.box >= 2 ? 1 : r.box === 1 ? 0.5 : 0; }
function mastery(qs) { return qs.length ? qs.reduce((a, q) => a + qScore(q.id), 0) / qs.length : null; }
function coreOf(pred) { return CLASS.questions.filter(q => !q.enrichment && pred(q)); }
function unitQs(u) { return coreOf(q => q.unit === u.id); }
function topicQs(t) { return coreOf(q => q.topic === t.id); }
function unitOpen(i) {
  if (preview || i === 0) return true;
  const th = CLASS.settings.unlock_threshold;
  return CLASS.units.slice(0, i).every(u => { const m = mastery(unitQs(u)); return m === null || m >= th; });
}
function openUnitIds() { return new Set(CLASS.units.filter((u, i) => unitOpen(i)).map(u => u.id)); }
function stars(m) { const n = (CLASS.settings.stars || []).filter(t => (m || 0) >= t).length; return '★'.repeat(n) + `<span class="off">${'★'.repeat(3 - n)}</span>`; }
function mistakes() { return CLASS.questions.filter(q => { const r = S.progress[q.id]; return r && r.wrong > 0 && r.box < 3; }); }
function dueMistakes() { const now = Date.now(); return mistakes().filter(q => S.progress[q.id].due <= now); }

function record(q, outcome) {           // outcome: 'first' | 'second' | 'fail'
  const r = rec(q.id), now = Date.now();
  r.seen++;
  if (outcome === 'first') { if (now >= r.due) r.box = Math.min(4, r.box + 1); }
  else { r.wrong++; r.box = outcome === 'second' ? Math.min(r.box, 1) : 0; }
  r.due = today() + INTERVALS[r.box] * DAY;
  const t = today();
  if (S.streak.last !== t) { S.streak.days = S.streak.last === t - DAY ? S.streak.days + 1 : 1; S.streak.last = t; }
  save();
}
function streakDays() { return S.streak.last >= today() - DAY ? S.streak.days : 0; }

/* ---------- screens ---------- */
async function boot() {
  if ('serviceWorker' in navigator) navigator.serviceWorker.register('sw.js').catch(() => {});
  if (S.cls) {
    try { CLASS = await fetchJSON('content/' + S.cls.file); return home(); }
    catch (e) { /* offline with no cache, or the class was removed */ }
  }
  join();
}
async function fetchJSON(url) { const r = await fetch(url, { cache: 'no-cache' }); if (!r.ok) throw new Error(r.status); return r.json(); }

function join(msg) {
  app.innerHTML = `
    <h1>מתרגלים קוד</h1>
    <p class="muted">מקלידים את קוד הכיתה שקיבלתם מהמורה, ומתחילים לתרגל.</p>
    <div class="card stack">
      <label for="code">קוד כיתה</label>
      <input id="code" class="ltr" autocomplete="off" autocapitalize="characters" spellcheck="false" placeholder="לדוגמה: PY8-DEMO">
      <button class="primary" id="go">כניסה</button>
      ${msg ? `<div class="feedback bad">${esc(msg)}</div>` : ''}
    </div>
    <p class="muted footer">אין הרשמה ואין איסוף מידע. ההתקדמות נשמרת רק במכשיר הזה.</p>`;
  const go = async () => {
    const code = document.getElementById('code').value.trim().toUpperCase();
    if (!code) return;
    try {
      const idx = await fetchJSON('content/index.json');
      const c = idx.classes.find(x => String(x.code).toUpperCase() === code);
      if (!c) return join('לא מצאנו כיתה עם הקוד הזה. בדקו שוב את הקוד.');
      S.cls = { code: c.code, file: c.file, id: c.id }; save();
      CLASS = await fetchJSON('content/' + c.file); home();
    } catch (e) { join('אין חיבור לאינטרנט. בכניסה הראשונה צריך חיבור.'); }
  };
  document.getElementById('go').onclick = go;
  document.getElementById('code').onkeydown = e => { if (e.key === 'Enter') go(); };
}

function home() {
  const due = dueMistakes().length, all = mistakes().length;
  const units = CLASS.units.map((u, i) => {
    const qs = unitQs(u), m = mastery(qs), open = unitOpen(i);
    const prev = CLASS.units[i - 1];
    const topics = u.topics.filter(t => topicQs(t).length).map(t => {
      const tm = mastery(topicQs(t));
      return `<button data-topic="${t.id}" ${open ? '' : 'disabled'}><div class="row"><span>${esc(t.title)}</span>
        <span class="stars" aria-label="${pct(tm)} אחוז">${stars(tm)}</span></div>
        <div class="bar"><span style="width:${pct(tm)}%"></span></div></button>`;
    }).join('');
    return `<section class="card ${open ? '' : 'locked'}">
      <div class="row"><h2>${esc(u.title)}</h2><span class="pill">${m === null ? 'בקרוב' : open ? pct(m) + '%' : '🔒'}</span></div>
      ${m !== null ? `<div class="bar"><span style="width:${pct(m)}%"></span></div>` : ''}
      ${!open ? `<p class="muted">ייפתח אחרי ${pct(CLASS.settings.unlock_threshold)}% שליטה ב־${esc(prev.id)}.</p>` : ''}
      <div class="stack" style="margin-top:8px">${topics}</div></section>`;
  }).join('');
  app.innerHTML = `
    <div class="topbar"><div><h1>${esc(CLASS.name)}</h1><span class="muted">בהצלחה בתרגול!</span></div>
      <span class="pill" title="ימים ברצף">🔥 ${streakDays()}</span></div>
    <div class="grid2" style="margin-top:12px">
      <button id="mist"><strong>הטעויות שלי</strong><br><span class="muted">${due ? due + ' לחזרה היום' : all ? 'אין חזרות להיום' : 'עוד אין טעויות'}</span></button>
      <button id="exam"><strong>מבחן מדומה</strong><br><span class="muted">כמו במבחן, בלי רמזים</span></button>
    </div>
    ${units}
    <div class="footer"><p class="muted">ההתקדמות נשמרת רק במכשיר הזה.</p>
      <button class="ghost" id="switch">החלפת כיתה</button></div>`;
  app.querySelectorAll('[data-topic]').forEach(b => b.onclick = () => {
    const t = CLASS.units.flatMap(u => u.topics).find(x => x.id === b.dataset.topic);
    practice(pick(topicQs(t)), t.title);
  });
  document.getElementById('mist').onclick = () => {
    const qs = dueMistakes();
    if (qs.length) practice(qs.slice(0, SESSION_SIZE), 'הטעויות שלי', true);
  };
  document.getElementById('exam').onclick = examStart;
  document.getElementById('switch').onclick = () => { if (confirm('לעבור לכיתה אחרת? ההתקדמות של הכיתה הזו תישאר במכשיר.')) { S.cls = null; save(); join(); } };
}

function pick(qs) {            // unseen first, then due, then weakest
  const now = Date.now();
  const key = q => { const r = S.progress[q.id]; return !r ? 0 : r.due <= now ? 1 + r.box : 10 + r.box; };
  return shuffle(qs).sort((a, b) => key(a) - key(b)).slice(0, SESSION_SIZE);
}

/* ---------- practice ---------- */
function practice(queue, title, review) {
  let i = 0, right = 0;
  const next = () => {
    if (i >= queue.length) return summary();
    const q = queue[i++];
    showQuestion(q, { title, pos: `${i}/${queue.length}`, exam: false, onDone: ok => { if (ok) right++; next(); } });
  };
  const summary = () => {
    app.innerHTML = `<div class="card stack"><h1>${right === queue.length ? 'סיבוב מושלם! 🎉' : 'סיימתם סיבוב! 👏'}</h1>
      <p>ענית נכון על <span class="num">${right}</span> מתוך <span class="num">${queue.length}</span> שאלות.</p>
      ${review ? '<p class="muted">שאלה יוצאת מ"הטעויות שלי" אחרי שעונים עליה נכון בכמה ימים שונים.</p>' : ''}
      <button class="primary" id="home">חזרה לדף הבית</button></div>`;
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
  let tries = 0, finished = false;

  btn.onclick = () => {
    if (finished) return ctx.onDone(lastOk);
    const ok = widget.check();
    tries++;
    if (ctx.exam) { finished = true; lastOk = ok; return ctx.onDone(ok, widget.value()); }
    if (ok) {
      record(q, tries === 1 ? 'first' : 'second');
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
      record(q, 'fail');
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
  const codeish = q.type === 'fill';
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
['mcq', 'tf', 'bug', 'fill', 'state', 'pseudo'].forEach(t => WIDGETS[t] = choiceWidget);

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
  let order = [];
  const draw = () => {
    slot.innerHTML = order.map(i => `<button class="line" data-i="${i}">${esc(q.lines[i])}</button>`).join('');
    pool.innerHTML = q.lines.map((l, i) => order.includes(i) ? '' : `<button class="line" data-i="${i}">${esc(l)}</button>`).join('');
    slot.querySelectorAll('button').forEach(b => b.onclick = () => { order = order.filter(x => x !== +b.dataset.i); draw(); });
    pool.querySelectorAll('button').forEach(b => b.onclick = () => { order.push(+b.dataset.i); draw(); });
    setReady(order.length === q.answer.length);
  };
  draw();
  return {
    check: () => order.length === q.answer.length && order.every((x, i) => x === q.answer[i]), value: () => order,
    specificHint: () => { const k = order.findIndex((x, i) => x !== q.answer[i]); return k >= 0 ? `השורות עד שורה ${k} נכונות. בדקו את שורה ${k + 1}.` : null; },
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

function exam(qs, minutes) {
  const results = [];
  const end = minutes ? Date.now() + minutes * 60000 : 0;
  let i = 0;
  const next = () => {
    if (i >= qs.length || (end && Date.now() > end)) return finish();
    const q = qs[i++];
    const left = end ? Math.max(0, Math.round((end - Date.now()) / 60000)) : null;
    showQuestion(q, { pos: `${i}/${qs.length}` + (left !== null ? ` · ⏱ ${left}′` : ''), exam: true,
      onDone: ok => { results.push({ q, ok }); if (!ok) record(q, 'fail'); else record(q, 'first'); next(); } });
  };
  const finish = () => {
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
