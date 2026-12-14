/* check_lesson7_browser.js: drives explorer lesson 7 in a real browser (Playwright + Chromium; not run in CI, which
 * has no browser). Checks asked for by ChatGPT's review (P1-EDU-02): on a fresh channel the "work it out yourself"
 * exercise is closed; after 200 blocks it is open; an answer typed while 2,000 blocks are running keeps its text and
 * focus; the right answer is accepted; the long-run panel carries its caveats; no console errors.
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
  must(errs.length === 0, "no console errors: " + errs.join("; "));
  await b.close();
  console.log(JSON.stringify({ failures: bad }));
  process.exit(bad.length ? 1 : 0);
})();
