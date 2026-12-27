/* Exercise all four choices on all 42 items in the quiz. The first pass alternates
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
const plasma = JSON.parse(fs.readFileSync(path.join(__dirname, 'quiz_walk_plasma.json'), 'utf8'));
const waves = JSON.parse(fs.readFileSync(path.join(__dirname, 'quiz_walk_waves.json'), 'utf8'));
const light = JSON.parse(fs.readFileSync(path.join(__dirname, 'quiz_walk_light.json'), 'utf8'));
const quiz = { ...base, groups: [...base.groups, extra.group, plasma.group, waves.group, light.group],
  questions: [...base.questions, ...extra.questions, ...plasma.questions, ...waves.questions, ...light.questions] };
const Q = quiz.questions;
const errs = [];
const summary = { ok: false, questions: Q.length, choicesChecked: 0, score: '', after: '', errs };
const score = (right, done) => `Score ${right} of ${done} answered (${Q.length} questions)`;

async function check(page) {
  page.on('pageerror', e => errs.push(String(e)));
  const url = pathToFileURL(path.join(__dirname, 'explorer.html')).href;
  const requests = [];
  page.on('request', request => requests.push(request.url()));
  await page.goto(url);
  const tab = page.locator('#tabs button[data-l="13"]');
  assert.equal(await tab.textContent(), '14. Quiz');
  await tab.click();
  assert.deepEqual(JSON.parse(await page.textContent('#quizdata')), base);
  assert.deepEqual(JSON.parse(await page.textContent('#recoilquiz')), extra);
  assert.deepEqual(JSON.parse(await page.textContent('#plasmaquiz')), plasma);
  assert.deepEqual(JSON.parse(await page.textContent('#wavesquiz')), waves);
  assert.deepEqual(JSON.parse(await page.textContent('#lightquiz')), light);
  assert.deepEqual(await page.evaluate(() => QUIZ), quiz, 'quiz differs from the five source files');
  assert.equal(Q.length, 42);
  const jump = page.locator('#qjump');
  const next = page.locator('button[data-qnav="1"]');
  const back = page.locator('button[data-qnav="-1"]');
  const buttons = page.locator('button[data-qa]');
  const readScore = () => page.textContent('#qscore');
  const feedback = () => page.textContent('#qfeedback');
  // Collect each view in one round trip. Playwright still clicks every answer and Next.
  const question = () => page.evaluate(() => ({
    index: document.querySelector('#qjump').value,
    text: document.querySelector('#lesson > p > b').textContent,
    group: document.querySelector('#lesson > p.muted').textContent,
    options: Array.from(document.querySelectorAll('button[data-qa]'), b => b.textContent),
    feedback: document.querySelector('#qfeedback').textContent,
    enabled: document.querySelectorAll('[data-qa]:enabled').length,
  }));
  const result = () => page.evaluate(() => ({
    feedback: document.querySelector('#qfeedback').textContent,
    locked: document.querySelectorAll('[data-qa]:disabled').length,
    correct: Array.from(document.querySelectorAll('[data-qa].ok'), b => b.dataset.qa),
    wrong: Array.from(document.querySelectorAll('[data-qa].bad'), b => b.dataset.qa),
    score: document.querySelector('#qscore').textContent,
  }));

  // Navigation alone must not count as an answer.
  assert.equal(await jump.locator('option').count(), Q.length);
  await jump.selectOption({ label: String(Q.length) });
  assert.equal(await page.textContent('#lesson > p > b'), Q[Q.length - 1].q);
  assert.equal(await next.isDisabled(), true);
  for (const boundary of [30, 33, 36, 39]) {
    await jump.selectOption({ label: String(boundary) });
    assert.equal(await page.textContent('#lesson > p > b'), Q[boundary - 1].q);
    assert.equal(await next.isEnabled(), true);
    await next.click();
    assert.equal(await page.textContent('#lesson > p > b'), Q[boundary].q);
  }
  await jump.selectOption({ label: '1' });
  assert.equal(await readScore(), score(0, 0));

  for (let pass = 0; pass < 4; pass++) {
    let right = 0;
    for (const [i, q] of Q.entries()) {
      const pick = (q.correct + (i % 2 ? 0 : 1) + pass) % 4;
      const hit = pick === q.correct;
      const where = `question ${i + 1}, choice ${'ABCD'[pick]}`;
      const before = await question();
      assert.equal(before.index, String(i), where);
      assert.equal(before.text, q.q, where);
      assert.equal(before.group,
        q.group + (q.limit ? ' · tests a limit or a failed prediction' : ''), where);
      assert.deepEqual(before.options, q.opts.map((o, k) => `${'ABCD'[k]}) ${o}`), where);
      assert.equal(before.feedback, '', where);
      assert.equal(before.enabled, 4, where);
      await buttons.nth(pick).click();
      if (hit) right++;
      const after = await result(), text = after.feedback;
      const verdict = hit ? 'Right.' : `Not quite: the answer is ${'ABCD'[q.correct]}.`;
      assert.ok(text.startsWith(verdict), where);
      for (const field of ['why', 'miscon', 'section']) {
        assert.ok(q[field] && text.includes(q[field]), `${where}, missing ${field}`);
      }
      assert.equal(after.locked, 4, where);
      assert.deepEqual(after.correct, [String(q.correct)], where);
      assert.deepEqual(after.wrong, hit ? [] : [String(pick)], where);
      assert.equal(after.score, score(right, i + 1), where);
      summary.choicesChecked++;
      if (i < Q.length - 1) await next.click();
    }
    if (pass === 0) {
      summary.score = await readScore();
      assert.equal(summary.score, score(21, 42));
      await back.click();
      assert.ok((await feedback()).includes(Q[40].why));
      assert.equal(await page.locator('[data-qa]:disabled').count(), 4);
      await jump.selectOption({ label: '38' });
      assert.ok((await feedback()).includes(Q[37].why));
      assert.equal(await page.locator('[data-qa]:disabled').count(), 4);
      await jump.selectOption({ label: '35' });
      assert.ok((await feedback()).includes(Q[34].why));
      assert.equal(await page.locator('[data-qa]:disabled').count(), 4);
      await jump.selectOption({ label: '32' });
      assert.ok((await feedback()).includes(Q[31].why));
      assert.equal(await page.locator('[data-qa]:disabled').count(), 4);
      await jump.selectOption({ label: '29' });
      assert.ok((await feedback()).includes(Q[28].why));
      await jump.selectOption({ label: '1' });
      assert.ok((await feedback()).includes(Q[0].why));
      assert.equal(await readScore(), summary.score);
      await jump.selectOption({ label: String(Q.length) });
    }
    await page.click('button[data-qrestart]');
    summary.after = await readScore();
    assert.equal(summary.after, score(0, 0));
    assert.equal(await back.isDisabled(), true);
    assert.equal(await jump.inputValue(), '0');
    assert.equal(await feedback(), '');
    assert.equal(await page.locator('[data-qa]:enabled').count(), 4);
  }
  assert.deepEqual(requests, [url]);
}

(async () => {
  const browser = await pw.chromium.launch();
  try {
    await check(await browser.newPage({ offline: true }));
    summary.ok = !errs.length && summary.choicesChecked === 168;
  } finally {
    await browser.close();
  }
})().catch(e => errs.push(String(e))).finally(() => {
  if (errs.length) summary.ok = false;
  console.log(JSON.stringify(summary));
  if (!summary.ok) process.exitCode = 1;
});
