/* check_lesson7_browser.js: drives explorer lesson 7 in a real browser (Playwright + Chromium; not run in CI, which
 * has no browser). Checks asked for by ChatGPT's review (P1-EDU-02): on a fresh channel the "work it out yourself"
 * exercise is closed; after 200 blocks it is open; an answer typed while 2,000 blocks are running keeps its text and
 * focus; the right answer is accepted; the long-run panel carries its caveats; no console errors.
 * Also the width laboratory (questions before the reveal, the 12-row world).
 * Usage: node viewer/check_lesson7_browser.js   (exit status 0 only if every check holds) */
"use strict";
const path = require("path");
const { chromium } = require("playwright");
(async () => {
  const b = await chromium.launch(), p = await b.newPage({ viewport: { width: 1280, height: 900 } });
  const errs = [], bad = [], must = (ok, what) => { if (!ok) bad.push(what); };
  p.on("console", (m) => { if (m.type() === "error") errs.push(m.text()); });
  p.on("pageerror", (e) => errs.push(String(e)));
  await p.goto("file://" + path.join(__dirname, "explorer.html"));
  await p.click('#tabs button[data-l="6"]'); await p.click("#loadChannel"); await p.click('button[data-toggle="why"]');
  must(/opens once the chain has 100 blocks/.test(await p.innerText("#lesson")) && !(await p.isVisible("#guess")), "exercise closed on a fresh channel");
  await p.click('button[data-run="200"]');
  await p.waitForFunction(() => !document.querySelector('button[data-run="stop"]'), null, { timeout: 120000 });
  must(await p.isVisible("#guess"), "exercise open after 200 blocks");
  await p.click('button[data-run="2000"]'); await p.waitForTimeout(600);
  await p.focus("#guess"); await p.keyboard.type("0.07", { delay: 250 }); await p.waitForTimeout(1500);
  must((await p.inputValue("#guess")) === "0.07", "half-typed answer survives redraws during a run");
  must(await p.evaluate(() => document.activeElement && document.activeElement.id === "guess"), "focus kept during a run");
  must(await p.evaluate(() => S.chain.blocks.length - 1 > 230), "the run went on while typing");
  await p.dispatchEvent('button[data-run="stop"]', "pointerdown"); await p.waitForTimeout(300);
  must(!(await p.evaluate(() => S.running)), "Stop ends the run");
  const want = await p.evaluate(() => profile().centrePred);
  await p.fill("#guess", want.toFixed(4)); await p.press("#guess", "Enter");
  must(/Right: /.test(await p.innerText("#lesson")), "right answer accepted");
  await p.click('button[data-toggle="showRef"]');
  const t = await p.innerText("#lesson");
  for (const k of ["same 200 blocks", "sample standard deviation", "virtual wall position", "arithmetic, not independent proof"]) must(t.includes(k), "long-run panel says: " + k);
  // Width laboratory: nothing measured before both questions are answered; answers cannot be changed; the reveal
  // carries the failed predictions and its caveats; the 12-row channel loads and runs.
  await p.click('button[data-toggle="lab"]');
  let lab = await p.innerText("#lesson");
  must(lab.includes("Question 1") && !lab.includes("Question 2") && !lab.includes("The reveal"), "laboratory opens on question 1 only");
  await p.click('button[data-labq="1"][data-pick="1"]');
  lab = await p.innerText("#lesson");
  must(lab.includes("Question 2") && !lab.includes("The reveal") && !/2\.61/.test(lab), "no measured number before question 2 is answered");
  must(await p.isDisabled('button[data-labq="1"][data-pick="2"]'), "answer 1 cannot be changed");
  await p.click('button[data-labq="2"][data-pick="0"]');
  lab = await p.innerText("#lesson");
  for (const k of ["Both predictions failed", "2.61", "working threshold"]) must(lab.includes(k), "reveal says: " + k);
  must(!lab.includes("Knudsen") && !lab.includes("Question 3"), "the long reading stays folded until opened");
  for (const k of ["miss", "diag", "mid", "limits"]) await p.click(`button[data-labopen="${k}"]`);
  lab = await p.innerText("#lesson");
  for (const k of ["cannot say which of the two", "9.5 cells", "no particle was followed", "still a hypothesis", "Question 3", "not one of the project's registered science results"]) must(lab.includes(k), "panels say: " + k);
  must(!/16 rows\s+\d/.test(await p.innerText("#diagOut")) && !lab.includes("So is C right"), "16- and 20-row results hidden before question 3");
  await p.fill("#diagB", "0"); await p.fill("#diagNu", "0.68");
  must(/too low/.test(await p.innerText("#diagOut")), "sliders: the textbook pair is too low");
  await p.click('button[data-labq="3"][data-pick="2"]');
  lab = await p.innerText("#lesson");
  for (const k of ["It agreed at both", "So is C right", "three different achievements"]) must(lab.includes(k), "stage 2 says: " + k);
  await p.fill("#diagB", "3.73"); await p.fill("#diagNu", "1.008");
  must(/matches every width shown/.test(await p.innerText("#diagOut")), "sliders: model C matches all four widths");
  await p.click('button[data-labreset="1"]');
  lab = await p.innerText("#lesson");
  must(lab.includes("Attempt 2") && !lab.includes("The reveal") && !(await p.isDisabled('button[data-labq="1"][data-pick="0"]')), "reset clears the answers and says it is practice");
  await p.click('button[data-world="ch16"]');
  must(await p.evaluate(() => G.h === 18 && profile().rows.length === 16), "16-row channel loads from the row buttons");
  await p.click('button[data-world="narrow"]');
  must(await p.evaluate(() => G.h === 14 && S.forced && profile().rows.length === 12), "12-row channel loads");
  await p.click('button[data-run="200"]');
  await p.waitForFunction(() => !S.running, null, { timeout: 120000 });
  must(/same hash as block 200 of the laboratory/.test(await p.innerText("#lesson")), "12-row chain matches the laboratory run at block 200");
  await p.click('button[data-run="2000"]');
  await p.waitForFunction(() => S.chain.blocks.length > 640, null, { timeout: 240000 });
  must(/Live Q/.test(await p.innerText("#l7live")), "live Q appears once the long average has begun");
  must(await p.evaluate(() => { const q = profile().liveQ; return q === null || (q > 0 && Number.isFinite(q)); }), "live Q is a real peak or withheld");
  await p.dispatchEvent('button[data-run="stop"]', "pointerdown");
  must(errs.length === 0, "no console errors: " + errs.join("; "));
  await b.close();
  console.log(JSON.stringify({ failures: bad }));
  process.exit(bad.length ? 1 : 0);
})();
