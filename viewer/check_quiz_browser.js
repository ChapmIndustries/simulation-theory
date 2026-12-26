/* Exercise all four choices on all 33 items in the quiz. The first pass alternates
 * wrong and right answers. Each later pass rotates the choice one place. */
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const { pathToFileURL } = require('node:url');

let pw;
try {
  // Node looks in the repository's node_modules and then NODE_PATH.
  pw = require('playwright');
} catch (e) {
  if (e.code !== 'MODULE_NOT_FOUND' || !e.message.startsWith("Cannot find module 'playwright'")) throw e;
  console.log('SKIP');
  process.exit(0);
}

const base = JSON.parse(fs.readFileSync(path.join(__dirname, 'quiz_v0.2.json'), 'utf8'));
const extra = JSON.parse(fs.readFileSync(path.join(__dirname, 'quiz_recoil.json'), 'utf8'));
const quiz = { ...base, groups: [...base.groups, extra.group], questions: [...base.questions, ...extra.questions] };
const Q = quiz.questions;
const errs = [];
const summary = { ok: false, questions: Q.length, choicesChecked: 0, score: '', after: '', errs };
const score = (right, done) => `Score ${right} of ${done} answered (${Q.length} questions)`;

async function check(page) {
  page.on('pageerror', e => errs.push(String(e)));
  await page.goto(pathToFileURL(path.join(__dirname, 'explorer.html')).href);
  await page.click('#tabs button[data-l="10"]');
  assert.deepEqual(JSON.parse(await page.textContent('#quizdata')), base);
  assert.deepEqual(JSON.parse(await page.textContent('#recoilquiz')), extra);
  assert.deepEqual(await page.evaluate(() => QUIZ), quiz, 'quiz differs from the two source files');
  assert.equal(Q.length, 33);
  const jump = page.locator('#qjump');
  const next = page.locator('button[data-qnav="1"]');
  const back = page.locator('button[data-qnav="-1"]');
  const buttons = page.locator('button[data-qa]');
  const readScore = () => page.textContent('#qscore');
  const feedback = () => page.textContent('#qfeedback');

  // Navigation alone must not count as an answer.
  assert.equal(await jump.locator('option').count(), Q.length);
  await jump.selectOption({ label: '33' });
  assert.equal(await page.textContent('#lesson > p > b'), Q[32].q);
  assert.equal(await next.isDisabled(), true);
  await jump.selectOption({ label: '30' });
  assert.equal(await page.textContent('#lesson > p > b'), Q[29].q);
  assert.equal(await next.isEnabled(), true);
  await next.click();
  assert.equal(await page.textContent('#lesson > p > b'), Q[30].q);
  await jump.selectOption({ label: '1' });
  assert.equal(await readScore(), score(0, 0));

  for (let pass = 0; pass < 4; pass++) {
    let right = 0;
    for (const [i, q] of Q.entries()) {
      const pick = (q.correct + (i % 2 ? 0 : 1) + pass) % 4;
      const hit = pick === q.correct;
      const where = `question ${i + 1}, choice ${'ABCD'[pick]}`;
      assert.equal(await jump.inputValue(), String(i), where);
      assert.equal(await page.textContent('#lesson > p > b'), q.q, where);
      assert.deepEqual(await buttons.allTextContents(), q.opts.map((o, k) => `${'ABCD'[k]}) ${o}`), where);
      assert.equal(await feedback(), '', where);
      assert.equal(await page.locator('[data-qa]:enabled').count(), 4, where);
      await buttons.nth(pick).click();
      if (hit) right++;
      const text = await feedback();
      const verdict = hit ? 'Right.' : `Not quite: the answer is ${'ABCD'[q.correct]}.`;
      assert.ok(text.startsWith(verdict), where);
      for (const field of ['why', 'miscon', 'section']) {
        assert.ok(q[field] && text.includes(q[field]), `${where}, missing ${field}`);
      }
      assert.equal(await page.locator('[data-qa]:disabled').count(), 4, where);
      assert.equal(await page.locator('[data-qa].ok').getAttribute('data-qa'), String(q.correct), where);
      assert.equal(await page.locator('[data-qa].bad').count(), hit ? 0 : 1, where);
      assert.equal(await readScore(), score(right, i + 1), where);
      summary.choicesChecked++;
      if (i < Q.length - 1) await next.click();
    }
    if (pass === 0) {
      summary.score = await readScore();
      assert.equal(summary.score, score(16, 33));
      await back.click();
      assert.ok((await feedback()).includes(Q[31].why));
      assert.equal(await page.locator('[data-qa]:disabled').count(), 4);
      await jump.selectOption({ label: '29' });
      assert.ok((await feedback()).includes(Q[28].why));
      await jump.selectOption({ label: '1' });
      assert.ok((await feedback()).includes(Q[0].why));
      assert.equal(await readScore(), summary.score);
      await jump.selectOption({ label: '33' });
    }
    await page.click('button[data-qrestart]');
    summary.after = await readScore();
    assert.equal(summary.after, score(0, 0));
    assert.equal(await back.isDisabled(), true);
    assert.equal(await jump.inputValue(), '0');
    assert.equal(await feedback(), '');
    assert.equal(await page.locator('[data-qa]:enabled').count(), 4);
  }
}

(async () => {
  const browser = await pw.chromium.launch();
  try {
    await check(await browser.newPage());
    summary.ok = !errs.length && summary.choicesChecked === 132;
  } finally {
    await browser.close();
  }
})().catch(e => errs.push(String(e))).finally(() => {
  if (errs.length) summary.ok = false;
  console.log(JSON.stringify(summary));
  if (!summary.ok) process.exitCode = 1;
});
