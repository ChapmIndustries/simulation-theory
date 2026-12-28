/* Copy only explorer.html into an empty directory. Keep the independent
 * Python oracle in Node, outside the offline browser. */
"use strict";
const assert = require("node:assert/strict");
const fs = require("node:fs");
const os = require("node:os");
const path = require("node:path");
const {pathToFileURL} = require("node:url");
const {chromium} = require("playwright");
const oracle = require("../tests/fixtures/walk_light_turn.json");

async function check(browser,url) {
  const page = await browser.newPage({offline:true,reducedMotion:"reduce",viewport:{width:1280,height:940}});
  const errors = [], requests = [];
  page.on("pageerror",e => errors.push(e.message));
  page.on("console",m => { if (m.type() === "error") errors.push(m.text()); });
  page.on("request",r => requests.push(r.url()));
  await page.goto(url);
  const el = id => page.locator("#"+id);
  const text = id => el(id).textContent();
  const click = id => el(id).click();
  const tab = i => page.locator('#tabs button[data-l="'+i+'"]');
  const modeButton = name => el("trModes").locator('button[data-tr-mode="'+name+'"]');
  const key = name => el("trSeek").press(name);
  const fits = async () => {
    const bad = await page.evaluate(() => {
      const parts = document.querySelectorAll("#turnLab, #trScope, #turnLab button, #turnLab .tr-clock, #trControls");
      return [document.documentElement,...parts].filter(n => n.scrollWidth > n.clientWidth+1)
        .map(n => n.id || n.textContent.trim().slice(0,25));
    });
    assert.deepEqual(bad,[],"horizontal overflow");
  };
  async function concealed() {
    assert.ok(await el("trAsk").isVisible());
    assert.ok(await el("trResult").isHidden());
    assert.ok(await el("trReveal").isDisabled());
    for (const id of ["trVerdict","trClocks","trGap","trPrecision","trFieldNE","trFieldSE","trProgress"])
      assert.equal(await text(id),"");
    assert.equal(await page.locator("#trGraph polyline").count(),0);
    assert.equal(await page.locator('#trChoices [aria-pressed="true"]').count(),0);
    await fits();
  }
  async function direction(name) {
    const chosen = page.locator('#trDirections [aria-pressed="true"]');
    assert.equal(await chosen.textContent(),name);
    const m = await el("trRotor").evaluate(e => {
      const a = e.getCTM(), b = e.ownerSVGElement.getCTM().inverse().multiply(a);
      return [b.a,b.b,b.e + b.a*140 + b.c*80,b.f + b.b*140 + b.d*80];
    });
    const sign = name === "NE" ? -1 : 1;
    assert.ok(m[0] > 0 && Math.abs(m[1]/m[0] - sign/2) < 1e-5,"wrong mirror angle");
    assert.ok(Math.abs(m[2]-140)<0.001 && Math.abs(m[3]-80)<0.001,"pivot moved");
    assert.equal(await text("trAimText"),name+" · 2 right, 1 "+(sign < 0 ? "up" : "down"));
  }
  let predictions = 0, readings = 0, vertices = 0, replayed = 0;
  async function compare(mode) {
    const cases = oracle.cases.filter(c => c.mode === mode);
    assert.deepEqual(cases.map(c => c.tag),["NE","SE"]);
    const scale = Math.max(...cases.flatMap(c => c.trace.map(Math.abs)));
    const {lines,frames} = await page.evaluate(() => {
      const at = id => document.getElementById(id), tags = ["NE","SE"];
      const lines = tags.map(tag => Array.from(at("trTrace"+tag).points,p => [p.x,p.y]));
      const frames = [];
      for (let t=0; t<=64; ++t) {
        at("trSeek").value = String(t);
        at("trSeek").dispatchEvent(new Event("input",{bubbles:true}));
        const cursor = at("trCursor");
        frames.push({
          time:at("trTime").textContent, x:[cursor.x1.baseVal.value,cursor.x2.baseVal.value],
          rows:tags.map(tag => {
            const value = at("trField"+tag), dot = at("trPoint"+tag);
            const hand = at("trHand"+tag).transform.baseVal.getItem(0);
            return {raw:value.dataset.raw,display:value.textContent,angle:hand.angle,
              laps:at("trCycles"+tag).textContent,point:[dot.cx.baseVal.value,dot.cy.baseVal.value]};
          })
        });
      }
      return {lines,frames};
    });
    assert.equal(frames.length,65);
    for (const [i,c] of cases.entries()) {
      assert.equal(await text("trRate"+c.tag),c.rate);
      assert.equal(lines[i].length,65);
      for (const [t,v] of c.trace.entries()) {
        const [x,y] = lines[i][t], frame = frames[t], row = frame.rows[i];
        assert.equal(x,10+7.5*t);
        assert.ok(Math.abs(y-(39+78*i-34*v/scale)) < 1e-4,"trace height "+[mode,c.tag,t]);
        vertices++;
        assert.equal(frame.time,"Tick "+t+" / 64");
        assert.deepEqual(frame.x,[x,x]);
        assert.deepEqual(row.point,[x,y]);
        assert.equal(row.raw,String(v));
        assert.equal(row.display,(v/2**24).toFixed(5));
        const rad = Number(c.rate)*t;
        assert.ok(Math.abs(row.angle-rad*180/Math.PI)<0.0002,"hand "+[mode,c.tag,t]);
        assert.equal(row.laps,(rad/(2*Math.PI)).toFixed(3)+" cycles");
        readings++;
      }
    }
    assert.ok(await el("trNext").isDisabled());
    await click("trMirror");
    await direction("SE");
    assert.equal(await el("trClocks").locator(".tr-focus").getAttribute("id"),"trClockSE");
    assert.equal(await text("trTime"),"Tick 64 / 64");
    await el("trDirections").locator("button").first().press("Space");
    await direction("NE");
    await key("Home");
    assert.ok(await el("trPrev").isDisabled());
    await key("ArrowRight");
    assert.equal(await text("trTime"),"Tick 1 / 64");
    await click("trNext");
    assert.equal(await text("trTime"),"Tick 2 / 64");
    await click("trPrev");
    assert.equal(await text("trTime"),"Tick 1 / 64");
    const box = await el("trGraph").boundingBox();
    await el("trGraph").click({position:{x:box.width/2,y:box.height/3}});
    assert.equal(await text("trTime"),"Tick 32 / 64");
    await el("trAudit").locator("summary").click();
    if (mode === "full") {
      for (const token of [oracle.measured,oracle.predicted,"0.009424672"])
        assert.ok((await text("trPrecision")).includes(token));
    }
    await fits();
    await click("trVerify");
    await page.waitForFunction(() => document.getElementById("trVerify").textContent === "Check both curves",
      null,{timeout:240000});
    assert.equal(await text("trProgress"),"All 130 field readings match.");
    replayed += 130;
  }

  const block = await text("block");
  assert.equal(await tab(13).textContent(),"14. Turning light");
  await tab(13).click();
  assert.ok(await el("gasView").isHidden());
  assert.equal(await page.evaluate(() => document.activeElement.textContent),"NE");
  await direction("NE");
  await el("trMirror").press("Enter");
  await direction("SE");
  await click("trMirror");
  await direction("NE");
  for (const mode of ["feedback-off","phase-off","full"]) {
    if (mode === "phase-off") await page.setViewportSize({width:360,height:780});
    if (mode === "full") await page.setViewportSize({width:320,height:750});
    await modeButton(mode).click();
    assert.equal(await modeButton(mode).getAttribute("aria-pressed"),"true");
    assert.equal(await page.locator('#trModes [aria-pressed="true"]').count(),1);
    for (const guess of ["NE","tie","SE"]) {
      await concealed();
      const choice = page.locator('[data-tr-guess="'+guess+'"]');
      await choice.press("Space");
      assert.equal(await choice.getAttribute("aria-pressed"),"true");
      assert.ok(await el("trResult").isHidden());
      assert.ok(await el("trReveal").isEnabled());
      await el("trReveal").press("Enter");
      assert.equal(await page.evaluate(() => document.activeElement.id),"trVerdict");
      const verdict = await text("trVerdict");
      assert.ok(verdict.startsWith(guess === (mode === "full" ? "SE" : "tie") ? "Right." : "You chose"));
      assert.ok(verdict.includes(mode === "full" ? "SE beats 2.04% faster" : "same rhythm"));
      assert.ok((await text("trGap")).includes(mode === "full" ? oracle.measured : "0.000000000"));
      assert.equal(await text("trTime"),"Tick 0 / 64");
      await fits();
      predictions++;
      if (guess !== "SE") await click("trReset");
    }
    await compare(mode);
  }
  await key("End");
  await click("trPlay");
  await page.waitForFunction(() => Number(document.getElementById("trSeek").value) > 0 &&
    Number(document.getElementById("trSeek").value) < 64);
  await click("trPlay");
  const paused = await text("trTime");
  await page.waitForTimeout(370);
  assert.equal(await text("trTime"),paused);
  assert.equal(await text("trPlay"),"Play");
  await key("End");
  await click("trPrev");
  await click("trPlay");
  await page.waitForFunction(() => document.getElementById("trPlay").textContent === "Play");
  assert.equal(await text("trTime"),"Tick 64 / 64");
  // Interrupt synchronously so even a fast worker cannot finish before cancellation.
  await page.evaluate(() => {
    const b = document.getElementById("trVerify");
    b.click();
    b.click();
  });
  assert.equal(await text("trProgress"),"Check stopped.");
  await page.evaluate(() => {
    for (const id of ["trVerify","trPlay","openCut"]) document.getElementById(id).click();
  });
  const stopped = await text("trTime");
  await page.waitForTimeout(350);
  assert.ok(await el("turnLab").isHidden());
  assert.equal(await text("trTime"),stopped);
  assert.equal(await text("trPlay"),"Play");
  assert.equal(await text("trProgress"),"Check stopped.");
  await click("openTurn");
  await click("trQuiz");
  assert.equal(await el("qjump").inputValue(),"42");
  await page.locator('[data-qa="1"]').click();
  assert.equal(await text("qscore"),"Score 1 of 1 answered (48 questions)");
  await click("openTurn");
  await click("trReset");
  await concealed();
  await tab(15).click();
  assert.equal(await text("qscore"),"Score 1 of 1 answered (48 questions)");
  await tab(0).click();
  assert.equal(await text("block"),block);
  assert.equal(await text("play"),"Play");
  assert.deepEqual(errors,[]);
  assert.deepEqual(requests.filter(u => !u.startsWith("blob:")),[url]);
  assert.deepEqual([predictions,vertices,readings,replayed],[9,390,390,390]);
  console.log(JSON.stringify({offline:true,errors,predictions,vertices,readings,replayed,
    keyboard:true,mirror:true,narrow:true,navigation:true,reset:true}));
}

(async () => {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(),"explorer14-"));
  let browser;
  try {
    const html = path.join(dir,"explorer.html");
    fs.copyFileSync(path.join(__dirname,"explorer.html"),html);
    assert.ok(fs.statSync(html).size < 1300000);
    browser = await chromium.launch();
    await check(browser,pathToFileURL(html).href);
  } finally {
    if (browser) await browser.close();
    fs.rmSync(dir,{recursive:true,force:true});
  }
})().catch(e => { console.error(e); process.exitCode = 1; });
