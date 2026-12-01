/* StudyMode – מנוע האפליקציה: ניתוב, שמירת התקדמות ו־9 סוגי שאלות + תרגול אינסופי וכרטיסיות */
(function () {
  'use strict';
  const C = window.STUDY_CONTENT;
  const $ = (sel, root) => (root || document).querySelector(sel);
  const app = $('#app');
  const QBY = Object.fromEntries(C.questions.map((q) => [q.id, q]));

  /* ================= שמירת התקדמות =================
     כרגע נשמר במכשיר (localStorage). שלב 2: Store.sync יקבל פונקציה ששולחת את
     הנתונים לשרת לפי הקישור האישי של התלמיד, בלי לשנות שום דבר אחר בקוד. */
  const KEY = 'studymode.cs10.v1';
  const Store = {
    data: null,
    sync: null,
    blank() { return { answers: {}, steps: {}, cards: {}, quizzes: [], practice: { n: 0, ok: 0, best: 0 }, last: null,
      xp: 0, daily: { last: null, streak: 0, best: 0, scores: {} }, sprint: { best: 0, runs: 0 }, badges: {} }; },
    addXp(n) { this.data.xp = (this.data.xp || 0) + n; this.save(); },
    load() {
      try { this.data = Object.assign(this.blank(), JSON.parse(localStorage.getItem(KEY) || '{}')); }
      catch (e) { this.data = this.blank(); }
    },
    save() {
      try { localStorage.setItem(KEY, JSON.stringify(this.data)); } catch (e) { /* אחסון חסום – ממשיכים בזיכרון */ }
      if (typeof this.sync === 'function') { try { this.sync(this.data); } catch (e) { /* שלב 2 */ } }
    },
    answer(id, ok) {
      if (!id) return;
      const a = this.data.answers[id] || { n: 0, ok: 0 };
      a.n++; if (ok) a.ok++; a.last = ok; a.t = Date.now();
      this.data.answers[id] = a; this.save();
    },
    stepDone(lesson, step) {
      const m = (this.data.steps[lesson] = this.data.steps[lesson] || {});
      if (!m[step]) { m[step] = 1; this.data.xp = (this.data.xp || 0) + XP.lesson; }
      this.save();
    },
    stepsDone(lesson) { return Object.keys(this.data.steps[lesson] || {}).length; },
    mistakes() { return Object.keys(this.data.answers).filter((id) => QBY[id] && this.data.answers[id].last === false); },
    totals() {
      let n = 0, ok = 0;
      Object.values(this.data.answers).forEach((a) => { n += a.n; ok += a.ok; });
      return { n: n + this.data.practice.n, ok: ok + this.data.practice.ok };
    },
    reset() { this.data = this.blank(); this.save(); }
  };
  Store.load();

  /* ================= עזרים ================= */
  const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const shuffle = (xs) => { const a = xs.slice(); for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };
  function el(tag, attrs, ...kids) {
    const n = document.createElement(tag);
    if (attrs) for (const k in attrs) {
      const v = attrs[k];
      if (k === 'class') n.className = v; else if (k === 'html') n.innerHTML = v;
      else if (k.startsWith('on')) n.addEventListener(k.slice(2), v);
      else if (v !== false && v != null) n.setAttribute(k, v === true ? '' : v);
    }
    kids.flat().forEach((k) => { if (k != null && k !== false) n.append(k.nodeType ? k : document.createTextNode(k)); });
    return n;
  }
  function toast(msg) { const t = $('#toast'); t.textContent = msg; t.classList.add('show'); clearTimeout(toast.h); toast.h = setTimeout(() => t.classList.remove('show'), 1800); }
  function vibrate(ok) { try { if (navigator.vibrate) navigator.vibrate(ok ? 15 : [30, 40, 30]); } catch (e) { /* */ } }

  /* ---- הדגשת תחביר C# ---- */
  const TOK = /(\/\/.*$)|("(?:[^"\\\n]|\\.)*")|('(?:[^'\\\n]|\\.)*')|(\b\d+(?:\.\d+)?\b)|(\b(?:int|double|string|char|bool|new|for|while|if|else|true|false|return|static|void)\b)|(\b(?:Console|Math)\b)/gm;
  const CLS = [null, 'c-com', 'c-str', 'c-str', 'c-num', 'c-kw', 'c-cls'];
  function hl(code) {
    let out = '', last = 0, m; TOK.lastIndex = 0;
    while ((m = TOK.exec(code))) {
      out += esc(code.slice(last, m.index));
      const g = m.findIndex((x, i) => i > 0 && x !== undefined);
      out += `<span class="${CLS[g]}">${esc(m[0])}</span>`; last = m.index + m[0].length;
    }
    return out + esc(code.slice(last));
  }
  const codeBlock = (code) => el('pre', { class: 'code', dir: 'ltr', html: hl(code) });
  const cellText = (v, chars) => chars ? (v === ' ' ? '␣' : `'${v}'`) : String(v);

  function arrayView(name, values, opts = {}) {
    const wrap = el('div', { class: 'arr', dir: 'ltr' });
    if (name) wrap.append(el('div', { class: 'arr-name' }, name + (opts.label ? ' · ' + opts.label : '')));
    const row = el('div', { class: 'arr-row' });
    values.forEach((v, i) => {
      const cell = el(opts.onTap ? 'button' : 'div', { class: 'arr-cell' + ((opts.hl || []).includes(i) ? ' hl' : '') + (opts.ask === i ? ' ask' : ''), type: opts.onTap ? 'button' : null, 'aria-label': `${name}[${i}]` },
        el('span', { class: 'arr-v' }, opts.ask === i ? '?' : cellText(v, opts.chars)), el('span', { class: 'arr-i' }, String(i)));
      if (opts.onTap) cell.addEventListener('click', () => opts.onTap(i, cell, row));
      row.append(cell);
    });
    wrap.append(row);
    return wrap;
  }

  /* ================= סוגי השאלות =================
     כל רנדרר מקבל (q, box, done) ומחזיר כלום. done(ok, correctHtml) נקרא פעם אחת. */
  const norm = (s) => String(s).replace(/\r/g, '').split('\n').map((l) => l.replace(/\s+$/, '')).join('\n').trim();
  const normChar = (s) => norm(s).replace(/^['"]|['"]$/g, '');

  function checkBtn(label, onClick, disabled) { return el('button', { class: 'btn primary check', type: 'button', disabled, onclick: onClick }, label || 'בדיקה'); }

  const R = {
    mcq(q, box, done) {
      if (q.code) box.append(codeBlock(q.code));
      const opts = el('div', { class: 'opts' });
      q.options.forEach((o, i) => {
        const b = el('button', { class: 'opt' + (q.codeOptions ? ' code-opt' : ''), type: 'button', dir: q.codeOptions ? 'ltr' : null, onclick: () => {
          if (opts.dataset.done) return; opts.dataset.done = 1;
          const ok = i === q.answer; b.classList.add(ok ? 'good' : 'bad'); opts.children[q.answer].classList.add('good');
          done(ok, esc(q.options[q.answer]));
        } }, q.codeOptions ? el('code', null, o) : o);
        opts.append(b);
      });
      box.append(opts);
    },
    tf(q, box, done) {
      const row = el('div', { class: 'tf' });
      [[true, 'נכון ✓'], [false, 'לא נכון ✗']].forEach(([v, label]) => row.append(el('button', { class: 'opt big', type: 'button', onclick: (e) => {
        if (row.dataset.done) return; row.dataset.done = 1;
        const ok = v === q.answer; e.currentTarget.classList.add(ok ? 'good' : 'bad');
        [...row.children][q.answer ? 0 : 1].classList.add('good');
        done(ok, q.answer ? 'נכון' : 'לא נכון');
      } }, label)));
      box.append(row);
    },
    output(q, box, done) {
      box.append(codeBlock(q.code));
      const isNum = /^\d+$/.test(q.answer);
      const multi = q.answer.includes('\n');
      const inp = el(multi ? 'textarea' : 'input', { class: 'answer-in', dir: 'ltr', inputmode: isNum ? 'numeric' : 'text', autocomplete: 'off', autocapitalize: 'off', spellcheck: 'false', placeholder: 'הפלט שיודפס', 'aria-label': 'הפלט' });
      const btn = checkBtn('בדיקה', () => {
        if (!inp.value.trim()) { inp.focus(); return; }
        const ok = norm(inp.value) === norm(q.answer); inp.disabled = true; btn.disabled = true;
        inp.classList.add(ok ? 'good' : 'bad'); done(ok, `<code dir="ltr">${esc(q.answer)}</code>`);
      });
      inp.addEventListener('keydown', (e) => { if (e.key === 'Enter' && !multi) btn.click(); });
      if (q.hint) box.append(el('p', { class: 'hint' }, q.hint));
      box.append(el('div', { class: 'answer-row' }, inp, btn));
    },
    fill(q, box, done) {
      const chosen = q.blanks.map(() => null);
      const parts = q.code.split(/\[\[(\d+)\]\]/);
      const pre = el('pre', { class: 'code', dir: 'ltr' });
      const slots = [];
      parts.forEach((p, i) => {
        if (i % 2 === 0) pre.insertAdjacentHTML('beforeend', hl(p));
        else { const s = el('span', { class: 'slot' }, `(${+p + 1})`); slots[+p] = s; pre.append(s); }
      });
      box.append(pre);
      const groups = el('div', { class: 'fill-groups' });
      const btn = checkBtn('בדיקה', () => {
        const ok = q.blanks.every((b, i) => chosen[i] === b.answer);
        q.blanks.forEach((b, i) => slots[i].classList.add(chosen[i] === b.answer ? 'good' : 'bad'));
        groups.querySelectorAll('button').forEach((b) => (b.disabled = true)); btn.disabled = true;
        done(ok, q.blanks.map((b, i) => `(${i + 1}) <code dir="ltr">${esc(b.answer)}</code>`).join(' · '));
      }, true);
      q.blanks.forEach((b, bi) => {
        const g = el('div', { class: 'fill-group' }, el('span', { class: 'fill-label' }, `חסר (${bi + 1}):`));
        shuffle(b.options).forEach((o) => g.append(el('button', { class: 'chip', type: 'button', dir: 'ltr', onclick: (e) => {
          chosen[bi] = o; slots[bi].textContent = o === '(בלי כלום)' ? '∅' : o; slots[bi].classList.add('filled');
          g.querySelectorAll('.chip').forEach((c) => c.classList.toggle('sel', c === e.currentTarget));
          btn.disabled = chosen.some((c) => c == null);
        } }, o)));
        groups.append(g);
      });
      box.append(groups, btn);
    },
    cell(q, box, done) {
      box.append(codeBlock(q.code));
      if (q.mode === 'tap') {
        let sel = null;
        const btn = checkBtn('בדיקה', () => {
          const ok = sel === q.answer; btn.disabled = true;
          const cells = view.querySelectorAll('.arr-cell'); cells.forEach((c) => (c.disabled = true));
          cells[q.answer].classList.add('good'); if (!ok) cells[sel].classList.add('bad');
          done(ok, `${q.name}[${q.answer}]`);
        }, true);
        const view = arrayView(q.name, q.start, { chars: q.chars, onTap: (i, cell, row) => { sel = i; row.querySelectorAll('.arr-cell').forEach((c) => c.classList.toggle('sel', c === cell)); btn.disabled = false; } });
        box.append(view, btn);
      } else {
        const same = q.start.join('|') === q.final.join('|');
        box.append(arrayView(q.name, q.start, { chars: q.chars, label: same ? null : 'לפני הקוד', ask: q.hideAsk ? null : (same ? q.ask : null) }));
        box.append(el('p', { class: 'ask', html: `מה יש ב־<code dir="ltr">${q.name}[${q.ask}]</code>${same ? '' : ' אחרי הקוד'}?` }));
        const inp = el('input', { class: 'answer-in', dir: 'ltr', inputmode: q.chars ? 'text' : 'numeric', autocomplete: 'off', autocapitalize: 'off', placeholder: q.chars ? 'תו' : 'מספר', 'aria-label': 'הערך בתא' });
        const want = q.final[q.ask];
        const btn = checkBtn('בדיקה', () => {
          if (!inp.value.trim()) { inp.focus(); return; }
          const ok = q.chars ? normChar(inp.value) === String(want) : norm(inp.value) === String(want);
          inp.disabled = true; btn.disabled = true; inp.classList.add(ok ? 'good' : 'bad');
          box.append(arrayView(q.name, q.final, { chars: q.chars, label: 'אחרי הקוד', hl: [q.ask] }));
          done(ok, `<code dir="ltr">${esc(cellText(want, q.chars))}</code>`);
        });
        inp.addEventListener('keydown', (e) => { if (e.key === 'Enter') btn.click(); });
        box.append(el('div', { class: 'answer-row' }, inp, btn));
      }
    },
    bug(q, box, done) {
      let sel = null;
      const list = el('div', { class: 'lines', dir: 'ltr' });
      const btn = checkBtn('זו השורה', () => {
        const ok = q.bug.includes(sel); btn.disabled = true;
        [...list.children].forEach((r, i) => { r.disabled = true; if (q.bug.includes(i)) r.classList.add('good'); });
        if (!ok) list.children[sel].classList.add('bad');
        done(ok, `שורה ${q.bug[0] + 1}`);
      }, true);
      q.lines.forEach((ln, i) => list.append(el('button', { class: 'line', type: 'button', onclick: (e) => {
        sel = i; [...list.children].forEach((r) => r.classList.toggle('sel', r === e.currentTarget)); btn.disabled = false;
      } }, el('span', { class: 'ln' }, String(i + 1)), el('code', { html: hl(ln) }))));
      box.append(list, btn);
    },
    order(q, box, done) {
      const items = q.lines.map((t, i) => ({ t, i }));
      let pool = shuffle(items); let tries = 0;
      while (pool.every((x, k) => x.t === q.lines[k]) && tries++ < 10) pool = shuffle(items);
      const ans = [];
      const built = el('div', { class: 'lines built', dir: 'ltr' });
      const poolEl = el('div', { class: 'lines pool', dir: 'ltr' });
      const btn = checkBtn('בדיקה', check, true);
      function draw() {
        built.innerHTML = ''; poolEl.innerHTML = '';
        if (!ans.length) built.append(el('div', { class: 'placeholder' }, 'הקישו על שורות למטה כדי לבנות את התוכנית'));
        // הזחה אוטומטית לפי הסוגריים המסולסלים, כמו ב־Visual Studio
        let depth = 0;
        ans.forEach((it, k) => {
          const t = it.t.trim(); if (t.startsWith('}')) depth = Math.max(0, depth - 1);
          const shown = '    '.repeat(depth) + t; if (t.endsWith('{')) depth++;
          built.append(el('button', { class: 'line', type: 'button', onclick: () => { ans.splice(k, 1); pool.push(it); draw(); } },
            el('span', { class: 'ln' }, String(k + 1)), el('code', { html: hl(shown) })));
        });
        pool.forEach((it, k) => poolEl.append(el('button', { class: 'line', type: 'button', onclick: () => { pool.splice(k, 1); ans.push(it); draw(); } },
          el('code', { html: hl(it.t.trim()) }))));
        btn.disabled = pool.length > 0;
      }
      function accepted() {
        const out = [q.lines.slice()];
        (q.swaps || []).forEach(([a, b]) => { out.slice().forEach((s) => { const t = s.slice(); [t[a], t[b]] = [t[b], t[a]]; out.push(t); }); });
        return out;
      }
      function check() {
        // משווים בלי ההזחה: בבריכה השורות מוצגות בלי רווחים, אז "{" ו־"    {" נראות אותו דבר
        const tr = (t) => t.trim();
        const got = ans.map((x) => tr(x.t));
        const acc = accepted().map((s) => s.map(tr));
        const ok = acc.some((s) => s.every((t, k) => t === got[k]));
        btn.disabled = true;
        const ref = acc.reduce((best, s) => { const sc = s.filter((t, k) => t === got[k]).length; return sc > best.sc ? { s, sc } : best; }, { s: acc[0], sc: -1 }).s;
        [...built.children].forEach((r, k) => { r.disabled = true; r.classList.add(got[k] === ref[k] ? 'good' : 'bad'); });
        done(ok, `<pre class="code small" dir="ltr">${hl(q.lines.join('\n'))}</pre>`);
      }
      box.append(el('div', { class: 'sub' }, 'התוכנית שלכם:'), built, el('div', { class: 'sub' }, 'שורות לבחירה:'), poolEl, btn);
      draw();
    },
    match(q, box, done) {
      const left = q.pairs.map((p, i) => ({ t: p[0], i }));
      const right = shuffle(q.pairs.map((p, i) => ({ t: p[1], i })));
      const pairOf = {}; // left index -> right index
      let selL = null;
      const grid = el('div', { class: 'match' });
      const L = el('div', { class: 'mcol', dir: 'ltr' }), Rr = el('div', { class: 'mcol' });
      const btn = checkBtn('בדיקה', () => {
        btn.disabled = true; let ok = true;
        left.forEach((l) => { const good = pairOf[l.i] === l.i; if (!good) ok = false; L.children[l.i].classList.add(good ? 'good' : 'bad'); });
        grid.querySelectorAll('button').forEach((b) => (b.disabled = true));
        done(ok, '<ul class="pairs">' + q.pairs.map((p) => `<li><code dir="ltr">${esc(p[0])}</code> ← ${esc(p[1])}</li>`).join('') + '</ul>');
      }, true);
      function paint() {
        const used = Object.values(pairOf);
        [...L.children].forEach((b, i) => { b.classList.toggle('sel', selL === i); b.dataset.pair = pairOf[i] != null ? Object.keys(pairOf).indexOf(String(i)) % 6 : ''; });
        [...Rr.children].forEach((b) => { const ri = +b.dataset.ri; const li = Object.keys(pairOf).find((k) => pairOf[k] === ri); b.dataset.pair = li != null ? Object.keys(pairOf).indexOf(li) % 6 : ''; b.classList.toggle('used', used.includes(ri)); });
        btn.disabled = Object.keys(pairOf).length < q.pairs.length;
      }
      left.forEach((l) => L.append(el('button', { class: 'mitem', type: 'button', onclick: () => { if (pairOf[l.i] != null) { delete pairOf[l.i]; selL = null; } else selL = l.i; paint(); } }, el('code', null, l.t))));
      right.forEach((r) => Rr.append(el('button', { class: 'mitem', type: 'button', 'data-ri': r.i, onclick: () => {
        const owner = Object.keys(pairOf).find((k) => pairOf[k] === r.i);
        if (owner != null) { delete pairOf[owner]; }
        else if (selL != null) { pairOf[selL] = r.i; selL = null; }
        else toast('בחרו קודם פריט מהעמודה הימנית');
        paint();
      } }, r.t)));
      grid.append(L, Rr);
      box.append(el('p', { class: 'hint' }, 'הקישו על קוד, ואחר כך על ההסבר שמתאים לו. הקשה על זוג מבטלת אותו.'), grid, btn);
      paint();
    },
    trace(q, box, done) {
      box.append(codeBlock(q.code));
      const table = el('table', { class: 'trace', dir: 'ltr' });
      table.append(el('tr', null, q.cols.map((c) => el('th', null, c))));
      let row = 0, allOk = true;
      const inputs = [];
      q.rows.forEach((r, ri) => {
        const tr = el('tr', { class: ri === 0 ? 'cur' : 'later' });
        r.forEach((v, ci) => {
          if (ci === q.askCol) {
            const inp = el('input', { class: 'cell-in', dir: 'ltr', inputmode: typeof v === 'number' ? 'numeric' : 'text', autocomplete: 'off', autocapitalize: 'off', disabled: ri !== 0, 'aria-label': `${q.cols[ci]} בסיבוב ${ri + 1}` });
            inp.addEventListener('keydown', (e) => { if (e.key === 'Enter') btn.click(); });
            inputs.push(inp); tr.append(el('td', null, inp));
          } else tr.append(el('td', null, ri === 0 ? String(v) : '·'));
        });
        table.append(tr);
      });
      const btn = checkBtn('בדיקת הסיבוב', () => {
        const inp = inputs[row]; if (!inp.value.trim()) { inp.focus(); return; }
        const want = String(q.rows[row][q.askCol]);
        const ok = typeof q.rows[row][q.askCol] === 'number' ? norm(inp.value) === want : normChar(inp.value) === want;
        if (!ok) { allOk = false; inp.value = want; }
        inp.disabled = true; inp.classList.add(ok ? 'good' : 'bad'); vibrate(ok);
        const trs = table.querySelectorAll('tr'); trs[row + 1].classList.remove('cur');
        row++;
        if (row < q.rows.length) {
          const tr = trs[row + 1]; tr.classList.remove('later'); tr.classList.add('cur');
          q.rows[row].forEach((v, ci) => { if (ci !== q.askCol) tr.children[ci].textContent = String(v); });
          inputs[row].disabled = false; inputs[row].focus();
        } else { btn.disabled = true; done(allOk, 'הערכים הנכונים מופיעים בטבלה'); }
      });
      box.append(el('div', { class: 'scroll-x' }, table), btn);
    }
  };

  /* מציג שאלה עם כותרת, הוראה ומשוב. opts: {retry, onResult(ok), next:{label,fn}, number} */
  function renderQuestion(q, mount, opts = {}) {
    const card = el('section', { class: 'qcard' });
    const head = el('div', { class: 'qhead' }, el('span', { class: 'badge t-' + q.type }, C.TYPE_NAMES[q.type]));
    if (opts.number) head.append(el('span', { class: 'qnum' }, opts.number));
    card.append(head);
    const defaultPrompt = { output: 'מה יודפס?', cell: '', order: '', trace: '' }[q.type];
    if (q.prompt || defaultPrompt) card.append(el('p', { class: 'prompt', html: q.prompt || defaultPrompt }));
    const body = el('div', { class: 'qbody' });
    card.append(body);
    const fb = el('div', { class: 'feedback', hidden: true, 'aria-live': 'polite' });
    card.append(fb);
    let answered = false;
    R[q.type](q, body, (ok, correctHtml) => {
      if (answered) return; answered = true;
      vibrate(ok);
      card.querySelectorAll('.check').forEach((b) => b.remove());
      if (q.id) Store.answer(q.id, ok);
      Store.addXp(ok ? XP.correct : XP.tried);
      if (ok) burst(card);
      fb.hidden = false; fb.className = 'feedback ' + (ok ? 'ok' : 'no');
      fb.innerHTML = `<b>${ok ? pickPraise() : 'לא בדיוק.'}</b>` + (!ok && correctHtml ? `<div class="right">התשובה הנכונה: ${correctHtml}</div>` : '') + (q.explain ? `<p>${q.explain}</p>` : '');
      const actions = el('div', { class: 'fb-actions' });
      if (!ok && opts.retry) actions.append(el('button', { class: 'btn ghost', type: 'button', onclick: () => { const n = renderQuestion(q, null, opts); card.replaceWith(n); } }, 'לנסות שוב'));
      if (opts.next) actions.append(el('button', { class: 'btn primary', type: 'button', onclick: opts.next.fn }, opts.next.label));
      if (actions.children.length) fb.append(actions);
      if (opts.onResult) opts.onResult(ok);
      updateTop(); checkBadges();
      setTimeout(() => fb.scrollIntoView({ behavior: 'smooth', block: 'nearest' }), 60);
    });
    if (mount) mount.append(card);
    return card;
  }
  const PRAISE = ['נכון!', 'מצוין!', 'בדיוק!', 'יפה מאוד!', 'כל הכבוד!'];
  const pickPraise = () => PRAISE[Math.floor(Math.random() * PRAISE.length)];

  /* ================= משחקיות: נקודות, רמות, הישגים ================= */
  const XP = { correct: 10, tried: 2, daily: 30, lesson: 15 };
  const LEVELS = [
    [0, 'מתחילים'], [100, 'סופרי תאים'], [250, 'רוכבי לולאות'], [450, 'צוברי נקודות'],
    [700, 'ציידי מקסימום'], [1000, 'בוני מחרוזות'], [1400, 'מאסטרים של מערכים'], [2000, 'אגדות C#']
  ];
  function levelInfo(xp) {
    let i = 0; while (i + 1 < LEVELS.length && xp >= LEVELS[i + 1][0]) i++;
    const from = LEVELS[i][0], to = i + 1 < LEVELS.length ? LEVELS[i + 1][0] : from;
    return { n: i + 1, name: LEVELS[i][1], from, to, max: i + 1 === LEVELS.length };
  }
  const D = () => Store.data;
  const BADGES = [
    { id: 'first', icon: '👣', name: 'צעד ראשון', how: 'לענות על שאלה ראשונה', test: () => Store.totals().n > 0 },
    { id: 'arrays', icon: '📦', name: 'מערכים ✓', how: 'לסיים את כל שלבי המערכים', test: () => Store.stepsDone('arrays') >= C.lessons[0].steps.length },
    { id: 'strings', icon: '🔤', name: 'מחרוזות ✓', how: 'לסיים את שלבי המחרוזות', test: () => Store.stepsDone('strings') >= C.lessons[1].steps.length },
    { id: 'daily1', icon: '📅', name: 'אתגר ראשון', how: 'להשלים אתגר יומי', test: () => Object.keys(D().daily.scores).length > 0 },
    { id: 'streak3', icon: '🔥', name: '3 ימים ברצף', how: 'אתגר יומי 3 ימים ברצף', test: () => D().daily.best >= 3 },
    { id: 'streak7', icon: '🌋', name: 'שבוע ברצף', how: 'אתגר יומי 7 ימים ברצף', test: () => D().daily.best >= 7 },
    { id: 'combo10', icon: '⚡', name: 'קומבו 10', how: '10 נכונות ברצף בתרגול האינסופי', test: () => D().practice.best >= 10 },
    { id: 'sprint10', icon: '⏱️', name: 'ספרינטר', how: '10 נכונות בספרינט של דקה', test: () => D().sprint.best >= 10 },
    { id: 'types', icon: '🧩', name: 'כל הסוגים', how: 'לענות נכון על כל 9 סוגי השאלות', test: () => Object.keys(C.TYPE_NAMES).every((t) => C.questions.some((q) => q.type === t && D().answers[q.id] && D().answers[q.id].ok)) },
    { id: 'perfect', icon: '💯', name: 'מושלם', how: '100 במבחן המסכם', test: () => D().quizzes.some((q) => q.topic === 'all' && q.score === q.total) },
    { id: 'clean', icon: '🧹', name: 'דף נקי', how: 'לתקן את כל הטעויות (אחרי 20 תשובות לפחות)', test: () => Store.totals().n >= 20 && Store.mistakes().length === 0 },
    { id: 'level5', icon: '👑', name: 'רמה 5', how: 'להגיע לרמה 5', test: () => levelInfo(D().xp || 0).n >= 5 }
  ];
  function checkBadges() {
    let got = null;
    BADGES.forEach((b) => { if (!D().badges[b.id] && b.test()) { D().badges[b.id] = today(); got = b; } });
    if (got) { Store.save(); setTimeout(() => toast(`${got.icon} הישג חדש: ${got.name}`), 400); }
  }
  /* זיקוקים קטנים על תשובה נכונה */
  function burst(card) {
    if (window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    const b = el('div', { class: 'burst', 'aria-hidden': 'true' });
    for (let i = 0; i < 14; i++) { const s = el('i'); s.style.setProperty('--a', (i * 360) / 14 + 'deg'); s.style.setProperty('--h', (i * 47) % 360); b.append(s); }
    card.append(b); setTimeout(() => b.remove(), 900);
  }

  /* ---- תאריכים ואקראיות קבועה (כדי שלכל הכיתה יהיה אותו אתגר יומי) ---- */
  const today = () => new Date().toLocaleDateString('en-CA', { timeZone: 'Asia/Jerusalem' });
  const dayBefore = (d) => { const x = new Date(d + 'T12:00:00Z'); x.setUTCDate(x.getUTCDate() - 1); return x.toISOString().slice(0, 10); };
  function seeded(seed) { return function () { seed = (seed + 0x6D2B79F5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
  function withRandom(rng, fn) { const r = Math.random; Math.random = rng; try { return fn(); } finally { Math.random = r; } }
  function dailyQuestions(date) {
    const rng = seeded(+date.replace(/-/g, ''));
    return withRandom(rng, () => {
      const bank = shuffle(C.questions.filter((q) => q.type !== 'order' && q.type !== 'match'));
      const quick = C.generators.filter((g) => g.id !== 'g-trace');
      const gen = [0, 1].map(() => quick[Math.floor(Math.random() * quick.length)].make());
      const big = shuffle(C.questions.filter((q) => q.type === 'order' || q.type === 'match'))[0];
      return [bank[0], gen[0], bank[1], gen[1], big];
    });
  }
  async function share(text) {
    try { if (navigator.share) { await navigator.share({ text }); return; } } catch (e) { return; }
    try { await navigator.clipboard.writeText(text); toast('הועתק! אפשר להדביק בקבוצה'); } catch (e) { toast('לא הצלחנו להעתיק'); }
  }
  const SITE = 'studymode.co.il';

  /* ================= מסכים ================= */
  function setTitle(t) { document.title = t ? `${t} · StudyMode` : 'StudyMode · מערכים ומחרוזות'; }
  function liveStreak() { const d = D().daily; return d.last === today() || d.last === dayBefore(today()) ? d.streak : 0; }
  function updateTop() {
    const xp = D().xp || 0, s = liveStreak();
    $('#topStat').textContent = (s ? `🔥${s}  ` : '') + (xp ? `⭐ ${xp}` : '');
  }
  function progressBar(v, max) { return el('div', { class: 'pbar', role: 'progressbar', 'aria-valuenow': v, 'aria-valuemax': max }, el('span', { style: `width:${max ? Math.round((100 * v) / max) : 0}%` })); }

  function viewHome() {
    setTitle('');
    const u = C.unit;
    const lv = levelInfo(D().xp || 0);
    app.append(el('div', { class: 'hero' }, el('h1', null, u.title), el('p', null, u.subtitle),
      el('a', { class: 'level', href: '#/badges' },
        el('span', { class: 'lv-num' }, String(lv.n)),
        el('span', { class: 'lv-txt' }, el('b', null, `רמה ${lv.n} · ${lv.name}`), progressBar((D().xp || 0) - lv.from, lv.max ? 1 : lv.to - lv.from),
          el('small', null, lv.max ? `${D().xp} נקודות · הרמה הגבוהה ביותר!` : `${D().xp || 0} נקודות · עוד ${lv.to - (D().xp || 0)} לרמה הבאה`)))));

    const t0 = today(); const dd = D().daily; const doneToday = dd.scores[t0] != null; const s = liveStreak();
    app.append(el('a', { class: 'tile daily' + (doneToday ? ' done' : ''), href: '#/daily' },
      el('div', { class: 'tile-top' }, el('b', null, '📅 האתגר היומי'), el('span', { class: 'flame' }, s ? `🔥 ${s}` : '')),
      el('p', null, doneToday ? `השלמתם היום: ${dd.scores[t0]}/5. אתגר חדש מחר!` : '5 שאלות, בערך 3 דקות. אותו אתגר לכל הכיתה.'),
      doneToday ? null : el('span', { class: 'btn primary small' }, s ? 'לשמור על הרצף ←' : 'להתחיל ←')));

    const last = Store.data.last;
    if (last && last.route && last.route !== '#/') app.append(el('a', { class: 'btn ghost block continue', href: last.route }, '▶ להמשיך מאיפה שעצרתי · ' + last.label));

    app.append(el('h2', null, 'לומדים'));
    C.lessons.forEach((l) => {
      const d = Store.stepsDone(l.id); const next = Math.min(d, l.steps.length - 1);
      app.append(el('a', { class: 'tile lesson', href: `#/learn/${l.id}/${next}` },
        el('div', { class: 'tile-top' }, el('b', null, l.title), el('span', { class: 'tag' }, l.tag)),
        el('p', null, l.blurb), progressBar(d, l.steps.length), el('small', null, `${d} מתוך ${l.steps.length} שלבים`)));
    });

    app.append(el('h2', null, 'מתרגלים'));
    const best = Store.data.quizzes.reduce((b, q) => Math.max(b, Math.round((100 * q.score) / q.total)), 0);
    const grid = el('div', { class: 'grid2' });
    const fresh = newQuestions();
    if (fresh.length) grid.append(el('a', { class: 'tile fresh', href: '#/new' }, el('b', null, '✨ חדש!'), el('p', null, `${fresh.length} שאלות חדשות נוספו`)));
    grid.append(
      el('a', { class: 'tile feature', href: '#/quiz/all' }, el('b', null, '🏁 מבחן מסכם'), el('p', null, '15 שאלות מכל הסוגים'), best ? el('small', null, `השיא שלך: ${best}`) : null),
      el('a', { class: 'tile', href: '#/sprint' }, el('b', null, '⏱️ ספרינט דקה'), el('p', null, 'כמה תספיקו ב־60 שניות?'), D().sprint.best ? el('small', null, `השיא שלך: ${D().sprint.best}`) : null),
      el('a', { class: 'tile', href: '#/practice' }, el('b', null, '♾️ תרגול אינסופי'), el('p', null, 'מספרים חדשים בכל פעם'), Store.data.practice.best ? el('small', null, `רצף שיא: ${Store.data.practice.best}`) : null),
      el('a', { class: 'tile', href: '#/cards' }, el('b', null, '🃏 כרטיסיות'), el('p', null, 'חזרה מהירה על הכללים')),
      el('a', { class: 'tile', href: '#/mistakes' }, el('b', null, '🎯 הטעויות שלי'), el('p', null, Store.mistakes().length ? `${Store.mistakes().length} שאלות לחזרה` : 'אין כרגע'))
    );
    app.append(grid);

    app.append(el('h2', null, 'תרגול לפי סוג שאלה'));
    const types = el('div', { class: 'types' });
    Object.keys(C.TYPE_NAMES).forEach((t) => {
      const qs = C.questions.filter((q) => q.type === t);
      const done = qs.filter((q) => Store.data.answers[q.id] && Store.data.answers[q.id].ok).length;
      types.append(el('a', { class: 'type-chip t-' + t, href: '#/type/' + t }, el('span', null, C.TYPE_NAMES[t]), el('small', null, `${done}/${qs.length}`)));
    });
    app.append(types);

    const earned = BADGES.filter((b) => D().badges[b.id]).length;
    app.append(el('h2', null, el('a', { class: 'h-link', href: '#/badges' }, `🏅 הישגים (${earned}/${BADGES.length})`)));
    app.append(el('a', { class: 'badge-strip', href: '#/badges' }, BADGES.map((b) => el('span', { class: 'bdg' + (D().badges[b.id] ? ' on' : ''), title: b.name }, b.icon))));

    const t = Store.totals();
    if (t.n) app.append(el('p', { class: 'stats' }, `ענית על ${t.n} שאלות, ${Math.round((100 * t.ok) / t.n)}% נכון.`));
    const reset = el('button', { class: 'link-btn', type: 'button', onclick: () => {
      if (reset.dataset.armed) { Store.reset(); toast('ההתקדמות אופסה'); render(); }
      else { reset.dataset.armed = 1; reset.textContent = 'בטוח? הקישו שוב כדי למחוק את כל ההתקדמות'; }
    } }, 'איפוס התקדמות');
    app.append(el('footer', { class: 'foot' }, el('p', null, 'ההתקדמות נשמרת במכשיר הזה.'), reset));
  }

  function viewLesson(lessonId, stepIdx) {
    const lesson = C.lessons.find((l) => l.id === lessonId); if (!lesson) return viewNotFound();
    const i = Math.max(0, Math.min(lesson.steps.length - 1, +stepIdx || 0));
    const step = lesson.steps[i];
    setTitle(`${lesson.title}: ${step.title}`);
    remember(`#/learn/${lessonId}/${i}`, `${lesson.title} · ${step.title}`);
    const dots = el('div', { class: 'dots' }, lesson.steps.map((s, k) => el('a', { href: `#/learn/${lessonId}/${k}`, class: 'dot' + (k === i ? ' on' : '') + (Store.data.steps[lessonId] && Store.data.steps[lessonId][s.id] ? ' done' : ''), 'aria-label': s.title }, String(k + 1))));
    app.append(el('div', { class: 'lesson-head' }, el('small', null, `${lesson.title} · שלב ${i + 1} מתוך ${lesson.steps.length}`), el('h1', null, step.title), dots));
    step.blocks.forEach((b) => {
      if (b.t === 'p') app.append(el('p', { class: 'lp', html: b.html }));
      else if (b.t === 'code') app.append(codeBlock(b.code));
      else if (b.t === 'list') app.append(el('ul', { class: 'll' }, b.items.map((h) => el('li', { html: h }))));
      else if (b.t === 'tip') app.append(el('div', { class: 'note tip', html: '💡 ' + b.html }));
      else if (b.t === 'warn') app.append(el('div', { class: 'note warn', html: '⚠️ ' + b.html }));
      else if (b.t === 'array') app.append(arrayView(b.name, b.values, { hl: b.hl, chars: b.chars }));
      else if (b.t === 'q' && QBY[b.id]) { app.append(el('div', { class: 'try' }, 'נסו בעצמכם')); renderQuestion(QBY[b.id], app, { retry: true }); }
    });
    const nav = el('div', { class: 'lesson-nav' });
    if (i > 0) nav.append(el('a', { class: 'btn ghost', href: `#/learn/${lessonId}/${i - 1}` }, '→ הקודם'));
    const isLast = i === lesson.steps.length - 1;
    nav.append(el('button', { class: 'btn primary', type: 'button', onclick: () => {
      Store.stepDone(lessonId, step.id); checkBadges();
      if (!isLast) go(`#/learn/${lessonId}/${i + 1}`);
      else { const other = C.lessons.find((l) => l.id !== lessonId && Store.stepsDone(l.id) < l.steps.length); go(other ? `#/done/${lessonId}` : '#/quiz/all'); }
    } }, isLast ? 'סיום ✓' : 'הבא ←'));
    app.append(nav);
  }

  function viewDone(lessonId) {
    const lesson = C.lessons.find((l) => l.id === lessonId) || C.lessons[0];
    setTitle('כל הכבוד');
    app.append(el('div', { class: 'center' }, el('div', { class: 'big-emoji' }, '🎉'), el('h1', null, `סיימת את ${lesson.title}!`),
      el('p', null, 'עכשיו כדאי לבדוק את עצמך.'),
      el('a', { class: 'btn primary block', href: `#/quiz/${lesson.id}` }, `מבחן קצר על ${lesson.title}`),
      ...C.lessons.filter((l) => l.id !== lesson.id).map((l) => el('a', { class: 'btn ghost block', href: `#/learn/${l.id}/0` }, `להמשיך ל${l.title}`)),
      el('a', { class: 'btn ghost block', href: '#/' }, 'למסך הבית')));
  }

  /* ---- מבחן ---- */
  function buildQuiz(topic, size) {
    const pool = C.questions.filter((q) => topic === 'all' || q.topic === topic);
    const byType = {};
    shuffle(pool).forEach((q) => (byType[q.type] = byType[q.type] || []).push(q));
    const picked = Object.values(byType).map((xs) => xs[0]);
    const rest = shuffle(pool.filter((q) => !picked.includes(q)));
    return shuffle(picked.concat(rest).slice(0, Math.min(size, pool.length)));
  }
  function viewQuiz(topic, list, title, opts = {}) {
    const label = title || (topic === 'all' ? 'מבחן מסכם' : `מבחן: ${(C.lessons.find((l) => l.id === topic) || {}).title}`);
    setTitle(label);
    const qs = list || buildQuiz(topic, 15);
    let k = 0, score = 0; const wrong = [], results = [];
    const head = el('div', { class: 'quiz-head' }, el('h1', null, label));
    const bar = progressBar(0, qs.length);
    const counter = el('small', null, '');
    const stage = el('div');
    head.append(bar, counter);
    app.append(head, stage);
    function show() {
      stage.innerHTML = ''; counter.textContent = `שאלה ${k + 1} מתוך ${qs.length} · ${score} נכונות`;
      bar.firstChild.style.width = Math.round((100 * k) / qs.length) + '%';
      renderQuestion(qs[k], stage, {
        number: `${k + 1}/${qs.length}`,
        onResult: (ok) => { results.push(ok); if (ok) score++; else wrong.push(qs[k]); counter.textContent = `שאלה ${k + 1} מתוך ${qs.length} · ${score} נכונות`; },
        next: { label: k === qs.length - 1 ? 'לתוצאות' : 'הבאה ←', fn: () => { k++; if (k < qs.length) { show(); window.scrollTo(0, 0); } else finish(); } }
      });
    }
    function finish() {
      if (opts.onFinish) { bar.firstChild.style.width = '100%'; stage.innerHTML = ''; counter.textContent = ''; opts.onFinish({ score, total: qs.length, results, wrong, stage }); return; }
      if (!list) { Store.data.quizzes.push({ topic, score, total: qs.length, t: Date.now() }); Store.save(); }
      bar.firstChild.style.width = '100%';
      const pct = Math.round((100 * score) / qs.length);
      stage.innerHTML = ''; counter.textContent = '';
      stage.append(el('div', { class: 'center' },
        el('div', { class: 'score-ring', style: `--p:${pct}` }, el('b', null, pct), el('small', null, 'מתוך 100')),
        el('p', null, `${score} תשובות נכונות מתוך ${qs.length}`),
        el('p', { class: 'muted' }, pct >= 90 ? 'מעולה! את/ה שולט/ת בחומר.' : pct >= 70 ? 'יפה! כדאי לעבור על הטעויות.' : 'שווה לחזור לשלבי הלמידה ולנסות שוב.')));
      if (wrong.length) {
        stage.append(el('h2', null, 'מה כדאי לחזור עליו'));
        stage.append(el('ul', { class: 'wrong-list' }, wrong.map((q) => el('li', null, el('span', { class: 'badge t-' + q.type }, C.TYPE_NAMES[q.type]), ' ', el('span', { html: (q.prompt || 'מה יודפס?').replace(/<[^>]+>/g, '') })))));
        stage.append(el('button', { class: 'btn primary block', type: 'button', onclick: () => { app.innerHTML = ''; viewQuiz(topic, shuffle(wrong), 'חזרה על הטעויות'); } }, 'לתרגל שוב רק את הטעויות'));
      }
      stage.append(el('button', { class: 'btn ghost block', type: 'button', onclick: () => { app.innerHTML = ''; viewQuiz(topic); } }, 'מבחן חדש'), el('a', { class: 'btn ghost block', href: '#/' }, 'למסך הבית'));
    }
    show();
  }

  function viewType(type) {
    if (!C.TYPE_NAMES[type]) return viewNotFound();
    setTitle(C.TYPE_NAMES[type]);
    remember('#/type/' + type, C.TYPE_NAMES[type]);
    const qs = shuffle(C.questions.filter((q) => q.type === type));
    viewQuiz(null, qs, C.TYPE_NAMES[type]);
  }

  function viewMistakes() {
    const ids = Store.mistakes();
    setTitle('הטעויות שלי');
    if (!ids.length) {
      app.append(el('div', { class: 'center' }, el('div', { class: 'big-emoji' }, '🎯'), el('h1', null, 'אין טעויות פתוחות'), el('p', null, 'כל שאלה שתטעו בה תופיע כאן, עד שתענו עליה נכון.'), el('a', { class: 'btn primary block', href: '#/quiz/all' }, 'למבחן מסכם')));
      return;
    }
    viewQuiz('all', shuffle(ids.map((id) => QBY[id])), 'הטעויות שלי');
  }

  /* ---- תרגול אינסופי ---- */
  function viewPractice(genId) {
    setTitle('תרגול אינסופי');
    remember('#/practice', 'תרגול אינסופי');
    const gens = genId && genId !== 'mix' ? C.generators.filter((g) => g.id === genId) : C.generators;
    let streak = 0;
    const head = el('div', { class: 'quiz-head' }, el('h1', null, '♾️ תרגול אינסופי'));
    const st = el('div', { class: 'streak' });
    const chips = el('div', { class: 'gen-chips' },
      el('a', { class: 'chip' + (!genId || genId === 'mix' ? ' sel' : ''), href: '#/practice/mix' }, 'הכול'),
      C.generators.map((g) => el('a', { class: 'chip' + (g.id === genId ? ' sel' : ''), href: '#/practice/' + g.id }, g.title)));
    const stage = el('div');
    head.append(chips, st);
    app.append(head, stage);
    const paintStreak = () => { st.innerHTML = `רצף: <b>${streak}</b> · שיא: <b>${Store.data.practice.best}</b>`; };
    function next() {
      stage.innerHTML = ''; paintStreak();
      const q = gens[Math.floor(Math.random() * gens.length)].make();
      renderQuestion(q, stage, {
        onResult: (ok) => {
          const p = Store.data.practice; p.n++; if (ok) { p.ok++; streak++; if (streak > p.best) p.best = streak; } else streak = 0;
          Store.save(); paintStreak(); updateTop();
        },
        next: { label: 'עוד אחד ←', fn: () => { next(); window.scrollTo(0, 0); } }
      });
    }
    next();
  }

  /* ---- כרטיסיות ---- */
  function viewCards(topic) {
    setTitle('כרטיסיות');
    remember('#/cards', 'כרטיסיות');
    let deck = shuffle(C.cards.map((c, i) => Object.assign({ i }, c)).filter((c) => !topic || topic === 'all' || c.topic === topic));
    deck.sort((a, b) => (Store.data.cards[a.i] || 0) - (Store.data.cards[b.i] || 0));
    let k = 0;
    const head = el('div', { class: 'quiz-head' }, el('h1', null, '🃏 כרטיסיות'),
      el('div', { class: 'gen-chips' }, [['all', 'הכול'], ['arrays', 'מערכים'], ['strings', 'מחרוזות']].map(([id, t]) => el('a', { class: 'chip' + ((topic || 'all') === id ? ' sel' : ''), href: '#/cards/' + id }, t))));
    const counter = el('small');
    const stage = el('div');
    head.append(counter);
    app.append(head, stage);
    function show() {
      stage.innerHTML = '';
      const known = deck.filter((c) => (Store.data.cards[c.i] || 0) > 0).length;
      counter.textContent = `כרטיס ${k + 1} מתוך ${deck.length} · ${known} כבר ידועים`;
      const c = deck[k];
      const card = el('button', { class: 'flash', type: 'button', 'aria-label': 'הפיכת הכרטיס', onclick: () => card.classList.toggle('flip') },
        el('div', { class: 'face front' }, el('small', null, 'הקישו כדי להפוך'), el('p', null, c.front)),
        el('div', { class: 'face back' }, el('p', null, c.back), c.code ? codeBlock(c.code) : null));
      stage.append(card, el('div', { class: 'card-actions' },
        el('button', { class: 'btn ghost', type: 'button', onclick: () => mark(-1) }, 'עוד לא 🤔'),
        el('button', { class: 'btn primary', type: 'button', onclick: () => mark(1) }, 'ידעתי ✓')));
    }
    function mark(d) { const c = deck[k]; Store.data.cards[c.i] = Math.max(0, (Store.data.cards[c.i] || 0) + d); Store.save(); k = (k + 1) % deck.length; if (k === 0) toast('סיבוב שלם! מתחילים שוב'); show(); }
    show();
  }

  /* ---- האתגר היומי: אותן 5 שאלות לכל מי שנכנס באותו יום ---- */
  function viewDaily(replay) {
    setTitle('האתגר היומי'); remember('#/daily', 'האתגר היומי');
    const t0 = today(); const dd = D().daily; dd.marks = dd.marks || {};
    if (dd.scores[t0] != null && !replay) { dailyResult(app, false); return; }
    viewQuiz(null, dailyQuestions(t0), replay ? 'האתגר היומי · סיבוב חוזר' : 'האתגר היומי', {
      onFinish: ({ score, results, wrong, stage }) => {
        let first = false;
        if (dd.scores[t0] == null) {
          first = true;
          dd.scores[t0] = score; dd.marks[t0] = results.map((r) => (r ? '🟩' : '🟥')).join('');
          dd.streak = dd.last === dayBefore(t0) ? dd.streak + 1 : 1; dd.last = t0; dd.best = Math.max(dd.best, dd.streak);
          Object.keys(dd.scores).sort().slice(0, -60).forEach((k) => { delete dd.scores[k]; delete dd.marks[k]; });
          Store.addXp(XP.daily + (score === results.length ? 20 : 0)); checkBadges(); updateTop();
        }
        dailyResult(stage, first, wrong);
      }
    });
  }
  function dailyResult(mount, first, wrong) {
    const t0 = today(); const dd = D().daily; const score = dd.scores[t0]; const marks = (dd.marks || {})[t0] || '';
    const [y, m, d] = t0.split('-');
    const box = el('div', { class: 'center' },
      el('div', { class: 'big-emoji' }, score === 5 ? '🏆' : '🔥'),
      el('h1', null, first ? (score === 5 ? 'מושלם!' : 'האתגר של היום הושלם!') : 'כבר השלמתם את האתגר של היום'),
      el('div', { class: 'marks' }, marks), el('p', null, `${score} מתוך 5 נכונות${first ? ` · +${XP.daily + (score === 5 ? 20 : 0)} נקודות בונוס` : ''}`),
      el('div', { class: 'streak-big' }, el('b', null, `🔥 ${dd.streak}`), el('span', null, dd.streak === 1 ? 'יום ברצף' : 'ימים ברצף'), el('small', null, `השיא: ${dd.best}`)),
      el('p', { class: 'muted' }, 'אתגר חדש מחכה מחר. אל תשברו את הרצף!'),
      el('button', { class: 'btn primary block', type: 'button', onclick: () => share(`StudyMode · האתגר היומי ${+d}.${+m}\n${marks} ${score}/5\n🔥 ${dd.streak} ימים ברצף\n${SITE}`) }, 'לשתף את התוצאה 📤'));
    if (wrong && wrong.length) box.append(el('button', { class: 'btn ghost block', type: 'button', onclick: () => { app.innerHTML = ''; viewQuiz(null, wrong, 'חזרה על הטעויות'); } }, 'לתרגל את מה שטעיתי'));
    box.append(el('button', { class: 'btn ghost block', type: 'button', onclick: () => { app.innerHTML = ''; viewDaily(true); } }, 'לשחק שוב (בלי שינוי בתוצאה)'),
      el('a', { class: 'btn ghost block', href: '#/' }, 'למסך הבית'));
    mount.append(box);
  }

  /* ---- ספרינט: כמה שיותר תשובות נכונות בדקה ---- */
  function viewSprint() {
    setTitle('ספרינט דקה'); remember('#/sprint', 'ספרינט דקה');
    const sp = D().sprint;
    app.append(el('div', { class: 'center' }, el('div', { class: 'big-emoji' }, '⏱️'), el('h1', null, 'ספרינט דקה'),
      el('p', null, 'יש לכם 60 שניות. כמה תשובות נכונות תספיקו?'),
      el('p', { class: 'muted' }, 'טעות לא מורידה נקודות, אבל לוקחת זמן.'),
      sp.best ? el('p', null, `השיא שלכם: `, el('b', null, String(sp.best))) : null,
      el('button', { class: 'btn primary block', type: 'button', onclick: runSprint }, 'יאללה, מתחילים!')));
  }
  function runSprint() {
    app.innerHTML = ''; window.scrollTo(0, 0);
    const SECS = 60; const end = Date.now() + SECS * 1000; let score = 0, n = 0, over = false;
    const gens = C.generators.filter((g) => g.id !== 'g-trace');
    const tbar = el('div', { class: 'tbar' }, el('span'));
    const info = el('div', { class: 'sprint-info' });
    const stage = el('div');
    app.append(el('div', { class: 'sprint-head' }, tbar, info), stage);
    const paint = () => { const left = Math.max(0, Math.ceil((end - Date.now()) / 1000)); info.innerHTML = `<b>${left}</b> שניות · <b>${score}</b> נכונות`; tbar.firstChild.style.width = (100 * Math.max(0, end - Date.now())) / (SECS * 1000) + '%'; tbar.classList.toggle('low', left <= 10); };
    const timer = setInterval(() => { paint(); if (Date.now() >= end) finish(); }, 200);
    window.addEventListener('hashchange', () => { over = true; clearInterval(timer); }, { once: true });
    function next() {
      if (over) return;
      stage.innerHTML = '';
      const q = gens[Math.floor(Math.random() * gens.length)].make();
      const card = renderQuestion(q, stage, { onResult: (ok) => { n++; if (ok) score++; paint(); setTimeout(next, ok ? 450 : 1400); } });
      const inp = card.querySelector('.answer-in'); if (inp) inp.focus({ preventScroll: true });
    }
    function finish() {
      if (over) return; over = true; clearInterval(timer);
      const best = score > D().sprint.best; D().sprint.runs++; if (best) D().sprint.best = score; Store.save(); checkBadges();
      stage.innerHTML = ''; paint();
      stage.append(el('div', { class: 'center' }, el('div', { class: 'big-emoji' }, best && score ? '🏆' : '⏱️'), el('h1', null, best && score ? 'שיא חדש!' : 'נגמר הזמן!'),
        el('div', { class: 'score-ring', style: `--p:${Math.min(100, score * 5)}` }, el('b', null, String(score)), el('small', null, 'נכונות')),
        el('p', null, `ענית על ${n} שאלות. השיא שלך: ${D().sprint.best}`),
        el('button', { class: 'btn primary block', type: 'button', onclick: runSprint }, 'עוד סיבוב'),
        el('button', { class: 'btn ghost block', type: 'button', onclick: () => share(`⏱️ ספרינט דקה ב־StudyMode: ${score} תשובות נכונות! מי עוקף?\n${SITE}`) }, 'לשתף 📤'),
        el('a', { class: 'btn ghost block', href: '#/' }, 'למסך הבית')));
    }
    paint(); next();
  }

  /* ---- הישגים ורמות ---- */
  function viewBadges() {
    setTitle('הישגים');
    const lv = levelInfo(D().xp || 0);
    app.append(el('h1', null, '🏅 הישגים'));
    app.append(el('div', { class: 'badges' }, BADGES.map((b) => el('div', { class: 'bcard' + (D().badges[b.id] ? ' on' : '') },
      el('span', { class: 'bicon' }, b.icon), el('b', null, b.name), el('small', null, D().badges[b.id] ? 'הושג ✓' : b.how)))));
    app.append(el('h2', null, 'רמות'));
    app.append(el('ol', { class: 'levels' }, LEVELS.map(([x, name], i) => el('li', { class: i + 1 === lv.n ? 'cur' : i + 1 < lv.n ? 'past' : '' }, el('b', null, name), el('small', null, `${x} נקודות`)))));
    app.append(el('p', { class: 'muted' }, `נקודות: ${XP.correct} לתשובה נכונה, ${XP.tried} על ניסיון, ${XP.lesson} לכל שלב למידה, ${XP.daily} על אתגר יומי (ועוד 20 על אתגר מושלם).`));
  }

  /* ---- שאלות חדשות: שאלה עם added מ־21 הימים האחרונים ---- */
  function newQuestions() {
    const lim = new Date(); lim.setDate(lim.getDate() - 21); const L = lim.toISOString().slice(0, 10);
    return C.questions.filter((q) => q.added && q.added >= L);
  }
  function viewNew() {
    const qs = newQuestions();
    if (!qs.length) { go('#/'); return; }
    viewQuiz(null, shuffle(qs), '✨ שאלות חדשות');
  }

  function viewNotFound() { app.append(el('div', { class: 'center' }, el('h1', null, 'העמוד לא נמצא'), el('a', { class: 'btn primary', href: '#/' }, 'למסך הבית'))); }

  /* ================= ניתוב ================= */
  function remember(route, label) { Store.data.last = { route, label }; Store.save(); }
  function go(h) { if (location.hash === h) render(); else location.hash = h; }
  function render() {
    const h = location.hash || '#/';
    const parts = h.replace(/^#\/?/, '').split('/').filter(Boolean);
    app.innerHTML = '';
    $('#backBtn').hidden = parts.length === 0;
    window.scrollTo(0, 0);
    const [a, b, c] = parts;
    if (!a) viewHome();
    else if (a === 'learn') viewLesson(b, c);
    else if (a === 'done') viewDone(b);
    else if (a === 'quiz') viewQuiz(b || 'all');
    else if (a === 'type') viewType(b);
    else if (a === 'practice') viewPractice(b);
    else if (a === 'cards') viewCards(b);
    else if (a === 'mistakes') viewMistakes();
    else if (a === 'daily') viewDaily();
    else if (a === 'sprint') viewSprint();
    else if (a === 'badges') viewBadges();
    else if (a === 'new') viewNew();
    else viewNotFound();
    updateTop();
    app.focus({ preventScroll: true });
  }
  $('#backBtn').addEventListener('click', () => { if (history.length > 1) history.back(); else go('#/'); });
  window.addEventListener('hashchange', render);
  render();

  if ('serviceWorker' in navigator && location.protocol === 'https:') {
    window.addEventListener('load', () => navigator.serviceWorker.register('sw.js').catch(() => {}));
  }
  window.StudyMode = { Store, renderQuestion, R };
})();
