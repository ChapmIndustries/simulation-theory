/* check_quiz_browser.js: drives explorer lesson 9 (the quiz) in a real browser (Playwright + Chromium; CI job
 * explorer-browser, and tests/test_explorer_quiz.py). Answers every question, half right and half wrong; checks the
 * verdict and explanation appear, the other options lock, the score reads 12 of 24 and "Start again" clears it. */
// Resolve Playwright from the repository (CI installs it in node_modules), then from NODE_PATH.
const path = require('path');
let pw;
try { pw = require('module').createRequire(path.join(__dirname, '..', 'package.json'))('playwright'); }
catch (e) { try { pw = require('playwright'); } catch (e2) { console.log('SKIP'); process.exit(0); } }
(async () => {
  const b = await pw.chromium.launch(); const p = await b.newPage();
  const errs = []; p.on('pageerror', e => errs.push(String(e)));
  await p.goto('file://' + path.join(__dirname, 'explorer.html'));
  await p.click('#tabs button[data-l="8"]');
  const Q = await p.evaluate(() => QUIZ.questions);
  const out = [];
  for (let i = 0; i < Q.length; i++) {
    const pick = i % 2 ? Q[i].correct : (Q[i].correct + 1) % 4;
    await p.click(`button[data-qa="${pick}"]`);
    const t = await p.textContent('#lesson');
    out.push([t.includes(i % 2 ? 'Right.' : 'Not quite'), t.includes(Q[i].why.slice(0, 40))]);
    if (await p.isDisabled(`button[data-qa="${(pick + 1) % 4}"]`) !== true) out.push([false, 'not locked']);
    if (i < Q.length - 1) await p.click('button[data-qnav="1"]');
  }
  const score = await p.textContent('#qscore');
  await p.click('button[data-qrestart]');
  const after = await p.textContent('#qscore');
  const ok = errs.length === 0 && out.every(([a, b]) => a === true && b === true) && score.startsWith('Score 12 of 24') && after.startsWith('Score 0 of 0');
  console.log(JSON.stringify({ ok, out, score, after, errs }));
  if (!ok) process.exitCode = 1;
  await b.close();
})();
