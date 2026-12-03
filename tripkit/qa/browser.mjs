// Picks the browser `trip qa` drives. Order: TRIP_QA_BROWSER (a path), Playwright's own Chromium if it was
// downloaded, then a Chrome or Edge already on this computer (Edge ships with Windows), so most people never
// download the ~150 MB Playwright Chromium.
import { existsSync } from "node:fs";
import path from "node:path";

const env = process.env;
const win = (...p) => [env["PROGRAMFILES"], env["PROGRAMFILES(X86)"], env.LOCALAPPDATA].filter(Boolean).map(r => path.join(r, ...p));
const SYSTEM = {
  win32: [...win("Microsoft", "Edge", "Application", "msedge.exe"), ...win("Google", "Chrome", "Application", "chrome.exe")],
  darwin: ["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
           "/Applications/Chromium.app/Contents/MacOS/Chromium"],
  linux: ["/usr/bin/google-chrome", "/usr/bin/google-chrome-stable", "/opt/google/chrome/chrome", "/usr/bin/microsoft-edge",
          "/usr/bin/chromium", "/usr/bin/chromium-browser"],
}[process.platform] || [];

// -> {source, path} or null. `source` is "TRIP_QA_BROWSER", "playwright" or "system".
export function findBrowser(chromium) {
  if (env.TRIP_QA_BROWSER) return existsSync(env.TRIP_QA_BROWSER) ? { source: "TRIP_QA_BROWSER", path: env.TRIP_QA_BROWSER } : null;
  try { const p = chromium.executablePath(); if (p && existsSync(p)) return { source: "playwright", path: p }; } catch {}
  const p = SYSTEM.find(existsSync);
  return p ? { source: "system", path: p } : null;
}

export async function launchBrowser(chromium) {
  const b = findBrowser(chromium);
  if (!b) throw new Error("no browser for trip qa: install Chrome or Edge, or run `npx playwright install chromium` in tripkit/qa");
  return chromium.launch(b.source === "playwright" ? {} : { executablePath: b.path });
}
