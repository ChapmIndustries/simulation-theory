/* node viewer/check_lesson10_browser.js
 * The browser gets only the offline page. Node keeps the Python observations.
 */
"use strict";
const { chromium } = require("playwright");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const os = require("node:os");
const path = require("node:path");
const { pathToFileURL } = require("node:url");
const fixture = require("../tests/fixtures/recoil_lab.json");
const D = 1n << 34n;
const signed = v => (v > 0n ? "+" : v < 0n ? "−" : "") + (v < 0n ? -v : v).toLocaleString("en-US");

async function check(browser, url) {
  const page = await browser.newPage({ offline: true, viewport: { width: 1280, height: 980 } });
  const requests = [], errors = [];
  page.on("request", request => requests.push(request.url()));
  page.on("pageerror", e => errors.push(e.message));
  page.on("console", msg => { if (msg.type() === "error") errors.push(msg.text()); });
  await page.goto(url);
  const el = id => page.locator("#" + id);
  const click = id => el(id).click();
  const text = id => el(id).textContent();
  const tab = i => page.locator('#tabs [data-l="' + i + '"]').click();
  const choice = i => page.locator('[data-guess="' + i + '"]');
  const seek = key => el("rcSeek").press(key);
  const fits = async () => assert.ok(await page.evaluate(() =>
    document.documentElement.scrollWidth <= innerWidth &&
    [...document.querySelectorAll("#rcTable td")].every(td => td.scrollWidth <= td.clientWidth + 1)));
  const gated = async () => {
    assert.ok(await el("rcAsk").isVisible());
    assert.ok(await el("rcResult").isHidden());
    assert.ok(await el("rcReveal").isDisabled());
    assert.equal(await page.locator("#rcControls :enabled").count(), 0);
    assert.equal(await page.locator('#rcChoices [aria-pressed="true"]').count(), 0);
    assert.equal(await page.locator("#rcTable td").count(), 0);
    assert.equal(await text("rcVerdict"), "");
    assert.equal(await text("rcRoot"), "");
    assert.equal(await text("rcTime"), "Tick 2 / 6");
    assert.equal(await el("rcBody").getAttribute("data-cell"), "4");
    await fits();
  };

  // Compare every visible chart cell, zero line, sign and bar length.
  // No answers are read from the in-page simulation API.
  let frames = 0, bars = 0;
  async function verify(name, t) {
    const expected = fixture[name][t], label = name + " at " + t;
    const mobile = !!expected.tag;
    const view = await page.evaluate(() => {
      const doc = id => document.getElementById(id);
      const table = doc("rcTable"), tag = doc("rcBody");
      const read = cell => {
        const bar = cell.querySelector("i");
        if (!bar) return [cell.textContent, cell.dataset.value];
        const r = bar.getBoundingClientRect(), rail = bar.parentElement.getBoundingClientRect();
        return [cell.textContent, cell.dataset.value, {
          width: r.width, height: r.height, track: rail.width, left: r.left-rail.left,
          color: getComputedStyle(bar).backgroundColor,
        }];
      };
      return {
        table: Array.from(table.rows).slice(1).map(tr => [tr.cells[0].textContent, ...[...tr.cells].slice(1).map(read)]),
        cell: tag.dataset.cell, half: tag.dataset.half, x: tag.transform.baseVal[0].matrix.e,
        packets: [...doc("rcTrack").querySelectorAll("[data-packet]")].map(g =>
          [Number(g.dataset.x), Number(g.dataset.dir), g.transform.baseVal[0].matrix.e,
            Math.sign(g.querySelector("path").transform.baseVal[0].matrix.a)]),
        clock: doc("rcTime").textContent, root: doc("rcRoot").textContent,
        balance: doc("rcBalance").textContent, tick: doc("rcSeek").value,
        prev: doc("rcPrev").disabled, next: doc("rcNext").disabled,
      };
    });
    assert.equal(view.clock, "Tick " + t + " / 6", label);
    assert.equal(view.tick, String(t), label);
    assert.equal(view.prev, t === 0, label);
    assert.equal(view.next, t === 6, label);
    assert.equal(view.root, expected.joint, label);
    assert.equal(view.cell, mobile ? expected.tag[0] : "4", label);
    const half = mobile ? 2*Number(expected.tag[0]) + Number(expected.tag[6])/Number(expected.tag[2]) : 8;
    assert.equal(view.half, String(half), label);
    assert.equal(view.x, 96 + 28*half, label);
    assert.deepEqual(view.packets, expected.walks.map(w => {
      const index = Number(w.cells.split(":")[0]), x = Math.floor(index/8) % 9, dir = index % 8 < 2 ? 1 : -1;
      return [x, dir, 96 + 56*x, dir];
    }), label);
    assert.equal(view.balance, "All three totals match tick 0.", label);
    assert.deepEqual(view.table.map(row => row[0]), ["Field","Walkers",mobile ? "Tag + grains" : "Support","Plasma","Total"]);
    const rows = expected.rows.map(row => row.map(BigInt));
    for (const [col, j] of [1,2,0].entries()) {
      const peak = Math.max(...rows.map(row => Math.abs(Number(row[j]))));
      for (let i = 0; i < 4; i++) {
        const v = rows[i][j], [shown, raw, bar] = view.table[i][col+1];
        assert.equal(shown, signed(j ? v : v/D), label);
        assert.equal(raw, String(v), label);
        assert.ok(bar.track > 0 && bar.height > 0, label);
        const width = peak ? Math.abs(Number(v))/peak * bar.track/2 : 0;
        assert.ok(Math.abs(bar.width - width) < 0.1, label + " bar size");
        assert.ok(Math.abs(bar.left - bar.track/2 + (v < 0n ? width : 0)) < 0.1, label + " zero line");
        assert.equal(bar.color, v < 0n ? "rgb(181, 74, 25)" : "rgb(20, 124, 134)", label);
        bars++;
      }
    }
    assert.deepEqual(view.table[4].slice(1), [["+256","256"],["0","0"],["0","0"]], label);
    await fits();
    frames++;
  }

  await click("play");
  await tab(9);
  const gas = await text("block");
  assert.ok(await el("gasView").isHidden());
  assert.ok(await el("recoilLab").isVisible());
  await gated();
  await choice(3).click();
  assert.ok(await el("rcResult").isHidden());
  await el("rcReveal").press("Enter");
  assert.match(await text("rcVerdict"), /chose cell 3.*enters cell 5/);
  await verify("free", 3);
  await click("rcFreeze");
  await verify("frozen", 3);
  assert.match(await text("rcLedger"), /Support Px \+256/);
  await click("rcNext");
  await verify("frozen", 4);
  await click("rcFreeze");
  await verify("free", 4);
  assert.match(await text("rcLedger"), /Tag Px \+512.*Fuel 0 G/);
  await click("rcPrev");
  await verify("free", 3);
  await click("rcReset");
  await gated();
  await page.setViewportSize({ width: 360, height: 780 });
  await gated();
  await choice(5).press("Space");
  assert.ok(await el("rcResult").isHidden());
  await click("rcReveal");
  assert.match(await text("rcVerdict"), /^Right!/);
  await page.locator("#rcAudit summary").click();
  for (const name of ["free", "frozen", "frozenPlasma", "plasma"]) {
    await el("rcFreeze").setChecked(name.startsWith("frozen"));
    await el("rcPlasma").setChecked(name.toLowerCase().includes("plasma"));
    await seek("Home");
    for (let t = 0; t <= 6; t++) {
      if (t) await seek("ArrowRight");
      await verify(name, t);
    }
  }
  await click("rcTurn");
  assert.equal(await el("rcSeek").inputValue(), "3");
  await seek("End");
  await click("rcPlay");
  await page.waitForFunction(() => document.getElementById("rcSeek").value === "1");
  await click("rcPlay");
  assert.equal(await text("rcPlay"), "Play");
  await verify("plasma", 1);

  // No timer may continue changing the hidden lab. Preserve each tab's own progress.
  await click("rcPlay");
  await click("openWalk");
  const stopped = await text("rcTime");
  assert.ok(await el("wlAsk").isVisible());
  await click("openLight");
  await click("emPlay");
  await page.waitForFunction(() => document.getElementById("emTime").textContent !== "Tick 0 / 128");
  await click("openRecoil");
  const light = await text("emTime");
  await page.waitForTimeout(1150);
  assert.equal(await text("rcTime"), stopped);
  assert.equal(await text("emTime"), light);
  assert.equal(await text("rcPlay"), "Play");
  await click("rcQuiz");
  assert.equal(await el("qjump").inputValue(), "30");
  await page.locator('button[data-qa="1"]').click();
  assert.equal(await text("qscore"), "Score 1 of 1 answered (33 questions)");
  await click("openRecoil");
  assert.equal(await text("rcTime"), stopped);
  await click("rcReset");
  await gated();
  assert.ok(!await el("rcFreeze").isChecked() && !await el("rcPlasma").isChecked());
  await tab(10);
  assert.equal(await text("qscore"), "Score 1 of 1 answered (33 questions)");
  await tab(0);
  assert.equal(await text("block"), gas);
  assert.equal(await text("play"), "Play");
  assert.ok(await el("gasView").isVisible());
  assert.deepEqual(requests, [url]);
  assert.deepEqual(errors, []);
  assert.equal(frames, 5 + 4*7 + 1); // comparisons, complete histories, replay
  assert.equal(bars, frames * 4 * 3);
  console.log(JSON.stringify({ offline: true, requests: requests.length, errors, frames, bars,
    predictions: true, narrow: true, navigation: true, keyboard: true, reset: true }));
}

(async () => {
  const browser = await chromium.launch();
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), "explorer10-"));
  try {
    const html = path.join(dir, "explorer.html");
    fs.copyFileSync(path.join(__dirname, "explorer.html"), html);
    await check(browser, pathToFileURL(html).href);
  } finally {
    await browser.close();
    fs.rmSync(dir, { recursive: true, force: true });
  }
})().catch(error => { console.error(error); process.exitCode = 1; });
