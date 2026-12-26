/* Run node viewer/check_lesson9_browser.js. The offline directory has only explorer.html. */
"use strict";
const assert = require("node:assert/strict");
const fs = require("node:fs");
const os = require("node:os");
const path = require("node:path");
const { pathToFileURL } = require("node:url");
const { chromium } = require("playwright");

async function check(browser, url) {
  const page = await browser.newPage({ offline: true, viewport: { width: 1280, height: 900 } });
  const requests = [], errors = [];
  page.on("request", req => requests.push(req.url()));
  page.on("pageerror", e => errors.push(e.message));
  page.on("console", msg => { if (msg.type() === "error") errors.push(msg.text()); });
  await page.goto(url);
  const el = id => page.locator("#" + id);
  const text = id => el(id).innerText();
  const click = id => el(id).click();
  const tick = i => el("wlTicks").locator("button").nth(i);
  const odds = () => el("wlOdds").locator("b").allTextContents();
  const samples = () => el("wlSamples").locator("strong").allTextContents();
  const fits = async () => assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
  const pristine = async () => {
    assert.ok(await el("wlAsk").isVisible());
    assert.ok(await el("wlResult").isHidden());
    assert.ok(await el("wlReveal").isDisabled());
    assert.deepEqual(await odds(), []);
    assert.doesNotMatch(await text("wlStrips"), /\/50|You got it|higher probability/);
    for (const i of [2, 3, 4]) assert.ok(await tick(i).isDisabled());
  };
  // Check rendered geometry and colour as well as the numbers in the caption.
  const ink = (selector, attribute, value, color) => page.locator(selector).evaluateAll(
    (items, [attr, v, shade]) => items.some(item => {
      const box = item.getBoundingClientRect();
      const css = getComputedStyle(item);
      return item.getAttribute(attr) === v && box.width + box.height > 0 &&
        (attr === "data-b" ? css.fill === shade && Number(css.fillOpacity) > 0 :
          css.stroke === shade && parseFloat(css.strokeWidth) > 1);
    }), [attribute, value, color]);
  const teal = "rgb(96, 228, 223)", orange = "rgb(255, 173, 103)";

  await click("play");
  await page.click('#tabs button[data-l="8"]');
  const gas = await el("block").textContent();
  assert.ok(await el("gasView").isHidden());
  assert.ok(await el("walkLab").isVisible());
  assert.equal((await text("wlLimits")).split(".").filter(v => v.trim()).length, 2);
  assert.match(await text("wlLimits"), /classical.*QED/s);
  await pristine();
  assert.equal(await page.locator('#wlMap line:not([data-field="0"])').count(), 0);
  await click("wlNorth");
  assert.ok(await el("wlResult").isHidden());
  await click("wlReveal");
  assert.match(await text("wlVerdict"), /chose North.*East has/);
  const one = await odds();
  assert.deepEqual(one, ["9/50", "1/50", "40/50"]);
  await tick(2).click();
  assert.match(await text("wlStage"), /amplitudes 2 and 1/);
  await click("wlCompare");
  await pristine();
  assert.match(await text("wlStage"), /32 and 8/);
  assert.ok(await ink("#wlMap line", "data-field", "32", teal));
  await click("wlNorth");
  await el("wlReveal").press("Enter");
  assert.match(await text("wlVerdict"), /You got it.*North has/);
  const two = await odds();
  assert.deepEqual(two, ["1/50", "9/50", "40/50"]);
  assert.ok(await ink("#wlMap line", "data-field", "-36", orange));
  await tick(2).click();
  assert.match(await text("wlStage"), /amplitudes 2 and −1/);
  await click("wlOne");
  assert.match(await text("wlStage"), /amplitudes 2 and 1/);
  assert.deepEqual(await odds(), one);
  await click("wlTwo");
  await tick(4).click();
  assert.match(await text("wlStage"), /−11/);
  await page.setViewportSize({ width: 360, height: 780 });
  await fits();
  await click("wlFront");
  const first = await samples();
  assert.deepEqual(first, ["256", "64", "16", "4", "1"]);
  for (let i = 0; i < 5; i++) {
    await el("wlSamples").locator("button").nth(i).click();
    assert.equal(await text("wlClock"), "Tick " + (12 + i) + " / 16");
    assert.ok((await text("wlProbe")).includes("Row " + (23 + i) + " · B = " + first[i] + "."));
    assert.equal(await page.locator("#wlField rect[data-b]").nth((23+i)*33+16).getAttribute("data-b"), first[i]);
    assert.ok(await ink("#wlField rect", "data-b", first[i], teal));
    await fits();
  }
  assert.ok(await el("wlNext").isDisabled());
  await click("wlPrev");
  assert.equal(await el("wlTime").inputValue(), "15");
  await click("wlNext");
  await click("wlPlus");
  assert.deepEqual(await samples(), first.map(n => "−" + n));
  assert.ok(await ink("#wlField rect", "data-b", "-1", orange));
  await click("wlStraight");
  assert.deepEqual(await samples(), Array(5).fill("0"));
  assert.equal(await page.locator('#wlField rect[data-b]:not([data-b="0"])').count(), 0);
  await click("wlMinus");
  await el("wlTime").press("Home");
  assert.ok(await el("wlPrev").isDisabled());
  assert.match(await text("wlProbe"), /Tick 0 .* B = 0/);
  await el("wlTime").press("End");
  assert.match(await text("wlProbe"), /Tick 16 .* B = 1/);
  await click("wlDetector");
  assert.deepEqual(await odds(), two);
  await click("wlReset");
  await pristine();
  await click("wlOne");
  await pristine();
  await fits();

  // Every lab owns its own state. The quiz still grades, and no hidden chain plays.
  await click("openLight");
  await click("emPlay");
  await page.waitForFunction(() => document.getElementById("emTime").textContent !== "Tick 0 / 128");
  await click("openWalk");
  const paused = await el("emTime").textContent();
  assert.ok(await el("lightLab").isHidden());
  await pristine();
  await page.click('#tabs button[data-l="10"]');
  assert.match(await text("qscore"), /Score 0 of 0 answered/);
  await page.click('button[data-qa="1"]');
  const score = await text("qscore");
  assert.match(score, /of 1 answered/);
  await click("openWalk");
  await page.click('#tabs button[data-l="10"]');
  assert.equal(await text("qscore"), score);
  await click("openLight");
  assert.equal(await text("emTime"), paused);
  assert.equal(await text("emPlay"), "Resume");
  await page.click('#tabs button[data-l="0"]');
  assert.equal(await el("block").textContent(), gas);
  assert.equal(await text("play"), "Play");
  assert.ok(await el("gasView").isVisible());
  assert.deepEqual(requests, [url]);
  assert.deepEqual(errors, []);
  console.log(JSON.stringify({ offline: true, requests: requests.length, errors, one, two, first,
    turnSignAndControl: true, predictions: true, reset: true, narrow: true, navigation: true }));
}

(async () => {
  const browser = await chromium.launch();
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), "explorer9-"));
  try {
    const html = path.join(dir, "explorer.html");
    fs.copyFileSync(path.join(__dirname, "explorer.html"), html);
    await check(browser, pathToFileURL(html).href);
  } finally {
    await browser.close();
    fs.rmSync(dir, { recursive: true, force: true });
  }
})().catch(error => { console.error(error); process.exitCode = 1; });
