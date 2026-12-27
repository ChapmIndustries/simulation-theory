/* node viewer/check_lesson11_browser.js
 * The page has only its embedded sources. Node independently reads the
 * Python observations, including the integer graph samples.
 */
"use strict";
const assert = require("node:assert/strict");
const fs = require("node:fs");
const os = require("node:os");
const path = require("node:path");
const { pathToFileURL } = require("node:url");
const { chromium } = require("playwright");
const fixture = require("../tests/fixtures/walk_plasma_lab.json");

const ref = (s, mode) => fixture.cases.find(c => c.s === s && c.mode === mode);
const tenths = v => v === null ? "No cycle" : (v/10).toFixed(1);
const fixed = (n, places) => {
  const digits = Math.abs(n).toString().padStart(places+1, "0");
  return (n < 0 ? "−" : n > 0 ? "+" : "") + digits.slice(0, -places) + "." + digits.slice(-places);
};

async function check(browser, url) {
  const page = await browser.newPage({ offline: true, viewport: { width: 1280, height: 1000 } });
  const requests = [], errors = [];
  page.on("request", r => requests.push(r.url()));
  page.on("pageerror", e => errors.push(e.message));
  page.on("console", m => { if (m.type() === "error") errors.push(m.text()); });
  await page.goto(url);
  const el = id => page.locator("#" + id);
  const text = id => el(id).textContent();
  const click = id => el(id).click();
  const tab = i => page.locator('#tabs [data-l="' + i + '"]').click();
  const choice = i => page.locator("#wpChoices button").nth(i);
  const seek = key => el("wpSeek").press(key);
  const fits = async () => assert.ok(await page.evaluate(() =>
    document.documentElement.scrollWidth <= innerWidth &&
    [...document.querySelectorAll("#plasmaLab button, #wpScope")].every(b => b.scrollWidth <= b.clientWidth+1)));
  const pristine = async () => {
    assert.ok(await el("wpAsk").isVisible());
    assert.ok(await el("wpResult").isHidden());
    assert.ok(await el("wpReveal").isDisabled());
    assert.equal(await page.locator('#wpChoices [aria-pressed="true"]').count(), 0);
    assert.equal(await page.locator("#wpScope polyline[points]").count(), 0);
    assert.equal(await text("wpVerdict"), "");
    assert.equal(await text("wpWindow"), "");
    await fits();
  };
  const seen = new Set();
  let points = 0, readings = 0;

  async function reading(c, t) {
    const [e, v] = c.plot[t];
    assert.equal(await text("wpE"), fixed(e, 6));
    assert.equal(await text("wpV"), fixed(v, 3));
    assert.equal(await text("wpTime"), "Tick " + t + " / 256");
    assert.equal(await el("wpSeek").inputValue(), String(t));
    assert.equal(await el("wpPrev").isDisabled(), t === 0);
    assert.equal(await el("wpNext").isDisabled(), t === 256);
    assert.ok(await page.locator("#wpScope svg").evaluateAll((svgs, k) => svgs.length === 2 && svgs.every(svg => {
      const p = svg.querySelector("polyline").points.getItem(k);
      const dot = svg.querySelector("circle"), cursor = svg.querySelector("line");
      return cursor.x1.baseVal.value === p.x && cursor.x2.baseVal.value === p.x &&
        dot.cx.baseVal.value === p.x && Math.abs(dot.cy.baseVal.value-p.y) < 0.0001;
    }), t));
    readings++;
  }

  async function graph(c) {
    const {s, mode, plot, count, windowCount, windowTenths} = c;
    const label = s + "/" + mode;
    const unit = mode === "feedback-off" ? 400 : [30, 16, 11][s-1];
    assert.equal(await el("wpDensity").inputValue(), String(s));
    assert.equal(await text("wpDensityText"), s*s + "/64");
    assert.equal(await page.locator('#wpModes [aria-pressed="true"]').getAttribute("data-mode"), mode);
    assert.equal(await page.locator('#wpPeriods [aria-pressed="true"] b').textContent(), tenths(c.periodTenths));
    assert.deepEqual(await page.locator("#wpPeriods b").allTextContents(),
      [1,2,3].map(n => tenths(ref(n, mode).periodTenths)));
    assert.equal(await text("wpScale"), "Guides at ±1 and ±" + unit);
    assert.equal(await el("wpCross").isDisabled(), !count);
    const short = windowCount ? windowCount + " downward crossings · " + tenths(windowTenths) +
      " ticks per cycle" : "No crossings";
    assert.equal(await text("wpWindow"), "Graph · 256 ticks · " + short);
    if (count) {
      assert.ok((await text("wpCompare")).includes(count + " downward crossings"));
      assert.match(await text("wpCompare"), /1\/√n/);
    } else {
      assert.match(await text("wpRead"), mode === "feedback-off" ? /walk moves/ : /current stay zero/);
    }

    // SVGPoint is stored as a browser float. Only this geometry check
    // allows drawing error. The two text readings above are exact strings.
    const curves = await page.locator("#wpScope polyline").evaluateAll(lines => lines.map(line => {
      const svg = line.ownerSVGElement, box = svg.getBoundingClientRect(), css = getComputedStyle(line);
      return { points: Array.from(line.points, p => [p.x, p.y]), color: css.stroke,
        visible: box.width > 250 && box.height > 80 && parseFloat(css.strokeWidth) >= 2 &&
          css.visibility === "visible" && css.opacity === "1" };
    }));
    assert.deepEqual(curves.map(g => g.color), ["rgb(96, 228, 223)", "rgb(255, 179, 106)"]);
    for (const [i, g] of curves.entries()) {
      assert.ok(g.visible, label);
      assert.equal(g.points.length, 257);
      for (const [t, [x, y]] of g.points.entries()) {
        const expected = 60 - plot[t][i]*50 / (i ? unit*1000 : 1000000);
        assert.equal(x, 2*t, label);
        assert.ok(y >= 0 && y <= 120 && Math.abs(y-expected) < 0.0001, label + " curve " + i + " tick " + t);
        points++;
      }
    }
    seen.add(label);
    await fits();
  }

  await click("play");
  await tab(10);
  const gas = await text("block");
  assert.ok(await el("gasView").isHidden() && await el("plasmaLab").isVisible());
  assert.deepEqual(JSON.parse(await text("xb3periods")), fixture.cases.map(({s, mode, count, periodTenths}) =>
    ({s, mode, count, periodTenths})));
  await pristine();
  await choice(1).click();
  assert.ok(await el("wpResult").isHidden());
  await el("wpReveal").press("Enter");
  assert.match(await text("wpVerdict"), /chose “At rest”.*east/);
  await reading(ref(1, "full"), 28);
  await click("wpPrev");
  await reading(ref(1, "full"), 27);
  await click("wpNext");
  await reading(ref(1, "full"), 28);
  await click("wpReset");
  await page.setViewportSize({ width: 360, height: 780 });
  await pristine();
  await choice(2).press("Space");
  assert.ok(await el("wpResult").isHidden());
  await click("wpReveal");
  assert.match(await text("wpVerdict"), /^Right!/);
  for (const s of [1, 2, 3]) {
    if (s > 1) await el("wpDensity").press("ArrowRight");
    await reading(ref(s, "full"), s === 1 ? 28 : 256);
    await click("wpCross");
    const k = [28, 14, 9][s-1];
    for (const mode of ["full", "feedback-off", "phase-off"]) {
      const c = ref(s, mode);
      await page.locator('[data-mode="' + mode + '"]').click();
      await graph(c);
      await reading(c, k);
      await seek("Home");
      await reading(c, 0);
      await seek("ArrowRight");
      await seek("ArrowRight");
      await reading(c, 2);
      await seek("End");
      await reading(c, 256);
      // Compare both controls at the connected crossing tick.
      if (mode !== "phase-off") {
        await page.locator('[data-mode="full"]').click();
        await click("wpCross");
      }
    }
    await page.locator('[data-mode="full"]').click();
  }
  assert.equal(seen.size, 9);
  assert.equal(points, 4626);
  await page.locator("#wpPeriods button").first().click();
  await reading(ref(1, "full"), 256);
  await seek("ArrowLeft");
  await click("wpPlay");
  await page.waitForFunction(() => document.getElementById("wpSeek").value === "256");
  assert.equal(await text("wpPlay"), "Play");
  await click("wpPlay");
  await page.waitForFunction(() => {
    const t = +document.getElementById("wpSeek").value;
    return t > 0 && t < 256;
  });
  await click("wpPlay");
  assert.equal(await text("wpPlay"), "Play");
  await click("wpPlay");
  await click("openRecoil");
  const paused = await text("wpTime");
  assert.ok(await el("rcAsk").isVisible());
  await click("openWalk");
  assert.ok(await el("wlAsk").isVisible());
  await click("openLight");
  await click("emPlay");
  await page.waitForFunction(() => document.getElementById("emTime").textContent !== "Tick 0 / 128");
  await click("openPlasma");
  const light = await text("emTime");
  await page.waitForTimeout(320);
  assert.equal(await text("emTime"), light);
  assert.equal(await text("wpTime"), paused);
  assert.equal(await text("wpPlay"), "Play");
  await click("wpQuiz");
  assert.equal(await el("qjump").inputValue(), "33");
  await page.locator('[data-qa="2"]').click();
  assert.equal(await text("qscore"), "Score 1 of 1 answered (42 questions)");
  await click("openPlasma");
  assert.equal(await text("wpTime"), paused);
  await page.locator("#wpPeriods button").last().click();
  await page.locator('[data-mode="phase-off"]').click();
  await click("wpReset");
  await pristine();
  await choice(0).click();
  await click("wpReveal");
  assert.match(await text("wpVerdict"), /chose “West”.*east/);
  await reading(ref(1, "full"), 28);
  assert.equal(await el("wpDensity").inputValue(), "1");
  await tab(13);
  assert.equal(await text("qscore"), "Score 1 of 1 answered (42 questions)");
  await tab(0);
  assert.equal(await text("block"), gas);
  assert.ok(await el("gasView").isVisible());
  assert.equal(await text("play"), "Play");
  assert.deepEqual(requests, [url]);
  assert.deepEqual(errors, []);
  console.log(JSON.stringify({ offline:true, requests:requests.length, errors, histories:seen.size, points, readings,
    predictions:true, keyboard:true, narrow:true, navigation:true, reset:true }));
}

(async () => {
  const browser = await chromium.launch();
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), "explorer11-"));
  try {
    const html = path.join(dir, "explorer.html");
    fs.copyFileSync(path.join(__dirname, "explorer.html"), html);
    await check(browser, pathToFileURL(html).href);
  } finally {
    await browser.close();
    fs.rmSync(dir, { recursive:true, force:true });
  }
})().catch(error => { console.error(error); process.exitCode = 1; });
