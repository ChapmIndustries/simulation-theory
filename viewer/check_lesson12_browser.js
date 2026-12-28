/* node viewer/check_lesson12_browser.js
 * Only the offline HTML travels to the temporary directory. The external
 * Python oracle stays on the test side of the comparison.
 */
"use strict";
const assert = require("node:assert/strict");
const fs = require("node:fs");
const os = require("node:os");
const path = require("node:path");
const {pathToFileURL} = require("node:url");
const {chromium} = require("playwright");
const fixture = require("../tests/fixtures/walk_waves_lab.json");
const periods = ["37.50","37.80","35.93","28.96"];

async function check(browser, url) {
  const page = await browser.newPage({offline:true, viewport:{width:1270,height:1000}});
  const errors = [], requests = [];
  page.on("request", r => requests.push(r.url()));
  page.on("pageerror", e => errors.push(e.message));
  page.on("console", m => { if (m.type() === "error") errors.push(m.text()); });
  await page.goto(url);
  const el = id => page.locator("#" + id);
  const text = id => el(id).textContent();
  const click = id => el(id).click();
  const tab = index => page.locator('#tabs [data-l="' + index + '"]');
  const mode = i => el("wwModes").locator("button").nth(i);
  const choice = name => el("wwChoices").getByRole("button", {name});
  const key = k => el("wwSeek").press(k);
  const fits = async () => assert.ok(await page.evaluate(() =>
    document.documentElement.scrollWidth <= innerWidth &&
    [...document.querySelectorAll("#wavesLab, #wavesLab button, #wwScope, #wwTable")].every(
      n => n.scrollWidth <= n.clientWidth + 1)), "lesson overflow");
  async function before(m) {
    assert.ok(await el("wwAsk").isVisible());
    assert.ok(await el("wwResult").isHidden());
    assert.equal(await mode(m).getAttribute("aria-pressed"), "true");
    assert.equal(await page.locator('#wwModes [aria-pressed="true"]').count(), 1);
    assert.equal(await page.locator('#wwChoices [aria-pressed="true"]').count(), 0);
    assert.ok(await el("wwReveal").isDisabled());
    assert.equal(await page.locator("#wwScope polyline[points]").count(), 0);
    for (const id of ["wwVerdict","wwPeriod","wwBase","wwReport"]) assert.equal(await text(id), "");
    const names = ["the flat start","one wave","two waves","three waves"];
    assert.equal(await text("wwQuestion"),
      "Will " + names[m] + " take longer or shorter to repeat than " + names[m ? 0 : 1] + "?");
    await fits();
  }
  let points = 0, readings = 0;
  // Read SVG vertices back from the browser, independent of its JS
  // module. Also read the exact integer behind each selected value.
  async function graph(m) {
    const ref = fixture.cases[m];
    const result = await page.evaluate(() => {
      const at = id => document.getElementById(id);
      const vertices = line => Array.from(line.points, p => [p.x,p.y]);
      const initial = vertices(at("wwField").querySelector(".ww-start"));
      const preview = vertices(document.querySelector('#wwModes [aria-pressed="true"] polyline'));
      const frames = [];
      for (let t = 0; t <= 136; t++) {
        at("wwSeek").value = t;
        at("wwSeek").dispatchEvent(new Event("input", {bubbles:true}));
        const rows = ["wwField","wwDensity"].map((id,i) => {
          const svg = at(id), label = at(i ? "wwN" : "wwE");
          const data = vertices(svg.querySelector(".ww-now"));
          const dot = svg.querySelector("circle"), cursor = svg.querySelector("line");
          const [x,y] = data[8];
          if (cursor.x1.baseVal.value !== x || cursor.x2.baseVal.value !== x ||
              dot.cx.baseVal.value !== x || Math.abs(dot.cy.baseVal.value-y) > 0.0001)
            throw new Error("misplaced cursor at tick " + t);
          return {data, selected:label.dataset.raw, value:label.textContent};
        });
        frames.push({rows, tick:at("wwTime").textContent});
      }
      return {initial,preview,frames};
    });
    function sameCurve(display, row, i) {
      assert.equal(display.length, 32);
      row.forEach((n,r) => {
        const [x,y] = display[r];
        assert.equal(x, r*20 + (i ? 10 : 20));
        // SVG stores coordinates as float32. Only this pixel check
        // uses a tolerance. The integer parity checks have none.
        assert.ok(Math.abs(y - (60 - n*40/2**48)) < 0.0001, "geometry m=" + m + " site=" + r);
      });
    }
    sameCurve(result.initial, ref.field[0], 0);
    sameCurve(result.preview, ref.field[0], 0);
    assert.equal(result.frames.length, 137);
    result.frames.forEach(({rows,tick},t) => {
      assert.equal(tick, "Tick " + t + " / 136");
      rows.forEach(({data,selected,value},i) => {
        const row = i ? ref.density[t] : ref.field[t];
        sameCurve(data, row, i);
        points += 32;
        const n = row[8];
        assert.equal(selected, String(n));
        const sign = n === 0 ? "" : n < 0 ? "−" : "+";
        assert.equal(value, sign + (Math.abs(n)/2**48).toFixed(5));
        readings++;
      });
    });
    assert.ok(await el("wwNext").isDisabled());
    await key("Home");
    assert.ok(await el("wwPrev").isDisabled());
  }

  const gas = await text("block");
  assert.equal(await tab(11).textContent(), "12. Walk waves");
  await tab(11).click();
  assert.ok(await el("gasView").isHidden());
  assert.equal(await page.evaluate(() => document.activeElement.textContent.startsWith("m = 1")), true);
  await before(1);
  await choice("Longer").click();
  assert.ok(await el("wwReveal").isEnabled());
  await mode(0).click(); // discard an unsubmitted prediction
  await before(0);
  let guesses = 0;
  for (const m of [0,1,2,3]) {
    if (m === 2) await page.setViewportSize({width:360,height:820});
    await mode(m).click();
    for (const answer of ["Longer","Shorter"]) {
      await before(m);
      await choice(answer).press("Enter");
      assert.equal(await choice(answer).getAttribute("aria-pressed"), "true");
      await el("wwReveal").press("Enter");
      assert.ok(await el("wwAsk").isHidden());
      assert.ok(await el("wwResult").isVisible());
      assert.equal(await text("wwPeriod"), periods[m]);
      assert.equal(await text("wwBase"), periods[m ? 0 : 1]);
      const correct = (m === 1) === (answer === "Longer");
      const message = await text("wwVerdict");
      assert.ok(message.startsWith(correct ? "Right!" : "You chose “" + answer + "”."));
      assert.ok(message.includes(["0.30 tick shorter","0.30 tick longer","1.57 ticks shorter","8.54 ticks shorter"][m]));
      assert.ok((await text("wwCount")).includes(fixture.cases[m].count + " peaks"));
      assert.equal(await text("wwTime"), "Tick 0 / 136");
      assert.equal(await text("wwSiteLabel"), "Site 8");
      await fits();
      guesses++;
      if (answer === "Longer") {
        await graph(m);
        await click("wwNext");
        await key("ArrowRight");
        assert.equal(await text("wwTime"), "Tick 2 / 136");
        await el("wwSite").press("End");
        assert.equal(await el("wwN").getAttribute("data-raw"), String(fixture.cases[m].density[2][31]));
        await el("wwField").click({position:{x:1,y:10}});
        assert.equal(await text("wwSiteLabel"), "Site 0");
        await click("wwPrev");
        assert.equal(await text("wwTime"), "Tick 1 / 136");
        await el("wwCompare").locator("summary").click();
        assert.deepEqual(await el("wwTable").locator("td").allTextContents(), periods);
        assert.equal(await el("wwTable").locator("td.ww-current").textContent(), periods[m]);
        await fits();
        await click("wwReset");
        await before(1);
        await mode(m).click();
      }
    }
  }
  await key("End");
  await click("wwPlay");
  await page.waitForFunction(() => {
    const n = +document.getElementById("wwSeek").value;
    return n > 0 && n < 136;
  });
  await click("wwPlay");
  assert.equal(await text("wwPlay"), "Play");
  const stopped = await text("wwTime");
  await page.waitForTimeout(300);
  assert.equal(await text("wwTime"), stopped);
  await key("End");
  await click("wwPrev");
  await click("wwPlay");
  await page.waitForFunction(() => document.getElementById("wwPlay").textContent === "Play");
  assert.equal(await text("wwTime"), "Tick 136 / 136");
  await el("wwAudit").locator("summary").click();
  await click("wwVerify");
  assert.equal(await text("wwVerify"), "Stop check");
  await click("wwVerify");
  assert.equal(await text("wwReport"), "Check stopped.");
  await click("wwVerify");
  await click("wwPlay");
  await click("openPlasma");
  const paused = await text("wwTime");
  await page.waitForTimeout(320);
  assert.equal(await text("wwTime"), paused);
  assert.equal(await text("wwPlay"), "Play");
  assert.equal(await text("wwReport"), "Check stopped.");
  await click("openWaves");
  assert.equal(await text("wwTime"), paused);
  await click("wwVerify");
  await click("wwNext");
  await page.waitForFunction(() => document.getElementById("wwVerify").textContent === "Check this wave",
    null, {timeout:240000});
  const replay = await text("wwReport");
  assert.equal(replay, "All 8,768 samples match for m = 3.");
  await fits();
  await click("wwQuiz");
  assert.equal(await el("qjump").inputValue(), "36");
  await page.locator('[data-qa="3"]').click();
  assert.equal(await text("qscore"), "Score 1 of 1 answered (48 questions)");
  await click("openWaves");
  await click("wwReset");
  await before(1);
  await tab(15).click();
  assert.equal(await text("qscore"), "Score 1 of 1 answered (48 questions)");
  await tab(0).click();
  assert.ok(await el("gasView").isVisible());
  assert.equal(await text("block"), gas);
  assert.equal(await text("play"), "Play");
  assert.deepEqual(errors, []);
  assert.deepEqual(requests.filter(u => !u.startsWith("blob:")), [url]);
  assert.equal(points, 35072);
  assert.equal(readings, 1096);
  console.log(JSON.stringify({offline:true, errors, points, readings, guesses, replay,
    keyboard:true, narrow:true, navigation:true, reset:true}));
}

(async () => {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), "explorer12-"));
  let browser;
  try {
    const html = path.join(dir, "explorer.html");
    fs.copyFileSync(path.join(__dirname, "explorer.html"), html);
    browser = await chromium.launch();
    await check(browser, pathToFileURL(html).href);
  } finally {
    if (browser) await browser.close();
    fs.rmSync(dir, {recursive:true,force:true});
  }
})().catch(e => { console.error(e); process.exitCode = 1; });
