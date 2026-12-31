/* Run with node viewer/check_lesson8_browser.js. Only the single HTML file
 * enters the test directory. No server, remote resources or sibling scripts. */
"use strict";
const assert = require("node:assert/strict");
const fs = require("node:fs");
const os = require("node:os");
const path = require("node:path");
const { pathToFileURL } = require("node:url");
const { chromium } = require("playwright");
const em = require("./lattice_em.js");
const lab = require("./light_lab.js");

function expected(mode) {
  const trial = lab.experiment(mode);
  while (trial.tick < mode.end) trial.step();
  return trial.runs.map(run => em.stateRoot(run.s));
}

async function check(browser, url) {
  const page = await browser.newPage({ offline: true, viewport: { width: 1280, height: 900 } });
  const errors = [], requests = [];
  page.on("request", r => requests.push(r.url()));
  page.on("pageerror", e => errors.push(e.message));
  page.on("console", m => { if (m.type() === "error") errors.push(m.text()); });
  await page.goto(url);
  const click = selector => page.locator(selector).click();
  const text = selector => page.locator(selector).innerText();
  const roots = () => page.locator("#emRoots dd").allTextContents();
  const waitTick = n => page.waitForFunction(k =>
    Number(document.querySelector("#emTime").textContent.split(" ")[1]) >= k, n, { timeout: 240000 });

  // Opening light while gas is playing must pause the gas, never replace it.
  await click("#play");
  await click('#tabs [data-l="7"]');
  assert.equal(await page.isVisible("#gasView"), false);
  const gas = await page.textContent("#block");
  assert.equal(await text("#emTime"), "Tick 0 / 128");
  assert.equal(await page.locator("#emAnswer").getAttribute("open"), null);
  await click("#emPlay");
  await waitTick(2);
  await click("#emPlay");
  assert.equal(await text("#emPlay"), "Resume");
  const paused = await text("#emTime");
  await page.waitForTimeout(130);
  assert.equal(await text("#emTime"), paused);
  await click("#emReset");
  await click("#emStep");
  assert.equal(await text("#emTime"), "Tick 1 / 128");
  await click("#emReset");
  await click("#emJump");
  await click("#emJump");
  assert.equal(await text("#emTime"), "Tick 64 / 128");
  assert.equal(await text("#emValue0"), "Peak at cell 32");
  await click("#emReplay summary");
  await click("#emFinish");
  await waitTick(128);
  assert.equal(await text("#emValue0"), "Peak at cell 64");
  assert.match(await text("#emReading"), /0\.50/);
  assert.deepEqual(await roots(), expected(lab.pulse));
  assert.ok(await page.isDisabled("#emStep"));

  await click("#emSources");
  assert.equal(await text("#emTime"), "Tick 0 / 320");
  await click("#emPlay");
  await waitTick(320);
  assert.equal(await text("#emPlay"), "Replay");
  const signals = await page.locator(".em-scope figcaption span").allTextContents();
  assert.deepEqual(signals, ["1.40% at cell 24", "100.01% at cell 24"]);
  assert.deepEqual(await roots(), expected(lab.sources));
  await click("#emAnswer summary");
  assert.match(await text("#emAnswer"), /16 ticks.*cutoff/s);
  await page.setViewportSize({ width: 360, height: 780 });
  assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
  // Both charts must actually draw a non-flat field, even after a resize.
  await page.waitForFunction(() => [...document.querySelectorAll("#lightLab canvas")].every(cv => {
    const ctx = cv.getContext("2d");
    const pixels = ctx.getImageData(0, 0, cv.width, cv.height).data;
    for (let y = Math.ceil(cv.height * 0.17); y < cv.height * 0.35; y++) {
      for (let x = 0; x < cv.width; x++) {
        const k = (y * cv.width + x) * 4;
        if (pixels[k+3] > 210 && Math.abs(pixels[k] - pixels[k+2]) > 85) return true;
      }
    }
    return false;
  }));

  await click("#emPlay");
  await waitTick(2);
  await click('#tabs [data-l="16"]');
  assert.match(await text("#qscore"), /Score 0 of 0 answered/);
  const left = await page.textContent("#emTime");
  await click("#openLight");
  await page.waitForTimeout(130);
  assert.equal(await text("#emTime"), left);
  assert.equal(await text("#emPlay"), "Resume");
  await click("#emPulse");
  assert.equal(await text("#emTime"), "Tick 0 / 128");
  await click('#tabs [data-l="0"]');
  assert.equal(await page.textContent("#block"), gas);
  assert.equal(await text("#play"), "Play");
  assert.ok(await page.isVisible("#gasView"));
  assert.deepEqual(requests, [url]);
  assert.deepEqual(errors, []);
  console.log(JSON.stringify({ offline: true, requests: requests.length, errors,
    peakCells: [32, 64], signals, finalRootsChecked: 4, controls: "ok", narrow: "ok" }));
}

(async () => {
  const browser = await chromium.launch();
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), "explorer8-"));
  try {
    const page = path.join(dir, "explorer.html");
    fs.copyFileSync(path.join(__dirname, "explorer.html"), page);
    await check(browser, pathToFileURL(page).href);
  } finally {
    await browser.close();
    fs.rmSync(dir, { recursive: true, force: true });
  }
})().catch(error => { console.error(error); process.exitCode = 1; });
