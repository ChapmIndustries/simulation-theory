/* Explorer 16 in Chromium from one offline copy: the molecule movies load,
 * the census matches the Python generator's final census, the canvas draws,
 * and nothing overflows sideways on a phone. */
"use strict";
const assert = require("node:assert/strict");
const fs = require("node:fs");
const os = require("node:os");
const path = require("node:path");
const {pathToFileURL} = require("node:url");
const {chromium} = require("playwright");
const {movies} = require("../tests/fixtures/molecules_lab.json");

async function check(browser, url, viewport) {
  const page = await browser.newPage({offline: true, viewport});
  const errors = [], requests = [];
  page.on("pageerror", e => errors.push(e.message));
  page.on("console", m => { if (m.type() === "error") errors.push(m.text()); });
  page.on("request", r => requests.push(r.url()));
  await page.goto(url);
  const tab = page.locator('#tabs button[data-l="15"]');
  assert.equal(await tab.textContent(), "16. Molecules");
  await page.click("#openMol");
  assert.ok(await page.locator("#molLab").isVisible());
  assert.ok(await page.locator("#gasView").isHidden());
  assert.equal(await page.evaluate(() => document.activeElement.id), "molPlay");
  for (const m of movies) {
    await page.click(`[data-mol="${m.key}"]`);
    await page.locator("#molSeek").fill(String(m.frames - 1));
    const census = await page.evaluate(() =>
      [...document.querySelectorAll("#molCensus button")].map(b => b.dataset.mf + "=" + b.textContent.split("×")[1].trim()).sort());
    const want = Object.entries(m.finalCensus).map(([f, c]) => f + "=" + c).sort();
    assert.deepEqual(census, want, m.key + " final census");
    // Some pixels must be painted by atoms (not only the box lines).
    const painted = await page.evaluate(() => {
      const c = document.getElementById("molCanvas"), d = c.getContext("2d").getImageData(0, 0, c.width, c.height).data;
      let n = 0;
      for (let i = 3; i < d.length; i += 4) if (d[i] > 200) n++;
      return n;
    });
    assert.ok(painted > 500, m.key + " canvas painted " + painted);
    const first = Object.keys(m.finalCensus).find(f => f.length > 1 && !/^[HONC]$/.test(f));
    if (first) {
      await page.click(`#molCensus [data-mf="${first}"]`);
      assert.equal(await page.locator(`#molCensus [data-mf="${first}"]`).getAttribute("aria-pressed"), "true");
    }
  }
  // Ledger: genesis, the last block, then both forgeries get rejected and undo restores.
  await page.click('[data-mol="water"]');
  await page.locator("#molSeek").fill("0");
  await page.waitForFunction(() => document.getElementById("molChainHead").textContent.startsWith("✓ Genesis"));
  const last = movies[0].frames - 1;
  await page.locator("#molSeek").fill(String(last));
  await page.waitForFunction(n => document.getElementById("molChainHead").textContent.startsWith("✓ Block " + n + " of"), last, {timeout: 120000});
  for (const id of ["molTamperAtom", "molTamperHeat"]) {
    await page.click("#" + id);
    assert.match(await page.locator("#molChainHead").textContent(), /rejected/);
    await page.click("#molRestore");
    assert.match(await page.locator("#molChainHead").textContent(), /^✓ Block/);
  }
  await page.click("#molPlay");
  await page.waitForTimeout(400);
  await page.click("#molPlay");
  const bad = await page.evaluate(() => [document.documentElement, ...document.querySelectorAll("#molLab, #molLab *")]
    .filter(n => n.clientWidth && n.scrollWidth > n.clientWidth + 1 && getComputedStyle(n).overflowX !== "hidden")
    .map(n => n.id || n.tagName));
  assert.deepEqual(bad, [], "horizontal overflow");
  await page.click('#tabs button[data-l="16"]');
  assert.ok(await page.locator("#molLab").isHidden());
  assert.deepEqual(errors, []);
  assert.ok(requests.every(u => u.startsWith("file:")), "network request");
  await page.close();
}

(async () => {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), "explorer16-"));
  const file = path.join(dir, "explorer.html");
  fs.copyFileSync(path.join(__dirname, "explorer.html"), file);
  const browser = await chromium.launch();
  try {
    await check(browser, pathToFileURL(file).href, {width: 1300, height: 960});
    await check(browser, pathToFileURL(file).href, {width: 390, height: 844});
    console.log("PASS lesson 16: four molecule movies, census, canvas, 3D ledger checked to the tip, both forgeries rejected, phone width");
  } finally {
    await browser.close();
    fs.rmSync(dir, {recursive: true, force: true});
  }
})().catch(e => { console.error(e); process.exit(1); });
