// Usage: node run_qa.mjs <file-or-url> <report.md> [sizes]
// Needs (in tripkit/qa): npm i. Uses Chrome / Edge already on the computer, or Playwright's Chromium if downloaded (browser.mjs).
import { readFileSync, writeFileSync } from "node:fs";
import { pathToFileURL } from "node:url";
import path from "node:path";
import { launchBrowser } from "./browser.mjs";

const [target, out, sizesArg = "1440x900,1280x800,762x842,375x812"] = process.argv.slice(2);
let chromium;
try { ({ chromium } = await import("playwright")); }
catch { console.error("playwright not installed: run bin/setup (or `npm i` in tripkit/qa)"); process.exit(2); }

const url = /^https?:/.test(target) ? target : pathToFileURL(path.resolve(target)).href;
if (url.startsWith("file:")) console.error("warning: file:// cannot load the vector layers (routes, hover); results are not valid for acceptance. Pass a trip folder to `trip qa` or an http:// URL.");
const checks = readFileSync(new URL("./checks.js", import.meta.url), "utf8");
let browser;
try { browser = await launchBrowser(chromium); } catch (e) { console.error(String(e.message || e)); process.exit(2); }
const lines = [`# QA report`, ``, `Target: ${target}`, `Run: ${new Date().toISOString().slice(0, 16).replace("T", " ")}`,
  `Web fonts: Google Fonts blocked, system fonts used (as in mainland China; also keeps results independent of the network)`, ``];
let allOk = true;
for (const s of sizesArg.split(",")) {
  const [w, h] = s.split("x").map(Number);
  const page = await browser.newPage({ viewport: { width: w, height: h }, isMobile: w < 768, hasTouch: w < 768 });
  // Google Fonts is usually unreachable in mainland China, and a flaky font request is not a page bug
  await page.route(/fonts\.(googleapis|gstatic)\.com/, r => r.fulfill({ status: 200, contentType: "text/css", body: "" }));
  const errors = [];
  page.on("pageerror", e => errors.push(String(e)));
  page.on("console", m => { if (m.type() === "error") errors.push(m.text()); });
  await page.goto(url + "#cover", { waitUntil: "load" });
  await page.waitForTimeout(2500);
  await page.addScriptTag({ content: checks });
  const r = await page.evaluate(() => window.__tripQA());
  r.checks.push({ name: "no console errors", ok: errors.length === 0, detail: errors.slice(0, 3).join(" | ") });
  r.ok = r.checks.every(c => c.ok);
  allOk = allOk && r.ok;
  lines.push(`## ${r.size} ${r.ok ? "PASS" : "FAIL"}`, "", "| check | result | detail |", "|---|---|---|",
    ...r.checks.map(c => `| ${c.name} | ${c.ok ? "ok" : "**FAIL**"} | ${String(c.detail ?? "").replace(/\|/g, "/")} |`), "");
  await page.close();
}
await browser.close();
writeFileSync(out, lines.join("\n"));
console.log(lines.join("\n"));
process.exit(allOk ? 0 : 1);
