// Verifies every code-based answer by translating the C# snippet to JS and running it.
const fs = require('fs'); const vm = require('vm');
const ctx = { window: {} }; vm.createContext(ctx);
vm.runInContext(fs.readFileSync(process.argv[2] + '/content.js', 'utf8'), ctx);
const C = ctx.window.STUDY_CONTENT;
function toJs(cs) {
  let j = cs
    .replace(/int\[\] (\w+) = new int\[(\d+)\];/g, 'let $1 = Array($2).fill(0);')
    .replace(/int\[\] (\w+) = \{([^}]*)\};/g, 'let $1 = [$2];')
    .replace(/\b(int|string|double|bool) (\w+) =/g, 'let $2 =')
    .replace(/for \(int /g, 'for (let ')
    .replace(/Console\.WriteLine\((.*)\);/g, '__out += String($1) + "\\n";')
    .replace(/Console\.Write\((.*)\);/g, '__out += String($1);')
    .replace(/\.Length/g, '.length')
    .replace(/n \/ 10/g, 'Math.trunc(n / 10)')
    .replace(/(?<!\(double\))\bsum \/ a\.length/g, 'Math.trunc(sum / a.length)')
    .replace(/\(double\)/g, '');
  return j;
}
function run(cs, extra) { const code = 'let __out = "";\n' + toJs(cs) + '\n' + (extra || '') + '\n;({out: __out' + (extra ? ', x: __x' : '') + '})'; return vm.runInNewContext(code, { Math, String, Array }); }
const norm = (s) => String(s).replace(/\r/g, '').split('\n').map((l) => l.replace(/\s+$/, '')).join('\n').trim();
let bad = 0, n = 0;
const manual = { 'S-p4': String('H'.charCodeAt(0) + 'o'.charCodeAt(0)) };
function check(label, got, want) { n++; if (norm(got) !== norm(want)) { bad++; console.log('MISMATCH', label, JSON.stringify(got), 'want', JSON.stringify(want)); } }
for (const q of C.questions) {
  if (q.type === 'output') check(q.id, manual[q.id] ?? run(q.code).out, q.answer);
  if (q.type === 'cell' && q.mode === 'value' && q.code.includes('=') ) {
    const name = q.name; const r = run(q.code, `let __x = JSON.stringify(Array.isArray(${name}) ? ${name}.slice() : ${name}.split(''));`);
    check(q.id + ' final', r.x, JSON.stringify(q.final));
    check(q.id + ' start-len', q.start.length, q.final.length);
  }
  if (q.type === 'cell' && q.mode === 'value' && !q.code.includes('=')) check(q.id, JSON.stringify(q.final), JSON.stringify(q.start));
  if (q.type === 'cell' && q.mode === 'tap' && q.code.includes('max')) {
    const r = run(`int[] a = {${q.start.join(', ')}};\n` + q.code, 'let __x = place;'); check(q.id, r.x, q.answer);
  }
  if (q.type === 'cell' && q.mode === 'tap' && q.id === 'S-c1') check(q.id, 'STUDY'.indexOf('U'), q.answer);
  if (q.type === 'trace') {
    const askVar = q.cols[q.askCol];
    const body = q.code.replace(/\}\s*$/, `__rows.push([i, ${q.cols[1]}, ${askVar}]);\n}`);
    const r = vm.runInNewContext('let __rows=[]; let __out="";' + toJs(body) + ';__rows', { Math, String, Array });
    check(q.id, JSON.stringify(r), JSON.stringify(q.rows));
  }
  if (q.type === 'mcq' && q.id === 'A-m7') check(q.id, String(Math.trunc(15 / 2)), q.options[q.answer]);
  if (q.type === 'mcq' && q.id === 'S-m3') check(q.id, String(97 + 98), q.options[q.answer]);
  if (q.type === 'mcq' && q.id === 'A-m1') check(q.id, '6', q.options[q.answer]);
  if (q.type === 'mcq' && q.id === 'S-m1') check(q.id, String('Red Apple'.length), q.options[q.answer]);
  if (q.type === 'fill') q.blanks.forEach((b, i) => check(q.id + ' blank' + i, b.options.includes(b.answer), true));
  if (q.type === 'bug') q.bug.forEach((b) => check(q.id + ' bugline', b < q.lines.length, true));
  if (q.type === 'mcq') check(q.id + ' answer idx', q.answer < q.options.length, true);
  if (q.type === 'order') (q.swaps || []).forEach(([a, b]) => check(q.id + ' swap', a < q.lines.length && b < q.lines.length, true));
}
// lesson inline question ids exist
const ids = new Set(C.questions.map((q) => q.id));
if (ids.size !== C.questions.length) { bad++; console.log('DUPLICATE ids'); }
C.lessons.forEach((l) => l.steps.forEach((s) => s.blocks.filter((b) => b.t === 'q').forEach((b) => check('lesson ref ' + b.id, ids.has(b.id), true))));
// lesson examples
check('lesson a4', run('int[] a = {80, 95, 70, 88};\nint sum = 0;\nint count = 0;\nfor (int i = 0; i < a.Length; i++)\n{\n    sum = sum + a[i];\n    if (a[i] >= 85)\n    {\n        count++;\n    }\n}\ndouble avg = (double)sum / a.Length;\nConsole.WriteLine(avg + " " + count);').out, '83.25 2');
check('lesson a6', JSON.stringify(run('int[] count = new int[10];\nint n = 3713;\nwhile (n > 0)\n{\n    int d = n % 10;\n    count[d]++;\n    n = n / 10;\n}', 'let __x = count;').x), JSON.stringify([0, 1, 0, 2, 0, 0, 0, 1, 0, 0]));
// generators: run many times, verify answer against executing the generated code
for (const g of C.generators) for (let k = 0; k < 300; k++) {
  const q = g.make();
  if (q.type === 'output') check(g.id, run(q.code).out, q.answer);
  else if (q.type === 'cell' && q.mode === 'value') check(g.id, JSON.stringify(run(q.code, 'let __x = a;').x), JSON.stringify(q.final));
  else if (q.type === 'cell' && q.mode === 'tap') check(g.id, run(`int[] a = {${q.start.join(', ')}};\n` + q.code, 'let __x = place;').x, q.answer);
  else if (q.type === 'trace') { const body = q.code.replace(/\}\s*$/, `__rows.push([i, a[i], max]);\n}`); check(g.id, JSON.stringify(vm.runInNewContext('let __rows=[];' + toJs(body) + ';__rows', { Math, String, Array })), JSON.stringify(q.rows)); }
}
console.log(`${n} checks, ${bad} problems`); process.exit(bad ? 1 : 0);
