#!/usr/bin/env node
// Capture a design-concept gallery: page shot, one crop per theme, overflow check,
// rendered text dump for copy_check.py. Mirrors the loop in references/concept-gallery.md.
//
//   node scripts/capture-gallery.mjs --url http://127.0.0.1:3000/design \
//     --root .gallery-root --themes a,b --out /tmp/concept
//
// Playwright must resolve from the project (run it from the project root).

import { chromium } from "playwright";
import { mkdirSync, writeFileSync } from "node:fs";
import { join } from "node:path";

const args = Object.fromEntries(
  process.argv.slice(2).reduce((pairs, token, i, all) => {
    if (token.startsWith("--")) pairs.push([token.slice(2), all[i + 1]]);
    return pairs;
  }, []),
);

const url = args.url ?? "http://127.0.0.1:3000/";
const root = args.root ?? "body";
const themes = (args.themes ?? "").split(",").filter(Boolean);
const out = args.out ?? "concept-captures";
const widths = [
  [1440, 900, "wide"],
  [375, 812, "narrow"],
];

mkdirSync(out, { recursive: true });

const browser = await chromium.launch({
  headless: true,
  args: ["--no-sandbox", "--autoplay-policy=no-user-gesture-required", "--enable-unsafe-webgpu"],
});

const report = {};
for (const [width, height, tag] of widths) {
  const context = await browser.newContext({ viewport: { width, height } });
  // A shell boot or auth gate keys off session storage; a gallery renders without it.
  await context.addInitScript(() => {
    for (const key of Object.keys(sessionStorage)) {
      if (/boot|guest/i.test(key)) sessionStorage.setItem(key, "1");
    }
  });
  const page = await context.newPage();
  const errors = [];
  page.on("pageerror", (error) => errors.push(String(error).slice(0, 140)));
  await page.goto(url, { waitUntil: "networkidle" });
  await page
    .waitForFunction((selector) => document.querySelectorAll(selector).length > 0, root, { timeout: 30000 })
    .catch(() => {});
  await page.waitForTimeout(400);

  const present = await page.evaluate((selector) => document.querySelectorAll(selector).length, root);
  if (!present) {
    // Zero means a gate or a wrong root selector, not a layout bug: do not measure further.
    console.error(`${tag}: root "${root}" not found - the page is probably a gate screen`);
    report[tag] = { rootFound: false };
    await context.close();
    continue;
  }

  await page.screenshot({ path: join(out, `gallery-${tag}.png`), fullPage: true });
  for (const theme of themes) {
    const element = await page.$(`[data-theme="${theme}"]`);
    if (element) await element.screenshot({ path: join(out, `gallery-${tag}-${theme}.png`) });
  }

  report[tag] = await page.evaluate(() => ({
    rootFound: true,
    overflowX: document.documentElement.scrollWidth - window.innerWidth,
    height: document.documentElement.scrollHeight,
  }));
  report[tag].errors = errors;

  if (tag === "wide") {
    writeFileSync(join(out, "rendered-text.txt"), await page.evaluate(() => document.body.innerText));
  }
  await context.close();
}

await browser.close();
console.log(JSON.stringify(report, null, 1));
console.log(`captures in ${out}`);
console.log(`next: python3 scripts/copy_check.py ${join(out, "rendered-text.txt")}`);
