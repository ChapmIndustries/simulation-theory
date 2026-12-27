/* The browser gets one HTML file. Node keeps the independent Python
 * samples, including the fitted beat and envelope absent from that page. */
"use strict";
const assert = require("node:assert/strict");
const fs = require("node:fs");
const os = require("node:os");
const path = require("node:path");
const {pathToFileURL} = require("node:url");
const {chromium} = require("playwright");
const {cases} = require("../tests/fixtures/walk_light_lab.json");

async function check(browser, url) {
  const page = await browser.newPage({offline:true,viewport:{width:1280,height:980}});
  const errors = [], requests = [];
  page.on("request", r => requests.push(r.url()));
  page.on("pageerror", e => errors.push(e.message));
  page.on("console", m => { if (m.type() === "error") errors.push(m.text()); });
  await page.goto(url);
  const el = id => page.locator("#"+id);
  const text = id => el(id).textContent();
  const click = id => el(id).click();
  const pick = (id, i) => el(id).locator("button").nth(i);
  const tab = n => page.locator('#tabs [data-l="'+n+'"]');
  const key = k => el("ctSeek").press(k);
  const fits = async () => assert.deepEqual(await page.evaluate(() =>
    [document.documentElement,...document.querySelectorAll("#cutLab, #ctScope, #ctTable, #cutLab button")]
      .filter(e => e.scrollWidth > e.clientWidth + 1).map(e => e.id || e.textContent.slice(0,35))), []);
  let guesses = 0, readings = 0, points = 0;
  async function before(c) {
    assert.ok(await el("ctAsk").isVisible());
    assert.ok(await el("ctResult").isHidden());
    assert.ok(await el("ctReveal").isDisabled());
    assert.equal(await page.locator("#ctPlot polyline[points]").count(),0);
    for (const id of ["ctVerdict","ctMeasure","ctTable","ctProgress"]) assert.equal(await text(id),"");
    for (const [id,i] of [["ctDensity",c.s-2],["ctDrive",+c.upper]]) {
      assert.equal(await pick(id,i).getAttribute("aria-pressed"),"true");
      assert.equal(await el(id).locator('[aria-pressed="true"]').count(),1);
    }
    assert.equal(await el("ctChoices").locator('[aria-pressed="true"]').count(),0);
    assert.equal(await text("ctNatural"),(c.s===2 ? "56.5" : "37.5")+" ticks per cycle");
    assert.equal(await text("ctPeriod"),(c.upper ? "18" : "80")+" ticks per cycle");
    await fits();
  }
  async function graph(c) {
    // Read SVG's float32 point lists, cursor, time and exact data values.
    const frames = await page.evaluate(() => {
      const at = id => document.getElementById(id);
      function move(id, value) {
        at(id).value = value;
        at(id).dispatchEvent(new Event("input", {bubbles:true}));
      }
      const rows = [];
      for (let t = 0; t <= 128; ++t) {
        move("ctSite", t%24);
        move("ctSeek", t);
        const lines = ["ctRaw","ctBeat","ctAmp"].map(id => {
          const points = Array.from(at(id).points, p => [p.x,p.y]);
          const value = at(id+"Value");
          return [points,value.dataset.raw,value.textContent];
        });
        const [x,y] = lines[1][0][t%24];
        const cursor = at("ctCursor"), dot = at("ctPoint");
        if (cursor.x1.baseVal.value !== x || cursor.x2.baseVal.value !== x ||
            dot.cx.baseVal.value !== x || Math.abs(dot.cy.baseVal.value-y) > 0.0001)
          throw new Error("wrong cursor at "+t);
        rows.push([at("ctTime").textContent,at("ctLabel").textContent,lines]);
      }
      return rows;
    });
    assert.equal(frames.length,129);
    const limit = Math.max(...cases.filter(row => row.upper === c.upper).flatMap(row =>
      [...row.amplitude,...row.raw.flat().map(Math.abs)]));
    for (const [t,[time,label,lines]] of frames.entries()) {
      assert.equal(time,"Tick "+t+" / 128");
      assert.equal(label,"Stripe "+t%24);
      for (const [i,[pairs,raw,value]] of lines.entries()) {
        const expected = [c.raw[t],c.response[t],c.amplitude][i];
        assert.equal(pairs.length,24);
        for (const [r,[x,y]] of pairs.entries()) {
          assert.equal(x,12.5+25*r);
          assert.ok(Math.abs(y-(100-90*expected[r]/limit)) < 0.0001,"bad vertex "+[t,i,r]);
          points++;
        }
        assert.equal(raw,String(expected[t%24]));
        assert.equal(value,(expected[t%24]/2**24).toFixed(5));
        readings++;
      }
    }
    assert.ok(await el("ctNext").isDisabled());
    await key("Home");
    assert.ok(await el("ctPrev").isDisabled());
    await key("ArrowRight");
    assert.equal(await text("ctTime"),"Tick 1 / 128");
    await click("ctNext");
    assert.equal(await text("ctTime"),"Tick 2 / 128");
    await click("ctPrev");
    assert.equal(await text("ctTime"),"Tick 1 / 128");
    await el("ctSite").press("End");
    assert.equal(await text("ctLabel"),"Stripe 23");
    const rect = await el("ctPlot").boundingBox();
    await el("ctPlot").click({position:{x:rect.width*6.5/24,y:20}});
    assert.equal(await text("ctLabel"),"Stripe 6");
    await click("ctShowRaw");
    assert.ok(await el("ctRaw").isHidden());
    assert.ok(await el("ctBeat").isVisible());
    await click("ctShowRaw");
    assert.ok(await el("ctRaw").isVisible());
  }
  const block = await text("block");
  assert.equal(await tab(12).textContent(),"13. Light cutoff");
  await tab(12).click();
  assert.equal(await text("ctTitle"),"Why some light cannot get in");
  assert.ok(await el("gasView").isHidden());
  assert.equal(await page.evaluate(() => document.activeElement.textContent),"4/64");
  for (const c of cases) {
    if (c.s === 3) await page.setViewportSize({width:360,height:760});
    await pick("ctDensity",c.s-2).click();
    await pick("ctDrive",+c.upper).click();
    for (const choice of [1-Number(c.upper),Number(c.upper)]) {
      await before(c);
      await pick("ctChoices",choice).press("Space");
      assert.equal(await pick("ctChoices",choice).getAttribute("aria-pressed"),"true");
      assert.ok(await el("ctReveal").isEnabled());
      assert.ok(await el("ctResult").isHidden());
      await el("ctReveal").press("Enter");
      assert.equal(await page.evaluate(() => document.activeElement.id),"ctVerdict");
      assert.ok(await el("ctAsk").isHidden());
      const verdict = await text("ctVerdict");
      assert.ok(verdict.startsWith(choice === +c.upper ? "Right." : "You chose"));
      assert.ok(verdict.includes(c.upper ? "above cutoff" : "below cutoff"));
      assert.ok((await text("ctCaption")).includes("extends the fit backward"));
      const measure = c.upper ? (1/Number(c.ratio)).toFixed(1) : (100*Number(c.ratio)).toFixed(1)+"%";
      assert.ok((await text("ctMeasure")).includes(measure));
      await el("ctCompare").locator("summary").click();
      const data = await el("ctTable").locator("td").allTextContents();
      assert.deepEqual(data,cases.filter(x => x.upper === c.upper)
        .flatMap(x => [x.measured,x.ratio].map(v => Number(v).toFixed(3))));
      assert.equal(await el("ctTable").locator(".ct-selected th").textContent(),c.s**2+"/64");
      await fits();
      guesses++;
      if (choice !== +c.upper) await click("ctReset");
      else await graph(c);
    }
  }
  await key("End");
  await click("ctPlay");
  await page.waitForFunction(() => {
    const tick = +document.getElementById("ctSeek").value;
    return tick > 0 && tick < 128;
  });
  await click("ctPlay");
  const stopped = await text("ctTime");
  await page.waitForTimeout(350);
  assert.equal(await text("ctTime"),stopped);
  assert.equal(await text("ctPlay"),"Play");
  await key("End");
  await click("ctPrev");
  await click("ctPlay");
  await page.waitForFunction(() => document.getElementById("ctPlay").textContent === "Play");
  assert.equal(await text("ctTime"),"Tick 128 / 128");
  await el("ctAudit").locator("summary").click();
  await click("ctVerify");
  assert.equal(await text("ctVerify"),"Stop check");
  await click("ctVerify");
  assert.equal(await text("ctProgress"),"Check stopped.");
  await click("ctVerify");
  await click("ctPlay");
  await click("openWaves");
  const paused = await text("ctTime");
  await page.waitForTimeout(350);
  assert.equal(await text("ctTime"),paused);
  assert.equal(await text("ctPlay"),"Play");
  assert.equal(await text("ctProgress"),"Check stopped.");
  await click("openCut");
  await click("ctVerify");
  await key("Home");
  await page.waitForFunction(() => document.getElementById("ctVerify").textContent === "Check raw field",
    null,{timeout:240000});
  const replay = await text("ctProgress");
  assert.equal(replay,"All 3,096 raw samples match.");
  await fits();
  await click("ctQuiz");
  assert.equal(await el("qjump").inputValue(),"39");
  await page.locator('[data-qa="2"]').click();
  assert.equal(await text("qscore"),"Score 1 of 1 answered (42 questions)");
  await click("openCut");
  await click("ctReset");
  await before(cases[3]);
  await tab(13).click();
  assert.equal(await text("qscore"),"Score 1 of 1 answered (42 questions)");
  await tab(0).click();
  assert.equal(await text("block"),block);
  assert.equal(await text("play"),"Play");
  assert.deepEqual(requests.filter(u => !u.startsWith("blob:")),[url]);
  assert.deepEqual(errors,[]);
  assert.deepEqual([guesses,points,readings],[8,37152,1548]);
  console.log(JSON.stringify({offline:true,errors,guesses,points,readings,replay,
    keyboard:true,narrow:true,navigation:true,reset:true}));
}

(async () => {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(),"explorer13-"));
  let browser;
  try {
    const html = path.join(dir,"explorer.html");
    fs.copyFileSync(path.join(__dirname,"explorer.html"),html);
    browser = await chromium.launch();
    await check(browser,pathToFileURL(html).href);
  } finally {
    if (browser) await browser.close();
    fs.rmSync(dir,{recursive:true,force:true});
  }
})().catch(e => { console.error(e); process.exitCode = 1; });
